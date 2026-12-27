"""Small offline controls for the town and device coverage matrix."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_camera import classify
from update_dashboard import section


class CameraChecks(unittest.TestCase):
    def test_logs(self):
        lines = ["shot warm: figures 0 gl 0"]
        for i, name in enumerate(("top", "angled", "back"), start=1):
            lines.extend([f"shot {name}: figures 3 gl 0", f"3D frames {i}"])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            log = folder / "out.log"
            text = "\n".join(lines)
            log.write_text(text)
            with self.assertRaisesRegex(ValueError, "first town draw"):
                classify(folder)
            self.assertEqual(classify(folder, allow_empty_first=True)["figures"]["warm"], 0)
            log.write_text(text.replace("figures 0", "figures 2"))
            self.assertEqual(classify(folder)["figures"]["warm"], 2)
            for bad in (text.replace("gl 0", "gl 1"), text.replace("3D frames 3", "3D frames 2"),
                        text.replace("figures 3", "figures 0"), "\n".join(lines[:-2])):
                log.write_text(bad)
                with self.assertRaises(ValueError):
                    classify(folder)
            log.write_text(text.replace("figures 3 gl 0", "2D").replace("figures 0 gl 0", "2D")
                           .replace("frames 1", "frames 0").replace("frames 2", "frames 0")
                           .replace("frames 3", "frames 0"))
            self.assertEqual(classify(folder), {"path": "fallback"})

    def test_device_limit_stays_local(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        sessions = data["followUp"]["additionalSessions"]
        case = deepcopy(sessions["leafgreen-en"])
        case.pop("issue", None)
        case["devices"]["1"].update(modes=["4D Mode"], limitation="")
        case["devices"]["2"].update(modes=[], limitation="camera pending")
        data["followUp"]["additionalSessions"] = {"leafgreen-en": case}
        html = section(data)
        row = next(line for line in html.splitlines() if "camera pending" in line)
        self.assertIn('class="pass device">4D Mode</td>', row)
        self.assertIn('class="review device">camera pending</td>', row)
        self.assertNotIn("4D overhead", row)

    def test_live_coverage_requires_both_peers(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        data["thorTrials"]["visibility"]["sessions"].clear()
        data["thorTrials"]["sessions"].clear()
        data["thorTrials"]["retests"].clear()
        run = data["followUp"]
        data["startupRetest"]["liveSessions"] = {}
        sample = run.pop("additionalSessions")["frlgplus"]
        self.assertIn("Live multiplayer tested · 1/26", section(data))
        run["additionalSessions"] = {"frlgplus": sample}
        self.assertIn("Live multiplayer tested · 2/26", section(data))
        for key, item in (("frlgplus", {**sample, "devices": {"1": sample["devices"]["1"]}}),
                          ("frlgplus", {**sample, "observed": " "}),
                          ("firered", sample)):
            run["additionalSessions"] = {key: item}
            with self.assertRaises(ValueError):
                section(data)

    def test_camera_count_tracks_first_draw_and_context_reset(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        profiles = data["startupRetest"]["profiles"]
        total = sum(entry["path"] == "scene" for entry in profiles.values())
        self.assertIn(f"In {total}/{total} scenes", section(data))
        profiles["firered"]["direct4D"]["recovered"] = 0
        self.assertIn(f"In {total - 1}/{total} scenes", section(data))
        del profiles["firered"]
        with self.assertRaises(ValueError):
            section(data)

    def test_distinct_live_profiles_across_builds(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        current = data["startupRetest"]
        data["thorTrials"]["visibility"]["sessions"].clear()
        data["thorTrials"]["sessions"].clear()
        data["thorTrials"]["retests"].clear()
        prior = data["followUp"]["additionalSessions"]
        classic = current["liveSessions"]["classic"]
        data["followUp"]["additionalSessions"] = {"leafgreen-en": prior["leafgreen-en"]}
        current["liveSessions"] = {"classic": classic, "leafgreen-en": deepcopy(prior["leafgreen-en"])}
        html = section(data)
        self.assertIn("Live multiplayer tested · 3/26", html)
        self.assertIn("Shared Map · " + current["apkSha256"][:10], html)
        del current["liveSessions"]["leafgreen-en"]["devices"]["2"]
        with self.assertRaises(ValueError):
            section(data)

    def test_manual_launch_is_distinct_from_automatic_prompt(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        case = data["startupRetest"]["liveSessions"]["classic"]
        devices = case["devices"]
        for method, tone in (("Settings", "review"), ("prompt after walking", "pass")):
            devices["2"]["launch"] = method
            html = section(data)
            row = next(line for line in html.splitlines()
                       if "<th scope=\"row\">" + data["policy"]["classic"]["name"] + "</th>" in line)
            self.assertIn(f'data-label="Live link" class="{tone} device">Shared Map', row)
            self.assertIn("Thor 2 via " + method, row)
        devices["2"]["launch"] = "unknown"
        with self.assertRaisesRegex(ValueError, "launch"):
            section(data)

    def test_latest_camera_counts_require_both_devices(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        latest = data["startupRetest"]["liveSessions"]
        latest.clear()
        self.assertNotIn("Paired sessions on this build", section(data))
        case = deepcopy(data["followUp"]["additionalSessions"]["leafgreen-en"])
        latest["leafgreen-en"] = case
        def counts():
            self.assertIn("Paired sessions on this build · 1/26", section(data))
            return next(line.strip() for line in section(data).splitlines()
                        if "with angled 4D on both Thors" in line)
        self.assertIn("0 with angled 4D on both Thors · 1 overhead on both · 0 mixed or unverified", counts())
        case["devices"]["1"].update(modes=["4D Mode"], limitation="")
        self.assertIn("1 mixed or unverified", counts())
        case["devices"]["2"].update(modes=["4D Mode"], limitation="")
        self.assertIn("1 with angled 4D on both Thors", counts())
        case["devices"]["1"]["limitation"] = "4D overhead"
        with self.assertRaisesRegex(ValueError, "Conflicting 4D"):
            section(data)
