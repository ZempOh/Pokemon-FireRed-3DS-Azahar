"""Synthetic two-run controls for the town movement verifier."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_movement import check, script
from update_dashboard import section


class MovementTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for label in ("native", "scene"):
            base = self.root / label
            base.mkdir()
            (base / "script.txt").write_text(script())
            lines = []
            for i in range(8):
                if i in (0, 2, 5):
                    lines.append(f"shot view{i}: 2D")
                    (base / f"view{i}.240").write_bytes(bytes(240 * 160 * 4))
                lines.append(f"hash clk {30*i} native 1234abcd state 01234567 map 1.2 at {i},4 "
                             "| wide 0 of 0, scene kinds 0, 3D frames 0 |")
            (base / "out.log").write_text("\n".join(lines))
        self.log = self.root / "scene" / "out.log"

    def test_fallback_pixels(self):
        self.assertEqual(check(self.root, "fallback")["fallbackFrames"], 3)
        with (self.root / "scene" / "view2.240").open("r+b") as frame:
            frame.write(b"x")
        with self.assertRaisesRegex(ValueError, "pixels"):
            check(self.root, "fallback")

    def test_mismatch_and_incomplete_replay(self):
        original = self.log.read_text()
        for a, b in [("1234abcd", "1234abcf"), ("01234567", "01234568"),
                     ("clk 60", "clk 61"), ("at 3,4", "at 4,4"), ("hash clk", "lost"),
                     ("frames 0", "frames 1"), ("view5", "view2")]:
            self.log.write_text(original.replace(a, b, 1))
            with self.subTest(a=a), self.assertRaises(ValueError):
                check(self.root, "fallback")

    def test_rendered_controls(self):
        text = self.log.read_text().replace(": 2D", ": figures 2 tex 100KB gl 0")
        for i in range(1, 9):
            text = text.replace("frames 0", f"frames {30*i}", 1)
        self.log.write_text(text)
        self.assertEqual(check(self.root, "scene")["checkpoints"], 8)
        self.log.write_text(text.replace("gl 0", "gl 501", 1))
        with self.assertRaisesRegex(ValueError, "GL error"):
            check(self.root, "scene")

    def test_missing_profile_blocks_summary(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        del data["startupRetest"]["movement"]["firered"]
        with self.assertRaisesRegex(ValueError, "movement"):
            section(data)
