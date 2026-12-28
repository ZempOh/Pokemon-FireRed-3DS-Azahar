"""Consistency checks for the paired progression report."""
import json
from pathlib import Path
import unittest

from check_tracks import CAMERA, TRADE, track_panel

ROOT = Path(__file__).resolve().parent


class ProgressReportTest(unittest.TestCase):
    def setUp(self):
        self.games = json.loads((ROOT / "progress_tracks.json").read_bytes())["games"]
        self.profiles = json.loads((ROOT / "results.json").read_bytes())["policy"]

    def test_all_versions_have_explicit_evidence(self):
        self.assertEqual(set(self.games), set(self.profiles))
        for game in self.games.values():
            for rule in ("partnerBattle", "challenge", "story"):
                self.assertIs(type(game[rule]), bool)
            self.assertIn(game["camera"], CAMERA)
            self.assertIn(game["trade"], TRADE)

    def test_missing_game_is_not_silently_omitted(self):
        with self.assertRaises(ValueError):
            track_panel({})

    def test_trade_lobbies_do_not_count_as_exchanges(self):
        html = track_panel(self.profiles)
        self.assertEqual(html.count(TRADE["exchange"]),
                         sum(g["trade"] == "exchange" for g in self.games.values()))
        self.assertEqual(html.count('<th scope="row">'), len(self.profiles))
        self.assertIn("byte for byte", html)
