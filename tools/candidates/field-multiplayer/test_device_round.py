import json
import unittest
from check_device_round import HERE, panel


class DeviceRoundChecks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / 'results.json').read_bytes())
        self.run = json.loads((HERE / 'thor_depth.json').read_bytes())

    def test_all_profiles(self):
        self.assertEqual(panel(self.data, self.run).count("scope='row'"), 26)

    def test_partial_match(self):
        self.run['practice']['blue-en']['peers'] = 1
        self.assertRaises(ValueError, panel, self.data, self.run)

    def test_party_loss(self):
        self.run['trades'][0]['retained'][1] = 1
        self.assertRaises(ValueError, panel, self.data, self.run)

    def test_policy(self):
        self.run['trades'][0]['games'][0] = 'gaia'
        self.assertRaises(ValueError, panel, self.data, self.run)

    def test_failed_exchange_not_counted(self):
        self.assertIn('Failed', panel(self.data, self.run))
        self.run['failedTrades']['blue-en'] = self.run['failedTrades']['letsgo']
        self.assertRaises(ValueError, panel, self.data, self.run)

    def test_conflicting_winners(self):
        self.run['nativeBattle']['verdict'] = ['win', 'win']
        self.assertRaises(ValueError, panel, self.data, self.run)

    def test_retest_needs_both_devices(self):
        self.run['retest']['fps'].pop()
        self.assertRaises(ValueError, panel, self.data, self.run)
