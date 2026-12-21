"""No ROM or external asset dependencies."""
import unittest
import tempfile
from pathlib import Path
import scenery_animation_profiles as m


class MotionProfiles(unittest.TestCase):
    def test_source_drift(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / 'lib').mkdir()
            (root / 'lib/StadiumRig.lua').write_bytes(b'new release')
            with self.assertRaisesRegex(ValueError, 'StadiumRig'):
                m.sources(root)

    def test_constant(self):
        self.assertEqual(m.number("FPS = 30 -- rate", "FPS"), 30)
        for source in ["FPS = 30/2", "FPS = 30\nFPS = 60", "FPS = fn()"]:
            with self.assertRaises(ValueError):
                m.number(source, "FPS")

    def test_scope(self):
        recipe = dict(gb_fields=['gb'], weather_stages=['ff'])
        profiles = [dict(profile=k, rom_crc32=k, platform='test') for k in ('ff','xx','gb')]
        ledger = dict(profiles=profiles, required_asset_families=['npcs','battle_pokemon','trees'])
        actors = [dict(rom='ff',role='npcs',mask=0x41,eligible=True),
                  dict(rom='xx',role='npcs',mask=0xff,eligible=False)]
        result = m.census(ledger, actors, recipe)
        self.assertEqual(len(result), 9)
        self.assertEqual(sum(x['registered_poses'] for x in result), 2)
        self.assertEqual(sum(x['route']=='native source retained' for x in result), 6)
        self.assertTrue(all(x['review']=='unverified' for x in result))
        ledger['profiles'].append(profiles[0])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            m.census(ledger, actors, recipe)

    def test_bad_tracks(self):
        for invalid in [[], [[0,0,0]], [[0,0,0],[0,40000,0]], [[0,0,0],[1.5,0,0]]]:
            with self.assertRaises(ValueError):
                m.validate_tracks({'Idle':invalid, 'Stride':[[0,0,0],[1,2,3]]})
        with self.assertRaises(ValueError):
            m.validate_tracks({})


if __name__ == '__main__':
    unittest.main()
