"""Summarize completed Gradle unit tests without exporting paths or fixture data."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def summarize(folder):
    counts = dict(suites=0, passed=0, failed=0, skipped=0)
    for xml in sorted(folder.glob("TEST-*.xml")):
        suite = ET.parse(xml).getroot()
        cases = suite.findall("testcase")
        if suite.tag != "testsuite" or len(cases) != int(suite.attrib["tests"]):
            raise ValueError(f"Incomplete suite in {xml.name}")
        status = {"skipped": 0, "failure": 0, "error": 0}
        for case in cases:
            flags = [tag for tag in status if case.find(tag) is not None]
            if len(flags) > 1:
                raise ValueError(f"Conflicting result in {xml.name}")
            if flags:
                status[flags[0]] += 1
        for tag, field in (("skipped", "skipped"), ("failure", "failures"), ("error", "errors")):
            if status[tag] != int(suite.attrib[field]):
                raise ValueError(f"Inconsistent {field} in {xml.name}")
        counts["suites"] += 1
        counts["skipped"] += status["skipped"]
        counts["failed"] += status["failure"] + status["error"]
        counts["passed"] += len(cases) - sum(status.values())
    if not counts["suites"]:
        raise ValueError(f"No Gradle test reports in {folder.name}")
    return counts


def report(checkout):
    return {module: summarize(checkout / module / "build/test-results" / task)
            for module, task in (("app", "testDevUnitTest"), ("shared", "testDebugUnitTest"))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    results = report(parser.parse_args().checkout)
    print(json.dumps(results, indent=2))
    if any(row["failed"] for row in results.values()):
        raise SystemExit(1)
