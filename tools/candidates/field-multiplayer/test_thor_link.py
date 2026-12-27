import json
from pathlib import Path
import unittest

from check_thor_link import link_panel


class LinkChecks(unittest.TestCase):
    def setUp(self):
        self.run = json.loads(Path(__file__).with_name("thor_link.json").read_bytes())

    def test_split_builds(self):
        for sig in self.run["builds"].values():
            self.assertIn(sig[:12], link_panel(self.run))
        self.run["builds"]["trade"] = self.run["builds"]["colosseum"]
        self.assertRaises(ValueError, link_panel, self.run)

    def test_one_sided_trade(self):
        self.run["trade"]["swappedLeads"][1] = False
        self.assertRaises(ValueError, link_panel, self.run)

    def test_unisolated_marker(self):
        self.run["colosseum"]["trialMarkerOnly"][0] = False
        self.assertRaises(ValueError, link_panel, self.run)

    def test_missing_peer(self):
        self.run["modernEmerald"].pop()
        self.assertRaises(ValueError, link_panel, self.run)
