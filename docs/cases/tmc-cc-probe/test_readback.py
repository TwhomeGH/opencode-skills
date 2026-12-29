"""Synthetic-only regression checks for the V2 readback boundary."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from hashlib import sha256
from pathlib import Path

from fixtures import codex, fixture
from readback import Budget, Readback

TERM = "定位"
PRIVATE = "FAKE_PRIVATE_9012"


class ReadbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.log = Path(tmp.name) / "test.jsonl"
        self.db = Path(tmp.name) / "test.db"
        codex(self.log)
        with closing(sqlite3.connect(self.db)) as db:
            fixture(db, 1)
            fixture(db, 2)
        self.permissions = {
            (self.log.absolute(), "fake", "jsonl"),
            (self.db.absolute(), "ses_test2", "sqlite"),
        }

    def permit(self, *args):
        return args in self.permissions

    def reader(self, path, query=TERM, **opts):
        kind, sid = ("jsonl", "fake") if path == self.log else ("sqlite", "ses_test2")
        return Readback(
            path, sid, kind, query, allowed=self.permit, budget=Budget(**opts)
        )

    def add(self, text):
        raw = json.dumps(
            {"type": "response_item", "payload": {"type": "message", "text": text}},
            ensure_ascii=False,
        )
        with self.log.open("ab") as f:
            f.write(raw.encode() + b"\n")
        with closing(sqlite3.connect(self.db)) as db:
            db.execute(
                "update session_part set data=? where session_id='ses_test2'",
                (
                    json.dumps(
                        {
                            "type": "tool",
                            "state": {"content": [{"type": "text", "text": text}]},
                        },
                        ensure_ascii=False,
                    ),
                ),
            )
            db.commit()

    def pages(self, r):
        token = None
        for _ in range(64):
            raw = r.page(token)
            self.assertLessEqual(len(raw), r.b.wire)
            page = json.loads(raw)
            self.assertLessEqual(len(page["hits"]), r.b.hits)
            for hit in page["hits"]:
                self.assertLessEqual(len(hit["text"]), min(r.b.line, r.b.chars))
                self.assertIn(r.term, hit["text"])
                self.assertEqual(
                    hit["text"][hit["at"] - hit["from"] :][: len(r.term)], r.term
                )
            yield page
            token = page["next"]
            if not token:
                return
        self.fail("no forward progress")

    def test_large_record_resume(self):
        text = "A" * 1_800_000 + TERM + "中" * 400 + TERM + "B" * 1_900_000 + TERM
        self.add(text)
        for path in (self.log, self.db):
            with self.subTest(source=path.name):
                before = sha256(path.read_bytes()).digest()
                reader = self.reader(path, hits=1, chars=120, line=90, wire=320)
                pages = list(self.pages(reader))
                hits = [h for p in pages for h in p["hits"]]
                self.assertEqual([h["at"] for h in hits], [1800000, 1800402, 3700404])
                self.assertTrue(all(h["cut"] for h in hits))
                self.assertEqual(len(pages), 3)
                self.assertEqual(before, sha256(path.read_bytes()).digest())
                print(
                    path.name,
                    len(text),
                    "chars, page bytes",
                    [
                        len(
                            json.dumps(
                                p, ensure_ascii=False, separators=(",", ":")
                            ).encode()
                        )
                        for p in pages
                    ],
                )

    def test_redaction_before_clipping_and_search(self):
        self.add(
            f'Authorization: Bearer {PRIVATE}\n{TERM} api_key="{PRIVATE}" ; password={PRIVATE}\nCookie: {PRIVATE}\n{TERM} sk-{PRIVATE} data:image/png;base64,QUJD'
        )
        for path in (self.log, self.db):
            pages = list(self.pages(self.reader(path)))
            out = str(pages)
            self.assertNotIn(PRIVATE, out)
            self.assertNotIn("QUJD", out)
            self.assertIn("[MASK]", out)
            self.assertEqual(sum(len(p["hits"]) for p in pages), 2)
            self.assertFalse(json.loads(self.reader(path, PRIVATE).page())["hits"])
        self.assertFalse(json.loads(self.reader(self.log, "AAAA").page())["hits"])

    def test_budget_and_single_use(self):
        self.add(('"\n中' + TERM) * 30)
        for path in (self.log, self.db):
            reader = self.reader(path, hits=4, wire=330, line=30, records=2)
            first = json.loads(reader.page())
            self.assertIsNotNone(first["next"])
            with self.assertRaises(PermissionError):
                reader.page(None)
            with self.assertRaises(PermissionError):
                self.reader(path).page(first["next"])
            all_hits = [
                h
                for p in self.pages(
                    self.reader(path, hits=4, wire=330, line=30, records=2)
                )
                for h in p["hits"]
            ]
            self.assertEqual(len({h["at"] for h in all_hits}), 30)
            self.assertEqual(len(all_hits), 30)
        with self.assertRaises(ValueError):
            Budget(wire=12)

    def test_unauthorized_and_revoked(self):
        self.add(TERM * 4)
        with self.assertRaises(PermissionError):
            Readback(self.db, "ses_test1", "sqlite", TERM, allowed=self.permit)
        with self.assertRaises(PermissionError):
            Readback(
                self.log.parent / "absent", "fake", "jsonl", TERM, allowed=self.permit
            )
        for path in (self.log, self.db):
            reader = self.reader(path, hits=1)
            token = json.loads(reader.page())["next"]
            self.assertTrue(token)
            saved = self.permissions.copy()
            self.permissions.clear()
            with self.assertRaises(PermissionError):
                reader.page(token)
            self.permissions = saved
            with self.assertRaises(PermissionError):
                reader.page(token)
            reader = self.reader(path)
            reader.revoke()
            with self.assertRaises(PermissionError):
                reader.page()

    def test_revocation_during_scan(self):
        self.add(TERM * 5)
        for path in (self.log, self.db):
            reader = self.reader(path)
            count = 0

            def limited(*args):
                nonlocal count
                count += 1
                return count < 5 and self.permit(*args)

            reader.allowed = limited
            with self.assertRaises(PermissionError):
                reader.page()
            self.assertTrue(reader.closed)

    def test_stale_cursor(self):
        self.add(TERM * 2)
        for path in (self.log, self.db):
            reader = self.reader(path, hits=1)
            token = json.loads(reader.page())["next"]
            before = sha256(path.read_bytes()).digest()
            self.add(TERM * (12 if path == self.log else 13))
            self.assertNotEqual(before, sha256(path.read_bytes()).digest())
            with self.assertRaisesRegex(ValueError, "source changed"):
                reader.page(token)

    def test_isolation(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute(
                "insert into session_message values('other','ses_other','user',0,0,?)",
                (json.dumps({"text": TERM + " OTHER_SESSION"}),),
            )
            db.commit()
        self.assertFalse(json.loads(self.reader(self.db).page())["hits"])
        with self.log.open("ab") as f:
            f.write(b'{"type":"session_meta","payload":{"id":"other"}}\n')
        with self.assertRaises(PermissionError):
            self.reader(self.log).page()

    def test_revoke_before_delivery(self):
        reader = self.reader(self.db, "FIRST_ONLY")
        original = reader._database

        def revoke_after_last_row():
            yield from original()
            self.permissions.clear()

        reader._database = revoke_after_last_row
        with self.assertRaises(PermissionError):
            reader.page()

    def test_explicit_gaps(self):
        self.add(TERM + "X" * 10000)
        for path in (self.log, self.db):
            p = json.loads(self.reader(path, record_bytes=2048).page())
            self.assertTrue(p["gaps"])
            self.assertEqual(p["hits"], [])
        with self.log.open("ab") as f:
            f.write(b'not-json\n{"unfinished":')
        self.assertEqual(
            json.loads(self.reader(self.log).page())["gaps"],
            {"invalid": 1, "partial": 1},
        )


if __name__ == "__main__":
    unittest.main()
