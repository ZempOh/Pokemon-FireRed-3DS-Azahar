from pathlib import Path
import json
import unittest

from check_practice import verify, collect, battle_panel

HERE = Path(__file__).resolve().parent


class PracticeTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "results.json").read_bytes())
        self.report = json.loads((HERE / "practice.json").read_bytes())

    def test_complete(self):
        html = battle_panel(self.data)
        self.assertIn("54 completed matches", html)
        self.assertIn("synthetic parties", html)
        self.assertIn("rev 0", html)
        self.assertIn("rev 1", html)

    def test_reject_missing_revision(self):
        del self.report["sessions"]["platinum-rev0"]
        with self.assertRaisesRegex(ValueError, "profile"):
            verify(self.data, self.report)

    def test_reject_impossible_pair(self):
        self.report["sessions"]["ash-gray"]["turns"] = 0
        with self.assertRaisesRegex(ValueError, "two-match"):
            verify(self.data, self.report)

    def test_reject_duplicates_and_failures(self):
        for text in ("PASS ash-gray FIRERED 14\n" * 2, "FAIL ash-gray"):
            with self.assertRaisesRegex(ValueError, "duplicate"):
                collect(self.data, HERE / "practice.json", text)
