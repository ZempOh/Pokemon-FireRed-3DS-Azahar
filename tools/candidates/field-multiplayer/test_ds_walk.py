"""Run the DS walk verifier on synthetic control images and counters."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from check_ds_walk import check_walk, movement, STEPS, TRAIL


class WalkChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        sizes = patch("check_ds.SIZES", {"mainram": 2})
        sizes.start()
        self.addCleanup(sizes.stop)
        self.fixture = "hg-mid"
        clean = self.root / "clean1-hg-mid"
        clean.mkdir()
        (clean / "start.st").write_bytes(b"start")
        for mode in ("2", "3", "4"):
            path = self.root / ("walk" + mode + "-hg-mid")
            path.mkdir()
            (path / "start.st").write_bytes(b"start")
            (path / "script.txt").write_text(movement(self.fixture, mode))
            log = "booted test\ngpu: scale 1\n"
            if mode != "2":
                log += "gpu: scale 2\nDS scene crc=b64a5efb map=60 flags=7\nDS 3D back on the CPU\n"
            (path / "out.log").write_text(log + "gpu: scale 1\n")
            image = Image.new("RGB", (256, 384))
            image.putpixel((0, 0), (255, 255, 255))
            for n in ("1", "30", "120"):
                (path / n).mkdir()
                (path / n / "mainram.bin").write_bytes(b"ab")
                if n != "1":
                    image.save(path / ("step" + n), format="PNG")
            if mode == "2":
                image.save(clean / "native2", format="PNG")
            else:
                image = image.resize((512, 384))
                fixed = self.root / ("fixA" + mode + "-hg-mid")
                fixed.mkdir()
                image.save(fixed / (mode + ".png"))
            image.save(path / "before.png")
            image.putpixel((100, 100), (int(mode), 0, 0))
            image.save(path / (mode + ".png"))

    def test_counts_memory_and_both_screens_separately(self):
        path = self.root / "walk4-hg-mid"
        (path / "30/mainram.bin").write_bytes(b"ac")
        with Image.open(path / "step120") as image:
            edited = image.copy()
        edited.putpixel((10, 200), (20, 50, 80))
        edited.save(path / "step120", format="PNG")
        report = check_walk(self.root, self.fixture)
        self.assertEqual(report["3"], {"bytes": [0, 0, 0], "pixels": [0, 0]})
        self.assertEqual(report["4"], {"bytes": [0, 1, 0], "pixels": [0, 1]})

    def test_extended_replay(self):
        for mode in "234":
            path = self.root / ("trail" + mode + "-hg-mid")
            (self.root / ("walk" + mode + "-hg-mid")).rename(path)
            (path / "script.txt").write_text(movement(self.fixture, mode) + TRAIL)
            (path / "600").mkdir()
            (path / "600/mainram.bin").write_bytes(b"aa" if mode == "4" else b"ab")
            for i, (_, name) in enumerate(STEPS):
                image = Image.new("RGB", (256, 384))
                image.putpixel((1, 1), (i + 1, 2, 3))
                image.save(path / name, format="PNG")
        report = check_walk(self.root, self.fixture, extended=True)
        self.assertEqual(report["4"]["bytes"], [0, 0, 0, 1])
        self.assertEqual(report["3"]["pixels"], [0] * 6)
        cpu = self.root / "trail2-hg-mid"
        (cpu / "west").write_bytes((cpu / "south").read_bytes())
        with self.assertRaisesRegex(ValueError, "Frozen"):
            check_walk(self.root, self.fixture, extended=True)

    def test_changed_input(self):
        self.assertIn("hold DOWN 24", movement("pt-p10", "3"))
        path = self.root / "walk3-hg-mid/script.txt"
        path.write_text(path.read_text().replace("LEFT", "DOWN"))
        with self.assertRaisesRegex(ValueError, "input"):
            check_walk(self.root, self.fixture)

    def test_unchanged_camera_image(self):
        folder = self.root / "walk3-hg-mid"
        (folder / "3.png").write_bytes((folder / "before.png").read_bytes())
        with self.assertRaisesRegex(ValueError, "Unchanged"):
            check_walk(self.root, self.fixture)

    def test_mixed_result_and_incomplete_coverage(self):
        from update_dashboard import walk_summary
        run = {"profiles": {"platinum": {}}, "walk": {"platinum": {
            "3": {"bytes": [0, 0, 0], "pixels": [10, 0]},
            "4": {"bytes": [1, 0, 0], "pixels": [0, 0]},
        }}}
        self.assertEqual(walk_summary(run), (3, 4))
        run["walk"]["platinum"]["4"]["bytes"].pop()
        with self.assertRaisesRegex(ValueError, "Invalid"):
            walk_summary(run)
        del run["walk"]["platinum"]["4"]
        with self.assertRaisesRegex(ValueError, "mode"):
            walk_summary(run)
        run["walk"].clear()
        with self.assertRaisesRegex(ValueError, "profile"):
            walk_summary(run)

    def test_status_stays_local_to_its_mode(self):
        import json
        from update_dashboard import section
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        changed = data["dsReturn"]["walk"]["platinum"]["3"]
        changed["pixels"][0] = 5
        html = section(data)
        self.assertIn("After walking · 11/12 captures matched", html)
        row = next(line for line in html.splitlines() if ">Platinum</th>" in line)
        self.assertIn('class="review">PC walk · 1/2 return images', row)
        self.assertIn('class="pass">PC walk · 2/2 return images', row)

    def test_extended_results_are_separate(self):
        import json
        from update_dashboard import section
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        longer = data["dsReturn"]["extendedWalk"]
        longer["heartgold-en"]["4"]["bytes"] = 12
        longer["soulsilver-en"]["3"]["pixels"][2] = 7
        html = section(data)
        self.assertIn("Longer town walk · 15/16 images matched", html)
        self.assertIn("regions matched in 3/4 runs", html)
        self.assertIn("After walking · 12/12 captures matched", html)
        del longer["soulsilver-en"]["3"]
        with self.assertRaisesRegex(ValueError, "Missing extended"):
            section(data)
