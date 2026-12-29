"""Cross-check the synthetic Go driver against Python, Windows x64."""

import json
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from statistics import median
from time import perf_counter
from threading import Timer
from bench_distribution import peak
from test_active import ActiveTests
from test_readback import ReadbackTests, TERM, PRIVATE


@contextmanager
def process(root):
    with subprocess.Popen(
        [EXE], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as p:
        timer = Timer(90, p.kill)
        timer.start()

        def send(op, **kwargs):
            p.stdin.write(json.dumps(dict(op=op, **kwargs)).encode() + b"\n")
            p.stdin.flush()
            raw = p.stdout.readline().rstrip(b"\r\n")
            if not raw:
                raise RuntimeError("driver stopped")
            return raw

        try:
            yield send, p.pid
        finally:
            p.communicate(timeout=10)
            timer.cancel()
        if p.returncode:
            raise RuntimeError(p.returncode)


def eq(a, b):
    if a != b:
        raise AssertionError((str(a)[:220], str(b)[:220]))


def grant(send, r, **opts):
    return send(
        "open",
        path=r.path.name,
        sid=r.sid,
        kind=r.kind,
        term=r.term,
        budget={k.replace("_", ""): v for k, v in vars(r.b).items()},
        **opts,
    )


def compare(send, r):
    eq(grant(send, r), b"ok")
    a = b = None
    for _ in range(100):
        raw = send("page", token=b)
        ref = r.page(a)
        eq(len(raw), len(ref))
        left, right = json.loads(ref), json.loads(raw)
        a, b = left.pop("next"), right.pop("next")
        eq(bool(a), bool(b))
        eq(left, right)
        if not b:
            return
    raise AssertionError("stalled")


def regression():
    c = ReadbackTests()
    try:
        c.setUp()
        c.add(
            f'Authorization: Bearer {PRIVATE}\n{TERM} api_key="{PRIVATE}" ; password={PRIVATE}\nCookie: {PRIVATE}\n{TERM} sk-{PRIVATE} data:image/png;base64,QUJD'
        )
        with process(c.log.parent) as (send, _):
            for path in (c.log, c.db):
                for term in (TERM, PRIVATE, "AAAA", "OUTPUT_OK"):
                    compare(send, c.reader(path, term))
                r = c.reader(path, hits=1)
                eq(grant(send, r, stop=5), b"ok")
                eq(send("page"), b"denied")
                eq(grant(send, r), b"ok")
                ticket = json.loads(send("page"))["next"]
                eq(send("page"), b"denied")
                eq(send("revoke"), b"ok")
                eq(send("page", token=ticket), b"denied")
            c.add(('"\n中' + TERM) * 30)
            for path in (c.log, c.db):
                compare(send, c.reader(path, hits=4, wire=330, line=30, records=2))
            with c.log.open("ab") as f:
                f.write(b'not-json\n{"unfinished":')
            compare(send, c.reader(c.log))
            c.add("X" * 10000)
            for path in (c.log, c.db):
                compare(send, c.reader(path, record_bytes=2048))
            with c.log.open("ab") as f:
                f.write(b'{"type":"session_meta","payload":{"id":"other"}}\n')
            eq(grant(send, c.reader(c.log, "absent")), b"ok")
            eq(send("page"), b"denied")
    finally:
        c.doCleanups()


def active():
    for kind in ("jsonl", "sqlite"):
        c = ActiveTests()
        try:
            c.setUp()
            with process(c.log.parent) as (send, pid):
                samples = []
                for i in range(7):
                    eq(grant(send, c.reader(kind)), b"ok")
                    t = json.loads(send("page"))["next"]
                    if i < 6:
                        c.append(c.active, f"hit {i}")
                    elif kind == "jsonl":
                        offset = c.log.read_bytes().index(b"hit 0")
                        with c.log.open("r+b") as f:
                            f.seek(offset)
                            f.write(b"hit Z")
                    else:
                        c.writer.execute(
                            "update session_message set data=replace(data,'hit 0','hit Z')"
                        )
                        c.writer.commit()
                    eq(send("page", token=t), b"changed")
                    ref = c.collect(kind)
                    start = perf_counter()
                    eq(grant(send, c.reader(kind)), b"ok")
                    token = None
                    found = []
                    for _ in range(16):
                        result = json.loads(send("page", token=token))
                        found.extend(h["text"] for h in result["hits"])
                        token = result["next"]
                        if not token:
                            break
                    samples.append((perf_counter() - start) * 1000)
                    eq(token, None)
                    eq(found, ref)
                print(
                    kind,
                    "active median ms, max MiB",
                    round(median(samples), 2),
                    round(peak(pid), 2),
                )
                eq(grant(send, c.reader(kind)), b"ok")
                token = json.loads(send("page"))["next"]
                c.active = "b"
                eq(grant(send, c.reader(kind)), b"ok")
                eq(send("page", token=token), b"denied")
                compare(send, c.reader(kind))
            size = len(c.reader(kind).page())
            for limit in (size - 1, size, size + 1):
                with process(c.log.parent) as (send, _):
                    eq(grant(send, c.reader(kind), limit=limit), b"ok")
                    raw = send("page")
                    if limit < size:
                        eq(raw, b"limit")
                    else:
                        eq(len(raw), size)
                        eq(send("page", token=json.loads(raw)["next"]), b"limit")
                        c.active = "ses_test2"
                        eq(grant(send, c.reader(kind)), b"ok")
                        eq(send("page"), b"limit")
                        c.active = "b"
        finally:
            c.doCleanups()


def bench():
    c = ReadbackTests()
    try:
        c.setUp()
        for large in (False, True, "masked"):
            if large:
                if large == "masked":
                    c.doCleanups()
                    c = ReadbackTests()
                    c.setUp()
                c.add(
                    "A" * 1_800_000
                    + TERM
                    + "中" * 400
                    + TERM
                    + "B" * 1_900_000
                    + TERM
                    + (" password=PRIVATE" if large == "masked" else "")
                )
            for path in (c.log, c.db):
                times = []
                peaks = []
                for i in range(6):
                    r = c.reader(
                        path,
                        TERM if large else "FIX_LATER",
                        hits=1,
                        chars=120,
                        line=90,
                        wire=320,
                    )
                    expected = list(c.pages(r))
                    eq(sum(len(x["hits"]) for x in expected), 3 if large else 1)
                    start = perf_counter()
                    with process(path.parent) as (send, pid):
                        eq(grant(send, r), b"ok")
                        token = None
                        for page in expected:
                            raw = send("page", token=token)
                            eq(len(raw) <= 320, True)
                            result = json.loads(raw)
                            token = result.pop("next")
                            eq(bool(token), bool(page.pop("next")))
                            eq(result, page)
                        times.append((perf_counter() - start) * 1000)
                        peaks.append(peak(pid))
                print(
                    path.suffix,
                    "masked" if large == "masked" else "large" if large else "small",
                    "first/median ms,max MiB",
                    *(round(x, 2) for x in (times[0], median(times), max(peaks))),
                    flush=True,
                )
    finally:
        c.doCleanups()


if __name__ == "__main__":
    EXE = Path(sys.argv[1]).resolve(strict=True)
    regression()
    active()
    print("regression and active OK", flush=True)
    bench()
