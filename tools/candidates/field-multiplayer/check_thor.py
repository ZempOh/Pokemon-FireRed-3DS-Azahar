"""Check two local Thor reports and emit only aggregate metrics for review."""
import argparse
import json
from pathlib import Path
import re
from statistics import mean


def one(pattern, summary):
    rows = re.findall(pattern, summary, re.MULTILINE)
    if len(rows) != 1:
        raise ValueError("Expected exactly one report entry per device and file group")
    return rows[0]


def metrics(number, log, summary, baseline=None):
    if number not in ("1", "2"):
        raise ValueError("Unknown Thor")
    readings = []
    underruns = 0
    for line in log.splitlines():
        if not line.strip():
            continue
        match = re.search(r"\bpokedaisy: fps=(\d+(?:\.\d+)?)\s.*?\bunderruns=(\d+)\b", line)
        if not match:
            raise ValueError("Incomplete frame-rate sample")
        readings.append(float(match[1]))
        underruns += int(match[2])
    if not readings:
        raise ValueError("Missing frame-rate samples")
    row = one(rf"^{number} (\d+) fps ([\d.]+) ([\d.]+) ([\d.]+) underruns (\d+) "
              r"PSS KiB \['(\d+)'\] faults (\d+)[ \t\r]*$", summary)
    observed = (len(readings), round(mean(readings), 2), min(readings), max(readings), underruns)
    if observed != tuple(map(float, row[:5])):
        raise ValueError("Frame-rate report and samples disagree")
    groups = {area: int(one(rf"^{number} {area} (\d+) unchanged[ \t\r]*$", summary))
              for area in ("private", "external")}
    if baseline is not None:
        if not isinstance(baseline, dict) or set(baseline) != set(groups):
            raise ValueError("Expected private and external baseline groups")
        for area, count in groups.items():
            files = baseline[area]
            if not isinstance(files, dict) or count != sum(
                    not path.startswith("shared_prefs/") for path in files):
                raise ValueError(f"Thor {number} {area} count differs from baseline")
    intact = sum(groups.values())
    return dict(samples=len(readings), meanFps=observed[1], minFps=observed[2],
                maxFps=observed[3], underruns=underruns, pssKiB=int(row[5]),
                fatalLogEntries=int(row[6]), intactFiles=intact)


def collect(summary, first, second, *, baselines=None):
    if baselines is not None and (not isinstance(baselines, dict) or
                                  set(baselines) != {"1", "2"} or
                                  any(value is None for value in baselines.values())):
        raise ValueError("Expected both Thor baselines")
    return {n: metrics(n, log, summary, baselines[n] if baselines else None)
            for n, log in (("1", first), ("2", second))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("summary", "first", "second"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--baselines", nargs=2, type=Path, metavar=("FIRST", "SECOND"))
    args = parser.parse_args()
    baselines = None
    if args.baselines:
        baselines = {str(i): json.loads(path.read_bytes())
                     for i, path in enumerate(args.baselines, start=1)}
    result = collect(*(p.read_text(encoding="utf8") for p in (args.summary, args.first, args.second)),
                     baselines=baselines)
    print(json.dumps(result, indent=2))
