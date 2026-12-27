"""Compare local DS PC snapshots. Report counts without publishing memory or pixels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from PIL import Image

PROFILES = {"heartgold-en": "hg-mid", "soulsilver-en": "ss-mid", "platinum": "pt-p10"}
SIZES = {"mainram": 4194304, "swram": 32768, "dtcm": 16384, "itcm": 32768}


def memory_diff(reference, other):
    counts = {}
    for name, size in SIZES.items():
        a, b = [(folder / (name + ".bin")).read_bytes() for folder in (reference, other)]
        if len(a) != size or len(b) != size:
            raise ValueError(f"Incomplete {name} snapshot")
        counts[name] = 0 if a == b else sum(x != y for x, y in zip(a, b))
    return counts


def screenshot(path, size):
    with Image.open(path) as im:
        if im.size != size:
            raise ValueError("Unexpected screenshot size")
        rgb = im.convert("RGB")
        if all(low == high for low, high in rgb.getextrema()):
            raise ValueError("Uniform screenshot")
        return rgb.tobytes()


def commands(tag):
    lines = ["rtc 7 10 13 0", "climate 0", "strength 2", "stick 0 0"]
    direct = tag in ("direct3", "direct4")
    if direct:
        modes = [int(tag[-1])]
    elif tag in ("clean1", "clean2"):
        modes = [2]
    elif tag in ("hw", "ctrl"):
        modes = [2, 3, 4]
    else:
        raise ValueError("Unknown replay")
    for mode in modes:
        gpu = mode != 2 and tag != "ctrl"
        lines.extend(["gpu 1", f"sculpt {int(gpu and mode == 4)}"])
        if direct:
            lines.append("gpu 2")
        lines.append("loadstate start.st")
        if gpu and not direct:
            lines.append("gpu 2")
        lines.extend(["wait 24", f"dump {mode}"])
        lines.append(f"gpushot {mode}.png" if gpu else
                     "shot native" if tag == "hw" else f"shot native{mode}")
    return "\n".join(lines) + "\n"


def validate_camera(log, fixture, tag, *, return_to_cpu=False):
    expected = {"hg-mid": ("b64a5efb", "60"), "ss-mid": ("968cde08", "60"),
                "pt-p10": ("9253921d", "415")}[fixture]
    scenes = re.findall(r"DS scene crc=([0-9a-f]+) map=(\d+) ", log)
    count = 2 if tag == "hw" else int(tag.startswith("direct"))
    if scenes != [expected] * count:
        raise ValueError("Unexpected DS scene or cartridge")
    scales = re.findall(r"^gpu: scale (\d+)$", log, re.M)
    expected_scales = re.findall(r"^gpu (\d+)$", commands(tag), re.M)
    if return_to_cpu:
        expected_scales.append("1")
    if scales != expected_scales:
        raise ValueError("Requested renderer did not activate")


def verify(root, fixture):
    tags = ("hw", "ctrl", "clean1", "clean2", "direct3", "direct4")
    folders = {tag: root / (tag + "-" + fixture) for tag in tags}
    gpu, repeat, first, second = [folders[t] for t in tags[:4]]
    digests = set()
    timings = []
    for tag, path in folders.items():
        log = (path / "out.log").read_text(encoding="utf8", errors="replace")
        if "booted " not in log or re.search(r"failed|can't read|no frame|unknown command", log, re.I):
            raise ValueError("Incomplete DS run")
        validate_camera(log, fixture, tag)
        digests.add(sha256((path / "start.st").read_bytes()).digest())
        if (path / "script.txt").read_text() != commands(tag):
            raise ValueError("Unexpected sample sequence")
        if tag == "hw":
            timings = [int(v) for v in re.findall(r"GPU at 2x: switched on in (\d+) ms", log)]
            if len(timings) != 2:
                raise ValueError("Missing switch timings")
    if len(digests) != 1:
        raise ValueError("Different starting states")
    a = screenshot(first / "native2", (256, 384))
    if a != screenshot(second / "native2", (256, 384)):
        raise ValueError("Clean native screenshots differ")
    if any(memory_diff(first / "2", second / "2").values()):
        raise ValueError("Clean native memory differs")
    if a != screenshot(gpu / "native", (256, 384)):
        raise ValueError("Different initial native frame")
    if screenshot(gpu / "3.png", (512, 384)) == screenshot(gpu / "4.png", (512, 384)):
        raise ValueError("Identical 3D and 4D shots")
    result = {label: {k: memory_diff(path / "2", path / k) for k in ("3", "4")}
              for label, path in (("reload", repeat), ("camera", gpu))}
    result["switchMs"] = timings
    result["direct"] = {}
    result["samePixels"] = {}
    for k in ("3", "4"):
        direct = folders["direct" + k]
        result["direct"][k] = memory_diff(first / "2", direct / k)
        result["samePixels"][k] = (screenshot(direct / (k + ".png"), (512, 384)) ==
                                   screenshot(gpu / (k + ".png"), (512, 384)))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps({key: verify(args.root, fixture) for key, fixture in PROFILES.items()}, indent=2))
