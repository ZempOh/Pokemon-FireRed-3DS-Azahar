"""Verify that the shared 3D bamboo frame owns ten exact Seaglass source pairs."""

import argparse
import hashlib
import json
from pathlib import Path

from scenery_inputs import resolve_input
from scenery_inventory import MapArt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    registry_path = Path(__file__).resolve().parent / "scenery-profiles/android-potted-plants.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    rows = [(index, row) for index, row in enumerate(registry)
            if row["game"] == "seaglass" and row["shape"] == 2]
    if len(rows) != 10:
        raise ValueError(f"Expected ten Seaglass bamboo screens, found {len(rows)}")
    if len({(row["top"], row["bottom"]) for _, row in rows}) != 10:
        raise ValueError("Duplicate source pair")
    rom_hashes = {row["rom_sha256"] for _, row in rows}
    if len(rom_hashes) != 1:
        raise ValueError("Mixed cartridge identities")
    rom, _ = resolve_input(args.workspace.resolve(), "seaglass", rom_hashes.pop())
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    if inventory["rom_sha256"] != rows[0][1]["rom_sha256"]:
        raise ValueError("Inventory belongs to another cartridge")
    pair = next((item for item in inventory["tileset_pairs"]
                 if int(item["primary"], 16) == int(rows[0][1]["primary"], 16)
                 and int(item["secondary"], 16) == int(rows[0][1]["reference_secondary"], 16)), None)
    if pair is None:
        raise ValueError("Source tileset pair is absent")

    art = MapArt(rom)
    art.setup(inventory["numbers"], int(pair["primary"], 16), int(pair["secondary"], 16))
    results = []
    for index, row in rows:
        if (row["width"], row["height"], row["foot"]) != (16, 24, 32):
            raise ValueError(f"Screen geometry changed at registry row {index}")
        key = f'{row["top"]:x}/{row["bottom"]:x}'
        placements = pair["vertical_pairs"].get(key, 0)
        if not placements:
            raise ValueError(f"No mapped source pair for registry row {index}")
        top, bottom = art.layers(row["top"]), art.layers(row["bottom"])
        if len(top) != 2 or len(bottom) != 2:
            raise ValueError(f"Unexpected source layering at registry row {index}")
        top_pixels = sum(pixel[3] != 0 for pixel in top[1].get_flattened_data())
        bottom_pixels = sum(pixel[3] != 0 for pixel in bottom[1].get_flattened_data())
        if (top_pixels, bottom_pixels) != (128, 256):
            raise ValueError(f"Bamboo face ownership changed at registry row {index}")
        results.append({"registry_index": index, "top": row["top"], "bottom": row["bottom"],
                        "mapped_source_pairs": placements, "upper_pixels": [top_pixels, bottom_pixels]})

    total = sum(row["mapped_source_pairs"] for row in results)
    if total != 95:
        raise ValueError(f"Expected 95 mapped screen pairs, found {total}")
    report = {"game": "seaglass", "source_rows": len(results), "mapped_source_pairs": total,
              "registry_sha256": hashlib.sha256(registry_path.read_bytes()).hexdigest(),
              "inventory_sha256": hashlib.sha256(args.inventory.read_bytes()).hexdigest(),
              "source_checked": True, "thor_qualified": False, "rows": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(results)} bamboo profiles and {total} mapped source pairs")


if __name__ == "__main__":
    main()
