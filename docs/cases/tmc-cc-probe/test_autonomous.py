"""Policy tests and deterministic replay. No server required."""

import itertools
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from autonomous import CASES, DEFAULT_ORDER, POLICY, policy, run


class AutonomousTests(unittest.TestCase):
    def test_paths(self):
        for i, (_, _, _, action, answer) in enumerate(CASES):
            for source in (0, 1):
                replies = iter([action, answer])
                result = run(i, lambda _: (next(replies), "stop", 0), source)
                self.assertEqual(result["answer"], answer)
                self.assertEqual(result["read_bytes"] > 0, action == "lookup")

    def test_no_access(self):
        with patch("autonomous.cases") as open_source:
            for i, raw, stop, state in [
                (2, "lookup", "stop", "denied"),
                (1, "lookup", "length", "skip"),
                (1, "lookup more", "stop", "skip"),
                (1, "unknown", "stop", "skip"),
            ]:
                result = run(i, lambda _: (raw, stop, 0))
                self.assertEqual(result["state"], state)
                self.assertEqual(result["read_bytes"], 0)
            open_source.assert_not_called()

    def test_replay(self):
        rows = (
            Path(__file__)
            .with_name("auto64.jsonl")
            .read_text(encoding="utf8")
            .splitlines()
        )
        self.assertEqual(len(rows), len(CASES))
        for i, row in enumerate(rows):
            saved = json.loads(row)
            replies = iter(saved["replies"])
            result = run(i, lambda _: next(replies)[:3])
            self.assertEqual(result, saved)

    def test_policy_permutations(self):
        self.assertEqual(policy(), POLICY)
        orders = list(itertools.permutations(DEFAULT_ORDER))
        self.assertEqual(len({policy(order) for order in orders}), 6)
        for order in orders:
            lines = policy(order).splitlines()
            self.assertEqual([line.split(" = ")[0] for line in lines[1:]], list(order))
        with self.assertRaises(ValueError):
            policy(("continue", "continue", "lookup"))

    def test_order_replay(self):
        rows = (
            Path(__file__).with_name("order64.jsonl").read_text(encoding="utf8").splitlines()
        )
        self.assertEqual(len(rows), 6 * len(CASES))
        for row in rows:
            saved = json.loads(row)
            replies = iter(saved["replies"])
            result = run(
                saved["case"], lambda _: next(replies)[:3], order=tuple(saved["order"])
            )
            self.assertEqual({**result, "order": saved["order"]}, saved)

    def test_gap_replay(self):
        rows = (
            Path(__file__).with_name("gap64.jsonl").read_text(encoding="utf8").splitlines()
        )
        self.assertEqual(len(rows), len(CASES))
        for i, row in enumerate(rows):
            saved = json.loads(row)
            replies = iter(saved["replies"])
            result = run(i, lambda _: next(replies)[:3], gap=saved["gap"])
            self.assertEqual({**result, "gap": saved["gap"]}, saved)
