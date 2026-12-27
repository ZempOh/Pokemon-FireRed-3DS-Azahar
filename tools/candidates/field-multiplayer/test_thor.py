"""Telemetry-only controls. No ROMs, device access or identifiers required."""
import unittest

from check_thor import collect


class ThorChecks(unittest.TestCase):
    sample = ("pokedaisy: fps=58.0 (1.0x) underruns=0\n"
              "pokedaisy: fps=60.0 (1.0x) underruns=1\n")
    summary = "".join(
        f"{n} 2 fps 59.0 58.0 60.0 underruns 1 PSS KiB ['340000'] faults 1\n"
        f"{n} private 4 unchanged\n{n} external 9 unchanged\n"
        for n in ("1", "2")
    )

    def test_metrics_preserve_faults_without_raw_logs(self):
        data = collect(self.summary + "unrelated text\n", self.sample, self.sample)
        self.assertEqual(data["1"], data["2"])
        self.assertEqual(data["1"], dict(samples=2, meanFps=59, minFps=58, maxFps=60,
                                         underruns=1, pssKiB=340000, fatalLogEntries=1,
                                         intactFiles=13))

    def test_reject_partial_or_duplicate_session(self):
        for report in (self.summary.replace("2 external 9 unchanged", ""),
                       self.summary * 2, self.summary.replace("59.0", "57.5"),
                       self.summary.replace("underruns 1", "underruns 0")):
            with self.subTest(report=report), self.assertRaises(ValueError):
                collect(report, self.sample, self.sample)

    def test_reject_truncated_log(self):
        for log in ("", self.sample.splitlines()[0], self.sample + "pokedaisy: fps=59.0"):
            with self.subTest(log=log), self.assertRaises(ValueError):
                collect(self.summary, self.sample, log)

    def test_counts_must_match_each_storage_area(self):
        baseline = {"private": {f"files/saves/{i}": "hash" for i in range(4)},
                    "external": {f"states/{i}": "hash" for i in range(9)}}
        baseline["private"]["shared_prefs/settings.xml"] = "hash"
        pair = {"1": baseline, "2": baseline}
        data = collect(self.summary, self.sample, self.sample, baselines=pair)
        self.assertEqual(data["2"]["intactFiles"], 13)
        swapped = self.summary.replace("2 private 4", "2 private 5").replace(
            "2 external 9", "2 external 8")
        with self.assertRaisesRegex(ValueError, "Thor 2 private"):
            collect(swapped, self.sample, self.sample, baselines=pair)

    def test_reject_incomplete_baselines(self):
        for bad in ({}, {"1": {}}, {"1": None, "2": None},
                    {"1": {"private": {}, "external": []}, "2": {}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                collect(self.summary, self.sample, self.sample, baselines=bad)
