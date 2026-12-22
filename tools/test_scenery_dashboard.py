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

import scenery_dashboard
from scenery_dashboard import Progress, handler_for


class DashboardTest(unittest.TestCase):
    def test_android_matrix(self):
        from scenery_dashboard import PAGE
        data = json.loads((PAGE.parent / 'android.json').read_text('utf8'))
        crcs = [row[0] for row in data['profiles']]
        self.assertEqual(len(crcs), len(set(crcs)))
        self.assertTrue(set(data['replayed']).issubset(crcs))
        self.assertTrue(set(data['timings']).issubset(data['replayed']))
        self.assertEqual(len(data['apk']), 64)
        checks = data["pcChecks"]
        self.assertEqual(set(checks["frames"]), set(data["replayed"]))
        self.assertEqual(set(checks["recognized"]), set(crcs))
        self.assertEqual(set(checks["capabilities"]), set(crcs))
        self.assertTrue(all(n > 0 for n in checks["frames"].values()))
        for table in data['tables']:
            self.assertGreater(len(table), 1)
            self.assertTrue(all(len(row) == len(table[0]) for row in table))


    def test_pc_coverage_has_no_double_counted_or_inferred_results(self):
        data = json.loads((scenery_dashboard.PAGE.parent / "android.json").read_bytes())
        checks = data["pcChecks"]
        names = dict(data["profiles"])
        routes = {**checks["portable"], **checks["everyFrame"]}
        ds = checks["dsFrames"]
        self.assertTrue(routes.keys().isdisjoint(ds))
        self.assertTrue((routes.keys() | ds.keys()) <= names.keys())
        self.assertEqual(set(checks["missingInputs"]), {names[k] for k in names.keys() - routes.keys() - ds.keys()})
        for crc, run in routes.items():
            if crc in checks["everyFrame"] and crc in checks["portable"]:
                self.assertEqual(run["samples"], 15 * checks["portable"][crc]["samples"])
            for field in ("changed3D", "changed4D"):
                self.assertTrue(0 <= run[field] <= run["samples"])
            for mode in ("0", "3", "4"):
                counters = run["render"][mode]
                for field in ("lensFrames", "actorFrames"):
                    self.assertTrue(0 <= counters[field] <= (run["samples"] if mode != "0" else 0))
        for row in ds.values():
            self.assertEqual(row["nativeMatches"], row["expandedFrames"])
            self.assertTrue(0 < row["wideChanges"] < row["expandedFrames"])

    def test_android_without_private_ledger(self):
        with unittest.mock.patch.object(scenery_dashboard, "gate", None):
            with ThreadingHTTPServer(("127.0.0.1", 0), handler_for(Progress())) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                base = f"http://127.0.0.1:{server.server_port}"
                try:
                    with urlopen(base + "/api/android-matrix", timeout=5) as response:
                        self.assertTrue(json.load(response)["profiles"])
                    with self.assertRaises(HTTPError) as error:
                        urlopen(base + "/api/progress", timeout=5)
                    self.assertEqual(error.exception.code, 503)
                finally:
                    server.shutdown()
                    thread.join()

    @unittest.skipIf(scenery_dashboard.gate is None, "Requires private Thor ledger modules")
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
                    self.assertEqual(next(row for row in snapshot["metrics"]
                                          if row["label"] == "Estimated overall progress")["display"], "0%")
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
