"""Inventory exact shared reef art on Gaia's Aerous connection."""

from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import struct
import zlib

from scenery_inputs import resolve_input
from scenery_inventory import MapArt


CRC = 0xB9465C5A
BASE_MAP, REEF_MAP = (3, 3), (3, 26)
PRIMARY = 0x082D4A94
EXPECTED = {
    BASE_MAP: (0x08A8A2A4, 0x082D4AF4, 80, 52),
    REEF_MAP: (0x0888F998, 0x082D4B24, 72, 54),
}
SHAPES = (
    (0x0510, 0x0511, 0x0518, 0x0519),
    (0x05DB, 0x05DC, 0x05E3, 0x05E4),
    (0x05CB, 0x05CC, 0x05D3, 0x05D4),
)
# Keep the reviewed placements in render order. Append later admissions.
REVIEWED = ((0, 28), (2, 27), (4, 27), (3, 29), (6, 28), (6, 25), (0, 47), (2, 48), (1, 50))


def source_maps(art, inventory):
    maps = {}
    for tilesets in inventory["tileset_pairs"]:
        if int(tilesets["primary"], 16) != PRIMARY:
            continue
        for scene in tilesets["maps"]:
            key = (scene["group"], scene["map"])
            if key not in EXPECTED:
                continue
            layout, secondary, width, height = EXPECTED[key]
            assert (int(scene["layout"], 16), int(tilesets["secondary"], 16), scene["width"], scene["height"]) == EXPECTED[key]
            native = art.read(art.word(layout + 12), 2 * width * height)
            maps[key] = (struct.unpack(f"<{width * height}H", native), sha256(native).hexdigest())
    assert maps.keys() == EXPECTED.keys()
    return maps


def inventory_reefs(workspace, sources):
    rom, inventory = resolve_input(workspace, "gaia")
    raw_rom = rom.read_bytes()
    assert zlib.crc32(raw_rom) == CRC and sha256(raw_rom).hexdigest() == inventory["rom_sha256"]
    art = MapArt(rom)
    maps = source_maps(art, inventory)
    base_words, _ = maps[BASE_MAP]
    reef_words, reef_hash = maps[REEF_MAP]
    _, reef_secondary, width, height = EXPECTED[REEF_MAP]
    base_width, base_height = EXPECTED[BASE_MAP][2:]
    art.setup(inventory["numbers"], PRIMARY, reef_secondary)
    base_art = MapArt(rom)
    base_art.setup(inventory["numbers"], PRIMARY, EXPECTED[BASE_MAP][1])

    @lru_cache(maxsize=None)
    def rendered_cell(word, in_base_map):
        source = base_art if in_base_map else art
        return source.image(word & 1023)

    def cell(x, y):
        if x >= 0:
            return reef_words[y * width + x]
        assert 0 <= y - 4 < base_height and 0 <= x + base_width < base_width
        return base_words[(y - 4) * base_width + x + base_width]

    raw_shapes = sources.read_bytes()
    source_proof = json.loads(raw_shapes)
    assert source_proof["rom_sha256"] == inventory["rom_sha256"] and source_proof["map"] == list(BASE_MAP)
    assert source_proof["native_map_sha256"] == maps[BASE_MAP][1]
    assert tuple(tuple(row["words"]) for row in source_proof["source_words"]) == SHAPES
    masks = [row["masks"] for row in source_proof["source_profiles"]]
    assert len(masks) == len(SHAPES) and all(len(mask) == 32 and all(0 <= row < 1 << 32 for row in mask) for mask in masks)
    placements, held = {}, []
    for y in range(height - 1):
        for x in range(width - 1):
            words = tuple(cell(x + dx, y + dy) for dy in (0, 1) for dx in (0, 1))
            if words not in SHAPES:
                continue
            index = SHAPES.index(words)
            if y == 0 or x + 2 >= width or y + 2 >= height or (x == 0 and not 4 <= y < base_height + 3):
                held.append({"position": [x, y], "shape": index, "reason": "Incomplete native neighbor ring"})
                continue
            mask = masks[index]
            edge = [(u, -1) for u in range(32) if mask[0] & (1 << u)]
            edge += [(u, 32) for u in range(32) if mask[-1] & (1 << u)]
            edge += [(-1, v) for v in range(32) if mask[v] & 1]
            edge += [(32, v) for v in range(32) if mask[v] & (1 << 31)]
            for u, v in edge:
                px, py = x * 16 + u, y * 16 + v
                r, g, b, *_ = rendered_cell(cell(px // 16, py // 16), px < 0).getpixel((px % 16, py % 16))
                if b <= r + 50 or b <= g + 25:
                    held.append({"position": [x, y], "shape": index, "reason": "Source art contacts non-water"})
                    break
            else:
                ring = tuple(cell(x + dx, y + dy) for dx, dy in (
                    (0, -1), (1, -1), (0, 2), (1, 2), (-1, 0), (-1, 1), (2, 0), (2, 1)))
                placements[x, y] = {"position": [x, y], "shape": index, "ring": ring}
    assert set(REVIEWED) <= placements.keys()
    ordered = [*REVIEWED, *(position for position in placements if position not in REVIEWED)]
    return {"rom_sha256": inventory["rom_sha256"], "source_shapes_sha256": sha256(raw_shapes).hexdigest(),
            "layout_sha256": reef_hash, "placements": [placements[key] for key in ordered], "held": held}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--source-shapes", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--c-rows", type=Path, required=True)
    args = parser.parse_args()
    result = inventory_reefs(args.workspace, args.source_shapes)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    rows = []
    for row in result["placements"]:
        x, y = row["position"]
        ring = ", ".join(f"0x{word:04x}u" for word in row["ring"])
        rows.append(f"    {{{x}, {y}, {row['shape']}, {{{ring}}}}},")
    args.c_rows.write_text("\n".join(rows) + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
