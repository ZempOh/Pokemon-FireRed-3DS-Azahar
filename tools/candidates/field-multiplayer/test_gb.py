"""Synthetic Game Boy controls without game files or a device."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_gb import SCRIPT, VIEWS, verify
from update_dashboard import section


class GbChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for index, mode in enumerate(VIEWS):
            base = self.root / mode
            base.mkdir()
            (base / "script.txt").write_text(SCRIPT)
            log = []
            for i in range(8):
                size = "0x0 scene 4" if not index else "256x144 scene 0"
                log.append(f"shot view{i}: native 160x144 wide {size}")
                log.append(f"hash clk {i*30} native 00000001 state 00000002 map 0.0")
                pixel = bytes([i, 1, 2, index])
                (base / f"view{i}.gbraw").write_bytes(pixel * (160 * 144))
                if index:
                    row = bytes(48 * 4) + pixel * 160 + bytes(48 * 4)
                    if mode == "voxel":
                        row = bytes(128 * 4) + pixel * 128
                    (base / f"view{i}.expanded").write_bytes(row * 144)
            (base / "out.log").write_text("\n".join(log))

    def test_center_offset_and_unused_byte(self):
        self.assertEqual(verify(self.root), 8)
        with (self.root / "flat" / "view7.expanded").open("r+b") as frame:
            frame.seek(4 * (256 * 143 + 207))
            frame.write(b"x")
        with self.assertRaisesRegex(ValueError, "center"):
            verify(self.root)

    def test_changed_state(self):
        path = self.root / "voxel" / "out.log"
        path.write_text(path.read_text().replace("00000002", "00000003", 1))
        with self.assertRaisesRegex(ValueError, "state"):
            verify(self.root)

    def test_empty_and_unchanged_voxel_output(self):
        path = self.root / "voxel" / "view2.expanded"
        path.write_bytes(bytes(256 * 144 * 4))
        with self.assertRaisesRegex(ValueError, "Uniform"):
            verify(self.root)
        path.write_bytes((self.root / "flat" / path.name).read_bytes())
        with self.assertRaisesRegex(ValueError, "No visible"):
            verify(self.root)

    def test_truncated_native_output(self):
        (self.root / "flat" / "view5.gbraw").write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "length"):
            verify(self.root)

    def test_missing_room_cannot_count(self):
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        del data["gbReplay"]["silver-en"]["indoor"]
        with self.assertRaisesRegex(ValueError, "Game Boy"):
            section(data)
