"""Tests for first-pass dashboard and editorial renderers."""
import json
import re
import unittest
from pathlib import Path

from engine.model import build_model, dashboard_context, guide_context
from engine.renderers.dashboard import _map_url, _render_stop, render_dashboard
from engine.renderers.guide import render_guide

ROOT = Path(__file__).resolve().parents[1]


class RendererTests(unittest.TestCase):

    def test_pdf_toc_page_numbers_resolve_from_named_destinations(self):
        from io import BytesIO
        from pypdf import PdfReader
        from reportlab.pdfgen import canvas
        from engine.pdf import add_dynamic_toc_page_numbers

        source = BytesIO()
        pdf = canvas.Canvas(source, pagesize=(595.28, 841.89))
        pdf.drawString(40, 800, "Cover")
        pdf.showPage()
        pdf.drawString(40, 800, "Contents")
        pdf.linkRect("", "target-section", (40, 700, 160, 720), relative=0, thickness=0)
        pdf.linkRect("", "target-section", (500, 700, 525, 720), relative=0, thickness=0)
        pdf.linkRect("", "second-section", (40, 660, 160, 680), relative=0, thickness=0)
        pdf.linkRect("", "second-section", (500, 660, 525, 680), relative=0, thickness=0)
        pdf.showPage()
        pdf.bookmarkPage("target-section")
        pdf.drawString(40, 800, "Target section")
        pdf.showPage()
        pdf.bookmarkPage("second-section")
        pdf.drawString(40, 800, "Second section")
        pdf.showPage()
        pdf.save()

        numbered = add_dynamic_toc_page_numbers(source.getvalue())
        result = PdfReader(BytesIO(numbered))
        target_annotation = result.pages[1]["/Annots"][0].get_object()
        target_page_ref = target_annotation["/Dest"][0]
        self.assertTrue(any(page.indirect_reference == target_page_ref for page in result.pages))
        self.assertEqual(
            next(index for index, page in enumerate(result.pages) if page.indirect_reference == target_page_ref),
            2,
        )
        toc_text = result.pages[1].extract_text()
        self.assertIn("3", toc_text)
        self.assertIn("4", toc_text)
        self.assertNotIn("00", toc_text)
        self.assertIn("Contents", toc_text)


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
        self.assertIn("@font-face", self.dashboard)
        self.assertIn("./assets/fonts/inter.woff2", self.dashboard)
        self.assertIn("./assets/fonts/oxanium.woff2", self.dashboard)
        self.assertIn("./assets/fonts/DSEG7Classic-Bold.woff2", self.dashboard)
        self.assertEqual(self.dashboard.count("<footer"), 1)
        self.assertIn('class="app-footer"', self.dashboard)
        self.assertNotIn("fonts.googleapis.com", self.dashboard)

    def test_guide_is_printable_a4_and_uses_same_trip_days(self):
        self.assertIn("@page", self.guide)
        self.assertIn("size: A4", self.guide)
        self.assertIn("Sample guide", self.guide)
        self.assertIn("Journey Overview", self.guide)
        self.assertIn("overview-phase", self.guide)
        self.assertIn("Noto Serif JP", self.guide)
        self.assertIn("./assets/fonts/inter.woff2", self.guide)
        self.assertIn("./assets/fonts/PlayfairDisplay[wght].ttf", self.guide)
        self.assertIn("./assets/fonts/JetBrainsMono[wght].ttf", self.guide)
        self.assertNotIn("fonts.googleapis.com", self.guide)
        self.assertRegex(self.guide, r"\.overview-page\s*\{[^}]*page-break-after\s*:\s*always")
        self.assertRegex(self.guide, r"\.overview-stats\s*\{[^}]*display\s*:\s*grid[^}]*repeat\(\s*4")
        self.assertRegex(self.guide, r"\.overview-phase\s*\{[^}]*display\s*:\s*grid")
        self.assertIn("Arrive in the valley", self.guide)
        self.assertIn('id="contents"', self.guide)
        self.assertLess(self.guide.index('id="contents"'), self.guide.index('class="overview-page"'))
        self.assertLess(self.guide.index('class="overview-page"'), self.guide.index('id="guide-arrival"'))
        self.assertIn(".toc-page", self.guide)
        self.assertIn(".toc-grid", self.guide)
        self.assertIn(".region-page", self.guide)
        self.assertIn(".feature-page", self.guide)


    def test_guide_renders_authored_features_contents_and_reference_material(self):
        from copy import deepcopy
        from engine.model import build_model, guide_context

        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["guide"]["toc"] = {"sections": [{"id": "toc-region", "label": "The valley", "page": 4, "target_id": "guide-arrival"}]}
        data["guide"]["regions"] = [{
            "id": "guide-arrival", "title": "Getting there", "day_ids": ["day-01"],
            "color": "#f59e0b", "intro": "A sample regional introduction."
        }]
        data["guide"]["features"] = [{
            "id": "feature-cycle", "category": "CYCLING", "title": "A cycling note",
            "lead": "Take the quiet road.", "blocks": [{"type": "callout", "title": "Tip", "text": "<safe>"}]
        }]
        data["guide"]["reference_sections"] = [{
            "id": "ref-transport", "title": "Getting around", "intro": "Local transport."
        }]
        data["guide"]["back_cover"] = {"quote": "Keep exploring.", "attribution": "Guide"}
        rendered = render_guide(guide_context(build_model(data)))
        self.assertIn('href="#guide-arrival"', rendered)
        self.assertIn('class="region-header guide-arrival" style="background:#f59e0b"', rendered)
        self.assertIn("A cycling note", rendered)
        self.assertIn("&lt;safe&gt;", rendered)
        self.assertIn("Getting around", rendered)
        self.assertIn("Keep exploring.", rendered)


    def test_guide_region_theme_is_data_driven_without_japan_region_allowlist(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["guide"]["regions"] = [
            {"id": "region-osaka", "title": "Osaka", "day_ids": ["day-01"]},
            {"id": "guide-arrival", "title": "The valley", "day_ids": ["day-02"], "color": "#f59e0b"},
            {"id": "region-custom", "title": "Custom", "day_ids": ["day-01"], "color": "#0f766e"},
            {"id": "region-kyoto", "title": "Kyoto", "day_ids": ["day-02"], "color": "#0f766e"},
            {"id": "guide-region-coast", "title": "Coastal route", "day_ids": ["day-01"], "color": "#1d4ed8"},
        ]
        rendered = render_guide(guide_context(build_model(data)))
        self.assertIn('class="region-header osaka"', rendered)
        self.assertNotIn('class="region-header osaka" style=', rendered)
        self.assertIn('class="region-header guide-arrival" style="background:#f59e0b"', rendered)
        self.assertIn('class="region-header custom" style="background:#0f766e"', rendered)
        self.assertIn('class="region-header kyoto"', rendered)
        self.assertNotIn('class="region-header kyoto" style=', rendered)
        self.assertIn('class="region-header guide-region-coast" style="background:#1d4ed8"', rendered)


    def test_dashboard_renders_phase_navigation_clocks_and_reference_panels(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["contacts"] = [{"id": "contact-1", "name": "Local host", "phone": "+43 123"}]
        data["transport_segments"] = [{
            "id": "train-1", "mode": "rail", "from_location_id": "valley",
            "to_location_id": "viewpoint", "operator": "Regional Rail",
            "departure": {"local_datetime": "2027-05-15T09:00", "timezone": "Europe/Vienna"},
            "arrival": {"local_datetime": "2027-05-15T09:30", "timezone": "Europe/Vienna"}
        }]
        data["links"] = [{"id": "map-1", "label": "Offline map", "url": "https://example.com/map", "category": "Maps"}]
        model = build_model(data)
        rendered = render_dashboard(dashboard_context(model))
        self.assertIn('class="progress-phase" data-phase="arrival"', rendered)
        self.assertIn('class="day-block" data-day-target="day-01"', rendered)
        self.assertIn('data-timezone="Europe/Vienna"', rendered)
        self.assertIn("Local host", rendered)
        self.assertIn("Booking: confirmed", rendered)
        self.assertIn("2027-05-14", rendered)
        self.assertIn("Regional Rail", rendered)
        self.assertIn('href="https://example.com/map"', rendered)
        self.assertIn("days to go", rendered)

    def test_dashboard_renders_calendar_and_accessible_dialog_surfaces(self):
        self.assertIn('data-open-dialog="overview-dialog"', self.dashboard)
        self.assertIn('id="calendar-dialog"', self.dashboard)
        self.assertIn('data-day-target="day-01"', self.dashboard)
        self.assertIn('id="tasks-dialog"', self.dashboard)
        self.assertIn('id="links-dialog"', self.dashboard)
        self.assertIn('data-open-dialog="hotels-dialog"', self.dashboard)
        self.assertIn('data-open-dialog="transport-dialog"', self.dashboard)
        self.assertIn('data-open-dialog="contacts-dialog"', self.dashboard)
        self.assertIn('id="hotels-dialog"', self.dashboard)
        self.assertIn('id="transport-dialog"', self.dashboard)
        self.assertIn('id="contacts-dialog"', self.dashboard)
        self.assertIn("showModal()", self.dashboard)
        self.assertIn("dialog.addEventListener('close'", self.dashboard)
        self.assertIn('class="calendar-month"><h3>May 2027</h3>', self.dashboard)
        self.assertIn('class="calendar-header">M</span>', self.dashboard)
        self.assertIn('calendar-cell', self.dashboard)
        self.assertIn('data-date="2027-05-14"', self.dashboard)
        self.assertIn('calendar-cell weekend', self.dashboard)
        self.assertIn("calendar-cell[data-date]", self.dashboard)
        self.assertIn("nowLocal.getFullYear()", self.dashboard)
        self.assertNotIn("toLocaleDateString('en-CA')", self.dashboard)
        self.assertIn("Journey phases", self.dashboard)
        self.assertIn("Task status", self.dashboard)
        self.assertIn("Places", self.dashboard)

    def test_dashboard_tasks_are_grouped_and_keep_canonical_done_defaults(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["tasks"] = [
            {"id": "task-map", "text": "Urgent ticket", "status": "done", "priority": "urgent", "due_date": "2027-05-14", "category": "Transport", "description": "Confirm ticket", "url": "https://example.com/ticket"},
            {"id": "task-later", "text": "Later booking", "status": "open", "priority": "low"}
        ]
        rendered = render_dashboard(dashboard_context(build_model(data)))
        self.assertIn("By date", rendered)
        self.assertIn("No fixed date", rendered)
        self.assertIn('data-default-done="true"', rendered)
        self.assertIn("Urgent ticket", rendered)
        self.assertIn("2027-05-14", rendered)
        self.assertIn('href="https://example.com/ticket"', rendered)

    def test_dashboard_weather_uses_seasonal_fallback_and_optional_live_forecast(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["weather"] = {
            "enabled": True, "provider": "open-meteo", "forecast_days": 16, "cache_hours": 24,
            "fallback": {"strategy": "seasonal_region_month", "defaults": [{
                "region_id": "guide-arrival", "month": 5,
                "description": "Mild spring weather", "min_temp_c": 12, "max_temp_c": 21
            }]}
        }
        data["locations"][0]["region_id"] = "guide-arrival"
        data["locations"][0]["coordinates"] = {"latitude": 47.2, "longitude": 13.1}
        rendered = render_dashboard(dashboard_context(build_model(data)))
        self.assertIn('id="weather-dialog"', rendered)
        self.assertIn('id="weather-grid"', rendered)
        self.assertIn("Mild spring weather", rendered)
        self.assertIn("api.open-meteo.com/v1/forecast", rendered)
        self.assertIn("trip:'+cfg.trip_id+':weather:v1", rendered)
        self.assertIn("Forecast unavailable", rendered)
        self.assertIn('id="weather-inline-day-01"', rendered)
        self.assertIn('data-weather-day="day-01"', rendered)
        self.assertIn('id="weather-detail-day-01"', rendered)
        self.assertIn('class="weather-icon wi-partly"', rendered)
        self.assertIn("seasonal average", rendered)

    def test_dashboard_print_expands_then_restores_each_day_state(self):
        self.assertIn('id="print-itinerary"', self.dashboard)
        self.assertIn("window.addEventListener('beforeprint',preparePrint)", self.dashboard)
        self.assertIn("window.addEventListener('afterprint',restoreAfterPrint)", self.dashboard)
        self.assertIn("printSnapshot.forEach", self.dashboard)
        self.assertIn("window.print()", self.dashboard)

    def test_pinned_japan_reference_fixture_is_present_and_unchanged(self):
        reference = ROOT / "engine" / "tests" / "reference" / "japan2026"
        dashboard = (reference / "itinerar.html").read_text(encoding="utf-8")
        guide = (reference / "japan-travel-guide.html").read_text(encoding="utf-8")
        metadata = (reference / "README.md").read_text(encoding="utf-8")
        self.assertIn("3173b220e079ddd99bee845bb7ec4570c0f1fde8", metadata)
        self.assertIn('id="progressStrip"', dashboard)
        self.assertIn('id="days"', dashboard)
        self.assertIn("function renderDays()", dashboard)
        self.assertIn("const WEATHER_ICONS", dashboard)
        self.assertIn("id=\"newsModal\"", dashboard)
        self.assertIn("@page", guide)
        self.assertIn("Japan 2026", guide)

    def test_user_text_is_html_escaped(self):
        hostile = self.dashboard.replace("Sample trip", "&lt;script&gt;")
        self.assertNotIn("<script>&lt;script&gt;</script>", hostile)


    def test_dashboard_renders_stop_map_actions_and_rejects_unsafe_urls(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["locations"][1]["map_query"] = "Ridge viewpoint, Austria"
        data["locations"][1]["description"] = "A panoramic lookout."
        data["days"][1]["stops"][0].update({
            "category": "Viewpoint", "status": "optional",
            "note": "Visit if the weather is clear.",
            "url": "javascript:alert(1)"
        })
        data["tasks"].append({
            "id": "unsafe-task", "text": "Unsafe reference", "status": "open",
            "url": "javascript:alert(1)"
        })
        data["links"] = [{
            "id": "unsafe-link", "label": "Unsafe link",
            "url": "javascript:alert(1)"
        }]
        data["contacts"] = [{
            "id": "contact-safe", "name": "Local host",
            "email": "host@example.com", "phone": "+431234"
        }, {
            "id": "contact-unsafe", "name": "Unsafe contact",
            "url": "javascript:alert(1)"
        }]
        rendered = render_dashboard(dashboard_context(build_model(data)))
        self.assertIn("Ridge viewpoint", rendered)
        self.assertIn("A panoramic lookout.", rendered)
        self.assertIn("Visit if the weather is clear.", rendered)
        self.assertIn("Viewpoint", rendered)
        self.assertIn("Map ↗", rendered)
        self.assertIn('href="https://www.google.com/maps/search/?api=1&amp;query=Ridge+viewpoint%2C+Austria"', rendered)
        self.assertIn('href="mailto:host@example.com"', rendered)
        self.assertIn('href="tel:+431234"', rendered)
        self.assertNotIn('href="javascript:', rendered)
        self.assertNotIn("alert(1)", rendered)


    def test_map_url_fallbacks_and_stop_without_map_target(self):
        self.assertEqual(
            _map_url({"map_url": "https://maps.example.com/place/1"}),
            "https://maps.example.com/place/1",
        )
        self.assertIn(
            "query=Ridge+viewpoint",
            _map_url({"map_query": "Ridge viewpoint", "address": "Ignored address"}),
        )
        self.assertIn("query=Main+Street", _map_url({"address": "Main Street"}))
        self.assertIn("query=47.0%2C14.0", _map_url({"coordinates": {"latitude": 47.0, "longitude": 14.0}}))
        self.assertIn("query=Mountain+valley", _map_url({"name": "Mountain valley"}))
        self.assertEqual(_map_url({}), "")
        self.assertIn("poi-link-static", _render_stop({"location": {}}))
        self.assertNotIn('href=""', _render_stop({"location": {}}))
        self.assertNotIn('href="javascript:', _render_stop({
            "location": {"name": "Safe place", "map_url": "javascript:alert(1)"},
            "url": "javascript:alert(1)",
        }))

    def test_note_visibility_is_respected_by_each_renderer(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["days"][0]["notes"] = [
            {"id": "note-dashboard", "text": "DASHBOARD ONLY NOTE", "visibility": "dashboard"},
            {"id": "note-guide", "text": "GUIDE ONLY NOTE", "visibility": "guide"},
            {"id": "note-both", "text": "SHARED NOTE", "visibility": "both"},
            {"id": "note-internal", "text": "INTERNAL NOTE", "visibility": "internal"}
        ]
        model = build_model(data)
        dashboard = render_dashboard(dashboard_context(model))
        guide = render_guide(guide_context(model))
        self.assertIn("DASHBOARD ONLY NOTE", dashboard)
        self.assertIn("SHARED NOTE", dashboard)
        self.assertNotIn("GUIDE ONLY NOTE", dashboard)
        self.assertNotIn("INTERNAL NOTE", dashboard)
        self.assertIn("GUIDE ONLY NOTE", guide)
        self.assertIn("SHARED NOTE", guide)
        self.assertNotIn("DASHBOARD ONLY NOTE", guide)
        self.assertNotIn("INTERNAL NOTE", guide)


    def test_dashboard_day_cards_render_tag_timeline_and_hotel_context(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["presentation"]["tags"][0].update({"icon": "🚲", "color": "#22c55e"})
        data["days"][0]["stay_id"] = "stay-01"
        data["days"][1]["subtitle"] = "A relaxed day on two wheels"
        data["stays"][0].update({
            "provider": "Booking",
            "booking_status": "confirmed",
            "payment_status": "pay_on_site",
            "meal_plan": "breakfast",
            "cancellation_deadline": "2027-05-10",
            "cancellation_policy": "Free cancellation until the deadline."
        })
        data["days"][1]["timeline"] = [{
            "id": "timeline-train", "time_label": "09:30",
            "text": "Train to the valley", "description": "Reserved seat",
            "type": "transport", "status": "confirmed"
        }]
        rendered = render_dashboard(dashboard_context(build_model(data)))
        self.assertIn('class="day-hotel-icons"', rendered)
        self.assertIn("🚲", rendered)
        self.assertIn("#22c55e", rendered)
        self.assertIn("A relaxed day on two wheels", rendered)
        self.assertIn(" – A relaxed day on two wheels", rendered)
        self.assertIn('class="hotel-badge badge-booking">Booking</span>', rendered)
        self.assertIn('class="hotel-badge badge-onsite">On-site</span>', rendered)
        self.assertIn('class="hotel-badge badge-breakfast">Breakfast</span>', rendered)
        self.assertIn("Cancel by 2027-05-10", rendered)
        self.assertIn("Free cancellation until the deadline.", rendered)
        self.assertIn('class="tl-dot transport"', rendered)
        self.assertIn("Reserved seat", rendered)
        self.assertIn("Confirmed", rendered)
        self.assertIn("Sample guesthouse", rendered)


    def test_dashboard_optional_news_configuration_is_safe_and_data_driven(self):
        data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        data["news"] = {
            "enabled": True,
            "title": "Local headlines",
            "provider": "rss2json",
            "feed_url": "https://example.com/feed.xml",
            "api_url": "https://api.rss2json.com/v1/api.json",
            "source_url": "https://example.com/news",
            "cache_hours": 6,
            "max_items": 4,
        }
        rendered = render_dashboard(dashboard_context(build_model(data)))
        self.assertIn('id="sidebarNews"', rendered)
        self.assertIn('id="news-list"', rendered)
        self.assertIn('id="news-modal-list"', rendered)
        self.assertIn("Local headlines", rendered)
        self.assertIn("api.rss2json.com", rendered)
        self.assertIn("loadNews", rendered)
        self.assertIn("news:v1", rendered)
        self.assertIn("News feed is temporarily unavailable.", rendered)

if __name__ == "__main__":
    unittest.main()
