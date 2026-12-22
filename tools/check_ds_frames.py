"""Check DS software-renderer frames with and without Expand on a private copy."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile
import zlib

from PIL import Image


def pixels(path, shape):
    with Image.open(path) as image:
        if image.size != shape:
            raise ValueError(f"Unexpected dimensions in {path.name}: {image.size}")
        return image.convert("RGB").tobytes()


def compare_frames(root, count):
    changes = wide_changes = 0
    previous = previous_wide = None
    for index in range(count):
        stem = f"frame_{index:05d}"
        frame = pixels(root / "0" / (stem + ".png"), (256, 384))
        if frame != pixels(root / "48" / (stem + ".png"), (256, 384)):
            raise ValueError(f"Expand changed native frame {index}")
        extra = pixels(root / "48" / (stem + "_wide.png"), (352, 192))
        changes += previous is not None and previous != frame
        wide_changes += previous_wide is not None and previous_wide != extra
        previous, previous_wide = frame, extra
    if not changes or not wide_changes:
        raise ValueError("Static native or expanded output")
    return dict(nativeMatches=count, changedFrames=changes, expandedFrames=count, wideChanges=wide_changes)


def run(exe, rom):
    registry = dict(json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_bytes())["profiles"])
    if rom.suffix.lower() == ".zip":
        with zipfile.ZipFile(rom) as z:
            games = [i for i in z.infolist() if i.filename.lower().endswith(".nds")
                     and registry.get(f"{i.CRC:08x}") in ("heartgold-en", "soulsilver-en")]
            if len(games) != 1 or games[0].file_size > 256 * 1024 * 1024:
                raise ValueError("Expected one matching DS cartridge in ZIP")
            payload = z.read(games[0])
    else:
        payload = rom.read_bytes()
    crc = f"{zlib.crc32(payload):08x}"
    if registry.get(crc) not in ("heartgold-en", "soulsilver-en"):
        raise ValueError(f"Unregistered DS profile {crc}")
    commands = "ffmode 0 frame\nwait 120\n" + "hold A 4\nwait 25\n" * 33
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        cart = root / "game.nds"
        cart.write_bytes(payload)
        for margin in (0, 48):
            work = root / str(margin)
            work.mkdir()
            save = work / "blank.sav"
            save.write_bytes(b"\xff" * 524288)
            subprocess.run([exe.resolve(), cart, save], input=f"wide {margin}\n{commands}".encode(),
                           cwd=work, capture_output=True, check=True, timeout=600)
        return {"crc": crc, **compare_frames(root, 1110)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nds_dump", type=Path)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.nds_dump, args.rom)))
