"""Generate exact renderer admissions from reviewed GBA home stair placements."""
import argparse
import json
from pathlib import Path
import struct
from zlib import crc32

from scenery_inputs import resolve_input
from scenery_inventory import MapArt


def map_words(art, blocks, bounds, origin, span):
    width, height = bounds
    x, y = origin
    cols, rows = span
    if x < 0 or y < 0 or x + cols > width or y + rows > height:
        raise ValueError(f"Stair footprint {origin} {span} exceeds map bounds {bounds}")
    return [
        struct.unpack("<H", art.read(blocks + 2 * ((y + dy) * width + x + dx), 2))[0]
        for dy in range(rows)
        for dx in range(cols)
    ]


def header_source(work, evidence):
    lines = [
        "// Source-verified native reciprocal home staircase footprints.",
        "#pragma once",
        "static const struct SceneryHomeStairProfile sceneryHomeStairProfiles[] = {",
    ]
    for game, record in evidence["games"].items():
        if not record["placements"]:
            continue
        rom, _ = resolve_input(work, game, record["rom_sha256"])
        art = MapArt(rom)
        crc = crc32(art.data)
        if crc != int(record["crc32"], 16):
            raise ValueError(f"Cartridge identity changed for {game}")
        locations = set()
        for place in record["placements"]:
            group, number = place["group"], place["map"]
            if (group, number) in locations:
                raise ValueError(f"Duplicate staircase admission for {game} {group}/{number}")
            locations.add((group, number))
            layout, primary, secondary, header = (
                int(place[key], 16) for key in ("layout", "primary", "secondary", "header")
            )
            if art.word(header) != layout or (art.word(layout + 16), art.word(layout + 20)) != (primary, secondary):
                raise ValueError(f"Native map header or tilesets changed for {game} {group}/{number}")
            bounds = struct.unpack("<II", art.read(layout, 8))
            if not all(0 < size <= 255 for size in bounds):
                raise ValueError(f"Invalid staircase map dimensions for {game} {group}/{number}")
            kind = place["kind"]
            if kind not in ("up_right", "down_left"):
                raise ValueError(f"Unknown native staircase orientation {kind}")
            upwards = kind == "up_right"
            x, y = place["top_left"]
            blocks = art.word(layout + 12)
            words = map_words(art, blocks, bounds, (x, y), (2, 2))
            declared = [int(value, 16) for row in place["full_words"] for value in row]
            if words != declared:
                raise ValueError(f"Native stair trigger neighborhood changed for {game} {group}/{number}")
            flight = map_words(art, blocks, bounds, (x + (1 if upwards else -1), y - 1), (2, 3))
            layout_ids = ",".join(f"0x{value:08x}u" for value in (crc, layout, primary, secondary))
            location = ",".join(map(str, (group, number, *bounds, x, y)))
            word_list = ",".join(f"0x{word:04x}" for word in words)
            flight_list = ",".join(f"0x{word:04x}" for word in flight)
            lines.append(
                f"    {{{layout_ids},{location},{str(upwards).lower()},{{{word_list}}},{{{flight_list}}}}},"
            )
    if len(lines) == 3:
        raise ValueError("No staircase profiles in reviewed source proof")
    return "\n".join([*lines, "};", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path("work"))
    parser.add_argument("--source-proof", type=Path, required=True)
    parser.add_argument("--header", type=Path, required=True)
    args = parser.parse_args()
    evidence = json.loads(args.source_proof.read_text(encoding="utf-8"))
    args.header.write_text(header_source(args.workspace, evidence), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()