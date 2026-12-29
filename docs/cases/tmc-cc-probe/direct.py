"""Experimental readers for trusted synthetic fixtures; no discovery or writes."""

import json
import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class Cursor:
    source: tuple
    offset: int
    anchor: bytes


def anchor(stream, end):
    stream.seek(max(0, end - 256))
    return sha256(stream.read(min(end, 256))).digest()


def follow(path, sid, cursor=None, limit=65536, batch=64):
    """Only return complete lines. A caller commits the returned cursor after use."""
    if limit < 1 or batch < 1:
        raise ValueError("positive limits required")
    with path.open("rb") as f:
        stat = os.fstat(f.fileno())
        source = (str(path.resolve()), stat.st_dev, stat.st_ino, sid)
        if cursor:
            if (
                cursor.source != source
                or cursor.offset > stat.st_size
                or cursor.anchor != anchor(f, cursor.offset)
            ):
                raise ValueError("stale cursor")
            f.seek(cursor.offset)
        rows = []
        for _ in range(batch):
            start = f.tell()
            line = f.readline(limit + 1)
            if not line:
                break
            large = len(line) > limit
            while large and line and not line.endswith(b"\n"):
                line = f.readline(limit + 1)
            if not line.endswith(b"\n"):
                f.seek(start)
                break
            if large:
                if start == 0:
                    raise ValueError("missing identity")
                rows.append((start, "oversize", None))
                continue
            try:
                item = json.loads(line)
                if not isinstance(item, dict):
                    raise ValueError
            except (ValueError, RecursionError):
                if start == 0:
                    raise ValueError("missing identity")
                rows.append((start, "invalid", None))
                continue
            kind = item.get("type", "unknown")
            data = item.get("payload")
            if start == 0 or kind == "session_meta":
                if (
                    kind != "session_meta"
                    or not isinstance(data, dict)
                    or data.get("id") != sid
                ):
                    raise ValueError("session mismatch")
            rows.append((start, kind, data))
        end = f.tell()
        return rows, Cursor(source, end, anchor(f, end)), end < stat.st_size


def snapshot(path, sid, generation=None):
    """Read one explicitly selected session. Keys locate rows within this source."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("pragma query_only=on")
        db.execute("pragma trusted_schema=off")
        db.execute("begin")
        tables = {
            r[0]
            for r in db.execute("select name from sqlite_schema where type='table'")
        }
        hits = [
            v
            for v, t in [(1, "session"), (2, "session_v2")]
            if t in tables
            and generation in (None, v)
            and db.execute(f"select 1 from {t} where id=?", (sid,)).fetchone()
        ]
        if len(hits) != 1:
            raise ValueError("ambiguous or absent session")
        v = hits[0]
        prefix = "session_" if v == 2 else ""
        m, p = prefix + "message", prefix + "part"
        if not {m, p} <= tables:
            raise ValueError("incomplete schema")
        fields = "type,seq" if v == 2 else "NULL,time_created"
        result = {}
        for mid, role, order, raw in db.execute(
            f"select id,{fields},data from {m} where session_id=? order by 3,id", (sid,)
        ):
            data = json.loads(raw)
            result[(m, mid)] = (role or data.get("role"), order, data)
        columns = {r[1] for r in db.execute(f"pragma table_info({p})")}
        call = "call_id" if "call_id" in columns else "NULL"
        key = "ordinal" if v == 2 else "id"
        for mid, k, c, raw in db.execute(
            f"select message_id,{key},{call},data from {p} where session_id=? order by 1,2",
            (sid,),
        ):
            where = (p, mid, k)
            if where in result or (m, mid) not in result:
                raise ValueError("unresolved part")
            result[where] = (c, json.loads(raw))
        stat = path.stat()
        return (str(path.resolve()), stat.st_dev, stat.st_ino, sid, v), result


def diff(old, new):
    """Report observed changes only, without guessing what happened between polls."""
    (src, a), (dst, b) = old, new
    if src != dst:
        raise ValueError("different sources")
    return {
        "added": b.keys() - a.keys(),
        "removed": a.keys() - b.keys(),
        "changed": {k for k in a.keys() & b.keys() if a[k] != b[k]},
    }
