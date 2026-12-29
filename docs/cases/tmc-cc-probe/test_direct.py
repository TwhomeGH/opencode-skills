"""Run with python -B test_direct.py. No Go, host, network or personal data required."""

import json
import sqlite3
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from fixtures import TAILS, codex, fixture
from direct import follow, snapshot, diff


class DirectTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "rollout-2026-01-01-test.jsonl"
        codex(self.path)

    def test_codex(self):
        before = self.path.read_bytes()
        rows, cursor, more = follow(self.path, "fake")
        self.assertEqual(len(rows), 7)
        self.assertFalse(more)
        self.assertEqual(rows[2][2]["call_id"], rows[3][2]["call_id"])
        self.assertEqual(rows[3][2]["output"][1]["type"], "input_image")
        self.assertEqual(rows[4][2]["message"], "DONE_SUM")
        self.assertEqual(rows[6][2]["info"]["last_token_usage"]["input_tokens"], 31337)
        self.assertIn(b"FIX_LATER", before[rows[5][0] :].splitlines()[0])
        self.assertIn("FIRST_ONLY", rows[1][2]["content"][0]["text"])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(follow(self.path, "fake", cursor)[0], [])
        with self.assertRaises(ValueError):
            follow(self.path, "wrong")

    def test_tails(self):
        clean = self.path.read_bytes()
        _, c, _ = follow(self.path, "fake")
        for tail in TAILS:
            self.path.write_bytes(clean + tail)
            r, next_c, pending = follow(self.path, "fake", c)
            if not tail.endswith(b"\n"):
                self.assertTrue(pending)
                self.assertEqual((r, next_c), ([], c))
                with self.path.open("ab") as f:
                    f.write(b"1}\n")
                r, done, _ = follow(self.path, "fake", next_c)
                self.assertEqual(len(r), 1)
                self.assertEqual(follow(self.path, "fake", done)[0], [])
            else:
                self.assertEqual(
                    r[0][1], "unknown" if b"NEW_KIND" in tail else "invalid"
                )
                self.assertFalse(pending)

    def test_cursor(self):
        r, c, more = follow(self.path, "fake", batch=2)
        self.assertTrue(more)
        self.assertEqual(len(r) + len(follow(self.path, "fake", c)[0]), 7)
        self.path.write_bytes(b"")
        with self.assertRaises(ValueError):
            follow(self.path, "fake", c)
        codex(self.path)
        _, c, _ = follow(self.path, "fake")
        with self.path.open("ab") as f:
            f.write(b"x" * 200000 + b"\n" + TAILS[2])
        r, _, _ = follow(self.path, "fake", c, limit=256)
        self.assertEqual([x[1] for x in r], ["oversize", "unknown"])

    def check_db(self, path, v):
        before = sha256(path.read_bytes()).digest()
        identity, data = snapshot(path, "ses_test" + str(v))
        self.assertEqual(before, sha256(path.read_bytes()).digest())
        self.assertEqual(identity[-1], v)
        for value in ["FIRST_ONLY", "FIX_LATER", "OUTPUT_OK", "call_123"]:
            self.assertIn(value, str(data))
        if v == 2:
            self.assertEqual(data["session_part", "msg_1", 0][0], "COLUMN_ONLY")
            self.assertEqual(data["session_message", "msg_3"][2]["summary"], "DONE_SUM")
            failed = data["session_message", "msg_4"][2]
            self.assertEqual(
                (failed["status"], failed["error"]["message"]),
                ("failed", "FAIL_REASON"),
            )
        else:
            self.assertEqual(data["part", "msg_3", "prt_3"][1]["type"], "compaction")
        return identity, data

    def test_versions_and_filename(self):
        for v in [1, 2]:
            p = self.root / f"opencode-{v}.db"
            with closing(sqlite3.connect(p)) as db:
                fixture(db, v)
            self.check_db(p, v)
        alt = self.root / "backup.db"
        alt.write_bytes(p.read_bytes())
        self.check_db(alt, 2)
        mixed = self.root / "opencode-mix.db"
        with closing(sqlite3.connect(mixed)) as db:
            fixture(db, 1)
            fixture(db, 2)
            for v in [1, 2]:
                self.check_db(mixed, v)
            db.execute("insert into session_v2(id) values('ses_test1')")
            db.commit()
            with self.assertRaises(ValueError):
                snapshot(mixed, "ses_test1")
            self.assertEqual(snapshot(mixed, "ses_test1", 1)[0][-1], 1)

    def test_wal_and_change(self):
        path = self.root / "opencode-2.db"
        with closing(sqlite3.connect(path)) as db:
            fixture(db, 2)
            self.assertEqual(db.execute("pragma journal_mode=wal").fetchone()[0], "wal")

            def read():
                return snapshot(path, "ses_test2")

            old = read()
            db.execute(
                "update session_message set data=replace(data,'FIX_LATER','WAL_LIVE')"
            )
            self.assertEqual(old, read())
            db.commit()
            self.assertTrue(Path(str(path) + "-wal").stat().st_size)
            new = read()
            self.assertIn("WAL_LIVE", str(new))
            self.assertEqual(diff(old, new)["changed"], {("session_message", "msg_2")})
            db.execute(
                "update session_part set data=replace(data,'OUTPUT_OK','REVISED')"
            )
            db.execute(
                "insert into session_message values('msg_new','ses_test2','user',9,1100,?)",
                (json.dumps({"text": "added"}),),
            )
            db.commit()
            changed = read()
            self.assertEqual(
                diff(new, changed)["changed"], {("session_part", "msg_1", 0)}
            )
            self.assertEqual(
                diff(new, changed)["added"], {("session_message", "msg_new")}
            )
            db.execute("delete from session_message where id='msg_new'")
            db.commit()
            self.assertEqual(
                diff(changed, read())["removed"], {("session_message", "msg_new")}
            )


if __name__ == "__main__":
    unittest.main()
