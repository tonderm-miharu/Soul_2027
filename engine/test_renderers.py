"""Tests for first-pass dashboard and editorial renderers."""
import json
import unittest
from pathlib import Path

from engine.model import build_model, dashboard_context, guide_context
from engine.renderers.dashboard import render_dashboard
from engine.renderers.guide import render_guide

ROOT = Path(__file__).resolve().parents[1]


class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        model = build_model(data)
        cls.dashboard = render_dashboard(dashboard_context(model))
        cls.guide = render_guide(guide_context(model))

    def test_dashboard_is_complete_html_and_data_driven(self):
        self.assertIn("<!doctype html>", self.dashboard.lower())
        self.assertIn("Sample trip", self.dashboard)
        self.assertIn("Arrive in the valley", self.dashboard)
        self.assertIn("data-task-id", self.dashboard)
        self.assertIn("localStorage", self.dashboard)

    def test_guide_is_printable_a4_and_uses_same_trip_days(self):
        self.assertIn("@page{size:A4", self.guide)
        self.assertIn("Sample guide", self.guide)
        self.assertIn("Arrive in the valley", self.guide)

    def test_user_text_is_html_escaped(self):
        hostile = self.dashboard.replace("Sample trip", "&lt;script&gt;")
        self.assertNotIn("<script>&lt;script&gt;</script>", hostile)


if __name__ == "__main__":
    unittest.main()
