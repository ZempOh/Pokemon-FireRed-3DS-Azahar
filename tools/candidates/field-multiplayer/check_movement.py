"""Verify local s3run movement against the same script with the renderer off."""
import argparse
import json
from pathlib import Path
import re


def script():
    lines = []
    for i, key in enumerate("0lrdu0rl"):
        switch = i in (0, 2, 5)
        if switch:
            lines.append("mode 4" if i == 2 else "mode 3")
        # A mode command already advances the emulator one frame.
        lines.extend([f"keys 18 {key}", "keys 11 0" if switch else "keys 12 0"])
        if switch:
            lines.append(f"shot view{i}")
        lines.append("hash")
    return "\n".join(lines) + "\n"


def checkpoints(log):
    rows = re.findall(r"^hash clk (\d+) native ([0-9a-f]{8}) state ([0-9a-f]{8}) "
                      r"map (\d+\.\d+ at -?\d+,-?\d+) \| .*?3D frames (\d+) \|", log, re.M)
    if len(rows) != 8 or len(re.findall(r"^hash ", log, re.M)) != 8:
        raise ValueError("Expected eight checkpoints")
    if any(int(row[0]) != int(rows[0][0]) + i * 30 for i, row in enumerate(rows)):
        raise ValueError("Unexpected clock spacing")
    if len({row[3] for row in rows}) < 2:
        raise ValueError("No movement detected")
    return rows


def check(folder, path):
    if path not in ("scene", "fallback"):
        raise ValueError("Unknown renderer path")
    runs = []
    for label in ("native", "scene"):
        base = folder / label
        if (base / "script.txt").read_text(encoding="utf8") != script():
            raise ValueError("Unexpected input sequence")
        log = (base / "out.log").read_text(encoding="utf8")
        rows = checkpoints(log)
        active = label == "scene" and path == "scene"
        if [int(row[4]) for row in rows] != ([30 * i for i in range(1, 9)] if active else [0] * 8):
            raise ValueError("Unexpected renderer activity")
        shots = re.findall(r"^shot (\w+): (.+)$", log, re.M)
        if [name for name, _ in shots] != ["view0", "view2", "view5"]:
            raise ValueError("Missing or unexpected shot")
        for name, stats in shots:
            if active:
                if not re.search(r"\bfigures [1-9]\d* .* gl 0$", stats):
                    raise ValueError("Missing figures or GL error")
            else:
                frame = (base / (name + ".240")).read_bytes()
                if stats != "2D" or len(frame) != 240 * 160 * 4:
                    raise ValueError("Incomplete native frame")
                if label == "scene" and frame != (folder / "native" / (name + ".240")).read_bytes():
                    raise ValueError("Fallback pixels differ")
        runs.append([row[:4] for row in rows])
    if runs[0] != runs[1]:
        raise ValueError("Native frame, game state, clock or position differs")
    return {"checkpoints": len(runs[0]), "positions": len({r[3] for r in runs[0]}),
            "fallbackFrames": 3 if path == "fallback" else 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    args = parser.parse_args()
    if args.root is None:
        print(script(), end="")
    else:
        data = json.loads(Path(__file__).with_name("results.json").read_bytes())
        profiles = data["startupRetest"]["profiles"]
        print(json.dumps({k: check(args.root / k, v["path"]) for k, v in profiles.items()}, indent=2))
