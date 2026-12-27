"""Controls for switching back to the software camera."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from check_ds import validate_camera
from check_ds_return import changed_pixels, sequence


class ReturnTests(unittest.TestCase):
    def test_capture_both_screens(self):
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.png", Path(tmp) / "b.png"
            im = Image.new("RGB", (256, 384))
            im.putpixel((0, 0), (1, 2, 3))
            im.save(a)
            self.assertEqual(changed_pixels(a, a), 0)
            im.putpixel((255, 383), (1, 2, 3))
            im.putpixel((100, 50), (1, 2, 3))
            im.save(b)
            self.assertEqual(changed_pixels(a, b), 2)

    def test_before_and_after_receive_identical_commands(self):
        for k in ("3", "4"):
            self.assertEqual(sequence("restore" + k), sequence("fixA" + k))
            self.assertIn("gpu 1\nsculpt 0\nwait 1\ndump 1\n", sequence("fixA" + k))
        self.assertEqual(sequence("nocam3"), sequence("restore3"))
        self.assertNotIn("gpu 2", sequence("cpu3"))
        with self.assertRaises(ValueError):
            sequence("fixA2")

    def test_no_success_without_software_return(self):
        log = "gpu: scale 1\ngpu: scale 2\nDS scene crc=b64a5efb map=60 flags=7\n"
        with self.assertRaisesRegex(ValueError, "renderer"):
            validate_camera(log, "hg-mid", "direct3", return_to_cpu=True)
        validate_camera(log + "gpu: scale 1\n", "hg-mid", "direct3", return_to_cpu=True)

    def test_dashboard_requires_controls_and_tracks_capture_mismatches(self):
        import json
        from update_dashboard import return_panel
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        case = data["dsReturn"]["profiles"]["platinum"]
        case["fixA3"]["pixels"][0] = 1
        self.assertIn("11/12 captures", return_panel(data))
        case["nocam3"]["bytes"][-1] = 1
        with self.assertRaisesRegex(ValueError, "camera-off"):
            return_panel(data)

    def test_stationary_mismatch_flags_only_affected_camera(self):
        import json
        from update_dashboard import section
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        data["dsReturn"]["profiles"]["platinum"]["fixA4"]["pixels"][0] = 1
        row = next(line for line in section(data).splitlines() if ">Platinum</th>" in line)
        self.assertEqual(row.count('class="review">PC walk'), 1)
        self.assertIn('class="pass">PC walk', row)
        self.assertIn('stationary 1/2 images matched', row)
