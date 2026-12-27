"""Classify local s3run town captures without publishing game data."""
import argparse
import json
from pathlib import Path
import re


def classify(folder):
    text = (folder / "out.log").read_text(encoding="utf8", errors="replace")
    shots = re.findall(r"^shot (\w+): ([^\r\n]*)", text, re.M)
    names = [name for name, _ in shots]
    frames = [int(x) for x in re.findall(r"3D frames (\d+)", text)]
    if names not in (["top", "angled", "back"], ["warm", "top", "angled", "back"]):
        raise ValueError(f"{folder.name}: missing or unexpected shots")
    if len(frames) != 3:
        raise ValueError(f"{folder.name}: expected three frame counters")
    if all(stats == "2D" for _, stats in shots) and not any(frames):
        return {"path": "fallback"}
    if not (0 < frames[0] < frames[1] < frames[2]):
        raise ValueError(f"{folder.name}: scene stopped advancing")
    counts = {}
    for name, stats in shots:
        match = re.search(r"\bfigures (\d+)\b.*\bgl 0$", stats)
        if not match:
            raise ValueError(f"{folder.name}: missing stats or GL error at {name}")
        counts[name] = int(match[1])
    if "warm" not in counts or not all(counts[n] for n in ("top", "angled", "back")):
        raise ValueError(f"{folder.name}: rerun with warm-up and verify figures")
    return {"path": "scene", "figures": counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", nargs="+", type=Path)
    args = parser.parse_args()
    result = {}
    for folder in args.folders:
        if folder.name in result:
            parser.error(f"Duplicate profile {folder.name}")
        result[folder.name] = classify(folder)
    print(json.dumps(result, indent=2, sort_keys=True))
