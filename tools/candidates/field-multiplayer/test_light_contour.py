"""Keep offline lighting results separate from device results."""
import json
from pathlib import Path
import unittest

from update_dashboard import contour_panel


class ContourTests(unittest.TestCase):
    def test_missing_or_failed_checks(self):
        run = json.loads(Path(__file__).with_name("results.json").read_bytes())["lightContour"]
        self.assertIn('class="pass"', contour_panel(run))
        run["acceptedAfter"] = 1
        self.assertIn('class="review"', contour_panel(run))
        run["acceptedAfter"] = 0
        run["cleanAccepted"] = False
        self.assertIn('class="review"', contour_panel(run))
        run["mutations"] = 0
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            contour_panel(run)
