"""Interleave synthetic writes with sequential, authorized reads."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fixtures import fixture
from readback import Budget, OutputLimit, OutputMeter, Readback, encode


class ActiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.log = root / "a.jsonl"
        self.db = root / "test.db"
        self.writer = sqlite3.connect(self.db)
        self.addCleanup(self.writer.close)
        self.writer.execute("pragma journal_mode=wal")
        fixture(self.writer, 2)
        self.writer.execute("insert into session_v2(id) values('b')")
        self.active = "ses_test2"
        self.meter = OutputMeter()
        for sid in (self.active, "b"):
            log = self.log if sid == self.active else root / "b.jsonl"
            log.write_bytes(
                encode({"type": "session_meta", "payload": {"id": sid}}) + b"\n"
            )
            self.append(sid, sid + " hit hit")

    def append(self, sid, text):
        raw = encode({"text": text})
        with (self.log if sid != "b" else self.log.with_name("b.jsonl")).open(
            "ab"
        ) as f:
            f.write(raw + b"\n")
        self.writer.execute(
            "insert into session_message(session_id,data) values(?,?)",
            (sid, raw.decode()),
        )
        self.writer.commit()

    def reader(self, kind):
        path = self.log if self.active != "b" else self.log.with_name("b.jsonl")
        return Readback(
            path if kind == "jsonl" else self.db,
            self.active,
            kind,
            "hit",
            allowed=lambda p, s, k: s == self.active,
            budget=Budget(hits=1),
            meter=self.meter,
        )

    def collect(self, kind):
        r = self.reader(kind)
        token = None
        hits = []
        for _ in range(20):
            page = json.loads(r.page(token))
            hits.extend(h["text"] for h in page["hits"])
            token = page["next"]
            if not token:
                return hits
        self.fail("no progress")

    def test_append_and_update(self):
        kinds = ("jsonl", "sqlite")
        expected = ["ses_test2 hit hit"] * 2
        for i in range(6):
            readers = [self.reader(k) for k in kinds]
            tickets = [json.loads(r.page())["next"] for r in readers]
            text = f"hit {i}"
            self.append(self.active, text)
            expected.append(text)
            for r, t in zip(readers, tickets):
                with self.assertRaisesRegex(ValueError, "source changed"):
                    r.page(t)
                self.assertEqual(self.collect(r.kind), expected)
        readers = [self.reader(k) for k in kinds]
        tickets = [json.loads(r.page())["next"] for r in readers]
        offset = self.log.read_bytes().index(b"hit 0")
        with self.log.open("r+b") as f:
            f.seek(offset)
            f.write(b"hit Z")
        self.writer.execute(
            "update session_message set data=replace(data,'hit 0','hit Z') where session_id=?",
            (self.active,),
        )
        self.writer.commit()
        expected[2] = "hit Z"
        for r, t in zip(readers, tickets):
            with self.assertRaisesRegex(ValueError, "source changed"):
                r.page(t)
            self.assertEqual(self.collect(r.kind), expected)

    def test_append_while_reading(self):
        for kind in ("jsonl", "sqlite"):
            reader = self.reader(kind)
            name = "_lines" if kind == "jsonl" else "_database"
            original = getattr(reader, name)

            def interleave():
                for row in original():
                    self.append(self.active, "late hit")
                    yield row
                    break

            setattr(reader, name, interleave)
            with self.assertRaisesRegex(ValueError, "source changed"):
                reader.page()
            self.assertEqual(self.meter.used, 0)

    def test_switch(self):
        for kind in ("jsonl", "sqlite"):
            self.active = "ses_test2"
            old = self.reader(kind)
            ticket = json.loads(old.page())["next"]
            self.active = "b"
            with self.assertRaises(PermissionError):
                old.page(ticket)
            with self.assertRaises(PermissionError):
                self.reader(kind).page(ticket)
            self.assertEqual(self.collect(kind), ["b hit hit"] * 2)

    def test_shared_limit(self):
        size = len(self.reader("jsonl").page())
        for limit in (size - 1, size, size + 1):
            self.meter = OutputMeter(limit)
            r = self.reader("jsonl")
            if limit < size:
                with self.assertRaises(OutputLimit):
                    r.page()
                self.assertEqual(self.meter.used, 0)
                continue
            token = json.loads(r.page())["next"]
            with self.assertRaises(OutputLimit):
                r.page(token)
            self.active = "b"
            with self.assertRaises(OutputLimit):
                self.reader("sqlite").page()
            self.assertEqual(self.meter.used, size)
            self.active = "ses_test2"
