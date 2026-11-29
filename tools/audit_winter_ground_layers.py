"""Verify exact winter-ground masks against the cartridge's native art layers."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack

from scenery_inputs import resolve_input
from scenery_inventory import MapArt
from scenery_material_masks import material_rows, visible_palette_indices


def mask_rows(matches):
    return [sum(1 << x for x in range(16) if matches(x, y)) for y in range(16)]


def audit(workspace, profile, patch):
    rom, inventory = resolve_input(workspace, profile["cart"], profile["rom_sha256"])
    group, number = profile["map"]
    layout = int(profile["layout"], 16)
    matches = [
        (pair, mapped)
        for pair in inventory["tileset_pairs"]
        for mapped in pair["maps"]
        if (mapped["group"], mapped["map"], int(mapped["layout"], 16)) == (group, number, layout)
    ]
    assert len(matches) == 1, "Expected one native map and tileset pair"
    pair, mapped = matches[0]
    numbers = inventory["numbers"]
    width, height = mapped["width"], mapped["height"]
    art = MapArt(rom)
    art.setup(numbers, int(pair["primary"], 16), int(pair["secondary"], 16))
    grid = art.read(art.word(layout + 12), 2 * width * height)
    assert sha256(grid).hexdigest() == profile["native_grid"], "Native map cells changed"
    metatiles = unpack(f"<{width * height}H", grid)
    sand_slots = set(profile["native_sand_slots"])
    checked = []
    for row in profile["source_rows"]:
        tile = int(row["tile"], 16)
        y = row["row"]
        columns = row["columns"]
        assert 0 <= y < height and columns and all(0 <= x < width for x in columns)
        assert all(metatiles[y * width + x] & numbers["mask"] == tile for x in columns)

        layers = art.layers(tile)
        assert len(layers) == 2 and layers[0].getchannel("A").getextrema() == (255, 255)
        assert sha256(b"".join(layer.tobytes() for layer in layers)).hexdigest() == row["exact_layer_hash"]
        upper = layers[1].getchannel("A")
        ground = mask_rows(lambda x, y: upper.getpixel((x, y)) == 0)
        sand = [
            base & sand_pixels
            for base, sand_pixels in zip(ground, material_rows(visible_palette_indices(art, tile), sand_slots), strict=True)
        ]
        assert (ground, sand) == (row["ground_rows"], row["sand_rows"]), f"Source mask mismatch at {tile:#x}"
        pattern = rf"^\+\s*\{{{tile:#05x},\s*\{{([^}}]+)\}},\s*\{{([^}}]+)\}}\}},"
        found = re.findall(pattern, patch, flags=re.MULTILINE)
        assert len(found) == 1, f"Expected one runtime row for {tile:#x}"
        runtime = tuple([int(word, 16) for word in values.split(",")] for values in found[0])
        assert runtime == (ground, sand), f"Runtime mask mismatch at {tile:#x}"
        checked.append({"tile": hex(tile), "cells": len(columns), "ground_pixels": sum(x.bit_count() for x in ground),
                        "sand_pixels": sum(x.bit_count() for x in sand)})
    return {"game": profile["cart"], "map": [group, number], "cells": sum(row["cells"] for row in checked),
            "native_grid_sha256": profile["native_grid"], "checked": checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("profile", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = audit(args.workspace, json.loads(args.profile.read_bytes()), args.patch.read_text(encoding="utf-8"))
    payload = json.dumps(result, indent=2)
    if args.report:
        args.report.write_text(payload + "\n", encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
