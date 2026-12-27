"""Check clear-air perspective with the same replay commands as foot contact."""
import json
from pathlib import Path
from struct import pack
import sys

from check_contact import replay

HERE = Path(__file__).resolve().parent


def changed_pixels(before, after):
    # OpenGL readback starts in the lower left. The bottom 72 rows are
    # foreground controls in these fixed camera runs.
    if any(len(data) != 8 + 512 * 288 * 4 or not data.startswith(pack("<ii", 512, 288))
           for data in (before, after)):
        raise ValueError("Invalid frame")
    changed = {i // 4 for i, (a, b) in enumerate(zip(before[8:], after[8:]))
               if a != b and i % 4 != 3 and abs(a - b) > 1}
    if changed and min(changed) < 72 * 512:
        raise ValueError("Foreground changed")
    return len(changed)


def routes(data):
    modes = {name: game["path"] == "scene" for name, game in data["townCamera"]["profiles"].items()}
    modes.update({name: True for name in data["gbReplay"]})
    if len(modes) != 23:
        raise ValueError("Unexpected handheld profile count")
    return modes


def audit(root, data):
    modes = routes(data)
    results = {}
    for name, scene in modes.items():
        folder = root / (name + ("@direct" if scene else ""))
        count, pixels = replay(folder, scene, name == "crystal-en", changed_pixels)
        if scene and not all(pixels.values()):
            raise ValueError(f"No depth change in {name}")
        results[name] = {"checkpoints": count, "changedPixels": pixels}
    return results


if __name__ == "__main__":
    report = audit(Path(sys.argv[1]), json.loads((HERE / "results.json").read_bytes()))
    print(json.dumps(report, indent=2))


def panel(data):
    report = json.loads((HERE / "field_depth.json").read_bytes())
    modes = routes(data)
    if report.keys() != modes.keys():
        raise ValueError("Incomplete atmosphere results")
    counts = []
    total = 0
    for name, scene in modes.items():
        run = report[name]
        labels = {"solo3", "solo4", "end3"}
        if name == "crystal-en":
            labels.update(("guest3", "guest4", "back3"))
        frames = run["changedPixels"]
        if run["checkpoints"] != len(labels) or set(frames) != (labels if scene else set()):
            raise ValueError("Incomplete atmosphere checkpoints")
        if any(type(n) is not int or not 0 < n <= 512 * 216 for n in frames.values()):
            raise ValueError("Invalid depth comparison")
        total += len(labels)
        counts.extend(frames.values())
    return f"""
      <h3>Outdoor depth in 3D and 4D &#183; PC only &#183; 2026-12-27</h3>
      <p>Clear-air haze starts beyond the camera focus and follows zoom.
        All {total} paired checkpoints matched game state, clock, position and draw counts.
        Across {sum(modes.values())} enhanced games, {len(counts)} images changed by
        {min(counts):,} to {max(counts):,} pixels at 512 &times; 288.
        No RGB channel in the bottom quarter shifted by more than one level.</p>
      <p>All {total - len(counts)} native fallback images matched byte for byte.
        DS uses a different renderer. Modern Emerald was also inspected on both Thors. The pixel comparisons above are PC only.</p>"""
