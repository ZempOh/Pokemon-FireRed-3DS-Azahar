"""Recover source layouts from native layout IDs for held GBA map headers."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import struct

from scenery_inputs import resolve_input
from scenery_inventory import MapArt

ROM_BASE = 0x08000000
LAYOUT_ID = 0x12
MIN_ANCHORS = 32


def native_layout_id(art, header):
    return struct.unpack("<H", art.read(header + LAYOUT_ID, 2))[0]


def locate_layout_table(art, maps):
    known = defaultdict(set)
    for row in maps:
        index = native_layout_id(art, int(row["header"], 16))
        if index:
            known[index].add(int(row["layout"], 16))
    anchors = {index: next(iter(layouts)) for index, layouts in known.items() if len(layouts) == 1}
    if len(anchors) < MIN_ANCHORS:
        raise ValueError("Too few independently validated map layout IDs")

    candidates = Counter()
    for index, layout in sorted(anchors.items())[:55]:
        pattern = struct.pack("<I", layout)
        offset = 0
        while (pos := art.data.find(pattern, offset)) >= 0:
            offset = pos + 1
            base = pos - 4 * (index - 1)
            if base >= 0 and base % 4 == 0:
                candidates[base] += 1
    unanimous = []
    for base, votes in candidates.items():
        if votes < MIN_ANCHORS or base + 4 * max(anchors) > len(art.data):
            continue
        if all(struct.unpack_from("<I", art.data, base + 4 * (index - 1))[0] == layout
               for index, layout in anchors.items()):
            unanimous.append(ROM_BASE + base)
    if len(unanimous) != 1:
        raise ValueError(f"Expected one exact layout table, found {len(unanimous)}")
    return unanimous[0], anchors


def validate_layout(art, layout):
    width, height, _, cells, primary, secondary = struct.unpack("<6I", art.read(layout, 24))
    if not 1 <= width <= 512 or not 1 <= height <= 512:
        raise ValueError("Table entry has invalid map dimensions")
    art.read(cells, 2 * width * height)
    for tileset in (primary, secondary):
        art.read(tileset, 24)
        for offset in (4, 8, 12):
            art.read(art.word(tileset + offset), 2)
    return width, height, primary, secondary


def inbound_references(art, maps, targets):
    edges = defaultdict(list)
    malformed = []
    for row in maps:
        source = [row["group"], row["map"]]
        header = int(row["header"], 16)
        events = art.word(header + 4)
        if events:
            try:
                count = art.read(events + 1, 1)[0]
                if count:
                    for x, y, _, warp, num, bank in struct.iter_unpack(
                            "<hhBBBB", art.read(art.word(events + 8), count * 8)):
                        if (bank, num) in targets:
                            edges[bank, num].append(dict(source=source, warp=[x, y, warp]))
            except (ValueError, struct.error):
                malformed.append({"source": source, "type": "warps"})
        connections = art.word(header + 12)
        if connections:
            try:
                count = art.word(connections)
                if count > 64:
                    raise ValueError("Invalid connection count")
                if count:
                    for direction, offset, bank, num in struct.iter_unpack(
                            "<iiBBxx", art.read(art.word(connections + 4), count * 12)):
                        if (bank, num) in targets:
                            edges[bank, num].append(dict(source=source, connection=[direction, offset]))
            except (ValueError, struct.error):
                malformed.append({"source": source, "type": "connections"})
    return edges, malformed


def audit_layouts(art, inventory):
    maps = [row for tileset in inventory["tileset_pairs"] for row in tileset["maps"]]
    held = {(row["group"], row["map"]): row["error"] for row in inventory["failures"]}
    table, anchors = locate_layout_table(art, maps)
    references, malformed = inbound_references(art, maps, held)
    config = inventory["numbers"]
    cases = []
    for (bank, num), error in sorted(held.items()):
        case = dict(group=bank, map=num, previous_error=error, inbound_references=references[bank, num])
        try:
            bank_table = art.word(config["groups"] + bank * 4) ^ config["xor"]
            header = art.word(bank_table + num * 4)
            layout_id = native_layout_id(art, header)
            case.update(header=hex(header), direct_layout=hex(art.word(header)), layout_id=layout_id)
            if layout_id not in anchors and not 1 <= layout_id <= max(anchors):
                raise ValueError("Layout ID is outside the source-witnessed table extent")
            layout = art.word(table + 4 * (layout_id - 1))
            case["table_layout"] = hex(layout)
            width, height, primary, secondary = validate_layout(art, layout)
            case.update(status="source_layout_recovered", width=width, height=height,
                        primary=hex(primary), secondary=hex(secondary))
        except (ValueError, struct.error) as error:
            case.update(status="unresolved", reason=str(error))
        cases.append(case)
    return dict(rom_sha256=inventory["rom_sha256"], layout_table=hex(table),
                matching_independent_ids=len(anchors), malformed_source_edge_lists=malformed,
                cases=cases, dynamic_script_warps_checked=False, release_qualified=False)


def audit(workspace, game):
    rom, inventory = resolve_input(workspace, game)
    return dict(game=game, **audit_layouts(MapArt(rom), inventory))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--games", nargs="+", default=("ash-gray", "better-emerald-2", "rocket", "unbound"))
    args = parser.parse_args()
    reports = [audit(args.workspace, game) for game in dict.fromkeys(args.games)]
    args.output.write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    for row in reports:
        recovered = sum(case["status"] == "source_layout_recovered" for case in row["cases"])
        print(row["game"], f"{recovered}/{len(row['cases'])} held source layouts recovered", flush=True)


if __name__ == "__main__":
    main()
