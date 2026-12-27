"""Measure the contact core and penumbra against the depth build."""
import json
from pathlib import Path
from struct import pack
import sys

from check_contact import replay
from check_depth import routes

HERE = Path(__file__).resolve().parent


def measure(before, after):
    if any(len(buf) != 8 + 512 * 288 * 4 or not buf.startswith(pack("<ii", 512, 288))
           for buf in (before, after)):
        raise ValueError("Invalid readback")
    delta = [b - a for i, (a, b) in enumerate(zip(before[8:], after[8:])) if a != b and i % 4 != 3]
    return {"peak": max(map(abs, delta), default=0),
            "lighter": sum(d > 1 for d in delta), "darker": sum(d < -1 for d in delta)}


def audit(root, data):
    report = {}
    for name, scene in routes(data).items():
        folder = root / (name + ("@direct" if scene else ""))
        count, frames = replay(folder, scene, name == "crystal-en", measure)
        if scene and (not frames["solo4"]["peak"] or
                      not (frames["solo3"]["peak"] or frames["end3"]["peak"])):
            raise ValueError(f"No contact variation in both views for {name}")
        report[name] = {"checkpoints": count, "frames": frames}
    return report


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]), json.loads((HERE / "results.json").read_bytes())), indent=2))
