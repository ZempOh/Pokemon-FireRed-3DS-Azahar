"""Compare private matched GBA battle replays. Host checks only, never release credit."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageChops


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def terminal(folder):
    matches = re.findall(rb"battle end hash=([a-f0-9]{8})\b", (folder / "run.log").read_bytes())
    require(len(matches) == 1, f"{folder.name}: expected one completed replay")
    return matches[0].decode()


def events(folder):
    with (folder / "events.csv").open(newline="") as src:
        rows = list(csv.reader(src))
    require(rows and all(len(r) == 20 and int(r[0]) == i and r[1] in ("0", "1")
                         for i, r in enumerate(rows)), f"{folder.name}: incomplete event log")
    return rows


def render(path, detail):
    with Image.open(path) as im:
        require(im.size == ((480, 320) if detail else (240, 160)), f"{path.name}: wrong dimensions")
        return im.convert("RGB").resize((480, 320), Image.Resampling.NEAREST)


def compare(root, spec):
    old, new = (root / spec[k] for k in ("before", "after"))
    a, b = events(old), events(new)
    require(len(a) == len(b) == spec["frames"], f"{new.name}: length mismatch")
    end = terminal(new)
    require(end == terminal(old), f"{new.name}: end state differs")
    for i, (first, second) in enumerate(zip(a, b)):
        # Column 1 is the output resolution flag. Compare every remaining field.
        require(first[:1] + first[2:] == second[:1] + second[2:], f"{new.name}: game changed at {i}")
        if spec.get("original"):
            require(first[1] == second[1] == "0", f"{new.name}: 2D enabled detail at {i}")
    for first, last in spec.get("continuous", []):
        require(0 <= first <= last < len(b), "invalid range")
        for i in range(first, last + 1):
            require(b[i][1] == "1", f"{new.name}: detail dropped at {i}")
    frames = set(range(0, len(a), spec["stride"])) | {len(a) - 1}
    for folder in old, new:
        for prefix in ("native", "render"):
            expected = {f"{prefix}-{i:04}.ppm" for i in frames}
            require({p.name for p in folder.glob(f"{prefix}-*.ppm")} == expected,
                    f"{folder.name}: missing or stale {prefix} samples")
    checks = {}
    changed = 0
    for i in sorted(frames):
        raw, out = (f"{key}-{i:04}.ppm" for key in ("native", "render"))
        original = digest(old / raw)
        require(original == digest(new / raw), f"{new.name}: native pixels changed at {i}")
        before = render(old / out, int(a[i][1]))
        after = render(new / out, int(b[i][1]))
        diff = ImageChops.difference(before, after).getbbox()
        if diff:
            changed += 1
            require(not spec.get("original"), f"{new.name}: original view changed at {i}")
            require(diff[3] <= 224, f"{new.name}: changed dialogue or menu row at {i}")
        checks[i] = [original, digest(old / out), digest(new / out)]
    for i in spec.get("meadow", []):
        require(i in frames, f"{new.name}: missing selected pose {i}")
        image = render(new / f"render-{i:04}.ppm", True)
        # The center clearing is well clear of the HP panels, attack and actors.
        patch = image.crop((10, 92, 78, 148))
        require(len(patch.getcolors(4096) or []) > 40, f"{new.name}: flat clearing at {i}")
    return dict(name=new.name, frames=len(a), native_and_text_samples=len(frames),
                changed_samples=changed, terminal=end, before_events=digest(old / "events.csv"),
                after_events=digest(new / "events.csv"), frame_hashes=checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    base = args.plan.resolve().parent
    plan = json.loads(args.plan.read_text(encoding="utf8"))
    require(plan["runs"] and plan["inputs"], "no runs or unbound inputs")
    for name, expected in plan["inputs"].items():
        require(digest(base / name) == expected, f"changed input {Path(name).name}")
    runs = [compare(base, spec) for spec in plan["runs"]]
    data = dict(scope="Matched desktop battle replay only", plan=digest(args.plan), runs=runs)
    args.report.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")
    for entry in runs:
        print(entry["name"], entry["frames"], entry["native_and_text_samples"], entry["terminal"])


if __name__ == "__main__":
    main()
