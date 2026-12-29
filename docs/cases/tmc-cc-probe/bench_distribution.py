"""Windows x64 synthetic-only single-file smoke benchmark."""

import ctypes as c
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from statistics import median
from threading import Timer
from time import perf_counter
from fixtures import codex, fixture


def peak(pid):
    # PROCESS_MEMORY_COUNTERS on Windows x64: two DWORDs, eight SIZE_Ts.
    kernel = c.windll.kernel32
    kernel.OpenProcess.restype = c.c_void_p
    handle = c.c_void_p(kernel.OpenProcess(0x410, False, pid))
    if not handle:
        raise c.WinError()
    try:
        counters = (c.c_size_t * 9)()
        if not c.windll.psapi.GetProcessMemoryInfo(
            handle, c.byref(counters), c.sizeof(counters)
        ):
            raise c.WinError()
        return counters[1] / 2**20
    finally:
        kernel.CloseHandle(handle)


def run(exe, path):
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR")}
    env.update(
        PATH="",
        TEMP=str(path.parent),
        TMP=str(path.parent),
        USERPROFILE=str(path.parent),
    )
    start = perf_counter()
    with subprocess.Popen(
        [exe, path],
        cwd=path.parent,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as proc:
        timer = Timer(20, proc.kill)
        timer.start()
        try:
            pid = int(proc.stdout.readline())
            elapsed = (perf_counter() - start) * 1000
            worker = peak(pid)
            launcher = peak(proc.pid) if pid != proc.pid else 0
        finally:
            proc.communicate(b"\n", timeout=10)
            timer.cancel()
        if proc.returncode:
            raise RuntimeError(exe)
        return elapsed, worker, launcher


def main(folder):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        log = root / "rollout-2026-01-01-test.jsonl"
        db = root / "opencode-2.db"
        codex(log)
        with closing(sqlite3.connect(db)) as con:
            fixture(con, 2)
        for name in ("lean.exe", "cc.exe", "pyprobe.exe"):
            exe = Path(shutil.copy(folder / name, root))
            for path in (log, db):
                times, workers, launchers = zip(*(run(exe, path) for _ in range(6)))
                print(
                    name,
                    exe.stat().st_size,
                    path.suffix,
                    "first/median ms, max worker/launcher MiB",
                    *(
                        round(n, 2)
                        for n in (times[0], median(times), max(workers), max(launchers))
                    ),
                    flush=True,
                )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
