"""Verify every eligible trade transport result without storing private fixtures."""
import argparse
from datetime import date
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def carts(data):
    source = (HERE / "patches/multiplayer-preview.patch").read_text("utf8")
    lines = re.findall(r'"([0-9a-f]{40})" to MultiplayerAvailability\.(\w+), // ([\w-]+)', source)
    records = {key: (sha, mode) for sha, mode, key in lines}
    if len(lines) != len(records) or {k: m for k, (_, m) in records.items()} != {
            k: row["menu"] for k, row in data["policy"].items()}:
        raise ValueError("Update the profile inputs before running cable checks")
    return records


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(data, report):
    if report["testSha256"] != sha256((HERE / "TradeProfiles.kt").read_bytes().replace(b"\r\n", b"\n")).hexdigest():
        raise ValueError("Cable fixture changed")
    date.fromisoformat(report["date"])
    if not re.fullmatch("[0-9a-f]{64}", report["jvmSha256"]):
        raise ValueError("Missing tested class archive")
    records = carts(data)
    expected = set()
    count = 0
    for key, (_, mode) in records.items():
        if mode in {"DS_WIRELESS", "CLOSED"}:
            expected.add(f"ROUTE {key} {mode}")
        elif mode in {"CABLE", "LIMITED", "UNKNOWN"}:
            expected.update(f"PASS {key} {result}" for result in ("commit", "diverged"))
            count += 1
        else:
            raise ValueError("Unknown cable policy")
    if set(report["lines"]) != expected or len(report["lines"]) != len(expected):
        raise ValueError("Missing, duplicate or misrouted cable test")
    return count, len(records)


def cable_panel(data):
    run = json.loads((HERE / "cable_profiles.json").read_bytes())
    count, total = verify(data, run)
    return f"""
      <h3>Trade save handling on PC · {escape(run['date'])}</h3>
      <p>All {total} profile routes matched. For {count} cable profiles, two local clients
        committed a synthetic marker exchange and rejected a deliberate game-state mismatch.
        All {2 * count} network runs passed. Each client kept its own battery and backed up
        the previous file on successful exchange.</p>
      <p>These runs use simulated game data. They cannot confirm an in-game trade or
        open an unavailable link room. Closed rooms and DS wireless received routing checks only.</p>
      <small>JVM archive SHA-256 {run['jvmSha256']}</small>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    data = json.loads((HERE / "results.json").read_bytes())
    if args.log:
        report = {"date": date.today().isoformat(), "jvmSha256": digest(args.jar),
                  "testSha256": sha256((HERE / "TradeProfiles.kt").read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                  "lines": args.log.read_text("utf8").splitlines()}
        verify(data, report)
        print(json.dumps(report, indent=2))
    else:
        for name, (sha, mode) in carts(data).items():
            print(name, sha, mode)
