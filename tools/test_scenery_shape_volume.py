import unittest
import json
from pathlib import Path

from scenery_shape_volume import classify_source_art, volume_quads


class ShapeVolumeTest(unittest.TestCase):
    def test_connected_pixels_have_no_internal_side_faces(self):
        faces = volume_quads(["##", "##"], 3, 16, 32)
        self.assertEqual(len(faces), 16)  # 8 caps and 8 exposed sides
        self.assertEqual(sum(face[0] in ("north", "south", "east", "west") for face in faces), 8)
        self.assertEqual(faces[0][2][0], (16, 32))

    def test_hollow_shape_keeps_inner_wall(self):
        faces = volume_quads(["###", "#.#", "###"], 2)
        self.assertEqual(sum(face[0] in ("north", "south", "east", "west") for face in faces), 16)

    def test_walkable_ground_removes_open_air_but_preserves_enclosed_window(self):
        art = [".....", ".###.", ".#.#.", ".###.", "....."]
        mask = classify_source_art(art, [(0, 0)])
        self.assertFalse(mask[0][0])
        self.assertTrue(mask[2][2])
        self.assertEqual(len(volume_quads(art, 2, ground_seeds=[(0, 0)])), 30)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            volume_quads(["##", "#"], 2)
        with self.assertRaises(ValueError):
            volume_quads(["#"], 0)
        with self.assertRaises(ValueError):
            volume_quads(["#"], 1, max_quads=1)
        with self.assertRaises(ValueError):
            volume_quads(["#"], 1, ground_seeds=[(0, 0)])

    def test_every_ledger_family_has_one_starter_recipe(self):
        root = Path(__file__).resolve().parents[1]
        ledger = json.loads((root.parent / "scenery-completion/fidelity-pilot/library-ledger.json").read_text(encoding="utf-8-sig"))
        recipes = json.loads((root / "tools/voxel_family_recipes.json").read_text(encoding="utf-8"))
        mapped = [family for families in recipes["profiles"].values() for family in families]
        self.assertEqual(set(mapped), set(ledger["required_asset_families"]))
        self.assertEqual(len(mapped), len(set(mapped)))


if __name__ == "__main__":
    unittest.main()
