import json
from pathlib import Path
import unittest

from check_cable_profiles import HERE, verify


class TradeProfileTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "results.json").read_bytes())
        self.report = json.loads((HERE / "cable_profiles.json").read_bytes())

    def test_complete(self):
        self.assertEqual(verify(self.data, self.report), (20, 26))

    def test_duplicate(self):
        self.report["lines"].append(self.report["lines"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            verify(self.data, self.report)

    def test_no_invented_cable_or_missing_desync(self):
        for key in ("ROUTE ash-gray CLOSED", "ROUTE platinum DS_WIRELESS", "PASS firered diverged"):
            with self.subTest(key=key):
                lines = ["PASS firered commit" if row == key else row for row in self.report["lines"]]
                with self.assertRaisesRegex(ValueError, "misrouted"):
                    verify(self.data, dict(self.report, lines=lines))
