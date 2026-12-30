"""Synthetic operator decisions are explicit test inputs, not model predictions."""

import json
import tempfile
import unittest
from pathlib import Path
from evidence_window import EvidenceWindow, decision, verify_revision
from unittest.mock import Mock
from readback import Budget, OutputLimit, OutputMeter
from rehearsal import cases
from semantic import CASES, ROLES


class WindowTests(unittest.TestCase):
    def test_host_request(self):
        for source in self.sources(["匯出 A", "取消"]):
            for allowed, after, status in [
                (False, 4, "denied"),
                (True, 1, "insufficient"),
                (True, 4, "review"),
            ]:
                request = Mock(
                    side_effect=lambda: self.reader(source).inspect(
                        allow_follow=lambda *_: allowed, after=after
                    )
                )
                self.assertEqual(
                    verify_revision(needs_evidence=False, request_window=request),
                    ("skip", None),
                )
                request.assert_not_called()
                state, data = verify_revision(
                    needs_evidence=True, request_window=request
                )
                request.assert_called_once_with()
                self.assertEqual(state, status)
                self.assertEqual(data is None, status != "review")

    def sources(self, events):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return cases(Path(tmp.name).resolve(), events)

    def reader(self, source, **kwargs):
        path, kind, sid = source
        return EvidenceWindow(
            path,
            sid,
            kind,
            "匯出",
            allowed=lambda p, s, k: (p, k, s) == source,
            **kwargs,
        )

    def inspect(self, source, after=4, before=0, **opts):
        r = self.reader(source, **opts)
        raw = r.inspect(allow_follow=lambda *_: True, after=after, before=before)
        self.assertEqual(r.meter.used, len(raw))
        self.assertLessEqual(len(raw), r.b.wire)
        self.assertTrue(r.closed)
        return json.loads(raw)

    def test_coverage(self):
        for name, _, *messages in CASES:
            events = [
                f"{role}：{text}" for role, text in zip(ROLES, messages, strict=True)
            ]
            for source in self.sources(events):
                with self.subTest(case=name, source=source[1]):
                    result = self.inspect(source)
                    self.assertEqual(result["coverage"], "end")
                    self.assertFalse(result["prior"])
                    self.assertEqual([e["text"] for e in result["events"]], events)
                    self.assertEqual(decision(result, {}), ("unconfirmed", None))
                    if name in ("撤回", "全部撤銷"):
                        self.assertNotIn("匯出", events[-1])
                        self.assertEqual(
                            self.inspect(source, after=2)["coverage"], "window"
                        )

    def test_limits(self):
        for source in self.sources(["匯出 A", "password=PRIVATE", "取消" * 40]):
            for expected, opts in [
                ("window", dict(after=0)),
                ("scan", dict(budget=Budget(records=2))),
                ("cut", dict(budget=Budget(chars=12))),
                ("budget", dict(meter=OutputMeter(180))),
            ]:
                result = self.inspect(source, **opts)
                self.assertEqual(result["coverage"], expected)
                self.assertNotIn("PRIVATE", str(result))
                self.assertEqual(decision(result, {}), ("insufficient", None))
            with self.assertRaises(OutputLimit):
                self.inspect(source, meter=OutputMeter(1))

    def test_denial_and_revocation(self):
        for source in self.sources(["匯出 A", "取消"]):
            for permitted in (0, 1, 3):
                r = self.reader(source)
                calls = iter([True] * permitted)
                with self.assertRaises(PermissionError):
                    r.inspect(allow_follow=lambda *_: next(calls, False))
                self.assertEqual(r.meter.used, 0)
                self.assertTrue(r.closed)

    def test_gaps(self):
        log, db = self.sources(["匯出 A"])
        with log[0].open("ab") as f:
            f.write(b'{"partial":')
        self.assertEqual(self.inspect(log)["coverage"], "gap")
        for source in self.sources(["無關問題"]):
            self.assertEqual(self.inspect(source)["coverage"], "no_match")

    def test_review(self):
        for source in self.sources(["匯出 A", "改用 B", "取消設定"]):
            result = self.inspect(source)
            keys = [(e["source"], e["key"], e["text"]) for e in result["events"]]
            a, b, c = keys
            reviews: dict = {a: ("set", None), b: ("set", None), c: ("neutral", None)}
            self.assertEqual(decision(result, reviews), ("active", b[:2]))
            reviews[c] = ("revoke", a[:2])
            self.assertEqual(decision(result, reviews), ("conflict", None))
            reviews[c] = ("revoke", b[:2])
            self.assertEqual(decision(result, reviews), ("revoked", None))
            result["events"][2]["text"] = "changed"
            self.assertEqual(decision(result, reviews), ("unconfirmed", None))

    def test_lookback_after_revocation(self):
        events = [
            "使用者：輸出格式使用 XML。",
            "使用者：輸出格式改為 CSV。",
            "使用者：撤回上一項匯出修改，恢復最初設定。",
        ]
        for source in self.sources(events):
            short = self.inspect(source)
            self.assertEqual(short["coverage"], "end")
            self.assertEqual([e["text"] for e in short["events"]], [events[2]])
            self.assertTrue(short["prior"])

            partial = self.inspect(source, before=1)
            self.assertEqual([e["text"] for e in partial["events"]], events[1:])
            self.assertTrue(partial["prior"])

            full = self.inspect(source, before=2)
            self.assertEqual([e["text"] for e in full["events"]], events)
            self.assertFalse(full["prior"])
            keys = [(e["source"], e["key"]) for e in full["events"]]
            reviews = {
                (*keys[0], events[0]): ("set", None),
                (*keys[1], events[1]): ("set", None),
                (*keys[2], events[2]): ("restore", keys[1]),
            }
            self.assertEqual(decision(full, reviews), ("active", keys[0]))
            # Without lookback the earlier basis is absent and must not resolve.
            self.assertEqual(
                decision(short, {(*keys[2], events[2]): ("restore", keys[1])}),
                ("conflict", None),
            )
