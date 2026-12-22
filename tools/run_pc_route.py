"""Run the portable renderer on a CRC-matched private ROM in disposable directories."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile
import zlib

from compare_pc_routes import compare


def load_game(path, registry):
    """Read one matched entry without extracting archive paths or writing game data."""
    if path.suffix.lower() != ".zip":
        return path.read_bytes(), path.suffix
    with zipfile.ZipFile(path) as archive:
        entries = [item for item in archive.infolist()
                   if Path(item.filename).suffix.lower() in (".gb", ".gbc", ".gba", ".nds")
                   and f"{item.CRC:08x}" in registry]
        if len(entries) != 1:
            raise ValueError(f"Expected one registered game in archive, found {len(entries)}")
        entry = entries[0]
        if entry.file_size > 32 * 1024 * 1024 or entry.filename.lower().endswith(".nds"):
            raise ValueError("Only GB, GBC and GBA archives up to 32 MiB are supported")
        return archive.read(entry), Path(entry.filename).suffix


def route_for(name):
    if name in ("gold-en", "silver-en", "crystal-en"):
        return "johto", 1320
    if name in ("red-en", "blue-en", "yellow-en", "firered", "leafgreen-en"):
        return "pallet", 880
    if name in ("rocket", "fakemon", "unbound", "radical", "lazarus", "seaglass"):
        return "extended", 2200
    return "short", 800


def render_evidence(mode, stdout, stderr, samples):
    lines = [s for s in stdout.splitlines() if s.startswith(b"TILES ")]
    if not lines:
        return None  # Earlier binaries produced only the CSV.
    if len(lines) != 1:
        raise ValueError("Ambiguous tile report")
    _, frames, tiles = lines[0].split()
    frames, tiles = int(frames), int(tiles)
    lens = sum(s == b"LENS_FRAME" or s.startswith((b"GBA_LENS ", b"JOHTO_LENS "))
               for s in stderr.splitlines())
    if not (0 <= frames <= samples and frames <= tiles <= 4 * frames and lens <= samples):
        raise ValueError("Out-of-range renderer counters")
    if mode == "0" and (frames or lens):
        raise ValueError("Unexpected camera or actor overlay on the 2D route")
    return {"lensFrames": lens, "actorFrames": frames, "tiles": tiles}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("standard", type=Path)
    parser.add_argument("sculpt", type=Path)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--derived", type=Path)
    parser.add_argument("--every-frame", action="store_true", help="Render all frames, including short transitions")
    parser.add_argument("--check-state", action="store_true", help="Restore a temporary core state and replay 120 inputs")
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_bytes())
    try:
        game, suffix = load_game(args.rom, dict(data["profiles"]))
    except (ValueError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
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
    route, count = route_for(name)
    if args.every_frame:
        count *= 15
    counters = {}
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        rom = root / ("input" + suffix)
        rom.write_bytes(game)
        for mode in ("0", "3", "4"):
            work = root / mode
            work.mkdir()
            binary = args.sculpt if mode == "4" else args.standard
            command = [binary.resolve(), rom, crc, mode, route]
            if args.derived:
                command.append(args.derived.resolve())
            if args.every_frame:
                command.append("--every-frame")
            if args.check_state:
                command.append("--check-state")
            completed = subprocess.run(command, cwd=work, check=True,
                                       timeout=1800 if args.every_frame else 300, capture_output=True)
            report = render_evidence(mode, completed.stdout, completed.stderr, count)
            if args.check_state and completed.stdout.splitlines().count(b"RESTORED 120") != 1:
                raise ValueError(f"Missing state replay for mode {mode}")
            if report is not None:
                counters[mode] = report
        result = compare(root, count, stride=1 if args.every_frame else 15)
        if args.check_state:
            result["restoredPerMode"] = 120
        if counters:
            if len(counters) != 3:
                raise ValueError("Renderer binaries have inconsistent telemetry")
            result["render"] = counters
        print(json.dumps({name: result}))


if __name__ == "__main__":
    main()
