import unittest

from scenery_batch_plan import build_plan, render_markdown


def fixture():
    return {
        "scope": "test library",
        "required_asset_families": ["grass", "rocks"],
        "counts": {"game_titles": 3},
        "profiles": [
            {"profile": "a", "platform": "gba", "assets": {"work_items": {
                "grass": {"status": "open", "scene": "Route 1", "acceptance": "Full volume", "existing_evidence": ["private"]},
                "rocks": {"status": "blocked", "blocker": "missing source", "existing_evidence": []},
            }}},
            {"profile": "b", "platform": "gba", "assets": {"work_items": {
                "grass": {"status": "open", "scene": "Town", "acceptance": "Depth", "existing_evidence": []},
            }}},
            {"profile": "c", "platform": "gen1", "assets": {"work_items": {
                "grass": {"status": "hold", "scene": "Route 12", "existing_evidence": []},
            }}},
        ],
    }


class BatchPlanTests(unittest.TestCase):
    def test_groups_common_family_and_chunks_bounded_work(self):
        plan = build_plan(fixture(), batch_size=1)
        self.assertEqual(plan["open_profile_family_entries"], 4)
        self.assertEqual(plan["batches"][0]["asset_family"], "grass")
        self.assertEqual(plan["batches"][0]["platform"], "gba")
        self.assertEqual(plan["batches"][0]["coverage_count"], 1)
        self.assertEqual(plan["batches"][0]["runnable_count"], 1)
        self.assertEqual(plan["batch_count"], 4)

    def test_holds_remain_visible_and_are_not_runnable(self):
        plan = build_plan(fixture(), batch_size=10)
        hold = next(b for b in plan["batches"] if b["asset_family"] == "rocks")
        self.assertEqual(hold["blocked_count"], 1)
        self.assertEqual(hold["runnable_count"], 0)
        self.assertEqual(hold["profiles"][0]["blocker"], "missing source")

    def test_report_does_not_expose_private_evidence_paths(self):
        text = render_markdown(build_plan(fixture()))
        self.assertNotIn("private", text)
        self.assertIn("HOLD", text)

    def test_rejects_invalid_batch_size(self):
        with self.assertRaises(ValueError):
            build_plan(fixture(), batch_size=0)


if __name__ == "__main__":
    unittest.main()
