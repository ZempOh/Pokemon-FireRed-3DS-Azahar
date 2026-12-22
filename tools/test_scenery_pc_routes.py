import tempfile
import unittest
from pathlib import Path

from compare_pc_routes import compare


class RouteComparison(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for mode in "034":
            (self.folder / mode).mkdir()
            self.trace(mode, f"0,1,0,1\n15,2,0,{mode}\n")

    def trace(self, mode, text):
        (self.folder / mode / "frames.csv").write_text(text)

    def test_changes_are_distinct_from_native_mismatches(self):
        self.assertEqual(compare(self.folder, 2), dict(samples=2, changed3D=1, changed4D=1))

    def test_dense_route_checks_transient_frames(self):
        for mode in "034":
            self.trace(mode, "0,1,0,1\n1,9,0,3\n2,7,0,1\n")
        self.assertEqual(compare(self.folder, 3, stride=1)["samples"], 3)
        self.trace("4", "0,1,0,1\n1,5,0,3\n2,7,0,1\n")
        with self.assertRaisesRegex(ValueError, "frame 1"):
            compare(self.folder, 3, stride=1)

    def test_dense_route_rejects_sampled_data(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            compare(self.folder, 2, stride=1)

    def test_missing_last_frame(self):
        self.trace("3", "0,1,0,1\n")
        with self.assertRaisesRegex(ValueError, "incomplete"):
            compare(self.folder, 2)

    def test_native_regression(self):
        self.trace("4", "0,1,0,1\n15,4,0,1\n")
        with self.assertRaisesRegex(ValueError, "native mismatches"):
            compare(self.folder, 2)

    def test_static_output(self):
        self.trace("0", "0,1,0,1\n15,1,0,1\n")
        with self.assertRaisesRegex(ValueError, "static"):
            compare(self.folder, 2)


class ExpandFrames(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        from check_ds_frames import compare_frames
        self.compare = compare_frames
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for mode in ("0", "48"):
            (self.root / mode).mkdir()
            for i in range(3):
                path = self.root / mode / f"frame_{i:05d}"
                Image.new("RGB", (256, 384), i).save(str(path) + ".png")
                if mode == "48":
                    Image.new("RGB", (352, 192), i).save(str(path) + "_wide.png")

    def test_each_frame(self):
        self.assertEqual(self.compare(self.root, 3),
                         dict(nativeMatches=3, expandedFrames=3, changedFrames=2, wideChanges=2))

    def test_missing_wide(self):
        (self.root / "48/frame_00001_wide.png").unlink()
        with self.assertRaises(FileNotFoundError):
            self.compare(self.root, 3)

    def test_transient_mismatch(self):
        path = self.root / "48"
        (path / "frame_00001.png").write_bytes((path / "frame_00000.png").read_bytes())
        with self.assertRaisesRegex(ValueError, "native frame 1"):
            self.compare(self.root, 3)

    def test_static_wide(self):
        path = self.root / "48"
        for i in (1, 2):
            (path / f"frame_{i:05d}_wide.png").write_bytes((path / "frame_00000_wide.png").read_bytes())
        with self.assertRaisesRegex(ValueError, "Static"):
            self.compare(self.root, 3)


class CameraRoutes(unittest.TestCase):
    def test_telemetry(self):
        from run_pc_route import render_evidence
        evidence = render_evidence("4", b"TILES 2 3\r\n", b"LENS_FRAME\nWORLD 9\nGBA_LENS 5 1\nJOHTO_LENS 4\n", 3)
        self.assertEqual(evidence, {"lensFrames": 3, "actorFrames": 2, "tiles": 3})
        self.assertIsNone(render_evidence("3", b"", b"", 800))

    def test_invalid_counters(self):
        from run_pc_route import render_evidence
        for mode, line, log in (("0", b"TILES 1 1", b""), ("0", b"TILES 0 0", b"LENS_FRAME"),
                                ("4", b"TILES 2 9", b""), ("3", b"TILES 1 0", b""),
                                ("3", b"TILES 0 0", b"LENS_FRAME\n" * 4)):
            with self.subTest(mode=mode, line=line, log=log), self.assertRaises(ValueError):
                render_evidence(mode, line, log, 3)

    def test_routes(self):
        from run_pc_route import route_for
        self.assertEqual(route_for("gold-en"), ("johto", 1320))
        self.assertEqual(route_for("firered"), ("pallet", 880))
        self.assertEqual(route_for("ash-gray"), ("short", 800))
        self.assertEqual(route_for("unbound"), ("extended", 2200))

    def test_archive_selection(self):
        import zipfile
        import zlib
        from run_pc_route import load_game
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.zip"
            payload = b"private fixture"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("ignored.gba", b"unregistered")
                archive.writestr("nested/match.GBA", payload)
                archive.writestr("notes.txt", payload)
            registry = {f"{zlib.crc32(payload):08x}": "test"}
            self.assertEqual(load_game(path, registry), (payload, ".GBA"))
            self.assertFalse((Path(temp) / "nested").exists())
            with self.assertRaisesRegex(ValueError, "found 0"):
                load_game(path, {})
            with zipfile.ZipFile(path, "a") as archive:
                archive.writestr("duplicate.gba", payload)
            with self.assertRaisesRegex(ValueError, "found 2"):
                load_game(path, registry)
