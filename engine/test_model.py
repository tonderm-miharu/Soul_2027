"""Tests for the shared, read-only renderer build model."""
import copy
import json
import unittest
from pathlib import Path

from engine.model import build_model, dashboard_context, guide_context

ROOT = Path(__file__).resolve().parents[1]


class BuildModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))

    def test_model_does_not_mutate_canonical_input(self):
        source = copy.deepcopy(self.fixture)
        before = copy.deepcopy(source)
        build_model(source)
        self.assertEqual(source, before)

    def test_days_are_ordered_and_phase_membership_resolved(self):
        model = build_model(self.fixture)
        self.assertEqual([d["number"] for d in model["days"]], sorted(d["number"] for d in model["days"]))
        self.assertEqual(model["days"][0]["phase"]["id"], model["days"][0]["phase_id"])
        phase_day = model["phases"][0]["days"][0]
        self.assertIsNotNone(phase_day["location"])
        self.assertEqual(phase_day["id"], model["days"][0]["id"])

    def test_day_stay_and_accommodation_are_resolved(self):
        model = build_model(self.fixture)
        day = next((d for d in model["days"] if d.get("stay_id")), None)
        if day:
            self.assertEqual(day["stay"]["id"], day["stay_id"])
            self.assertEqual(day["accommodation"]["id"], day["stay"]["accommodation_id"])


    def test_guide_context_includes_ordered_phases(self):
        model = build_model(self.fixture)
        context = guide_context(model)
        self.assertEqual(context["phases"], model["phases"])

    def test_guide_context_includes_authored_cover(self):
        model = build_model(self.fixture)
        context = guide_context(model)
        self.assertEqual(context["cover"], self.fixture["guide"]["cover"])


    def test_dashboard_and_guide_contexts_share_same_day_objects(self):
        model = build_model(self.fixture)
        dashboard = dashboard_context(model)
        guide = guide_context(model)
        self.assertEqual(dashboard["days"], guide["days"])
        self.assertEqual(dashboard["trip"], guide["trip"])


if __name__ == "__main__":
    unittest.main()
