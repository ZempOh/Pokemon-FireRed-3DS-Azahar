from pathlib import Path
from struct import pack
import unittest

from check_contact import compare, measure, panel


class ContactTests(unittest.TestCase):
    def test_readbacks(self):
        image = pack("<ii", 512, 288) + bytes([75] * 512 * 288 * 4)
        dark = bytearray(image)
        dark[8:12] = bytes([68, 68, 74, 255])
        self.assertEqual(measure(image, dark), 1)
        with self.assertRaisesRegex(ValueError, "brightening"):
            measure(dark, image)
        with self.assertRaisesRegex(ValueError, "Bad GPU"):
            measure(image, dark[:-1])

    def test_panel(self):
        import json
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        html = panel(data)
        self.assertIn("72 paired checkpoints", html)
        self.assertIn("41/42 GPU images", html)
        self.assertIn("30 captures", html)
        data["gbReplay"].pop("crystal-en")
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            panel(data)
