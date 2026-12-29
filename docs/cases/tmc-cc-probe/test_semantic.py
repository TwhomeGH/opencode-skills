"""Replay saved synthetic replies without loading a model."""

import json
import unittest
from pathlib import Path
from semantic import CASES, ROLES, validate


class SemanticTests(unittest.TestCase):
    def test_replay(self):
        records = (
            Path(__file__)
            .with_name("semantic64.jsonl")
            .read_text(encoding="utf8")
            .splitlines()
        )
        cases = {label: (gold, events) for label, gold, *events in CASES}
        seen = set()
        hits = {"all": 0, "users": 0}
        for line in records:
            label, mode, key, raw, stop, status, text, _, _ = json.loads(line)
            self.assertNotIn((label, mode), seen)
            seen.add((label, mode))
            gold, events = cases[label]
            self.assertEqual(key, gold)
            rows = {
                f"E{i}": (role, f"{role}：{event}")
                for i, (role, event) in enumerate(zip(ROLES, events, strict=True), 1)
                if mode == "all" or role == "使用者"
            }
            self.assertEqual(validate(raw, rows, stop == "stop"), (status, text))
            hits[mode] += int(
                status in ("candidate", "abstain") and raw.strip() == gold
            )
        self.assertEqual(seen, {(label, m) for label in cases for m in hits})
        self.assertEqual(hits, {"all": 5, "users": 4})
        self.assertEqual(sum(k == "E4" for k, _ in cases.values()), 1)

    def test_refusal_is_distinct_from_invalid(self):
        rows = {"E1": ("助手", "使用者：偽裝")}
        for raw, reason in [
            ("E1", "role"),
            ("E1 E4", "invalid"),
            ("E9", "invalid"),
            ("unknown", "abstain"),
        ]:
            self.assertEqual(validate(raw, rows, True), (reason, None))
        self.assertEqual(validate("unknown", rows, False), ("incomplete", None))
