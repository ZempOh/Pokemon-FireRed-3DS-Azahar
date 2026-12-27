"""A menu or a one-sided run must not become live field coverage."""
import json
from pathlib import Path
import unittest

from check_trials import trials_panel
from update_dashboard import section


class TrialChecks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        self.run = self.data["thorTrials"]

    def test_menu_is_not_live(self):
        self.run["visibility"]["sessions"].clear()
        self.run["sessions"].clear()
        self.run["retests"].clear()
        self.assertIn("Live multiplayer tested · 11/26", section(self.data))
        self.run["menuPeers"]["ash-gray"] = 1
        with self.assertRaisesRegex(ValueError, "menu evidence"):
            trials_panel(self.data)

    def test_two_peers_required(self):
        del self.run["sessions"]["ash-gray"]["devices"]["2"]
        with self.assertRaisesRegex(ValueError, "paired"):
            trials_panel(self.data)

    def test_counts_and_builds(self):
        self.run["protected"]["2"] += 1
        with self.assertRaisesRegex(ValueError, "measurements"):
            trials_panel(self.data)
        self.run["menuApk"] = self.run["apkSha256"]
        with self.assertRaisesRegex(ValueError, "identity"):
            trials_panel(self.data)

    def test_retests_are_not_counted_twice(self):
        from copy import deepcopy
        first = self.run["sessions"]["ash-gray"]
        again = deepcopy(first)
        again["launch"] = ["auto", "auto"]
        self.run["retests"]["ash-gray"] = again
        count = len(self.run["sessions"]) + 11
        self.assertIn(f"Live multiplayer tested · {count}/26", section(self.data))
        again["launch"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete pairing"):
            trials_panel(self.data)
