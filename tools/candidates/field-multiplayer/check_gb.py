"""Compare private Game Boy replay logs and packed RGBA captures."""
import argparse
import json
from pathlib import Path
import re

GAMES = ("blue-en", "crystal-en", "gold-en", "red-en", "silver-en", "yellow-en")
VIEWS = ("native", "flat", "voxel")
SCRIPT = "".join(f"keys 18 {key}\nkeys 12 0\nshot view{i}\nhash\n"
                 for i, key in enumerate("0lrdu0rl"))


def rgb(path, width):
    raw = path.read_bytes()
    if len(raw) != width * 144 * 4:
        raise ValueError("Wrong frame length")
    # mGBA's fourth byte is unused.
    return tuple(raw[i::4] for i in range(3))


def verify(folder):
    logs = []
    for mode in VIEWS:
        base = folder / mode
        if (base / "script.txt").read_text(encoding="utf8") != SCRIPT:
            raise ValueError("Wrong inputs")
        log = (base / "out.log").read_text(encoding="utf8")
        dims = "0x0 scene 4" if mode == "native" else "256x144 scene 0"
        expected = [f"shot view{i}: native 160x144 wide {dims}" for i in range(8)]
        if [s for s in log.splitlines() if s.startswith("shot ")] != expected:
            raise ValueError("Missing or unexpected field capture")
        rows = re.findall(r"^hash clk (\d+) native ([0-9a-f]{8}) state ([0-9a-f]{8}) ", log, re.M)
        if len(rows) != 8 or len(re.findall(r"^hash ", log, re.M)) != 8 or any(
                int(row[0]) != int(rows[0][0]) + i * 30 for i, row in enumerate(rows)):
            raise ValueError("Incomplete checkpoint sequence")
        logs.append(rows)
    if not logs[0] == logs[1] == logs[2]:
        raise ValueError("Clock, native hash or state hash differs")
    for i in range(8):
        name = f"view{i}.gbraw"
        native, flat, voxel = [rgb(folder / mode / name, 160) for mode in VIEWS]
        if not native == flat == voxel:
            raise ValueError("Native RGB changed")
        name = f"view{i}.expanded"
        wide = rgb(folder / "flat" / name, 256)
        for channel, reference in zip(wide, native):
            center = b"".join(channel[j + 48:j + 208] for j in range(0, len(channel), 256))
            if center != reference:
                raise ValueError("Flat Expand center changed")
        rendered = rgb(folder / "voxel" / name, 256)
        if all(channel.count(channel[:1]) == len(channel) for channel in rendered):
            raise ValueError("Uniform voxel output")
        if rendered == wide:
            raise ValueError("No visible difference from flat Expand")
    return len(logs[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps({game: {"town": verify(args.root / game),
                             "indoor": verify(args.root / "indoor" / game)} for game in GAMES}))
