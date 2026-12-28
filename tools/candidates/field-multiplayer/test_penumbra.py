import json
import re
from struct import pack
import unittest

from check_penumbra import HERE, check_tilt, measure, unchanged_frame
from check_depth import routes


class PenumbraTests(unittest.TestCase):
    def test_contact_fades_at_floor_cutoff(self):
        source = (HERE / "patches/field-penumbra.patch").read_text()
        start, end = map(float, re.search(
            r"contact\*\(.+?\)\*smoothstep\(([.0-9]+),([.0-9]+),N.z\)", source
        ).groups())
        self.assertEqual(start, .83)
        self.assertLess(start, end)
        self.assertLessEqual(end, 1.)

        def weight(z):
            t = min(1., max(0., (z - start) / (end - start)))
            return t * t * (3 - 2 * t)

        self.assertEqual(weight(.83), 0.)
        self.assertEqual(weight(1.), 1.)
        values = [weight(i / 1000) for i in range(820, 1001)]
        self.assertTrue(all(0 <= b - a < .012 for a, b in zip(values, values[1:])))

    def test_contact_halo_fades_before_core(self):
        source = (HERE / "patches/field-penumbra.patch").read_text()
        self.assertIn(".56*core*core+.44*halo*edge*edge", source)
        start, end = map(float, re.search(
            r"halo=smoothstep\(([.0-9]+),([.0-9]+),N.z\)", source
        ).groups())
        self.assertGreater(start, .83)
        self.assertLess(start, end)
        self.assertLessEqual(end, 1.)

        def opacity(z, core, edge):
            t = min(1., max(0., (z - start) / (end - start)))
            halo = t * t * (3 - 2 * t)
            return .56 * core**2 + .44 * halo * edge**2

        self.assertAlmostEqual(opacity(1., 1., 1.), 1.)
        self.assertEqual(opacity(.84, 0., .5), 0.)
        self.assertGreater(opacity(.84, 1., 1.), 0.)
        self.assertTrue(0. < opacity(.895, 0., .5) < opacity(1., 0., .5))

    def test_rgb_direction_and_rounding(self):
        header = pack("<ii", 512, 288)
        data = bytes(512 * 288 * 4 - 4)
        self.assertEqual(measure(header + bytes((6, 2, 4, 0)) + data,
                                 header + bytes((3, 6, 5, 255)) + data),
                         {"darker": 1, "lighter": 1, "peak": 4})
        self.assertRaises(ValueError, measure, data, data)

    def test_replay_coverage(self):
        report = json.loads((HERE / "field_penumbra.json").read_bytes())
        modes = routes(json.loads((HERE / "results.json").read_bytes()))
        self.assertEqual(report.keys(), modes.keys())
        for name, scene in modes.items():
            frames = report[name]["frames"]
            expected = {"solo3", "solo4", "end3"}
            if name == "crystal-en":
                expected.update(("guest3", "guest4", "back3"))
            self.assertEqual(report[name]["checkpoints"], len(expected))
            self.assertEqual(set(frames), expected if scene else set())
            for label, frame in frames.items():
                self.assertLessEqual(frame["peak"], 5)
                if (name, label) != ("better-emerald-2", "solo3"):
                    self.assertGreater(frame["lighter"], 0)
                if label in ("guest3", "guest4"):
                    self.assertGreater(frame["darker"], 0)


class TownFrameTests(unittest.TestCase):
    def test_single_channel_difference(self):
        frame = pack("<ii", 512, 288) + bytes(512 * 288 * 4)
        unchanged_frame(frame, frame)
        with self.assertRaises(ValueError):
            unchanged_frame(frame, frame[:-4] + bytes([1, 0, 0, 0]))

    def test_matching_truncated_inputs(self):
        with self.assertRaises(ValueError):
            unchanged_frame(b"", b"")


class TiltTests(unittest.TestCase):
    def frame(self, rgb):
        return pack("<ii", 512, 288) + bytes((*rgb, 255)) + bytes((512 * 288 - 1) * 4)

    def test_softening(self):
        self.assertEqual(check_tilt(self.frame((10, 10, 10)), self.frame((10, 14, 10)))["peak"], 4)

    def test_no_effect_darkening_or_excessive_change(self):
        for rgb in [(10, 10, 10), (11, 10, 10), (13, 8, 10), (16, 10, 10)]:
            with self.subTest(rgb=rgb), self.assertRaises(ValueError):
                check_tilt(self.frame((10, 10, 10)), self.frame(rgb))
