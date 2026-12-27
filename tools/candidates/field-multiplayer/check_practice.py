"""Check a completed practice battle run and publish only aggregate results."""
from datetime import date
from hashlib import sha256
from html import escape
import argparse
import json
from pathlib import Path
import re

from check_loopback import inputs

HERE = Path(__file__).resolve().parent


def runner_digest():
    return sha256((HERE / "BattleProfiles.kt").read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify(data, report):
    if runner_digest() != report["runnerSha256"]:
        raise ValueError("Rerun the current practice battle harness")
    if not re.fullmatch("[a-f0-9]{64}", report["jvmInputSha256"]):
        raise ValueError("Missing pre-D8 build identity")
    date.fromisoformat(report["date"])
    expected = set(data["policy"]) | {"platinum-rev0"}
    if len(expected) != 27 or set(report["sessions"]) != expected:
        raise ValueError("Missing or unknown practice profile")
    for fields in report["sessions"].values():
        if (type(fields["turns"]) is not int or not 2 <= fields["turns"] <= 48
                or not re.fullmatch("[A-Z_]+", fields["table"])):
            raise ValueError("Invalid two-match result")


def collect(data, jar, log):
    report = {"date": date.today().isoformat(), "jvmInputSha256": sha256(jar.read_bytes()).hexdigest(),
              "runnerSha256": runner_digest(), "sessions": {}}
    for line in log.splitlines():
        row = re.fullmatch(r"PASS ([a-z0-9-]+) ([A-Z_]+) (\d+)", line)
        if row is None or row[1] in report["sessions"]:
            raise ValueError("Unexpected output or duplicate profile")
        report["sessions"][row[1]] = {"table": row[2], "turns": int(row[3])}
    verify(data, report)
    return report


def battle_panel(data):
    report = json.loads((HERE / "practice.json").read_bytes())
    verify(data, report)
    sessions = report["sessions"]
    turns = sum(case["turns"] for case in sessions.values())
    rows = []
    for key, case in sessions.items():
        title = data["policy"]["platinum" if key == "platinum-rev0" else key]["name"]
        version = {"platinum": " rev 1", "platinum-rev0": " rev 0"}.get(key, "")
        rows.append(f'<li>{escape(title)}{version} · {case["table"]} · {case["turns"]} turns</li>')
    attribution = ""
    if report["jvmInputSha256"] == "83be04efed5494c57c93c6d7d696fd9e3acc2d5229558a237e8d678a8241ded9":
        attribution = ("<p>Recorded with the boot and contact APK JVM input (APKs 25c57f5dcc and 132815dd0f). "
                       "The earlier visibility build input c4a68a22e1c0 completed the same "
                       "27 pairings. The total counts the newer run only.</p>")
    elif report["jvmInputSha256"] == "3db10d02b0bb34713e09fd5b9ca5c73b93b76d2caf0a5951294f3d5ce030f785":
        attribution = ("<p>Practice APK d48f36e6c9 · 18/18 JVM checks passed, including "
                       "specific local explanations for empty, fainted or unusable teams. "
                       "The earlier visibility and boot/contact inputs each completed 27 "
                       "sessions separately. The total counts the practice build only.</p>")
    return f"""
      <h3>Practice battles on PC · {escape(report["date"])}</h3>
      <p><strong>{len(sessions) * 2} completed matches · {turns} turns</strong><br>
        Two local clients used the Shared Map protocol for 26 profiles, including both US
        Platinum revisions. Each pair finished a match and a rematch. Both sides agreed
        on the result. Empty, fainted and unusable parties were refused. Duplicate and
        outdated move choices were rejected.</p>
      <p>These checks use synthetic parties and the indicated game tables. They do not
        exercise ROM party decoding, wireless hardware, cable battles or trades.</p>
      {attribution}
      <details><summary>Game tables and turn counts across both matches</summary>
      <ul>{''.join(rows)}</ul>
      <small>JVM input SHA-256 {report['jvmInputSha256']}</small></details>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--inputs", type=Path)
    action.add_argument("--log", type=Path)
    parser.add_argument("--jar", type=Path)
    options = parser.parse_args()
    data = json.loads(options.results.read_bytes())
    if options.inputs:
        print(inputs(data, options.inputs), end="")
    else:
        if not options.jar:
            parser.error("Supply the pre-D8 --jar used in this run")
        result = collect(data, options.jar, options.log.read_text("utf8"))
        print(json.dumps(result, indent=2))
