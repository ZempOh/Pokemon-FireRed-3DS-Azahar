"""Run the portable renderer on a CRC-matched private ROM in disposable directories."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import zlib

from compare_pc_routes import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("standard", type=Path)
    parser.add_argument("sculpt", type=Path)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--derived", type=Path)
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_bytes())
    game = args.rom.read_bytes()
    crc = f"{zlib.crc32(game):08x}"
    name = dict(data["profiles"]).get(crc)
    if not name:
        parser.error(f"Unregistered CRC {crc}")
    if name in ("heartgold-en", "soulsilver-en"):
        parser.error("Use nds_dump for DS games")
    if name == "fakemon" and not args.derived:
        parser.error("Provide the private CheckDerived result with --derived")
    if args.standard.samefile(args.sculpt):
        parser.error("Build separate standard and sculpt renderers")
    if name in ("gold-en", "silver-en", "crystal-en"):
        route, count = "johto", 1320
    elif name in ("rocket", "fakemon", "unbound", "radical", "lazarus", "seaglass"):
        route, count = "extended", 2200
    else:
        route, count = "short", 800
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        rom = root / ("input" + args.rom.suffix)
        rom.write_bytes(game)
        for mode in ("0", "3", "4"):
            work = root / mode
            work.mkdir()
            binary = args.sculpt if mode == "4" else args.standard
            command = [binary.resolve(), rom, crc, mode, route]
            if args.derived:
                command.append(args.derived.resolve())
            subprocess.run(command, cwd=work, check=True, timeout=300)
        print(json.dumps({name: compare(root, count)}))


if __name__ == "__main__":
    main()
