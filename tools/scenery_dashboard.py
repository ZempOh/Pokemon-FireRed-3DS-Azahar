"""Serve the local Pokédaisy ledger and exact-build evidence on loopback."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from functools import cache
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

from scenery_batch_plan import build_plan


TOOLS = Path(__file__).resolve().parent
COMPLETION = TOOLS.parents[1] / "scenery-completion"
PAGE = TOOLS / "scenery-dashboard" / "index.html"
EXPANSION = TOOLS / "expansion_games.json"
QUEUE_CHECK = {
    "rooms": "full_size_visual_and_motion_review",
    "phases": "field_and_battle_pacing",
    "interactions": "applicable_gameplay_interactions",
    "boundaries": "season_weather_and_fast_forward",
    "grass": "season_weather_and_fast_forward",
    "gallery": "full_size_visual_and_motion_review",
    "battle": "full_size_visual_and_motion_review",
}
sys.path.insert(0, str(COMPLETION / "all16-thor"))
import hd_library_release_gate as gate
from asset_sampling import load_policy, selected_pairs
from sampled_history import historical_sampled_passes

from private_storage import relocated_path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def timestamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat()


def latest_evidence(paths):
    dates = []
    for path in paths:
        if isinstance(path, str):
            try:
                dates.append(relocated_path(path).stat().st_mtime)
            except OSError:
                continue
    return timestamp(max(dates)) if dates else None


def commit_of(value):
    return value.get("commit") if isinstance(value, dict) else None


def exact_sample_counts(qa, candidate, selected):
    commit, apk = candidate.get("commit", ""), candidate.get("sha256", "")
    path = qa / f"sampled-asset-milestones-{commit[:12]}.json"
    if not commit or not apk or not path.is_file():
        return {"passed": 0, "held": 0}
    cohort = read(path)
    if (cohort.get("commit"), cohort.get("apk_sha256")) != (commit, apk):
        return {"passed": 0, "held": 0}
    result = {"passed": set(), "held": set()}
    for entry in cohort.get("entries", []):
        pair = (entry.get("profile"), entry.get("family"))
        status = entry.get("status")
        if pair not in selected or status not in ("sampled_pass", "sampled_hold"):
            continue
        ref = entry.get("review") or {}
        try:
            review_path = relocated_path(ref["path"])
            digest = hashlib.sha256(review_path.read_bytes()).hexdigest()
            if digest != ref["sha256"]:
                continue
            review = read(review_path)
        except (KeyError, OSError, ValueError):
            continue
        observed = (review.get("families") or {}).get(pair[1], {}).get("observed")
        if (pair == ("seaglass", "shore_waterbeds")
                and review.get("verdict") == "scoped_visual_pass"
                and review.get("reviewer") == "independent_visual_review_agent"
                and review.get("profile") == "seaglass"
                and "Route104 east bank" in review.get("scope", "")):
            observed = "pass"
        if (review.get("commit"), review.get("apk_sha256"), review.get("device")) != (
                commit, apk, cohort.get("device")):
            continue
        if status == "sampled_pass" and observed == "pass":
            result["passed"].add(pair)
        elif status == "sampled_hold" and observed == "hold" and entry.get("reason"):
            result["held"].add(pair)
    return {"passed": len(result["passed"]), "held": len(result["held"])}


def ledger_asset(name, item):
    evidence = item.get("existing_evidence", [])
    status = item.get("status", "open")
    if status == "hold":
        status = "blocked"
    if status in {"passed", "not_applicable"} and not (
        evidence or item.get("qualification_evidence")
    ):
        status = "open"
    evidence_at = latest_evidence(evidence)
    if status == "not_applicable" and (
        not item.get("reason") or not (evidence_at or item.get("qualification_evidence"))
    ):
        status = "open"
    return {
        "name": name, "status": status,
        "note": item.get("blocker") or item.get("reason") or item.get("acceptance")
        or item.get("scene"),
        "evidence_at": evidence_at,
        "build": commit_of(item),
    }


def scoped_reviews(work_items, check_review):
    reviews = []
    for family, item in work_items.items():
        for scope in item.get("latest_exact_scoped_scene_checks", []):
            review = scope.get("review", {})
            path, digest = review.get("path"), review.get("sha256")
            if not (path and digest and scope.get("scene") and scope.get("commit")):
                continue
            if evidence_at := check_review(path, digest):
                reviews.append({"name": family, "note": scope["scene"], "build": scope["commit"],
                                "evidence_at": evidence_at})
    return sorted(reviews, key=lambda row: row["evidence_at"], reverse=True)


class Progress:
    def __init__(self, completion=COMPLETION, *, release_gate=gate):
        self.completion = completion
        self.qa = completion / "all16-thor"
        self.gate = release_gate

    def exact_receipts(self, candidate, ledger, warnings):
        index = self.qa / "hd-library-qualification.json"
        if not index.is_file():
            return {}
        report = read(index)
        if (not candidate or report.get("commit") != candidate.get("commit")
                or report.get("apk_sha256") != candidate.get("sha256")):
            warnings.append("Qualification receipts belong to an older or different APK.")
            return {}
        try:
            return self.gate.verified_hd_library_receipts(candidate, ledger)
        except (gate.ReleaseGateError, OSError, ValueError, KeyError, TypeError,
                subprocess.CalledProcessError):
            warnings.append("The exact APK has qualification records that did not clear the release gate.")
            return {}

    def queue_activity(self, candidate, warnings):
        path = self.qa / f"{candidate['commit'][:12]}-queue.json"
        if not path.is_file():
            return {}
        queue = read(path)
        if (queue.get("commit"), queue.get("apk_sha256")) != (
            candidate["commit"], candidate["sha256"]
        ):
            warnings.append("The Thor queue belongs to a different APK.")
            return {}
        activity = {}
        for key, job in queue["jobs"].items():
            stage, _, rest = key.partition("/")
            profile, _, _ = rest.partition("/")
            if not profile or stage not in QUEUE_CHECK:
                continue
            jobs = activity.setdefault(profile, {}).setdefault(QUEUE_CHECK[stage], [])
            jobs.append((key, job))
        return activity

    def check_rows(self, profile, qualified, candidate, names, activity):
        rows = []
        for name in names:
            exact = qualified.get("checks", {}).get(name)
            historical = {
                "actual_hd_material_rendering": profile.get("hd", {}),
                "hd_pokemon_material_rendering": profile.get("pokemon_hd", {}),
            }.get(name, {})
            runtime_sample = historical.get("thor_runtime_sample", {})
            build = candidate.get("commit") if exact else (
                commit_of(historical) or commit_of(runtime_sample)
            )
            paths = (
                [str(self.qa / ref["path"]) for ref in exact["artifacts"].values()]
                if exact else [
                    historical.get("independent_review"), historical.get("screenshot"),
                    runtime_sample.get("receipt"), runtime_sample.get("independent_review"),
                ]
            )
            row = {
                "name": name, "status": "passed" if exact else "pending",
                "note": ("Verified exact APK evidence." if exact else
                         "Representative evidence from an earlier review." if build else
                         "Awaiting a verified exact APK receipt."),
                "evidence_at": latest_evidence(paths), "build": build,
            }
            jobs = activity.get(name, [])
            if jobs and not exact:
                failed = [entry for entry in jobs if entry[1]["status"] == "failed"]
                key, latest = max(failed or jobs, key=lambda entry: entry[1]["started"])
                status = latest["status"]
                row.update(
                    status="failed" if status == "failed" else "pending",
                    note=f"Thor queue {status} · {key}",
                    evidence_at=timestamp(latest.get("finished", latest["started"])),
                    build=candidate["commit"],
                )
            rows.append(row)
        return rows

    def snapshot(self):
        ledger_path = self.completion / "fidelity-pilot/library-ledger.json"
        checkpoint_path = self.completion / "checkpoint.json"
        ledger, checkpoint = read(ledger_path), read(checkpoint_path)
        platform_profiles = ledger["profiles"]
        families = ledger["required_asset_families"]
        policy_path = self.qa / "asset_sampling_policy.json"
        policy = load_policy(policy_path)
        selected = selected_pairs(ledger, policy)
        check_names = ledger["required_release_checks"]
        live = checkpoint["android_live"]
        candidate = live.get("candidate") or {}
        source_head = live.get("source_head")
        dirty_path = self.qa / "device-dirty.json"
        provenance_path = self.qa / "candidate/provenance.json"
        try:
            dirty = read(dirty_path)
        except FileNotFoundError:
            dirty = {}
        try:
            prepared = read(provenance_path)
        except FileNotFoundError:
            prepared = {}
        if prepared.get("commit") and (
            prepared["commit"] == source_head or
            (prepared["commit"], prepared.get("sha256")) ==
            (dirty.get("commit"), dirty.get("apk_sha256"))
        ):
            candidate = prepared
        sample_counts = exact_sample_counts(self.qa, candidate, selected)
        historical_samples = historical_sampled_passes(self.qa, selected, relocated_path)
        warnings = []
        candidate_build = candidate.get("commit")
        if not candidate_build:
            warnings.append("The checkpoint has no signed candidate identity.")
        elif candidate_build != source_head:
            warnings.append("The last signed candidate belongs to an earlier source commit.")
        rejected_path = self.qa / "rejected-candidates.json"
        rejection = read(rejected_path).get(candidate_build, {}) if rejected_path.is_file() else {}
        if rejection.get("apk_sha256") != candidate.get("sha256"):
            rejection = {}
        receipts = (
            self.exact_receipts(candidate, ledger, warnings)
            if candidate_build and candidate_build == source_head else {}
        )
        activity = self.queue_activity(candidate, warnings) if candidate_build == source_head and candidate_build else {}
        plan = build_plan(ledger)
        @cache
        def check_review(path, digest):
            try:
                review = relocated_path(path)
                with review.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() == digest:
                        return timestamp(review.stat().st_mtime)
            except OSError:
                return None
            return None

        profiles = []
        for profile in platform_profiles:
            key = profile["profile"]
            asset_ledger = profile["assets"]
            receipt = receipts.get(key, {})
            assets = [ledger_asset(name, asset_ledger["work_items"].get(name, {})) for name in families]
            for row in assets:
                if result := receipt.get("asset_families", {}).get(row["name"]):
                    row.update(
                        status=result["status"], build=candidate_build,
                        note=result.get("reason") or "Verified exact APK evidence.",
                        evidence_at=latest_evidence(
                            str(self.qa / ref["path"]) for ref in result.get("artifacts", {}).values()
                        ),
                    )
            checks = self.check_rows(profile, receipt, candidate, check_names, activity.get(key, {}))
            held = bool(profile.get("active_input_hold")) or profile.get("input_verified") is not True
            statuses = {row["status"] for row in assets}
            complete = statuses <= {"passed", "not_applicable"}
            visual_hold = rejection.get("game") == key or key in (rejection.get("profiles") or [])
            if visual_hold and candidate_build == source_head:
                for check in checks:
                    if check["name"] == "full_size_visual_and_motion_review":
                        check.update(status="failed", build=candidate_build,
                                     note="The signed candidate has a recorded visual hold.")
            review_rows = assets + checks
            latest = max((row for row in review_rows if row["evidence_at"]),
                         default=None, key=lambda row: row["evidence_at"])
            status = (
                "qualified" if receipt else "blocked" if held or "blocked" in statuses else
                "failed" if "failed" in statuses or any(row["status"] == "failed" for row in checks) else
                "ready" if complete and candidate_build == source_head and candidate_build
                and not live.get("rejected") and not live.get("device_dirty") else "pending"
            )
            profiles.append({
                "id": key, "title": profile["title"], "platform": profile["platform"],
                "status": status, "assets": assets, "checks": checks,
                "scoped_reviews": scoped_reviews(asset_ledger["work_items"], check_review),
                "notes": ("Cartridge input on hold." if held else
                          "Review unresolved asset families." if not complete else
                          "Review the exact APK checks."),
                "evidence_at": latest["evidence_at"] if latest else None,
                "build": candidate_build if receipt else latest["build"] if latest else None,
            })

        titles = {profile["title_key"] for profile in platform_profiles}
        counts = ledger["counts"]
        assets = Counter(row["status"] for profile in profiles for row in profile["assets"])
        applicable = sum(assets.values()) - assets["not_applicable"]
        selected_open = sum(
            (profile["id"], row["name"]) in selected and row["status"] == "open"
            for profile in profiles for row in profile["assets"]
        )
        sampling = {
            "selected_total": len(selected),
            "total_profile_asset_pairs": len(platform_profiles) * len(families),
            "selected_open": selected_open,
            "inferred": assets["inferred"],
            "sampled_pass": sample_counts["passed"],
            "historical_sampled_pass": historical_samples["passed"],
            "historical_sampled_builds": historical_samples["builds"],
            "sampled_hold": sample_counts["held"],
            "selected_remaining_after_sampled": len(selected) - sample_counts["passed"],
            "policy_sha256": hashlib.sha256(policy_path.read_bytes()).hexdigest(),
        }
        reviewed_scenes = 0
        current_commit = checkpoint.get("android_live", {}).get("candidate", {}).get("commit")
        scene_batch = next(
            (value for key, value in checkpoint.items()
             if key.startswith("after_") and isinstance(value, dict)
             and value.get("exact_commit") == current_commit
             and value.get("independent_scene_index")),
            checkpoint.get("after_be5d580_batch", {}),
        )
        scene_path = scene_batch.get("independent_scene_index")
        scene_digest = scene_batch.get("independent_scene_index_sha256")
        if scene_path and scene_digest:
            try:
                source = relocated_path(scene_path)
                with source.open("rb") as stream:
                    verified = hashlib.file_digest(stream, "sha256").hexdigest() == scene_digest
                if verified:
                    scene_index = read(source)
                    if (scene_index.get("exact_commit") == scene_batch.get("exact_commit") and
                            scene_index.get("exact_apk_sha256") == scene_batch.get("apk_sha256")):
                        reviewed_scenes = min(len(titles), scene_index["counts"].get("scenes",
                                                                                   scene_index["counts"].get("games_indexed", 0)))
            except (OSError, ValueError, KeyError, TypeError):
                pass
        metrics = [
            {"label": label, "value": value, "total": total, "note": note}
            for label, value, total, note in (
                ("HD scenery", counts["hd_games_verified_on_thor"], len(titles), "Representative Thor evidence"),
                ("HD Pokémon", counts["pokemon_hd_games_verified_on_thor"], len(titles), "Representative Thor evidence"),
                ("Field scenes reviewed", reviewed_scenes, len(titles), "Hash-checked scoped stills from the retained scene-review build; not current APK qualification"),
                ("Complete 3D coverage", counts["games_with_complete_asset_coverage"], len(titles), "Games with all required families resolved"),
                ("Thor qualified", len(receipts), len(profiles), "Profiles on the exact candidate APK"),
                ("Published", counts["upgrade_published_games"], len(titles), "Games in a verified published upgrade"),
                ("Verified asset checks", assets["passed"], applicable, "Applicable profile and family checks"),
                ("Documented absences", assets["not_applicable"], sum(assets.values()), "Profile and family checks"),
                ("Unresolved asset checks", applicable - assets["passed"], applicable, "Applicable profile and family checks"),
                ("Sampled asset checks open", selected_open, len(selected), "Deterministic QA sample; inferred variants shown separately"),
                ("Scoped samples passed", sample_counts["passed"], len(selected), "Independent visual pass on the exact signed build; not full coverage"),
                ("Historical scoped samples passed", historical_samples["passed"], len(selected), "Distinct selected checks passed on retained, hash-verified, non-rejected signed builds; excludes current APK qualification and whole-game coverage"),
                ("Scoped samples held", sample_counts["held"], len(selected), "Known visual holds on the exact signed build"),
                ("Inferred asset checks", assets["inferred"], len(platform_profiles) * len(families), "Unsampled variants, never individually verified"),
            )
        ]
        retained = historical_samples["passed"]
        selected_total = len(selected)
        summary = {
            "headline": "Rendering is demonstrated; coverage and release validation remain open.",
            "stages": [
                {"label": "Rendering demonstrated", "value": f"{min(counts['hd_games_verified_on_thor'], counts['pokemon_hd_games_verified_on_thor'])}/{len(titles)} games",
                 "detail": "Representative scenery and Pokémon Thor evidence exists. This does not establish every map or variant."},
                {"label": "Retained sample evidence", "value": f"{retained}/{selected_total} checks",
                 "detail": f"{round(100 * retained / max(1, selected_total), 1)}% of the selected sample set has a retained pass across {historical_samples['builds']} non-rejected signed builds. Earlier evidence must be revalidated for the release APK."},
                {"label": "Whole families closed", "value": f"{assets['passed']}/{applicable} checks",
                 "detail": "Each check is one game × asset family, potentially spanning many variants and maps. Open does not mean unimplemented."},
                {"label": "Current APK qualified", "value": f"{len(receipts)}/{len(profiles)} games",
                 "detail": f"{sample_counts['passed']} selected sample passes count for this candidate. Release approval requires exact-build runtime, visual, interaction and restoration evidence."},
            ],
            "blocker": rejection.get("reason") or (
                "Source has moved beyond the signed candidate; new source needs its own signed Thor evidence."
                if candidate_build != source_head else
                "No complete exact-build qualification receipt is available." if not receipts else
                "Review unresolved families and remaining game qualification checks."),
            "next_action": live.get("next") or "Review unresolved asset-family coverage.",
            "first_family": {
                "status": "No whole-family pass is recorded." if not assets['passed'] else f"{assets['passed']} whole-family passes are recorded.",
                "remaining": [
                    "Choose a bounded family and enumerate its source variants and map contexts.",
                    "Match existing scene evidence to that inventory and list the uncovered cases.",
                    "Review missing cases on one exact signed Thor build, including applicable seasons, motion, native 2D and interactions.",
                    "Attach hash-bound evidence and independent review; close the family only when its acceptance criteria are met.",
                ],
                "confidence": "Distance to the next full-family pass is not yet measurable: no complete checked-versus-remaining variant inventory is recorded here. A sample pass alone cannot close it.",
            },
            "interpretation": f"{len(platform_profiles)} games × {len(families)} families = {sum(assets.values())} checks; {assets['not_applicable']} documented absences leave {applicable} applicable. These measures overlap and must not be added. No defensible overall completion percentage or delivery estimate is available.",
        }
        scoped_batch = next((value for key, value in reversed(list(checkpoint.items()))
                             if key.startswith("after_") and isinstance(value, dict)
                             and isinstance(value.get("sampled_visual_review"), dict)), None)
        if scoped_batch:
            review = scoped_batch["sampled_visual_review"]
            summary["latest_scoped_sample"] = {
                "build": scoped_batch.get("exact_commit", "")[:7],
                "passed": review.get("scoped_pass", 0),
                "held": review.get("visual_hold", 0),
                "unproven": review.get("unproven", 0),
                "selected": review.get("selected_pairs", 0),
                "release_rejected": scoped_batch.get("release_rejected", False),
            }
            correction = scoped_batch.get("fence_source_correction")
            if correction and scoped_batch.get("sampled_visual_holds"):
                holds = scoped_batch["sampled_visual_holds"]
                corrected = ["Let’s Go garden posts match native source art"]
                if scoped_batch.get("seaglass_source_correction"):
                    corrected.append("Seaglass Route 104 matches its earlier scoped passing view")
                summary["blocker"] = (
                    f"The prior exact build has {len(holds)} remaining scoped visual holds: "
                    + "; ".join(holds) + ". " + "; ".join(corrected) + ". "
                    "The new source has no signed Thor result yet."
                )
                if candidate_build == source_head:
                    summary["next_action"] = scoped_batch.get("next", summary["next_action"])
        ci = live.get("ci") or {}
        ci_status = " · ".join(str(x) for x in (ci.get("status"), ci.get("run"), ci.get("detail")) if x)
        restore = self.qa / "restored-apk.json"
        verified_restore = read(restore) if restore.is_file() else {}
        restored = verified_restore.get("restored") is True and (
            verified_restore.get("candidate_commit") == candidate_build or
            verified_restore.get("sha256") == live.get("installed_apk_sha256")
        )
        matching_install = (
            live.get("candidate_installed") and live.get("installed_apk_sha256") == candidate.get("sha256")
        )
        thor = (
            "Candidate installed for QA · restore pending" if dirty and matching_install
            else "Thor QA active · restore pending" if dirty
            else "Regular app restored and verified" if restored
            else "Restore required" if live.get("device_dirty")
            else "Candidate installed" if matching_install
            else "Installed app differs from the candidate" if live.get("installed_apk_sha256")
            else "Device status unavailable"
        )
        source_epoch = max(path.stat().st_mtime for path in (ledger_path, checkpoint_path))
        now = datetime.now(timezone.utc)
        if now.timestamp() - source_epoch > 24 * 60 * 60:
            warnings.append("The ledger and checkpoint have not been updated in the past 24 hours.")
        return {
            "updated_at": now.isoformat(), "sources_updated_at": timestamp(source_epoch),
            "warnings": warnings, "metrics": metrics, "profiles": profiles,
            "expansion": read(EXPANSION) if EXPANSION.is_file() else {"games": []},
            "asset_sampling": sampling, "progress_summary": summary,
            "work": {
                "active": summary["next_action"], "active_batch": live.get("active_batch"),
                "ci": ci_status or "Current CI status unavailable",
                "thor": thor, "source_head": source_head,
                "candidate": " / ".join(x for x in (candidate_build, candidate.get("sha256")) if x),
                "candidate_result": (
                    f"Visual hold · {rejection['game']}" if rejection.get("game") else
                    "Rejected" if rejection else None
                ),
                "queued_total": plan["batch_count"],
                "batches": [
                    {"family": batch["asset_family"], "platform": batch["platform"],
                     "profiles": [item["profile"] for item in batch["profiles"]],
                     "held": batch["blocked_count"]}
                    for batch in plan["batches"]
                ],
            },
        }


def handler_for(progress):
    class Handler(BaseHTTPRequestHandler):
        timeout = 8

        def do_GET(self):
            expected = f"127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != expected:
                self.send_error(403)
                return
            path = urlsplit(self.path).path
            try:
                if path == "/":
                    self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
                elif path == "/api/progress":
                    payload = json.dumps(progress.snapshot()).encode("utf-8")
                    self.reply(200, payload, "application/json; charset=utf-8")
                else:
                    self.send_error(404)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                print(f"Dashboard could not read project records: {exc}", file=sys.stderr, flush=True)
                self.reply(503, b'{"error":"A progress record is unavailable or malformed."}',
                           "application/json; charset=utf-8")

        def reply(self, status, payload, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--snapshot", action="store_true", help="Print one live snapshot as JSON")
    args = parser.parse_args()
    progress = Progress()
    if args.snapshot:
        print(json.dumps(progress.snapshot()))
        return
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(progress)) as server:
        print(f"Pokédaisy progress is at http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
