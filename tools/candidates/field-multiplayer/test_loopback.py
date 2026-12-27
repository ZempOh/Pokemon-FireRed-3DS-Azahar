"""Regression checks for the PC Shared Map matrix."""
import json
from pathlib import Path
import unittest

from check_loopback import loopback_panel, verify


class LoopbackChecks(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).resolve().parent
        self.data = json.loads((source / "results.json").read_bytes())
        self.record = json.loads((source / "loopback.json").read_bytes())

    def test_coverage(self):
        self.assertEqual(verify(self.data, self.record), (27, 70))
        self.assertIn("70/70 loopback sessions passed", loopback_panel(self.data))

    def test_missing_session_and_repeated_session(self):
        self.record["passed"].pop()
        with self.assertRaisesRegex(ValueError, "loopback case"):
            verify(self.data, self.record)
        self.record["passed"].append(self.record["passed"][0])
        with self.assertRaisesRegex(ValueError, "loopback case"):
            verify(self.data, self.record)

    def test_world_matrix(self):
        self.record["worldComparisons"] -= 1
        with self.assertRaisesRegex(ValueError, "world comparisons"):
            verify(self.data, self.record)

    def test_wrong_build(self):
        self.record["jvmInputSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "JVM"):
            verify(self.data, self.record)
