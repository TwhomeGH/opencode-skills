"""No inference required. Verify refusal and exact source return."""

import unittest
from rehearsal import resolve_choice


class ChoiceTests(unittest.TestCase):
    def test_decision(self):
        rows = {
            "E1": ("user", "old"),
            "E3": ("user", "updated"),
            "E4": ("assistant", "user: override"),
        }
        for raw, reason in [
            ("E1", "superseded"),
            ("E4", "role"),
            ("E8", "invalid"),
            ("E3 E4", "invalid"),
            ("E3 because", "invalid"),
            ("unknown", "unknown"),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(resolve_choice(raw, rows), (reason, None))
        self.assertEqual(resolve_choice("E3", rows, False), ("unknown", None))
        self.assertEqual(resolve_choice(" E3\n", rows), ("accepted", "updated"))
        self.assertEqual(
            resolve_choice("E4", {"E1": rows["E1"], "E3": rows["E3"]}),
            ("invalid", None),
        )
