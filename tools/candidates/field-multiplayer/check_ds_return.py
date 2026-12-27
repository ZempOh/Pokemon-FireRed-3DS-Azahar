"""Validate DS30 camera return replays against an uninterrupted software control."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from check_ds import PROFILES, commands, memory_diff, screenshot, validate_camera

RETURN = ("gpu 1\nsculpt 0\nwait 1\ndump 1\nwait 29\ndump 30\nshot step30\n"
          "wait 90\ndump 120\nshot step120\n")


def sequence(tag):
    if tag not in ("cpu3", "nocam3", "restore3", "restore4", "fixA3", "fixA4"):
        raise ValueError("Unknown DS control")
    text = commands("direct" + tag[-1])
    if tag == "cpu3":
        text = text.replace("gpu 2\n", "").replace("gpushot", "shot")
    return text + RETURN


def changed_pixels(a, b):
    left, right = (screenshot(p, (256, 384)) for p in (a, b))
    if left == right:
        return 0
    return sum(left[i:i+3] != right[i:i+3] for i in range(0, len(left), 3))


def compare(root, fixture):
    cpu = root / ("cpu3-" + fixture)
    reference = (root / ("clean1-" + fixture) / "start.st").read_bytes()
    result = {}
    for tag in ("cpu3", "nocam3", "restore3", "restore4", "fixA3", "fixA4"):
        path = root / (tag + "-" + fixture)
        mode = tag[-1]
        if reference != (path / "start.st").read_bytes():
            raise ValueError("Different starting fixture")
        if (path / "script.txt").read_text() != sequence(tag):
            raise ValueError("Unexpected replay timing or input")
        log = (path / "out.log").read_text(encoding="utf8", errors="replace")
        if "booted " not in log or any(v in log.lower() for v in
                                       ("failed", "can't read", "no frame", "unknown command")):
            raise ValueError("Incomplete replay")
        if tag == "cpu3":
            if any(memory_diff(root / ("clean1-" + fixture) / "2", cpu / "3").values()):
                raise ValueError("Native control changed")
            continue
        if "DS 3D back on the CPU" not in log:
            raise ValueError("No software return")
        validate_camera(log, fixture, "direct" + mode, return_to_cpu=True)
        initial = screenshot(path / (mode + ".png"), (512, 384))
        if tag == "nocam3":
            if (path / "control.txt").read_text().strip() != "DS_NO_CAMERA=1":
                raise ValueError("Missing camera-off flag")
            if any(memory_diff(cpu / "3", path / "3").values()):
                raise ValueError("Camera-off control differs")
        elif initial != screenshot(root / ("direct" + mode + "-" + fixture) /
                                   (mode + ".png"), (512, 384)):
            raise ValueError("Active camera image changed")
        result[tag] = {
            "bytes": [sum(memory_diff(cpu / step, path / step).values())
                      for step in ("1", "30", "120")],
            "pixels": [changed_pixels(cpu / step, path / step) for step in ("step30", "step120")]
        }
    return result


if __name__ == "__main__":
    root = Path(sys.argv[1])
    print(json.dumps({"runnerSha256": sha256((root / "fix1/nds_dump.exe").read_bytes()).hexdigest(),
                      "profiles": {key: compare(root, fixture) for key, fixture in PROFILES.items()}},
                     indent=2))
