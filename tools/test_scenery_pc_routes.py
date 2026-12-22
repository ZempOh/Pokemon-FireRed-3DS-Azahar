import tempfile
import unittest
from pathlib import Path

from compare_pc_routes import compare


class RouteComparison(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for mode in "034":
            (self.folder / mode).mkdir()
            self.trace(mode, f"0,1,0,1\n15,2,0,{mode}\n")

    def trace(self, mode, text):
        (self.folder / mode / "frames.csv").write_text(text)

    def test_changes_are_distinct_from_native_mismatches(self):
        self.assertEqual(compare(self.folder, 2), dict(samples=2, changed3D=1, changed4D=1))

    def test_missing_last_frame(self):
        self.trace("3", "0,1,0,1\n")
        with self.assertRaisesRegex(ValueError, "incomplete"):
            compare(self.folder, 2)

    def test_native_regression(self):
        self.trace("4", "0,1,0,1\n15,4,0,1\n")
        with self.assertRaisesRegex(ValueError, "native mismatches"):
            compare(self.folder, 2)

    def test_static_output(self):
        self.trace("0", "0,1,0,1\n15,1,0,1\n")
        with self.assertRaisesRegex(ValueError, "static"):
            compare(self.folder, 2)
