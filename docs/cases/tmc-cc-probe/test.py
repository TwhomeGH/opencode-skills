"""Synthetic Windows-only characterization tests. No host sessions are opened."""

import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path
from hashlib import sha256

from fixtures import TAILS, codex, fixture

D = json.dumps


def case(path, sid=""):
    def mark():
        return sha256(path.read_bytes()).hexdigest()

    before = mark()
    t = time.monotonic()
    a = subprocess.run(
        [
            str(Path("probe.exe").resolve()),
            str(path) + sid,
        ],
        capture_output=True,
        env=env,
        timeout=15,
    )
    # Keep the CLI comparison outside the standalone probe's PATH.
    cli = subprocess.run(
        [str(wd.parent / "cccat.exe"), str(path) + sid],
        env=env,
        capture_output=True,
        timeout=15,
    )
    assert (cli.returncode == 0) == (a.returncode == 0), cli.stderr[:150]
    if not cli.returncode:
        assert b"FIRST_ONLY" in cli.stdout and b"OUTPUT_OK" in cli.stdout
    assert before == mark()
    expected_failure = path.name == "backup.db" or (
        path.name == "opencode-mix.db" and sid == "#ses_test1"
    )
    assert bool(a.returncode) == expected_failure, a.stderr[:150]
    if a.returncode:
        print(path.name, "ERROR", a.stderr[:145])

        return
    j = json.loads(a.stdout)
    s = D(j["events"])
    raw = j["native"]
    print(
        path.name,
        sid,
        len(j["events"]),
        round(1000 * (time.monotonic() - t)),
        j["writeError"],
        [x for x in keys if x in s],
        [x for x in keys if x in raw],
    )
    assert j["writeError"] == "<nil>"
    assert all(
        s.index(k) >= 0
        for k in ["FIRST_ONLY", "call_123", "OUTPUT_OK", "compact_boundary"]
    )
    assert s.index("FIRST_ONLY") < s.index(
        "WAL_LIVE" if "WAL_LIVE" in keys else "FIX_LATER"
    )
    if not sid:
        assert len(j["events"]) == 7 and "input_image" in s and "31337" in s
        assert "FAKE_PRIVATE" in s and "DONE_SUM" in raw
    if sid.endswith("2"):
        assert "FAIL_REASON" in raw and "FAIL_REASON" not in s
        assert "COLUMN_ONLY" not in raw and "COLUMN_ONLY" not in s
        assert sum(e.get("subtype") == "compact_boundary" for e in j["events"]) == 2
        assert any(e.get("isApiErrorMessage") for e in j["events"])
        print(
            "compaction flags:",
            [
                (x.get("uuid"), x.get("isApiErrorMessage"), list(x.keys()))
                for x in j["events"]
                if x.get("subtype") == "compact_boundary"
            ][:2],
        )


keys = [
    "COLUMN_ONLY",
    "FIRST_ONLY",
    "FIX_LATER",
    "call_123",
    "OUTPUT_OK",
    "compact_boundary",
    "DONE_SUM",
    "FAIL_REASON",
    "failed",
    "msg_2",
    "FAKE_PRIVATE",
    "input_image",
    "31337",
]
with tempfile.TemporaryDirectory(dir=".") as work:
    wd = Path(work).resolve()
    shutil.copy("probe.exe", wd)
    os.chdir(wd)
    env = {k: os.environ[k] for k in ["SystemRoot", "WINDIR"] if k in os.environ}
    env.update(PATH="", HOME=str(wd), USERPROFILE=str(wd))
    path = Path("rollout-2026-01-01-test.jsonl")
    codex(path)
    case(path)
    clean = path.read_bytes()
    for suffix in TAILS:
        path.write_bytes(clean + suffix)
        run = subprocess.run(
            [str(wd / "probe.exe"), str(path)], env=env, capture_output=True, timeout=15
        )
        tail = subprocess.run(
            [str(wd / "probe.exe"), str(path)],
            env={**env, "PROBE_TAIL": "1"},
            capture_output=True,
            timeout=15,
            check=True,
        )
        if b"NEW_KIND" in suffix:
            assert run.returncode == 0 and b"NEW_KIND" in run.stdout
        else:
            assert (
                run.returncode and b"line 8" in run.stderr and b"rows=7" in tail.stdout
            )
        print("offset API", tail.stdout[:110])
        print(
            "tail",
            suffix[:10],
            run.returncode,
            len(json.loads(run.stdout)["events"]) if run.stdout else 0,
            b"NEW_KIND" in run.stdout,
            run.stderr[:60],
        )
    path.write_bytes(clean)
    for v in [1, 2]:
        dbp = Path(f"opencode-{v}.db")
        db = sqlite3.connect(dbp)
        fixture(db, v)
        db.close()
        case(dbp, "#ses_test" + str(v))
    shutil.copy(dbp, "backup.db")
    case(Path("backup.db"), "#ses_test2")
    mixed = Path("opencode-mix.db")
    db = sqlite3.connect(mixed)
    fixture(db, 1)
    fixture(db, 2)
    db.close()
    for v in [1, 2]:
        case(mixed, "#ses_test" + str(v))
    db = sqlite3.connect(dbp)
    assert db.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
    db.execute("UPDATE session_message SET data=replace(data,'FIX_LATER','WAL_LIVE')")
    db.commit()
    assert Path(str(dbp) + "-wal").stat().st_size > 0
    keys.append("WAL_LIVE")
    case(dbp, "#ses_test2")
    db.close()
    os.chdir("..")
