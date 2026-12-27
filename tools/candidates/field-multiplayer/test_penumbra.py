import json
from struct import pack
import unittest

from check_penumbra import HERE, measure
from check_depth import routes


class PenumbraTests(unittest.TestCase):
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
