"""Compare a private field replay against its paired controls. Does not approve builds."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


def compare(folder, plan):
    paths = {role: folder / name for role, name in plan["frames"].items()}
    frames = {}
    for role, path in paths.items():
        with Image.open(path) as frame:
            if list(frame.size) != plan["size"]:
                raise ValueError(f"Unmatched dimensions for {role}")
            frames[role] = frame.convert("RGB")
    report = {"name": plan["name"], "scope": "host pixels", "checks": [],
              "sha256": {role: hashlib.sha256(p.read_bytes()).hexdigest()
                         for role, p in paths.items()}}

    def crop(image, region):
        if region is None:
            return image
        x, y, r, b = region
        if not (0 <= x < r <= image.width and 0 <= y < b <= image.height):
            raise ValueError("Crop outside frame")
        return image.crop(region)

    for test in plan["checks"]:
        a, b = test["frames"]
        region = test.get("region")
        left, right = (crop(frames[key], region) for key in [a, b])
        if "contrast" in test:
            ref = crop(frames[b], test["contrast"])
            diff = abs(ImageStat.Stat(left.convert("L")).mean[0] -
                       ImageStat.Stat(ref.convert("L")).mean[0])
            ok = diff >= test["minimum"]
            result = dict(luma_difference=round(diff, 3))
        else:
            delta = ImageChops.difference(left, right)
            box = delta.getbbox()
            rgb = delta.split()
            mask = ImageChops.lighter(ImageChops.lighter(rgb[0], rgb[1]), rgb[2])
            count = left.width * left.height - mask.histogram()[0]
            ok = test["minimum"] <= count <= test.get("maximum", left.width * left.height)
            if "within" in test:
                x, y, r, bottom = test["within"]
                ok = bool(ok and box and x <= box[0] < box[2] <= r and y <= box[1] < box[3] <= bottom)
            result = dict(changed=count, bounds=box)
        report["checks"].append(dict(name=test["name"], ok=ok, **result))
    report["ok"] = bool(report["checks"]) and all(x["ok"] for x in report["checks"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    scenes = json.loads(args.manifest.read_text(encoding="utf-8"))
    results = [compare(args.manifest.resolve().parent, scene) for scene in scenes]
    args.report.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    for result in results:
        print(result["name"], sum(x["ok"] for x in result["checks"]), "/", len(result["checks"]))
    return 0 if results and all(result["ok"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
