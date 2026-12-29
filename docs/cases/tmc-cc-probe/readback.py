"""V2 bounded evidence experiment for trusted local fixtures, not a security sandbox."""

import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

# Match before searching or clipping. Only expose selected text, never arbitrary JSON keys.
_PRIVATE = re.compile(
    r"(?i)(?:\b(?:set-cookie|cookie|authorization)\s*:\s*[^\r\n]+"
    r"|\b(?:authorization|password|passwd|secret|api[_-]?key|(?:access[_-]?)?token|cookie)"
    r"""["']?\s*[:=]\s*(?:bearer\s+|basic\s+)?(?:"[^"\r\n]*"|'[^'\r\n]*'|[^\r\n,;]+)"""
    r"|\b(?:bearer|basic)\s+[^\s,;]+|\b(?:sk-|ghp_|github_pat_)[a-z0-9_-]+"
    r"|data:[^,\s]{1,128};base64,[a-z0-9+/=]+)"
)


def texts(data):
    if isinstance(data, list):
        for child in data:
            yield from texts(child)
    elif isinstance(data, str):
        yield data
    elif isinstance(data, dict):
        if data.get("type") in (
            "input_image",
            "image",
            "file",
            "reasoning",
            "thinking",
        ):
            return
        for key in (
            "payload",
            "text",
            "content",
            "output",
            "message",
            "summary",
            "state",
        ):
            if key in data:
                yield from texts(data[key])


@dataclass(frozen=True)
class Budget:
    hits: int = 3
    chars: int = 300
    line: int = 300
    wire: int = 4096
    records: int = 64
    record_bytes: int = 8 * 1024 * 1024

    def __post_init__(self):
        if (
            min(self.hits, self.chars, self.line, self.records, self.record_bytes) < 1
            or self.wire < 256
        ):
            raise ValueError("invalid budget")


class OutputLimit(Exception):
    """Host must stop requesting pages for this task."""


class OutputMeter:
    """Host-owned counter shared across sequential retries and session switches."""

    def __init__(self, limit=65536):
        if type(limit) is not int or limit < 1:
            raise ValueError("invalid output limit")
        self.limit = limit
        self.used = 0

    def check(self, size):
        if self.used + size > self.limit:
            raise OutputLimit("cumulative output exhausted")


def stamp(path):
    s = path.stat()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf8")


