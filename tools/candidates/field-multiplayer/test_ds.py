"""Synthetic PC replay checks. No game data is required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from check_ds import commands, memory_diff, screenshot, validate_camera


class DSChecks(unittest.TestCase):
    def test_clean_and_sequential_scripts_differ_only_where_expected(self):
        for k in ("3", "4"):
            direct = commands("direct" + k)
            self.assertIn("gpu 2\nloadstate start.st\nwait 24", direct)
            self.assertIn("sculpt " + str(int(k == "4")), direct)
        self.assertEqual(commands("hw").count("loadstate start.st\ngpu 2\nwait 24"), 2)
        self.assertEqual(commands("ctrl").count("loadstate start.st\nwait 24"), 3)
        self.assertNotIn("gpu 2", commands("ctrl"))
        self.assertEqual(commands("clean1"), commands("clean2"))
        with self.assertRaises(ValueError):
            commands("other")

    def test_counts_differences_without_exposing_values(self):
        with TemporaryDirectory() as tmp, patch("check_ds.SIZES", {"mainram": 4}):
            a, b = Path(tmp), Path(tmp) / "second"
            b.mkdir()
            (a / "mainram.bin").write_bytes(b"test")
            (b / "mainram.bin").write_bytes(b"tEst")
            self.assertEqual(memory_diff(a, b), {"mainram": 1})
            (b / "mainram.bin").write_bytes(b"tes")
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                memory_diff(a, b)

    def test_wrong_game_and_gpu_fallback(self):
        log = "gpu: scale 1\ngpu: scale 2\nDS scene crc=b64a5efb map=60 flags=7"
        validate_camera(log, "hg-mid", "direct4")
        with self.assertRaisesRegex(ValueError, "cartridge"):
            validate_camera(log, "ss-mid", "direct4")
        with self.assertRaisesRegex(ValueError, "renderer"):
            validate_camera(log.replace("scale 2", "scale 1"), "hg-mid", "direct4")

    def test_reject_blank_or_wrong_dimensions(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "view.png"
            im = Image.new("RGB", (32, 16))
            im.save(path)
            with self.assertRaisesRegex(ValueError, "Uniform"):
                screenshot(path, (32, 16))
            im.putpixel((3, 2), (255, 0, 0))
            im.save(path)
            with self.assertRaisesRegex(ValueError, "size"):
                screenshot(path, (16, 16))
            self.assertEqual(screenshot(path, (32, 16)), im.tobytes())
