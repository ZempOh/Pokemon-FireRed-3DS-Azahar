"""Validate complete LanLink PC test logs and render the recorded dashboard panel."""
import argparse
from datetime import date
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SISTERS = (("blue-en", "red-en"), ("gold-en", "silver-en"), ("heartgold-en", "soulsilver-en"),
           ("firered", "leafgreen-en"))


def cases(policy):
    versions = set(policy) | {"platinum-rev0"}
    if len(policy) != 26 or len(versions) != 27 or "platinum" not in policy:
        raise ValueError("Review the registered game list before extending the loopback matrix")
    pairs = {(k, k) for k in versions}
    for a, b in SISTERS:
        if {a, b} - versions:
            raise ValueError("Missing sister game")
        pairs.update(((a, b), (b, a)))
    return versions, pairs


def verify(data, report):
    versions, pairs = cases(data["policy"])
    if report["jvmInputSha256"] != data["jvmInputSha256"]:
        raise ValueError("Check the JVM source build")
    if report["testSha256"] != sha256((HERE / "FieldProfiles.kt").read_bytes().replace(b"\r\n", b"\n")).hexdigest():
        raise ValueError("Loopback harness changed")
    date.fromisoformat(report["date"])
    if report["worldComparisons"] != len(versions)**2:
        raise ValueError("Incomplete world comparisons")
    expected = {f"{a} {b} {leaver}" for a, b in pairs for leaver in ("host", "guest")}
    if len(report["passed"]) != len(expected) or set(report["passed"]) != expected:
        raise ValueError("Missing, duplicate or unexpected loopback case")
    return len(versions), len(expected)


def loopback_panel(data):
    report = json.loads((HERE / "loopback.json").read_bytes())
    count, total = verify(data, report)
    return f"""
      <h3>Shared Map on PC · {escape(report["date"])}</h3>
      <p><strong>{total}/{total} loopback sessions passed</strong> across {len(data["policy"])} profiles
        and {count} versions, including both US Platinum revisions.
        Two local clients used the app’s network code with simulated position and battle reports.
        Each sent seven updates covering movement, entering a different map, rejoining, hiding the marker
        during battle, a missing location and returning to the field. Each pairing ran twice so both
        players took a turn disconnecting.</p>
      <p>All {report["worldComparisons"]} ordered world lookups matched the compatibility list.
        Cross-version sessions ran both ways for Red and Blue, Gold and Silver,
        HeartGold and SoulSilver, and FireRed and LeafGreen. Platinum revisions use separate worlds.</p>
      <small>JVM input {escape(report["jvmInputSha256"][:12])} · Synthetic telemetry only.
        This check does not establish gameplay, trade, battle or Thor coverage.</small>"""


def inputs(data, test):
    versions, _ = cases(data["policy"])
    entries = re.findall(r'"([0-9a-f]{40})" to MultiplayerAvailability\.(\w+), // ([\w-]+)', test.read_text("utf8"))
    profiles = {key: (sha, menu) for sha, menu, key in entries}
    if len(entries) != len(profiles) or {k: m for k, (_, m) in profiles.items()} != {
            k: profile["menu"] for k, profile in data["policy"].items()}:
        raise ValueError("Profile policy does not match")
    if profiles["platinum"][0] != "0862ec35b24de5c7e2dcb88c9eea0873110d755c":
        raise ValueError("Expected US Platinum revision 1 in menu test")
    profiles["platinum-rev0"] = ("ce81046eda7d232513069519cb2085349896dec7", "DS_WIRELESS")
    return "".join(f"{k} {profiles[k][0]} {profiles[k][1]}\n" for k in sorted(versions))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", type=Path)
    ap.add_argument("classes_jar", type=Path)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inputs", type=Path, help="MultiplayerAvailabilityTest.kt from the prepared overlay")
    mode.add_argument("--log", type=Path, help="stdout from a successful FieldProfilesKt execution")
    args = ap.parse_args()
    data = json.loads(args.results.read_bytes())
    digest = sha256(args.classes_jar.read_bytes()).hexdigest()
    if digest != data["jvmInputSha256"]:
        raise SystemExit("Wrong JVM input")
    if args.inputs:
        print(inputs(data, args.inputs), end="")
    else:
        first, *lines = args.log.read_text("utf8").splitlines()
        if not first.startswith("WORLDS ") or any(not row.startswith("PASS ") for row in lines):
            raise SystemExit("Unexpected loopback output")
        report = {
            "date": date.today().isoformat(),
            "jvmInputSha256": digest,
            "testSha256": sha256((HERE / "FieldProfiles.kt").read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "worldComparisons": int(first.split()[1]),
            "passed": [row[5:] for row in lines],
        }
        verify(data, report)
        print(json.dumps(report, indent=2))
