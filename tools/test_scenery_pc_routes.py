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
