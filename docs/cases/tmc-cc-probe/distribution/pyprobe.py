"""Only the two generated benchmark files are supported."""

import os
import sys
from pathlib import Path
from readback import Readback

log = Path("rollout-2026-01-01-test.jsonl").resolve()
db = Path("opencode-2.db").resolve()
path = Path(sys.argv[1]).resolve()
reader = Readback(
    path,
    "fake" if path == log else "ses_test2",
    "jsonl" if path == log else "sqlite",
    "FIX_LATER",
    allowed=lambda p, s, k: p in (log, db),
)
if b"FIX_LATER" not in reader.page():
    raise SystemExit(1)
print(os.getpid(), flush=True)
sys.stdin.readline()
