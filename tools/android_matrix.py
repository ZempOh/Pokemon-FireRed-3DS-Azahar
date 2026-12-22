"""Refresh declared compatibility from a patched checkout, retaining separate test evidence."""
import json
from pathlib import Path
import re
import sys


def tables(source):
    result = []
    for block in re.findall(r"(?m)(?:^\|.*\n)+", source):
        rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in block.splitlines()]
        if len(rows) > 2 and rows[0][0] == "Game":
            result.append([rows[0], *rows[2:]])
    return result


if __name__ == "__main__":
    source = Path(sys.argv[1])
    target = Path(__file__).parent / "scenery-dashboard/android.json"
    data = json.loads(target.read_text("utf8"))
    data["tables"] = [table for name in ("docs/ROM_FEATURES.md", "README.md")
                      for table in tables((source / name).read_text("utf8"))]
    profiles = (source / "app/src/main/cpp/pk_sculpt_profiles.h").read_text("utf8")
    data["profiles"] = re.findall(r"case 0x([a-f0-9]+)u: /\* (.*?) \*/", profiles)
    if not data["profiles"] or len(data["tables"]) < 3:
        raise ValueError("Missing profiles or game tables")
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf8")
