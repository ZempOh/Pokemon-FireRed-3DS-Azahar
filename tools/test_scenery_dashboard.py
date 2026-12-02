"""Local dashboard refresh and provenance checks using disposable records."""
import hashlib
import json
from http.server import ThreadingHTTPServer
from pathlib import Path
import socket
import tempfile
from threading import Thread
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError
from urllib.request import urlopen

from scenery_dashboard import Progress, handler_for


class DashboardTest(unittest.TestCase):
    def test_expansion_inventory_is_separate_from_signed_release_counts(self):
        inventory = json.loads((Path(__file__).parent / "expansion_games.json").read_text(encoding="utf-8"))
        self.assertEqual({game["id"] for game in inventory["games"]},
                         {"gold-en", "silver-en", "crystal-en", "leafgreen-en", "heartgold-en", "soulsilver-en"})
        self.assertTrue(all(game["publication"] == "not published" for game in inventory["games"]))

    def test_summary_keeps_historical_evidence_separate_without_http(self):
        with tempfile.TemporaryDirectory() as root:
            completion = Path(root)
            (completion / "fidelity-pilot").mkdir()
            qa = completion / "all16-thor"
            qa.mkdir()
            ledger = {
                "required_asset_families": ["flowers"], "required_release_checks": [],
                "counts": {"hd_games_verified_on_thor": 1, "pokemon_hd_games_verified_on_thor": 1,
                           "games_with_complete_asset_coverage": 0, "upgrade_published_games": 0},
                "profiles": [{"profile": "test", "title": "Test", "title_key": "test",
                              "platform": "gba", "input_verified": True,
                              "assets": {"work_items": {"flowers": {"status": "open"}}}}],
            }
            def write(path, value):
                path.write_text(json.dumps(value), encoding="utf-8")
            write(completion / "fidelity-pilot/library-ledger.json", ledger)
            write(qa / "asset_sampling_policy.json", {"seed": "test", "source_groups": {"test": "test"},
                                                     "outlier_pairs": [], "known_holds": []})
            commit, apk = "a" * 40, "b" * 64
            write(completion / "checkpoint.json", {"android_live": {
                "source_head": commit, "candidate": {"commit": commit, "sha256": apk}, "next": "Retest pond"}})
            write(qa / "rejected-candidates.json", {commit: {"apk_sha256": apk, "reason": "Pond depth hold"}})
            with unittest.mock.patch("scenery_dashboard.historical_sampled_passes", return_value={"passed": 1, "builds": 1}):
                snapshot = Progress(completion).snapshot()
            summary = snapshot["progress_summary"]
            self.assertEqual([row["value"] for row in summary["stages"]],
                             ["1/1 games", "1/1 checks", "0/1 checks", "0/1 games"])
            self.assertEqual(summary["blocker"], "Pond depth hold")
            self.assertEqual(summary["next_action"], "Retest pond")
            self.assertIn("not yet measurable", summary["first_family"]["confidence"])
            self.assertFalse(any(row["label"].startswith("Estimated") for row in snapshot["metrics"]))

    def test_refresh_bad_records_and_previous_candidate(self):
        with tempfile.TemporaryDirectory() as root:
            completion = Path(root)
            ledger_dir = completion / "fidelity-pilot"
            ledger_dir.mkdir()
            qa = completion / "all16-thor"
            qa.mkdir()
            (qa / "asset_sampling_policy.json").write_text(json.dumps({
                "seed": "dashboard-test", "source_groups": {"test-cartridge": "test"},
                "outlier_pairs": [], "known_holds": [],
            }), encoding="utf-8")
            checkpoint_path = completion / "checkpoint.json"
            ledger = {
                "required_asset_families": ["grass"],
                "required_release_checks": ["field_and_battle_pacing"],
                "counts": {
                    "hd_games_verified_on_thor": 0, "pokemon_hd_games_verified_on_thor": 0,
                    "games_with_complete_asset_coverage": 0, "upgrade_published_games": 0,
                },
                "profiles": [{
                    "profile": "test-cartridge", "title": "Test", "title_key": "test",
                    "platform": "gba", "input_verified": True,
                    "assets": {"work_items": {"grass": {"status": "open"}}},
                }],
            }
            scoped_review = completion / "scoped-review.json"
            scoped_review.write_text('{}', encoding="utf-8")
            ledger["profiles"][0]["assets"]["work_items"]["grass"]["latest_exact_scoped_scene_checks"] = [{
                "commit": "a" * 40, "apk_sha256": "d" * 64, "scene": "Three grass tufts reviewed",
                "review": {"path": str(scoped_review), "sha256": hashlib.sha256(b"{}").hexdigest()},
            }]
            (ledger_dir / "library-ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
            checkpoint = {"android_live": {"source_head": "b" * 40, "next": "Review grass",
                                           "candidate": {"commit": "b" * 40, "sha256": "c" * 64}}}
            checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")
            (qa / "hd-library-qualification.json").write_text(
                json.dumps({"commit": "a" * 40, "apk_sha256": "d" * 64}), encoding="utf-8"
            )
            gate = Mock()
            with ThreadingHTTPServer(("127.0.0.1", 0), handler_for(Progress(completion, release_gate=gate))) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                url = f"http://127.0.0.1:{server.server_port}/api/progress"

                def get():
                    with urlopen(url, timeout=5) as response:
                        return json.load(response)

                try:
                    with socket.create_connection(("127.0.0.1", server.server_port), timeout=2):
                        snapshot = get()
                    self.assertEqual(snapshot["work"]["active"], "Review grass")
                    self.assertTrue(any("different APK" in warning for warning in snapshot["warnings"]))
                    self.assertEqual(next(row for row in snapshot["metrics"]
                                          if row["label"] == "Thor qualified")["value"], 0)
                    self.assertEqual(next(row for row in snapshot["metrics"]
                                          if row["label"] == "Scoped samples passed")["value"], 0)
                    past_commit, past_apk = "a" * 40, "d" * 64
                    sample_review = qa / "past-review.json"
                    sample_review.write_text(json.dumps({
                        "commit": past_commit, "apk_sha256": past_apk, "device": "thor",
                        "families": {"grass": {"observed": "pass"}},
                    }), encoding="utf-8")
                    (qa / f"sampled-asset-milestones-{past_commit[:12]}.json").write_text(
                        json.dumps({
                            "commit": past_commit, "apk_sha256": past_apk, "device": "thor",
                            "entries": [{"profile": "test-cartridge", "family": "grass",
                                         "status": "sampled_pass", "review": {
                                             "path": str(sample_review),
                                             "sha256": hashlib.sha256(sample_review.read_bytes()).hexdigest()}}],
                        }), encoding="utf-8")
                    self.assertEqual(get()["asset_sampling"]["historical_sampled_pass"], 1)
                    self.assertEqual(get()["asset_sampling"]["sampled_pass"], 0)
                    (qa / "rejected-candidates.json").write_text(json.dumps({
                        past_commit: {"apk_sha256": past_apk}
                    }), encoding="utf-8")
                    self.assertEqual(get()["asset_sampling"]["historical_sampled_pass"], 0)
                    (qa / "rejected-candidates.json").unlink()
                    self.assertFalse(any(row["label"].startswith("Estimated") for row in snapshot["metrics"]))
                    summary = get()["progress_summary"]
                    self.assertEqual(summary["stages"][1]["value"], "1/1 checks")
                    self.assertEqual(summary["stages"][2]["value"], "0/1 checks")
                    self.assertEqual(summary["stages"][3]["value"], "0/1 games")
                    self.assertIn("not yet measurable", summary["first_family"]["confidence"])
                    # Historical evidence must never close a family or qualify a new APK.
                    self.assertEqual(get()["profiles"][0]["assets"][0]["status"], "open")
                    profile = snapshot["profiles"][0]
                    self.assertEqual(profile["scoped_reviews"][0]["note"], "Three grass tufts reviewed")
                    self.assertEqual(profile["assets"][0]["status"], "open")
                    scoped_review.write_text('{"changed":true}', encoding="utf-8")
                    self.assertEqual(get()["profiles"][0]["scoped_reviews"], [])
                    gate.verified_hd_library_receipts.assert_not_called()
                    queue = qa / ("b" * 12 + "-queue.json")
                    jobs = {"phases/test-cartridge/field": {"status": "failed", "started": 1770000000}}
                    record = {"commit": "b" * 40, "apk_sha256": "d" * 64, "jobs": jobs}
                    queue.write_text(json.dumps(record), encoding="utf-8")
                    self.assertEqual(get()["profiles"][0]["checks"][0]["status"], "pending")
                    record["apk_sha256"] = "c" * 64
                    queue.write_text(json.dumps(record), encoding="utf-8")
                    self.assertEqual(get()["profiles"][0]["status"], "failed")
                    checkpoint["android_live"]["next"] = "Review cliffs"
                    checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")
                    self.assertEqual(get()["work"]["active"], "Review cliffs")
                    checkpoint_path.write_text("{", encoding="utf-8")
                    with self.assertRaises(HTTPError) as error:
                        get()
                    with error.exception as response:
                        self.assertEqual(response.code, 503)
                        self.assertIn("malformed", json.load(response)["error"])
                    checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")
                    self.assertEqual(get()["work"]["active"], "Review cliffs")
                    # Keep the last checkpoint while the QA runner moves to a new signed candidate.
                    original=checkpoint["android_live"]["candidate"]
                    prepared={"commit": "e"*40, "sha256": "f"*64}
                    checkpoint["android_live"].update(source_head=prepared["commit"],device_dirty=True)
                    checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")
                    marker=qa/"device-dirty.json"
                    marker.write_text(json.dumps({"commit":prepared["commit"], "apk_sha256":prepared["sha256"]}),encoding="utf-8")
                    provenance=qa/"candidate/provenance.json"
                    provenance.parent.mkdir()
                    provenance.write_text(json.dumps(prepared), encoding="utf-8")
                    live_work=get()["work"]
                    self.assertIn(prepared["commit"],live_work["candidate"])
                    self.assertNotIn(original["commit"],live_work["candidate"])
                    self.assertEqual(live_work["thor"],"Thor QA active · restore pending")
                    (qa/"restored-apk.json").write_text(json.dumps({
                        "candidate_commit":prepared["commit"], "sha256":"a"*64, "restored":True
                    }),encoding="utf-8")
                    marker.unlink()
                    self.assertEqual(get()["work"]["thor"],"Regular app restored and verified")
                finally:
                    server.shutdown()
                    thread.join(5)


if __name__ == "__main__":
    unittest.main()
