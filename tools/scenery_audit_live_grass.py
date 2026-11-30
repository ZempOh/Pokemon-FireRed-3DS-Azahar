"""Compare decoded native grass-effect identities with the renderer registry."""

import argparse
from collections import Counter
import json
from pathlib import Path


DEFAULT_REGISTRY = Path(__file__).resolve().parent / "scenery-profiles/android-grass-effects.json"
IDENTITY_FIELDS = (
    "rom_sha256", "field_table", "template", "images", "palette_tag",
    "template_sha256", "frames",
)


def index(rows):
    records = {}
    for row in rows:
        key = row["game"], row["rom_crc32"], row["index"]
        if key in records:
            raise ValueError(f"Duplicate grass identity {key}")
        records[key] = row
    return records


def audit(decoded, registry):
    observed = index(decoded)
    registered = index(registry)
    selected = {key[0] for key in observed}
    rows = []
    for key in sorted(observed.keys() | {key for key in registered if key[0] in selected}):
        sample = observed.get(key)
        review = registered.get(key)
        differences = []
        reason = None
        if sample is None:
            status = "registered_source_missing"
        elif review is None:
            status = "unregistered"
        else:
            differences = [name for name in IDENTITY_FIELDS if sample[name] != review[name]]
            if differences:
                status = "identity_mismatch"
            elif review.get("reviewed") and review.get("climate_foliage") is True:
                status = "approved"
            elif review.get("reviewed") and review.get("climate_foliage") is False and review.get("exclusion"):
                status, reason = "documented_exclusion", review["exclusion"]
            else:
                status = "missing_review"
        rows.append({
            "profile": key[0], "crc32": key[1], "effect_index": key[2],
            "status": status, "different_fields": differences, "reason": reason,
        })
    counts = Counter(row["status"] for row in rows)
    return {
        "source_profiles": len(selected), "observed_effects": len(observed),
        "counts": dict(counts), "results": rows,
        "source_identity_complete": bool(rows) and not counts.keys() - {"approved", "documented_exclusion"},
        "thor_qualified": False,
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--decoded", required=True, type=Path, help="profiles.json emitted by scenery_effect_review.py")
    cli.add_argument("--registry", default=DEFAULT_REGISTRY, type=Path)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    result = audit(read_json(args.decoded), read_json(args.registry))
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "results"}, indent=2))
    raise SystemExit(0 if result["source_identity_complete"] else 1)


if __name__ == "__main__":
    main()