class Readback:
    """Host creates one single-query grant. Host owns this object, not the caller."""

    def __init__(self, path, sid, kind, term, *, allowed, budget=Budget(), meter=None):
        self.meter = meter if meter is not None else OutputMeter()
        if (
            kind not in ("jsonl", "sqlite")
            or not sid
            or not term
            or len(term) > min(budget.line, budget.chars)
        ):
            raise ValueError("invalid request")
        self.path = Path(path).absolute()
        self.sid, self.kind, self.term, self.allowed, self.b = (
            sid,
            kind,
            term,
            allowed,
            budget,
        )
        self.closed = False
        self.token = None
        self.pos = (0, None, 0, 0)
        self._permit()
        self.target = self.path.resolve(strict=True)
        if self.target != self.path:
            raise PermissionError("authorize the resolved file directly")
        self.signature = self._signature()
        self._check()

    def _signature(self):
        wal = Path(str(self.target) + "-wal")
        return (
            stamp(self.target),
            stamp(wal) if self.kind == "sqlite" and wal.exists() else None,
        )

    def revoke(self):
        self.closed = True
        self.token = None

    def _permit(self):
        if self.closed or not self.allowed(self.path, self.sid, self.kind):
            self.revoke()
            raise PermissionError("read not authorized")

    def _check(self):
        self._permit()
        if self.path.resolve() != self.target or self._signature() != self.signature:
            self.revoke()
            raise ValueError("source changed")

    def _lines(self):
        with self.target.open("rb") as stream:
            s = os.fstat(stream.fileno())
            if (s.st_dev, s.st_ino) != self.signature[0][:2]:
                raise ValueError("source changed")
            header = stream.readline(65537)
            if len(header) > 65536:
                raise ValueError("invalid header")
            meta = json.loads(header)
            if meta.get("type") != "session_meta" or meta["payload"]["id"] != self.sid:
                raise PermissionError("session mismatch")
            stream.seek(self.pos[1] or stream.tell())
            while True:
                self._permit()
                offset = stream.tell()
                line = stream.readline(self.b.record_bytes + 1)
                if not line:
                    return
                if len(line) > self.b.record_bytes:
                    # Do not skip across an unparsed session boundary.
                    yield 0, "jsonl", offset, None, "oversize"
                    return
                if not line.endswith(b"\n"):
                    yield 0, "jsonl", offset, None, "partial"
                    return
                yield 0, "jsonl", offset, line, None

    def _database(self):
        with closing(
            sqlite3.connect(self.target.as_uri() + "?mode=ro", uri=True)
        ) as db:
            db.execute("pragma query_only=on")
            db.execute("pragma trusted_schema=off")
            db.execute("begin")
            tables = {
                x[0]
                for x in db.execute("select name from sqlite_schema where type='table'")
            }
            prefixes = [
                p
                for t, p in (("session", ""), ("session_v2", "session_"))
                if t in tables
                and db.execute(f"select 1 from {t} where id=?", (self.sid,)).fetchone()
            ]
            if len(prefixes) != 1:
                raise PermissionError("absent or ambiguous session")
            for idx, suffix in enumerate(("message", "part")):
                if idx < self.pos[0]:
                    continue
                table = prefixes[0] + suffix
                if table not in tables:
                    raise ValueError("unsupported schema")
                query = f"""select rowid,case when length(cast(data as blob))<=? then data end
                    from {table} where session_id=?"""
                args = [self.b.record_bytes, self.sid]
                if idx == self.pos[0] and self.pos[1] is not None:
                    query += " and rowid>=?"
                    args.append(self.pos[1])
                for row, raw in db.execute(query + " order by rowid", args):
                    self._permit()
                    yield (
                        idx,
                        table,
                        row,
                        raw,
                        ("oversize_or_null" if raw is None else None),
                    )

    def page(self, token=None):
        """Return one UTF-8 JSON envelope; cursors never contain raw source data."""
        self._check()
        if token != self.token:
            raise PermissionError("invalid continuation")

        def check_output(size):
            try:
                self.meter.check(size)
            except OutputLimit:
                self.revoke()
                raise

        check_output(1)
        hits = []
        gaps = {}
        ticket = secrets.token_hex(16)

        def pack(items, next_id):
            return encode({"v": 2, "hits": items, "gaps": gaps, "next": next_id})

        def finish(position=None):
            result = pack(hits, ticket if position else None)
            if len(result) > self.b.wire:
                raise ValueError("budget too small")
            self._check()
            check_output(len(result))
            self.meter.used += len(result)
            if position:
                self.pos, self.token = position, ticket
            else:
                self.revoke()
            return result

        reader = self._lines if self.kind == "jsonl" else self._database
        with closing(reader()) as records:
            for count, (idx, table, key, raw, gap) in enumerate(records):
                self._permit()
                resume = self.pos[2:] if (idx, key) == self.pos[:2] else (0, 0)
                if count >= self.b.records:
                    return finish((idx, key, 0, 0))
                if not gap:
                    try:
                        data = json.loads(raw)
                    except (ValueError, RecursionError):
                        gap = "invalid"
                if gap:
                    previous = gaps.get(gap, 0)
                    gaps[gap] = previous + 1
                    if len(pack(hits, ticket)) > self.b.wire:
                        if previous:
                            gaps[gap] = previous
                        else:
                            del gaps[gap]
                        return finish((idx, key, 0, 0))
                    continue
                if (
                    table == "jsonl"
                    and isinstance(data, dict)
                    and data.get("type") == "session_meta"
                ):
                    raise PermissionError("second session")
                for field, text in enumerate(texts(data)):
                    if field < resume[0]:
                        continue
                    self._permit()
                    safe = _PRIVATE.sub("[MASK]", text)
                    start = resume[1] if field == resume[0] else 0
                    while (at := safe.find(self.term, start)) >= 0:
                        self._permit()
                        position = (idx, key, field, at)
                        if len(hits) >= self.b.hits:
                            return finish(position)
                        width = min(self.b.chars, self.b.line, len(safe))
                        while True:
                            left = max(
                                0,
                                min(
                                    at - (width - len(self.term)) // 2,
                                    len(safe) - width,
                                ),
                            )
                            item = {
                                "source": table,
                                "key": key,
                                "field": field,
                                "at": at,
                                "from": left,
                                "cut": width < len(safe),
                                "text": safe[left : left + width],
                            }
                            if len(pack(hits + [item], ticket)) <= self.b.wire:
                                break
                            if hits:
                                return finish(position)
                            if width <= len(self.term):
                                raise ValueError("budget too small for match")
                            width = max(len(self.term), width // 2)
                        hits.append(item)
                        start = at + len(self.term)
        return finish()
