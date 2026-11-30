"""Prioritize open scenery ledger items into reusable, bounded family batches.

This is a read-only planner. It never edits the ledger, declares work passed,
or treats host evidence as Thor qualification.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


DEFAULT_LEDGER = Path(__file__).resolve().parents[2] / "scenery-completion" / "fidelity-pilot" / "library-ledger.json"
OPEN_STATES = {"open", "pending", "in_progress", "blocked", "hold"}
BLOCKED_STATES = {"blocked", "hold"}


def build_plan(ledger: dict, batch_size: int = 6, limit: int | None = None) -> dict:
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    required = ledger.get("required_asset_families", [])
    family_order = {family: i for i, family in enumerate(required)}
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for profile in ledger.get("profiles", []):
        profile_id = profile.get("profile", "unknown")
        platform = profile.get("engine_family") or profile.get("platform") or "unknown"
        assets = profile.get("assets", {})
        for family, item in assets.get("work_items", {}).items():
            state = str(item.get("status", "unknown")).lower()
            if state not in OPEN_STATES:
                continue
            groups[(platform, family)].append({
                "profile": profile_id,
                "status": state,
                "scene": item.get("scene", ""),
                "acceptance": item.get("acceptance", ""),
                "blocker": item.get("blocker") or profile.get("active_input_hold"),
                "evidence_count": len(item.get("existing_evidence", [])),
            })

    ordered = sorted(
        groups.items(),
        key=lambda pair: (
            -sum(item["status"] not in BLOCKED_STATES for item in pair[1]),
            -len(pair[1]),
            family_order.get(pair[0][1], len(family_order)),
            pair[0][0],
            pair[0][1],
        ),
    )
    batches = []
    for (platform, family), entries in ordered:
        entries.sort(key=lambda item: (item["status"] in BLOCKED_STATES, item["profile"]))
        for offset in range(0, len(entries), batch_size):
            chunk = entries[offset:offset + batch_size]
            runnable = sum(item["status"] not in BLOCKED_STATES for item in chunk)
            batches.append({
                "platform": platform,
                "asset_family": family,
                "profiles": chunk,
                "runnable_count": runnable,
                "blocked_count": len(chunk) - runnable,
                "batch_size": batch_size,
                "coverage_count": len(chunk),
                "score": runnable,
            })
    if limit is not None:
        batches = batches[:max(0, limit)]
    return {
        "schema": 1,
        "read_only": True,
        "ledger_scope": ledger.get("scope", "unspecified"),
        "source_counts": ledger.get("counts", {}),
        "open_profile_family_entries": sum(len(values) for values in groups.values()),
        "batch_count": len(batches),
        "batches": batches,
        "rules": [
            "Batch only by engine family and asset family; keep exact profiles visible.",
            "Blocked entries remain listed and are never counted as runnable.",
            "This plan is not a test result or qualification claim.",
        ],
    }


def render_markdown(plan: dict) -> str:
    lines = ["# Scenery work batches", "", "Read-only plan; no work is marked complete.", ""]
    for index, batch in enumerate(plan["batches"], 1):
        lines.append(
            f"{index}. **{batch['asset_family']} / {batch['platform']}** "
            f"({batch['runnable_count']} runnable, {batch['blocked_count']} held)"
        )
        for item in batch["profiles"]:
            mark = "HOLD" if item["status"] in BLOCKED_STATES else item["status"].upper()
            detail = item["scene"] or "scene not specified"
            if item["acceptance"]:
                detail += "; accept: " + item["acceptance"]
            detail += f"; existing evidence files: {item['evidence_count']}"
            if item["blocker"]:
                detail += "; hold: " + str(item["blocker"])
            lines.append(f"   - `{item['profile']}` — {mark}; {detail}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--batch-size", type=int, default=6)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    parser.add_argument("--output", type=Path, help="Optional private report path; stdout by default")
    args = parser.parse_args()
    ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    plan = build_plan(ledger, args.batch_size, args.limit)
    text = json.dumps(plan, indent=2) + "\n" if args.format == "json" else render_markdown(plan)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
        print(args.output)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
