from struct import pack
import unittest

from check_depth import changed_pixels


class DepthTests(unittest.TestCase):
    def setUp(self):
        self.frame = pack("<ii", 512, 288) + bytes(512 * 288 * 4)

    def test_pixel_count_and_rounding(self):
        updated = bytearray(self.frame)
        updated[-8:] = bytes((0, 1, 0, 255, 10, 9, 8, 7))
        self.assertEqual(changed_pixels(self.frame, updated), 1)
        self.assertEqual(changed_pixels(updated, self.frame), 1)

    def test_foreground_limit(self):
        updated = bytearray(self.frame)
        updated[8 + 512 * 72 * 4] = 2
        self.assertEqual(changed_pixels(self.frame, updated), 1)
        updated[8 + 512 * 72 * 4 - 2] = 2
        with self.assertRaisesRegex(ValueError, "Foreground"):
            changed_pixels(self.frame, updated)

    def test_truncated(self):
        self.assertRaises(ValueError, changed_pixels, self.frame, self.frame[:-4])

    def test_report(self):
        import json
        from check_depth import HERE, panel
        data = json.loads((HERE / "results.json").read_bytes())
        html = panel(data)
        self.assertIn("72 paired checkpoints", html)
        self.assertIn("42 images", html)
        self.assertIn("30 native fallback images", html)
        data["gbReplay"].pop("crystal-en")
        self.assertRaises(ValueError, panel, data)
