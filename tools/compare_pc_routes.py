"""Compare portable-core traces without storing game data on the dashboard."""
import csv
import json
from pathlib import Path
import sys


def compare(folder, expected, stride=15):
    def read(mode):
        with (folder / mode / "frames.csv").open(newline="") as stream:
            rows = [tuple(map(int, row)) for row in csv.reader(stream)]
        if len(rows) != expected or any(len(row) != 4 or row[0] != i * stride
                                        for i, row in enumerate(rows)):
            raise ValueError(f"{folder.name}/{mode}: incomplete or unordered trace")
        if len({row[1] for row in rows}) < 2:
            raise ValueError(f"{folder.name}/{mode}: static native output")
        return rows

    normal, standard, sculpt = map(read, ("0", "3", "4"))
    differences = [a[0] for a, b, c in zip(normal, standard, sculpt) if a[1] != b[1] or b[1] != c[1]]
    if differences:
        raise ValueError(f"{folder.name}: {len(differences)} native mismatches from frame {differences[0]}")
    return dict(samples=expected,
                changed3D=sum(a[3] != b[3] for a, b in zip(normal, standard)),
                changed4D=sum(b[3] != c[3] for b, c in zip(standard, sculpt)))


if __name__ == "__main__":
    count = int(sys.argv[1])
    if count < 2 or not sys.argv[2:]:
        raise SystemExit("Usage: compare_pc_routes.py SAMPLES GAME_DIRECTORY ...")
    for path in map(Path, sys.argv[2:]):
        print(path.name, json.dumps(compare(path, count)))
