"""Check three private, stationary Thor field captures. Emit measurements only."""
import argparse
import json
from statistics import mean

from PIL import Image, ImageChops, ImageStat


def measure(original, stretch, expand):
    if any(im.size != (1920, 1080) for im in (original, stretch, expand)):
        raise ValueError("Expected three uncropped 1920 x 1080 Thor captures")
    original, stretch, expand = (im.convert("RGB") for im in (original, stretch, expand))

    # Ignore the tracker, minimap and bottom controls. Original GBA is 3:2.
    def bands(im):
        return [mean(ImageStat.Stat(im.crop((x, 220, x + 150, 800))).mean)
                for x in (0, 1770)]

    if max(bands(original)) > 5:
        raise ValueError("Original is missing its black side bars")
    if min(bands(stretch) + bands(expand)) < 10:
        raise ValueError("Side bars or dark scene in a wide capture")

    # A bright band can still be a single column smeared across the edge.
    # Exclude the system gesture indicator near the screen boundary.
    for frame in (stretch, expand):
        for x in (24, 1770):
            left = frame.crop((x, 220, x + 110, 800))
            right = frame.crop((x + 16, 220, x + 126, 800))
            if mean(ImageStat.Stat(ImageChops.difference(left, right)).mean) < 1:
                raise ValueError("Flat or clamped screen edge, use a textured field")

    def error(im, reference):
        delta = ImageChops.difference(im, reference).crop((200, 210, 1720, 862))
        return mean(ImageStat.Stat(delta).mean)

    wide = original.crop((150, 0, 1770, 1080)).resize(original.size, Image.Resampling.BICUBIC)
    result = {}
    for name, capture, expected, other in (("stretch", stretch, wide, original),
                                           ("expand", expand, original, wide)):
        match, alternate = error(capture, expected), error(capture, other)
        if match > 12 or alternate - match < 5:
            raise ValueError(f"Ambiguous or unexpected {name} geometry")
        result[name] = {"meanAbsoluteError": round(match, 2), "alternateError": round(alternate, 2)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("original", "stretch", "expand"):
        parser.add_argument(name)
    args = parser.parse_args()
    with Image.open(args.original) as a, Image.open(args.stretch) as b, Image.open(args.expand) as c:
        print(json.dumps(measure(a, b, c)))
