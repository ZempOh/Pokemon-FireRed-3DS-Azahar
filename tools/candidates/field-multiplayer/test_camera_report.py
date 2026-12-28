import json
from pathlib import Path
import unittest

from camera_report import camera_panel


class CameraResults(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).parent
        self.games = json.loads((root / "camera29.json").read_bytes())["games"]
        self.policy = json.loads((root / "progress_tracks.json").read_bytes())["games"]
        self.profiles = json.loads((root / "results.json").read_bytes())["policy"]

    def test_camera29_map_sweep(self):
        self.assertEqual(set(self.games), set(self.profiles))
        self.assertEqual(sum(g["maps"] for g in self.games.values()), 9560)
        self.assertEqual(sum(g["town"] for g in self.games.values()), 17)
        for game in self.games.values():
            self.assertEqual(game["town"], game["maps"] > 0)

    def test_rules_and_outcomes(self):
        for key, g in self.games.items():
            self.assertEqual(bool(g["offers"]), self.policy[key]["story"])
            self.assertEqual(g["balanceCases"], 4 * self.policy[key]["partnerBattle"])
        self.assertEqual(self.games["unbound"]["trade"], "disabled")
        self.assertEqual(self.games["seaglass"]["trade"], "pc")
        self.assertEqual(sum(g["trade"] == "prior" for g in self.games.values()), 16)

    def test_dashboard(self):
        self.assertEqual(camera_panel(self.profiles).count('<th scope="row">'), 26)
        with self.assertRaises(ValueError):
            camera_panel({})
