"""Compare DS camera returns after identical movement in three PC runs."""
import json
from pathlib import Path
import sys

from check_ds import PROFILES, memory_diff, screenshot, validate_camera
from check_ds_return import RETURN, changed_pixels


def movement(fixture, mode):
    if fixture not in PROFILES.values() or mode not in ("2", "3", "4"):
        raise ValueError("Unknown DS movement case")
    direction = "DOWN" if fixture == "pt-p10" else "LEFT"
    shot = "shot" if mode == "2" else "gpushot"
    lines = ["rtc 7 10 13 0", "climate 0", "strength 2", "stick 0 0",
             "gpu 1", f"sculpt {int(mode == '4')}"]
    if mode != "2":
        lines.append("gpu 2")
    lines += ["loadstate start.st", "wait 24", f"{shot} before.png",
              f"hold {direction} 24", "wait 23", f"dump {mode}", f"{shot} {mode}.png"]
    return "\n".join(lines) + "\n" + RETURN


def check_walk(root, fixture):
    cpu = root / ("walk2-" + fixture)
    clean = root / ("clean1-" + fixture)
    start = (clean / "start.st").read_bytes()
    if not start:
        raise ValueError("Empty DS fixture")
    captures = {}
    results = {}
    for mode in ("2", "3", "4"):
        path = root / ("walk" + mode + "-" + fixture)
        if (path / "start.st").read_bytes() != start:
            raise ValueError("Different DS fixture")
        if (path / "script.txt").read_text() != movement(fixture, mode):
            raise ValueError("Different input or timing")
        log = (path / "out.log").read_text(encoding="utf8", errors="replace")
        if "booted " not in log or any(word in log.lower() for word in
                                       ("failed", "can't read", "no frame", "unknown", "bad key")):
            raise ValueError("Incomplete movement run")
        if mode == "2":
            validate_camera(log, fixture, "clean1", return_to_cpu=True)
            reference = clean / "native2"
            size = (256, 384)
        else:
            validate_camera(log, fixture, "direct" + mode, return_to_cpu=True)
            if "DS 3D back on the CPU" not in log:
                raise ValueError("Did not resume software rendering")
            reference = root / ("fixA" + mode + "-" + fixture) / (mode + ".png")
            size = (512, 384)
        before = screenshot(path / "before.png", size)
        if before != screenshot(reference, size):
            raise ValueError("Unexpected starting frame")
        captures[mode] = screenshot(path / (mode + ".png"), size)
        if before == captures[mode]:
            raise ValueError("Unchanged image after input")
        if mode != "2":
            results[mode] = {
                "bytes": [sum(memory_diff(cpu / t, path / t).values()) for t in ("1", "30", "120")],
                "pixels": [changed_pixels(cpu / t, path / t) for t in ("step30", "step120")],
            }
    if captures["3"] == captures["4"]:
        raise ValueError("Identical camera images after movement")
    return results


if __name__ == "__main__":
    print(json.dumps({key: check_walk(Path(sys.argv[1]), fixture)
                      for key, fixture in PROFILES.items()}, indent=2))
