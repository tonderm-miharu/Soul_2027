"""Chromium integration tests for generated itinerary and guide outputs."""
import json
import os
from io import BytesIO
from pypdf import PdfReader
import shutil
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
from engine.build import build
from engine.pdf import add_dynamic_toc_page_numbers
from tools.migrate_legacy_trip import migrate
ROOT = Path(__file__).resolve().parents[1]

class BrowserIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.output = Path(cls.temp.name) / "site"
        build(ROOT / "schema" / "master-trip.example.json", cls.output)
        legacy_path = ROOT / "trip.json"
        legacy_bytes = legacy_path.read_bytes()
        canonical, cls.migration_report = migrate(json.loads(legacy_bytes.decode("utf-8")), legacy_bytes, Path("trip.json"))
        canonical_path = Path(cls.temp.name) / "seoul-2027.canonical.json"
        canonical_path.write_text(json.dumps(canonical, ensure_ascii=False), encoding="utf-8")
        cls.seoul_output = cls.output / "seoul"
        cjk_source = os.environ.get("CJK_FONT_SOURCE")
        cjk_license = os.environ.get("CJK_FONT_LICENSE")
        cjk_options = (
            {"cjk_font_source": Path(cjk_source), "cjk_font_license": Path(cjk_license)}
            if cjk_source and cjk_license else {}
        )
        build(canonical_path, cls.seoul_output, **cjk_options)
        news_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        news_data["news"] = {
            "enabled": True, "title": "Local headlines", "provider": "rss2json",
            "feed_url": "https://example.com/feed.xml",
            "api_url": "https://api.rss2json.com/v1/api.json",
            "source_url": "https://example.com/news", "cache_hours": 6, "max_items": 3,
        }
        news_path = Path(cls.temp.name) / "news-trip.json"
        news_path.write_text(json.dumps(news_data, ensure_ascii=False), encoding="utf-8")
        cls.news_output = cls.output / "news"
        build(news_path, cls.news_output)
        weather_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        weather_data["weather"] = {
            "enabled": True, "provider": "open-meteo", "forecast_days": 16, "cache_hours": 24,
            "fallback": {
                "strategy": "seasonal_region_month",
                "defaults": [{
                    "region_id": "guide-arrival", "month": 5,
                    "description": "Mild and partly cloudy", "min_temp_c": 9, "max_temp_c": 18,
                }],
            },
        }
        weather_data["locations"][0]["region_id"] = "guide-arrival"
        weather_data["locations"][0]["coordinates"] = {"latitude": 47.0, "longitude": 14.0}
        weather_data["days"][0]["timeline"] = [
            {"id": "timeline-transport", "time_label": "08:00", "text": "Train to the city", "type": "transport"},
            {"id": "timeline-food", "time_label": "09:00", "text": "Breakfast stop", "type": "food"},
            {"id": "timeline-sight", "time_label": "10:00", "text": "Visit the palace", "type": "sight"},
            {"id": "timeline-work", "time_label": "12:00", "text": "Remote work break", "type": "work"},
            {"id": "timeline-default", "time_label": "13:00", "text": "Uncategorised activity", "type": "other"},
        ]
        weather_data["days"][0]["notes"] = [
            {"id": "weather-warning", "kind": "warning", "text": "Check local conditions before setting out"},
            {"id": "weather-tip", "kind": "tip", "text": "Carry a light layer"},
        ]
        weather_data.setdefault("tasks", []).append({
            "id": "weather-check", "text": "Review the forecast before departure",
            "status": "open", "priority": "medium", "day_id": "day-01",
        })
        weather_data["days"][0]["task_ids"] = list(weather_data["days"][0].get("task_ids", [])) + ["weather-check"]
        weather_path = Path(cls.temp.name) / "weather-trip.json"
        weather_path.write_text(json.dumps(weather_data, ensure_ascii=False), encoding="utf-8")
        cls.weather_output = cls.output / "weather"
        build(weather_path, cls.weather_output)
        future_weather_data = json.loads(json.dumps(weather_data))
        future_start = date.today() + timedelta(days=30)
        future_weather_data["trip"]["start_date"] = future_start.isoformat()
        future_weather_data["trip"]["end_date"] = (future_start + timedelta(days=1)).isoformat()
        for index, future_day in enumerate(future_weather_data["days"]):
            future_day["date"] = (future_start + timedelta(days=index)).isoformat()
        future_weather_data["weather"]["forecast_days"] = 10
        future_weather_data["weather"]["fallback"] = {"strategy": "none", "defaults": []}
        future_weather_path = Path(cls.temp.name) / "future-weather-trip.json"
        future_weather_path.write_text(json.dumps(future_weather_data, ensure_ascii=False), encoding="utf-8")
        cls.future_weather_output = cls.output / "future-weather"
        build(future_weather_path, cls.future_weather_output)
        live_weather_data = json.loads(json.dumps(weather_data))
        live_today = date.today()
        live_weather_data["trip"]["start_date"] = live_today.isoformat()
        live_weather_data["trip"]["end_date"] = (live_today + timedelta(days=1)).isoformat()
        for index, live_day in enumerate(live_weather_data["days"]):
            live_day["date"] = (live_today + timedelta(days=index)).isoformat()
        live_weather_path = Path(cls.temp.name) / "live-weather-trip.json"
        live_weather_path.write_text(json.dumps(live_weather_data, ensure_ascii=False), encoding="utf-8")
        cls.live_weather_output = cls.output / "live-weather"
        build(live_weather_path, cls.live_weather_output)
        stay_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        stay_data["days"][0]["stay_id"] = "stay-01"
        stay_data["stays"][0].update({
            "provider": "Booking",
            "booking_status": "confirmed",
            "payment_status": "pay_on_site",
            "meal_plan": "breakfast",
            "cancellation_deadline": "2027-05-10",
            "cancellation_policy": "Free cancellation until the deadline.",
            "room_notes": "Quiet room overlooking the valley."
        })
        stay_path = Path(cls.temp.name) / "stay-metadata-trip.json"
        stay_path.write_text(json.dumps(stay_data, ensure_ascii=False), encoding="utf-8")
        cls.stay_output = cls.output / "stay-metadata"
        build(stay_path, cls.stay_output)
        visual_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        visual_data["presentation"]["tags"][0]["color"] = "#22c55e"
        visual_data["days"][0]["tag_ids"] = ["bike"]
        visual_path = Path(cls.temp.name) / "day-card-visual-trip.json"
        visual_path.write_text(json.dumps(visual_data, ensure_ascii=False), encoding="utf-8")
        cls.visual_output = cls.output / "day-card-visual"
        build(visual_path, cls.visual_output)
        long_text_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        long_text_data["locations"][0]["name"] = "Historic Riverside District and Central Station"
        long_text_data["days"][0]["title"] = "Explore the old town, riverside quarter and surrounding neighborhoods"
        long_text_data["days"][0]["subtitle"] = "with a late transfer and several flexible stops"
        long_text_path = Path(cls.temp.name) / "day-card-long-text-trip.json"
        long_text_path.write_text(json.dumps(long_text_data, ensure_ascii=False), encoding="utf-8")
        cls.long_text_output = cls.output / "day-card-long-text"
        build(long_text_path, cls.long_text_output)
        task_data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
        task_data["tasks"].extend([
            {"id": "task-open", "text": "Reserve a bicycle", "status": "open", "priority": "urgent", "due_date": "2027-05-14", "category": "Booking"},
            {"id": "task-progress", "text": "Check the rail timetable", "status": "in_progress", "priority": "high", "due_date": "2027-05-15", "category": "Transport"},
            {"id": "task-done", "text": "Book accommodation", "status": "done", "priority": "medium", "due_date": "2027-05-14"},
            {"id": "task-cancelled", "text": "Discarded option", "status": "cancelled", "priority": "low"},
            {"id": "task-undated", "text": "Pack a travel adapter", "status": "open", "priority": "low", "url": "https://example.com/reference"},
        ])
        task_path = Path(cls.temp.name) / "task-overview-trip.json"
        task_path.write_text(json.dumps(task_data, ensure_ascii=False), encoding="utf-8")
        cls.task_output = cls.output / "task-overview"
        build(task_path, cls.task_output)
        reference_dir = ROOT / "engine" / "tests" / "reference" / "japan2026"
        shutil.copyfile(reference_dir / "itinerar.html", cls.output / "japan-reference.html")
        shutil.copyfile(reference_dir / "japan-travel-guide.html", cls.output / "japan-guide-reference.html")
        legacy_dir = cls.output / "legacy"
        legacy_dir.mkdir()
        shutil.copyfile(ROOT / "docs" / "itinerar.html", legacy_dir / "itinerar.html")
        handler = partial(SimpleHTTPRequestHandler, directory=str(cls.output))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.artifacts = Path(os.environ.get("BROWSER_ARTIFACT_DIR", cls.temp.name))
        cls.artifacts.mkdir(parents=True, exist_ok=True)
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)
        cls.temp.cleanup()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1365, "height": 900})
        self.page = self.context.new_page()

    def tearDown(self):
        self.context.close()

    def test_countdown_uses_local_calendar_date_and_trip_end(self):
        cases = (
            ("2027-06-22T00:30:00+09:00", "Starts today"),
            ("2027-06-21T23:30:00+09:00", "1 day to go"),
            ("2027-07-01T00:30:00+09:00", "Trip completed"),
        )
        for fixed_now, expected in cases:
            with self.subTest(fixed_now=fixed_now):
                context = self.browser.new_context(
                    viewport={"width": 1365, "height": 900}, timezone_id="Asia/Tokyo"
                )
                page = context.new_page()
                page.add_init_script(f"""(() => {{
                  const NativeDate = Date;
                  const fixedTime = NativeDate.parse({json.dumps(fixed_now)});
                  class FixedDate extends NativeDate {{
                    constructor(...args) {{ super(...(args.length ? args : [fixedTime])); }}
                    static now() {{ return fixedTime; }}
                  }}
                  window.Date = FixedDate;
                }})();""")
                try:
                    page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
                    self.assertEqual(page.locator("#countdown").inner_text(), expected)
                finally:
                    context.close()

    def test_timezone_clocks_refresh_for_both_configured_zones(self):
        context = self.browser.new_context(viewport={"width": 1365, "height": 900})
        page = context.new_page()
        page.add_init_script("""(() => {
          window.__intervalDelays = [];
          const nativeSetInterval = window.setInterval.bind(window);
          window.setInterval = (callback, delay, ...args) => {
            window.__intervalDelays.push(delay);
            if (delay === 30000) window.__clockUpdateCallback = callback;
            return nativeSetInterval(callback, delay, ...args);
          };
        })();""")
        try:
            page.goto(self.base_url + "/seoul/itinerary.html", wait_until="domcontentloaded")
            page.wait_for_selector(".tz-block[data-timezone]", state="attached")
            page.wait_for_function("typeof window.__clockUpdateCallback === 'function'")
            result = page.evaluate("""() => {
              const NativeDate = Date;
              let fixedTime = NativeDate.parse('2027-06-22T00:00:00Z');
              class FixedDate extends NativeDate {
                constructor(...args) { super(...(args.length ? args : [fixedTime])); }
                static now() { return fixedTime; }
              }
              window.Date = FixedDate;
              const setFixedTime = value => { fixedTime = NativeDate.parse(value); };
              const read = () => Object.fromEntries(
                [...document.querySelectorAll('.tz-block[data-timezone]')].map(el => [
                  el.dataset.timezone,
                  el.querySelector('.tz-time')?.textContent
                ])
              );
              window.__clockUpdateCallback();
              const first = read();
              setFixedTime('2027-06-22T12:00:00Z');
              window.__clockUpdateCallback();
              return {first, second: read(), interval_delays: window.__intervalDelays};
            }""")
            self.assertIn(30000, result["interval_delays"])
            self.assertEqual(result["first"]["Asia/Seoul"], "09:00")
            self.assertEqual(result["first"]["Europe/Vienna"], "02:00")
            self.assertEqual(result["second"]["Asia/Seoul"], "21:00")
            self.assertEqual(result["second"]["Europe/Vienna"], "14:00")
        finally:
            context.close()

    def test_sticky_header_matches_japan_reference_composition(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        shell = self.page.locator("body > .sticky-header")
        self.assertEqual(shell.count(), 1)
        self.assertEqual(shell.locator(":scope > .progress-strip").count(), 1)
        self.assertEqual(shell.locator(":scope > header").count(), 1)
        order = self.page.locator("body > .sticky-header").evaluate(
            "(el) => [...el.children].map(child => child.classList.contains('progress-strip') ? 'progress' : child.tagName.toLowerCase())"
        )
        self.assertEqual(order, ["progress", "header"])
        self.assertTrue(self.page.locator('.filter-btn[data-filter="all"] .filter-text').is_visible())
        self.assertEqual(self.page.locator('.filter-btn[data-filter="all"] .filter-text').inner_text(), "All")
        self.assertEqual(
            shell.evaluate("(el) => getComputedStyle(el).position"),
            "sticky",
        )

    def test_day_card_phase_and_tag_colors_at_responsive_widths(self):
        for width, height, label in (
            (1365, 900, "desktop"),
            (768, 1024, "tablet"),
            (390, 844, "mobile"),
        ):
            self.page.set_viewport_size({"width": width, "height": height})
            self.page.goto(self.base_url + "/day-card-visual/itinerary.html", wait_until="networkidle")
            weekday = self.page.locator("#day-day-01")
            date_box = weekday.locator(".day-num-box")
            self.assertIn(
                "rgb(96, 165, 250)",
                date_box.evaluate("el => getComputedStyle(el).backgroundImage"),
                f"Weekday date box should use its canonical phase color at {width}px",
            )
            self.assertEqual(
                date_box.evaluate("el => getComputedStyle(el).color"),
                "rgb(255, 255, 255)",
            )
            weekday.locator(".day-toggle").click()
            self.page.wait_for_function("""() => {
              const body = document.querySelector("#day-day-01 .day-body");
              const inner = body?.querySelector(".day-body-inner");
              return !!body && !!inner && getComputedStyle(body).opacity === "1" &&
                body.getBoundingClientRect().height > 80 &&
                inner.scrollHeight <= inner.clientHeight + 1;
            }""")
            visible_tag = weekday.locator(".tag-box:visible").first
            self.assertTrue(visible_tag.is_visible(), f"Canonical tag should remain visible at {width}px")
            self.assertEqual(
                visible_tag.locator(".tag-icon").evaluate("el => getComputedStyle(el).stroke"),
                "rgb(34, 197, 94)",
                f"Tag icon should use its canonical color at {width}px",
            )
            weekend = self.page.locator("#day-day-02 .day-num-box")
            self.assertTrue(weekend.evaluate("el => el.classList.contains('weekend')"))
            self.assertNotEqual(
                weekend.evaluate("el => getComputedStyle(el).backgroundImage"),
                date_box.evaluate("el => getComputedStyle(el).backgroundImage"),
                "Weekend date boxes should retain a distinct muted treatment",
            )
            self.page.screenshot(path=str(self.artifacts / f"day-card-hierarchy-{label}.png"), full_page=True)

    def test_day_card_long_location_and_title_do_not_overflow(self):
        for width, height, label in (
            (1365, 900, "desktop"),
            (768, 1024, "tablet"),
            (390, 844, "mobile"),
            (360, 800, "narrow-mobile"),
        ):
            self.page.set_viewport_size({"width": width, "height": height})
            self.page.goto(self.base_url + "/day-card-long-text/itinerary.html", wait_until="networkidle")
            card = self.page.locator("#day-day-01")
            header = card.locator(".day-head")
            info = card.locator(".day-info")
            title = info.locator("h3")
            subtitle = info.locator("p")
            self.assertIn("Historic Riverside District", title.inner_text())
            self.assertIn("surrounding neighborhoods", subtitle.inner_text())
            self.assertIn("flexible stops", subtitle.inner_text())
            geometry = header.evaluate("""el => {
              const rect = selector => {
                const node = el.querySelector(selector);
                if (!node || getComputedStyle(node).display === "none") return null;
                const box = node.getBoundingClientRect();
                return {left: box.left, right: box.right, top: box.top, bottom: box.bottom};
              };
              return {
                date: rect(".day-num-box"),
                info: rect(".day-info"),
                hotel: rect(".day-hotel"),
                expand: rect(".expand-btn"),
                title: el.querySelector(".day-info h3").getBoundingClientRect(),
                subtitle: el.querySelector(".day-info p").getBoundingClientRect(),
                pageWidth: document.documentElement.scrollWidth,
                viewportWidth: window.innerWidth,
                infoScrollWidth: el.querySelector(".day-info").scrollWidth,
                infoClientWidth: el.querySelector(".day-info").clientWidth
              };
            }""")
            self.assertLessEqual(geometry["pageWidth"], geometry["viewportWidth"], f"Page must not overflow at {width}px")
            self.assertLessEqual(geometry["infoScrollWidth"], geometry["infoClientWidth"] + 1, f"Day text must wrap inside its column at {width}px")
            right_neighbor = geometry["hotel"] or geometry["expand"]
            self.assertLessEqual(geometry["info"]["right"], right_neighbor["left"] + 1, f"Day text must not overlap right-hand controls at {width}px")
            self.assertLessEqual(geometry["title"]["right"], geometry["info"]["right"] + 1)
            self.assertLessEqual(geometry["subtitle"]["right"], geometry["info"]["right"] + 1)
            self.page.screenshot(path=str(self.artifacts / f"day-card-long-text-{label}.png"), full_page=True)

    def test_calendar_navigation_search_filter_and_task_state(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.page.locator('[data-open-dialog="calendar-dialog"]').click()
        self.assertTrue(self.page.locator("#calendar-dialog").evaluate("(el) => el.open"))
        self.page.locator('#calendar-dialog [data-day-target="day-01"]').click()
        self.assertFalse(self.page.locator("#calendar-dialog").evaluate("(el) => el.open"))
        self.assertTrue(self.page.locator('#sidebarCalendar [data-day-target="day-01"]').evaluate("el => el.classList.contains('selected')"))
        self.assertEqual(self.page.locator('#sidebarCalendar [data-day-target="day-01"]').get_attribute("aria-current"), "location")
        calendar_phase_color = self.page.locator('#sidebarCalendar [data-day-target="day-01"]').evaluate("el => el.style.getPropertyValue('--day-phase-color')")
        card_phase_color = self.page.locator("#day-day-01").evaluate("el => el.style.getPropertyValue('--day-phase-color')")
        self.assertEqual(calendar_phase_color, card_phase_color)
        self.assertNotEqual(self.page.locator('#sidebarCalendar [data-day-target="day-01"]').evaluate("el => getComputedStyle(el, '::after').backgroundColor"), "rgba(0, 0, 0, 0)")
        self.assertTrue(self.page.locator('#calendar-dialog [data-day-target="day-01"]').evaluate("el => el.classList.contains('selected')"))
        self.assertEqual(self.page.locator("#day-day-01 .day-toggle").get_attribute("aria-expanded"), "true")
        month_grid = self.page.locator("#sidebarCalendar .calendar-month").first
        self.assertEqual(month_grid.locator(".calendar-cell").count(), 31)
        self.assertEqual(month_grid.locator(".calendar-outside").count(), 29)
        self.assertEqual(month_grid.locator(".calendar-outside").first.inner_text(), "1")
        self.assertEqual(month_grid.locator(".calendar-outside").first.locator("a").count(), 0)
        self.assertEqual(month_grid.locator('[data-day-target="day-01"]').count(), 1)
        first_day = self.page.locator("#day-day-01")
        self.assertEqual(first_day.locator(".day-toggle").get_attribute("aria-expanded"), "true")
        self.assertTrue(first_day.evaluate("(el) => el.classList.contains('expanded')"))
        day_body = first_day.locator(".day-body")
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-01 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          if (!body || !inner) return false;
          const bodyHeight = body.getBoundingClientRect().height;
          const innerHeight = inner.getBoundingClientRect().height;
          return bodyHeight > 120 && innerHeight > 80 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""", timeout=10000)
        timeline = first_day.locator(".timeline")
        self.assertTrue(day_body.is_visible())
        self.assertGreater(day_body.evaluate("(el) => el.getBoundingClientRect().height"), 120)
        self.assertLessEqual(day_body.locator(".day-body-inner").evaluate("(el) => el.scrollHeight - el.clientHeight"), 1)
        self.assertTrue(timeline.is_visible())
        self.assertEqual(timeline.locator(".tl-item").count(), 1)
        self.assertTrue(timeline.locator(".tl-dot.default").is_visible())
        self.assertTrue(timeline.locator(".tl-time").is_visible())
        self.assertEqual(timeline.locator(".tl-text").inner_text().strip(), "Arrive and check in")
        category_colors = self.page.evaluate("""() => ["transport", "food", "sight", "work"].map(kind => {
          const marker = document.createElement("span");
          marker.className = "tl-dot " + kind;
          document.body.appendChild(marker);
          const color = getComputedStyle(marker).backgroundColor;
          marker.remove();
          return color;
        })""")
        self.assertEqual(len(set(category_colors)), 4)
        self.page.screenshot(path=str(self.artifacts / "seoul-expanded-timeline.png"), full_page=False)
        self.page.locator("#search").fill("text that cannot match")
        self.assertTrue(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        self.page.locator("#search").fill("")
        self.page.locator('.filter-btn[data-tag="all"]').click()
        self.assertFalse(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        self.page.locator('.view-btn[data-open-dialog="tasks-dialog"]').click()
        self.assertTrue(self.page.locator("#tasks-dialog").evaluate("(el) => el.open"))
        self.page.locator('#tasks-dialog [data-task-id="task-map"]').check()
        self.page.reload(wait_until="networkidle")
        self.assertTrue(self.page.locator('#tasks-dialog [data-task-id="task-map"]').is_checked())
        for view in ("hotels", "transport", "contacts", "links"):
            self.page.locator(f'.view-btn[data-open-dialog="{view}-dialog"]').click()
            self.assertTrue(self.page.locator(f"#{view}-dialog").evaluate("(el) => el.open"))
            self.page.keyboard.press("Escape")
            self.assertFalse(self.page.locator(f"#{view}-dialog").evaluate("(el) => el.open"))

    def test_task_overview_summarizes_status_and_tracks_local_completion(self):
        self.page.goto(self.base_url + "/task-overview/itinerary.html", wait_until="networkidle")
        self.page.locator('.view-btn[data-open-dialog="tasks-dialog"]').click()
        dialog = self.page.locator("#tasks-dialog")
        self.assertTrue(dialog.evaluate("(el) => el.open"))
        summary = dialog.locator(".task-overview-summary")
        self.assertEqual(summary.get_attribute("aria-live"), "polite")
        expected = {"open": "3", "in_progress": "1", "done": "1", "cancelled": "1"}
        for task_status, count in expected.items():
            self.assertEqual(summary.locator(f'[data-task-count="{task_status}"]').inner_text(), count)
        self.assertEqual(dialog.locator(".task-group").count(), 2)
        self.assertEqual(dialog.locator(".task-group h3").all_inner_texts(), ["BY DATE", "NO FIXED DATE"])
        self.assertTrue(dialog.locator('[data-task-id="task-cancelled"]').is_disabled())
        dialog.locator('[data-task-id="task-open"]').check()
        self.assertEqual(summary.locator('[data-task-count="open"]').inner_text(), "2")
        self.assertEqual(summary.locator('[data-task-count="done"]').inner_text(), "2")
        dialog.locator('[data-task-id="task-progress"]').check()
        self.assertEqual(summary.locator('[data-task-count="in_progress"]').inner_text(), "0")
        self.assertEqual(summary.locator('[data-task-count="done"]').inner_text(), "3")
        dialog.locator('[data-task-id="task-done"]').uncheck()
        self.assertEqual(summary.locator('[data-task-count="open"]').inner_text(), "3")
        self.assertEqual(summary.locator('[data-task-count="done"]').inner_text(), "2")
        reference = dialog.locator('[data-task-id="task-undated"]').locator("xpath=..").locator("a")
        self.assertEqual(reference.get_attribute("rel"), "noopener noreferrer")
        self.page.screenshot(path=str(self.artifacts / "task-overview-desktop.png"), full_page=False)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.screenshot(path=str(self.artifacts / "task-overview-mobile.png"), full_page=False)

    def test_interactive_controls_have_accessible_names_and_status_landmarks(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        audit = self.page.evaluate("""() => {
          const visible = el => !!el.getClientRects().length &&
            getComputedStyle(el).visibility !== "hidden" &&
            !el.closest("[hidden]");
          const text = value => (value || "").replace(/\\s+/g, " ").trim();
          const name = el => {
            const labelledby = el.getAttribute("aria-labelledby");
            if (labelledby) {
              const value = labelledby.split(/\\s+/).map(id => text(document.getElementById(id)?.textContent)).filter(Boolean).join(" ");
              if (value) return value;
            }
            const aria = text(el.getAttribute("aria-label"));
            if (aria) return aria;
            if (el.labels?.length) {
              const value = [...el.labels].map(label => text(label.textContent)).filter(Boolean).join(" ");
              if (value) return value;
            }
            return text(el.textContent || el.value);
          };
          const controls = [...document.querySelectorAll("button, input, select, textarea, [role=button]")].filter(visible);
          return {
            unnamed: controls.filter(el => !name(el)).map(el => ({
              tag: el.tagName, type: el.getAttribute("type"), id: el.id,
              className: String(el.className || ""), role: el.getAttribute("role")
            })),
            dialogs: [...document.querySelectorAll("dialog")].map(el => {
              const id = el.getAttribute("aria-labelledby");
              return {id: el.id, labelledby: id, resolves: !!id && !!document.getElementById(id) && !!text(document.getElementById(id).innerText)};
            }),
            status: [...document.querySelectorAll('[role="status"], [aria-live]')].map(el => ({
              role: el.getAttribute("role"), live: el.getAttribute("aria-live"), id: el.id
            })),
            landmarks: {
              main: document.querySelectorAll("main").length,
              navigation: document.querySelectorAll("nav[aria-label]").length,
              itinerary: !!document.querySelector("#days[aria-label]")
            }
          };
        }""")
        self.assertEqual(audit["unnamed"], [], f"Visible interactive controls need accessible names: {audit['unnamed']}")
        self.assertTrue(all(dialog["resolves"] for dialog in audit["dialogs"]), audit["dialogs"])
        self.assertTrue(any(item["role"] == "status" and item["live"] == "polite" and item["id"] == "weather-status" for item in audit["status"]))
        self.assertEqual(audit["landmarks"]["main"], 1)
        self.assertGreaterEqual(audit["landmarks"]["navigation"], 1)
        self.assertTrue(audit["landmarks"]["itinerary"])

    def test_component_text_contrast_in_status_badge_weather_and_news_states(self):
        self.page.goto(self.base_url + "/stay-metadata/itinerary.html", wait_until="networkidle")
        audit = self.page.evaluate("""() => {
          const host = document.createElement("div");
          host.id = "contrast-component-probes";
          host.style.backgroundColor = getComputedStyle(document.body).getPropertyValue("--bg-card").trim();
          host.innerHTML = `
            <span class="hotel-badge badge-paid">Paid</span>
            <span class="hotel-badge badge-onsite">Pay on site</span>
            <span class="hotel-badge badge-breakfast">Breakfast</span>
            <span class="hotel-badge badge-halfboard">Half board</span>
            <span class="hotel-badge badge-cancel">Cancellation</span>
            <span class="hotel-badge badge-trip">Trip provider</span>
            <span class="hotel-badge badge-agoda">Agoda</span>
            <span class="hotel-badge badge-booking">Booking</span>
            <span class="hotel-badge badge-japanican">Japanican</span>
            <span class="hotel-badge badge-ikyu">Ikyu</span>
            <span class="hotel-badge badge-revolut">Revolut</span>
            <span class="hotel-badge badge-hotelweb">Hotel web</span>
            <span class="hotel-badge badge-klook">Klook</span>
            <span class="task-priority priority-high">High</span>
            <span class="task-priority priority-med">Medium</span>
            <span class="task-text done">Completed task</span>
            <span class="task-date today">Today</span>
            <span class="task-date late">Overdue</span>
            <span class="weather-badge weather-live">Live</span>
            <span class="weather-badge weather-avg">Seasonal</span>
            <div class="news-item news-warning">
              <div class="news-item-title">Warning headline</div>
              <div class="news-item-meta">Updated just now</div>
            </div>
            <div class="news-item news-transport">
              <div class="news-item-title">Transport headline</div>
            </div>
            <div class="tag-box"><svg class="tag-icon" viewBox="0 0 24 24"><path d="M3 12h18"/></svg></div>
          `;
          document.body.appendChild(host);
          const parse = value => {
            const match = String(value).match(/rgba?\\(([^)]+)\\)/);
            if (!match) return null;
            const parts = match[1].split(",").map(part => Number.parseFloat(part.trim()));
            return {r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1};
          };
          const blend = (front, back) => {
            const a = front.a + back.a * (1 - front.a);
            if (!a) return {r: 0, g: 0, b: 0, a: 0};
            return {
              r: (front.r * front.a + back.r * back.a * (1 - front.a)) / a,
              g: (front.g * front.a + back.g * back.a * (1 - front.a)) / a,
              b: (front.b * front.a + back.b * back.a * (1 - front.a)) / a,
              a
            };
          };
          const linear = value => {
            const channel = value / 255;
            return channel <= 0.04045 ? channel / 12.92 : Math.pow((channel + 0.055) / 1.055, 2.4);
          };
          const luminance = color => 0.2126 * linear(color.r) + 0.7152 * linear(color.g) + 0.0722 * linear(color.b);
          const ratio = (a, b) => {
            const values = [luminance(a), luminance(b)].sort((x, y) => y - x);
            return (values[0] + 0.05) / (values[1] + 0.05);
          };
          const background = el => {
            const chain = [];
            for (let node = el; node; node = node.parentElement) chain.push(node);
            let result = {r: 255, g: 255, b: 255, a: 1};
            for (const node of chain.reverse()) {
              const color = parse(getComputedStyle(node).backgroundColor);
              if (color && color.a > 0) result = blend(color, result);
            }
            return result;
          };
          const effectiveForeground = (el, property) => {
            const color = parse(getComputedStyle(el)[property]);
            if (!color) return null;
            let opacity = 1;
            for (let node = el; node; node = node.parentElement) opacity *= Number.parseFloat(getComputedStyle(node).opacity || "1");
            color.a *= opacity;
            return blend(color, background(el));
          };
          const selectors = [
            [".badge-paid", "color", 4.5], [".badge-onsite", "color", 4.5],
            [".badge-breakfast", "color", 4.5], [".badge-halfboard", "color", 4.5],
            [".badge-cancel", "color", 4.5], [".badge-trip", "color", 4.5],
            [".badge-agoda", "color", 4.5], [".badge-booking", "color", 4.5],
            [".badge-japanican", "color", 4.5], [".badge-ikyu", "color", 4.5],
            [".badge-revolut", "color", 4.5], [".badge-hotelweb", "color", 4.5],
            [".badge-klook", "color", 4.5], [".priority-high", "color", 4.5],
            [".priority-med", "color", 4.5], [".task-text.done", "color", 4.5],
            [".task-date.today", "color", 4.5], [".task-date.late", "color", 4.5],
            [".weather-live", "color", 4.5], [".weather-avg", "color", 4.5],
            [".news-warning .news-item-title", "color", 4.5],
            [".news-warning .news-item-meta", "color", 4.5],
            [".news-transport .news-item-title", "color", 4.5],
            [".tag-icon", "stroke", 3]
          ];
          const results = selectors.map(([selector, property, minimum]) => {
            const el = host.querySelector(selector);
            const foreground = el && effectiveForeground(el, property);
            const ratioValue = foreground ? ratio(foreground, background(el)) : null;
            return {selector, property, minimum, ratio: ratioValue === null ? null : Number(ratioValue.toFixed(2))};
          });
          host.remove();
          return results;
        }""")
        failures = [item for item in audit if item["ratio"] is None or item["ratio"] < item["minimum"]]
        self.assertEqual(
            failures, [],
            f"Rendered status/badge/weather/news text and tag icon contrast must meet their applicable thresholds: {failures}; measured={audit}",
        )

    def test_landmark_and_primary_content_reading_order(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        audit = self.page.evaluate("""() => {
          const nodes = [
            document.querySelector("nav.progress-strip"),
            document.querySelector("header"),
            document.querySelector("main"),
            document.querySelector("main .sidebar"),
            document.querySelector("main #days"),
            document.querySelector("footer.app-footer")
          ];
          const missing = nodes.map((node, index) => node ? null : index).filter(index => index !== null);
          const inOrder = nodes.every((node, index) =>
            index === 0 || !!(nodes[index - 1].compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING)
          );
          const visible = element => !!element.getClientRects().length &&
            getComputedStyle(element).visibility !== "hidden" &&
            !element.closest("[hidden], dialog:not([open])");
          const headings = [...document.querySelectorAll("h1, h2, h3, h4, h5, h6")].filter(visible);
          return {
            missing,
            inOrder,
            h1Count: document.querySelectorAll("h1").length,
            firstVisibleHeading: headings[0]?.tagName || null,
            mainContainsDayList: !!document.querySelector("main #days[aria-label='Daily itinerary']")
          };
        }""")
        self.assertEqual(audit["missing"], [], f"Primary reading-order landmarks must exist: {audit['missing']}")
        self.assertTrue(audit["inOrder"], "Phase navigation, header, main, sidebar, itinerary and footer must follow a logical DOM reading order")
        self.assertEqual(audit["h1Count"], 1, "The dashboard must expose one primary page heading")
        self.assertEqual(audit["firstVisibleHeading"], "H1", "The page title must be the first visible heading")
        self.assertTrue(audit["mainContainsDayList"], "The daily itinerary must be identified within the main landmark")

    def test_core_theme_text_tokens_meet_wcag_aa_on_base_surfaces(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        audit = self.page.evaluate("""() => {
          const css = getComputedStyle(document.documentElement);
          const read = name => css.getPropertyValue(name).trim();
          const parse = value => {
            const normalized = value.trim();
            const hex = normalized.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
            if (hex) {
              const digits = hex[1].length === 3
                ? hex[1].split("").map(character => character + character).join("")
                : hex[1];
              return [0, 2, 4].map(index => parseInt(digits.slice(index, index + 2), 16));
            }
            const match = normalized.match(/^rgb\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)\\s*\\)$/i);
            return match ? match.slice(1, 4).map(Number) : null;
          };
          const luminance = rgb => {
            const channels = rgb.map(value => {
              const c = value / 255;
              return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
            });
            return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
          };
          const ratio = (foreground, background) => {
            const values = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
            return (values[0] + 0.05) / (values[1] + 0.05);
          };
          const backgrounds = ["--bg", "--bg-card", "--bg-hover"];
          const foregrounds = ["--text", "--text-dim", "--text-muted", "--accent", "--accent-bright"];
          const missing = [];
          const results = [];
          for (const foreground of foregrounds) {
            const fg = parse(read(foreground));
            if (!fg) missing.push(foreground);
            for (const background of backgrounds) {
              const bg = parse(read(background));
              if (!bg) {
                if (!missing.includes(background)) missing.push(background);
                continue;
              }
              if (fg) results.push({foreground, background, ratio: Number(ratio(fg, bg).toFixed(2))});
            }
          }
          return {missing, results};
        }""")
        self.assertEqual(audit["missing"], [], f"Theme tokens must resolve to opaque RGB colors: {audit['missing']}")
        failures = [item for item in audit["results"] if item["ratio"] < 4.5]
        self.assertEqual(failures, [], f"Core theme text tokens must meet WCAG AA 4.5:1 on base surfaces: {failures}")

    def test_keyboard_focus_indicators_meet_non_text_contrast(self):
        self.page.goto(self.base_url + "/weather/itinerary.html", wait_until="networkidle")
        first_day = self.page.locator("#day-day-01")
        targets = [
            ("progress day button", self.page.locator('.progress-strip .day-block[data-day-target="day-01"]')),
            ("day card toggle", first_day.locator(".day-toggle")),
            ("day task checkbox", first_day.locator(".day-task-item input.day-task-checkbox")),
        ]

        def tab_to(target, label, max_tabs=120):
            for _ in range(max_tabs):
                if target.evaluate("(el) => document.activeElement === el"):
                    return
                self.page.keyboard.press("Tab")
            self.fail(f"Could not reach {label} through normal Tab navigation")

        # Start from the document's initial focus position and traverse the real tab order.
        tab_to(targets[0][1], targets[0][0])
        for label, target in targets:
            if not target.evaluate("(el) => document.activeElement === el"):
                tab_to(target, label)
            audit = target.evaluate("""el => {
              const parse = value => {
                const match = String(value).match(/rgba?\\(([^)]+)\\)/);
                if (!match) return null;
                const parts = match[1].split(",").map(part => Number.parseFloat(part.trim()));
                return {r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1};
              };
              const blend = (front, back) => {
                const a = front.a + back.a * (1 - front.a);
                return {
                  r: (front.r * front.a + back.r * back.a * (1 - front.a)) / a,
                  g: (front.g * front.a + back.g * back.a * (1 - front.a)) / a,
                  b: (front.b * front.a + back.b * back.a * (1 - front.a)) / a,
                  a
                };
              };
              const linear = value => {
                const channel = value / 255;
                return channel <= 0.04045 ? channel / 12.92 : Math.pow((channel + 0.055) / 1.055, 2.4);
              };
              const luminance = color => 0.2126 * linear(color.r) + 0.7152 * linear(color.g) + 0.0722 * linear(color.b);
              const contrast = (a, b) => {
                const values = [luminance(a), luminance(b)].sort((x, y) => y - x);
                return (values[0] + 0.05) / (values[1] + 0.05);
              };
              const parentBackground = node => {
                let result = {r: 255, g: 255, b: 255, a: 1};
                const chain = [];
                for (let current = node.parentElement; current; current = current.parentElement) chain.push(current);
                for (const current of chain.reverse()) {
                  const color = parse(getComputedStyle(current).backgroundColor);
                  if (color && color.a > 0) result = blend(color, result);
                }
                return result;
              };
              const style = getComputedStyle(el);
              const foreground = parse(style.outlineColor);
              const background = parentBackground(el);
              return {
                outlineStyle: style.outlineStyle,
                outlineWidth: Number.parseFloat(style.outlineWidth),
                outlineColor: style.outlineColor,
                ratio: foreground ? Number(contrast(foreground, background).toFixed(2)) : null,
                focusVisible: el.matches(":focus-visible")
              };
            }""")
            self.assertTrue(audit["focusVisible"], f"{label} must expose keyboard focus-visible state: {audit}")
            self.assertEqual(audit["outlineStyle"], "solid", f"{label} must use a visible solid focus ring: {audit}")
            self.assertGreaterEqual(audit["outlineWidth"], 2, f"{label} focus ring must be at least 2 CSS px: {audit}")
            self.assertIsNotNone(audit["ratio"], f"{label} focus ring color must be measurable: {audit}")
            self.assertGreaterEqual(audit["ratio"], 3.0, f"{label} focus indicator must reach 3:1 against its adjacent surface: {audit}")

            if label == "day card toggle":
                self.page.keyboard.press("Enter")
            if label == "day task checkbox":
                self.page.locator('.view-btn[data-open-dialog="calendar-dialog"]').click()
                calendar = self.page.locator("#calendar-dialog")
                calendar_day = calendar.locator(".calendar-cell[data-day-target]").first
                tab_to(calendar_day, "calendar day link")
                calendar_audit = calendar_day.evaluate("""el => {
                  const style = getComputedStyle(el);
                  const color = style.outlineColor.match(/rgba?\\(([^)]+)\\)/);
                  const background = getComputedStyle(el.parentElement).backgroundColor.match(/rgba?\\(([^)]+)\\)/);
                  if (!color || !background) return {outlineStyle: style.outlineStyle, outlineWidth: parseFloat(style.outlineWidth), ratio: null, focusVisible: el.matches(":focus-visible")};
                  const parse = value => value.split(",").map(part => Number.parseFloat(part.trim()));
                  const fg = parse(color[1]), bg = parse(background[1]);
                  const linear = value => { const c = value / 255; return c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); };
                  const lum = c => .2126 * linear(c[0]) + .7152 * linear(c[1]) + .0722 * linear(c[2]);
                  const values = [lum(fg), lum(bg)].sort((a,b) => b-a);
                  return {outlineStyle: style.outlineStyle, outlineWidth: parseFloat(style.outlineWidth), ratio: Number(((values[0]+.05)/(values[1]+.05)).toFixed(2)), focusVisible: el.matches(":focus-visible")};
                }""")
                self.assertTrue(calendar_audit["focusVisible"], f"calendar day link must expose keyboard focus-visible state: {calendar_audit}")
                self.assertEqual(calendar_audit["outlineStyle"], "solid", f"calendar day link must use a visible solid focus ring: {calendar_audit}")
                self.assertGreaterEqual(calendar_audit["outlineWidth"], 2, f"calendar day link focus ring must be at least 2 CSS px: {calendar_audit}")
                self.assertGreaterEqual(calendar_audit["ratio"] or 0, 3.0, f"calendar day link focus indicator must reach 3:1: {calendar_audit}")

    def test_progress_strip_and_calendar_are_keyboard_operable(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        first = self.page.locator('.progress-strip .day-block[data-day-target="day-01"]')
        first.focus()
        self.page.keyboard.press("Enter")
        self.page.wait_for_function("document.querySelector('#day-day-01')?.classList.contains('expanded')")
        self.assertEqual(first.get_attribute("aria-current"), "location")
        self.assertEqual(self.page.locator("#day-day-01 .day-toggle").get_attribute("aria-expanded"), "true")

        second = self.page.locator('.progress-strip .day-block[data-day-target="day-02"]')
        second.focus()
        self.page.keyboard.press("Space")
        self.page.wait_for_function("document.querySelector('#day-day-02')?.classList.contains('expanded')")
        self.assertEqual(second.get_attribute("aria-current"), "location")
        self.assertEqual(self.page.locator("#day-day-02 .day-toggle").get_attribute("aria-expanded"), "true")

        calendar_trigger = self.page.locator('.view-btn[data-open-dialog="calendar-dialog"]')
        calendar_trigger.click()
        calendar = self.page.locator("#calendar-dialog")
        self.assertTrue(calendar.evaluate("(el) => el.open"))
        calendar_day = calendar.locator('[data-day-target="day-01"]')
        calendar_day.focus()
        self.page.keyboard.press("Enter")
        self.assertFalse(calendar.evaluate("(el) => el.open"))
        self.assertEqual(calendar_day.get_attribute("aria-current"), "location")
        self.assertTrue(self.page.locator("#day-day-01").evaluate("(el) => el.classList.contains('expanded')"))
        self.assertTrue(calendar_trigger.evaluate("(el) => document.activeElement === el"))

    def test_mobile_menu_and_filter_keyboard_focus_path(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        menu = self.page.locator("#menuBtn")
        menu.focus()
        self.page.keyboard.press("Enter")
        self.assertEqual(menu.get_attribute("aria-expanded"), "true")
        self.assertEqual(self.page.locator("[data-mobile-filter-toggle]").count(), 0)
        news_button = self.page.locator("#menuDropdown .menu-item[data-open-dialog='news-dialog']")
        self.assertEqual(news_button.count(), 1)
        self.assertTrue(news_button.is_visible())
        self.page.keyboard.press("Escape")
        self.assertEqual(menu.get_attribute("aria-expanded"), "false")
        self.assertTrue(menu.evaluate("(el) => document.activeElement === el"))

        search = self.page.locator("#searchHeader")
        search.fill("text that cannot match")
        self.assertTrue(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        search.locator("xpath=..").locator(".search-clear").click()
        self.assertEqual(search.input_value(), "")
        self.assertFalse(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        self.assertTrue(search.locator("xpath=..").locator(".search-clear").get_attribute("aria-label"))

    def test_print_mode_restores_day_state(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        card = self.page.locator(".day-card").first
        toggle = card.locator(".day-toggle")
        toggle.click()
        self.assertEqual(toggle.get_attribute("aria-expanded"), "true")
        self.page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        self.assertTrue(card.evaluate("(el) => el.classList.contains('expanded')"))
        self.page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        self.assertEqual(toggle.get_attribute("aria-expanded"), "true")
        self.assertTrue(card.evaluate("(el) => el.classList.contains('expanded')"))
        self.page.screenshot(path=str(self.artifacts / "dashboard-desktop.png"), full_page=True)

    def test_dialogs_trap_focus_and_restore_visible_invokers(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        dialog_ids = ("overview", "calendar", "tasks", "hotels", "contacts", "transport", "weather", "links")
        for dialog_id in dialog_ids:
            trigger = self.page.locator(f'.view-btn[data-open-dialog="{dialog_id}-dialog"]')
            trigger.click()
            dialog = self.page.locator(f"#{dialog_id}-dialog")
            self.assertTrue(dialog.evaluate("(el) => el.open"), dialog_id)
            focusables = dialog.locator('button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])')
            self.assertGreaterEqual(focusables.count(), 1, dialog_id)
            first = focusables.first
            last = focusables.last
            last.focus()
            self.page.keyboard.press("Tab")
            self.assertTrue(dialog.evaluate("(el) => el.contains(document.activeElement)"), f"Tab escaped {dialog_id}")
            first.focus()
            self.page.keyboard.press("Shift+Tab")
            self.assertTrue(dialog.evaluate("(el) => el.contains(document.activeElement)"), f"Shift+Tab escaped {dialog_id}")
            self.page.mouse.click(2, 2)
            self.assertFalse(dialog.evaluate("(el) => el.open"), f"Backdrop did not dismiss {dialog_id}")
            self.assertTrue(trigger.evaluate("(el) => document.activeElement === el"), f"Focus was not restored for {dialog_id}")

        self.page.set_viewport_size({"width": 390, "height": 844})
        menu_button = self.page.locator("#menuBtn")
        menu_button.click()
        self.page.locator('#menuDropdown [data-open-dialog="news-dialog"]').click()
        news = self.page.locator("#news-dialog")
        self.assertTrue(news.evaluate("(el) => el.open"))
        news_close = news.locator(".dialog-close")
        news_close.focus()
        self.page.keyboard.press("Tab")
        self.assertTrue(news.evaluate("(el) => el.contains(document.activeElement)"))
        self.page.keyboard.press("Escape")
        self.assertFalse(news.evaluate("(el) => el.open"))
        self.page.wait_for_function("document.activeElement === document.getElementById('menuBtn')")
        self.assertTrue(menu_button.evaluate("(el) => document.activeElement === el"))

    def test_published_legacy_mobile_menu_has_news_but_no_trip_filters(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(self.base_url + "/legacy/itinerar.html", wait_until="networkidle")
        self.assertEqual(self.page.locator(".mobile-filter").count(), 0)
        self.assertFalse(self.page.locator('.filter-btn[data-filter="ho"]').is_visible())
        self.assertFalse(self.page.locator('.filter-btn[data-filter="car"]').is_visible())
        self.page.locator("#menuBtn").click()
        news_button = self.page.locator('#menuDropdown .menu-item[data-modal="news"]')
        self.assertTrue(news_button.is_visible())
        news_button.click()
        news_dialog = self.page.locator("#newsModal")
        self.assertTrue(news_dialog.evaluate("(el) => el.classList.contains('visible')"))
        self.assertIn("News is optional", news_dialog.inner_text())
        news_dialog.locator('[data-close="newsModal"]').click()
        self.assertFalse(news_dialog.evaluate("(el) => el.classList.contains('visible')"))
        self.page.set_viewport_size({"width": 1365, "height": 900})
        self.page.reload(wait_until="networkidle")
        self.assertTrue(self.page.locator('.filter-btn[data-filter="ho"]').is_visible())
        self.assertTrue(self.page.locator('.filter-btn[data-filter="car"]').is_visible())

    def test_mobile_layout_and_a4_guide_pdf(self):
        self.page.set_viewport_size({"width": 768, "height": 1024})
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.assertTrue(self.page.locator("#tzMobile").is_visible(), "Tablet header must retain timezone clocks when sidebar is hidden")
        tablet_logo = self.page.locator(".logo").bounding_box()
        tablet_clocks = self.page.locator("#tzMobile").bounding_box()
        tablet_search = self.page.locator(".mobile-search-wrapper").bounding_box()
        self.assertLess(abs(tablet_clocks["y"] - tablet_search["y"]), 12, "Tablet clocks and search should share a header row")
        self.page.screenshot(path=str(self.artifacts / "dashboard-tablet-768.png"), full_page=True)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.assertTrue(self.page.locator("#tzMobile").is_visible())
        self.assertEqual(self.page.locator("#tzMobile [data-timezone]:visible").count(), 1)
        logo_box = self.page.locator(".logo").bounding_box()
        search_box = self.page.locator(".mobile-search-wrapper").bounding_box()
        clocks_box = self.page.locator("#tzMobile").bounding_box()
        actions_box = self.page.locator(".nav-buttons").bounding_box()
        menu_box = self.page.locator("#menuBtn").bounding_box()
        self.assertLess(abs(logo_box["y"] - search_box["y"]), 12, "Logo and search should share the compact first header row")
        self.assertLess(abs(clocks_box["y"] - actions_box["y"]), 20, "Timezone clocks and quick actions should occupy the same compact header row")
        self.assertLess(abs(menu_box["y"] - actions_box["y"]), 12, "The menu button should remain beside the quick actions, not wrap below them")
        self.assertFalse(self.page.locator("#countdown").is_visible(), "The reference mobile shell omits the countdown to preserve room for actions")
        self.assertFalse(self.page.locator(".filter-row").is_visible(), "Tag filters should not displace primary mobile actions")
        self.assertEqual(self.page.locator(".view-row .view-btn:visible").count(), 4)
        self.assertTrue(self.page.locator("#menuBtn").is_visible())
        self.page.screenshot(path=str(self.artifacts / "dashboard-mobile.png"), full_page=True)
        self.page.goto(self.base_url + "/guide.html", wait_until="networkidle")
        pdf = self.page.pdf(format="A4", print_background=True)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 10000)
        self.assertGreaterEqual(pdf.count(b"/Type /Page"), 3)
        pdf = add_dynamic_toc_page_numbers(pdf)
        toc_text = PdfReader(BytesIO(pdf)).pages[1].extract_text()
        self.assertRegex(toc_text, r"The valley\s+4")
        self.assertNotIn("00", toc_text)
        (self.artifacts / "guide-a4.pdf").write_bytes(pdf)

    def test_japan_reference_screenshots_for_visual_comparison(self):
        self.page.route("https://api.open-meteo.com/**", lambda route: route.abort())
        self.page.route("https://**", lambda route: route.continue_() if "fonts.googleapis.com" in route.request.url or "fonts.gstatic.com" in route.request.url else route.abort())
        self.page.goto(self.base_url + "/japan-reference.html", wait_until="networkidle")
        self.page.evaluate("() => document.fonts.ready")
        self.page.screenshot(path=str(self.artifacts / "japan-reference-dashboard-desktop.png"), full_page=False)
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.screenshot(path=str(self.artifacts / "japan-reference-dashboard-mobile.png"), full_page=False)
        self.page.goto(self.base_url + "/japan-guide-reference.html", wait_until="networkidle")
        font_faces = self.page.evaluate("""async () => {
          await document.fonts.ready;
          const expected = ["Inter", "Playfair Display", "Noto Serif JP", "JetBrains Mono"];
          return Object.fromEntries(expected.map(family => [
            family,
            [...document.fonts].some(face => face.family === family && face.status === "loaded")
          ]));
        }""")
        self.assertTrue(all(font_faces.values()), f"Japan reference fonts must load before A4 comparison: {font_faces}")
        reference_pdf = self.page.pdf(format="A4", print_background=True)
        self.assertTrue(reference_pdf.startswith(b"%PDF"))
        reference_page_count = len(PdfReader(BytesIO(reference_pdf)).pages)
        self.assertEqual(reference_page_count, 45, "The fully loaded pinned Japan reference should produce its 45-page A4 layout")
        (self.artifacts / "japan-reference-guide-a4.pdf").write_bytes(reference_pdf)

    def test_stay_metadata_badges_render_in_expanded_day_card(self):
        self.page.goto(self.base_url + "/stay-metadata/itinerary.html", wait_until="networkidle")
        card = self.page.locator("#day-day-01")
        card.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-01 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 80 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""")
        badges = card.locator(".hotel-badges .hotel-badge")
        badge_text = badges.all_text_contents()
        for expected in ("Booking", "Confirmed", "On-site", "Breakfast", "Cancel by 2027-05-10"):
            self.assertIn(expected, badge_text)
        booking_status = card.locator(".hotel-badge.badge-booking-status")
        self.assertEqual(
            booking_status.evaluate("el => getComputedStyle(el).backgroundColor"),
            "rgba(96, 165, 250, 0.16)"
        )
        self.assertIn("Free cancellation until the deadline.", card.inner_text())
        self.assertIn("Quiet room overlooking the valley.", card.inner_text())
        self.page.screenshot(path=str(self.artifacts / "stay-metadata-expanded.png"), full_page=True)
        for width, label in ((768, "tablet"), (390, "mobile")):
            self.page.set_viewport_size({"width": width, "height": 1024 if width == 768 else 844})
            self.page.goto(self.base_url + "/stay-metadata/itinerary.html", wait_until="networkidle")
            responsive_card = self.page.locator("#day-day-01")
            responsive_card.locator(".day-toggle").click()
            self.page.wait_for_function("""() => {
              const body = document.querySelector("#day-day-01 .day-body");
              const inner = body?.querySelector(".day-body-inner");
              return !!body && !!inner && body.getBoundingClientRect().height > 80 &&
                inner.scrollHeight <= inner.clientHeight + 1 &&
                getComputedStyle(body).opacity === "1";
            }""")
            responsive_badges = responsive_card.locator(".hotel-badges .hotel-badge")
            responsive_text = responsive_badges.all_text_contents()
            for expected in ("Booking", "Confirmed", "On-site", "Breakfast", "Cancel by 2027-05-10"):
                self.assertIn(expected, responsive_text)
            responsive_status = responsive_card.locator(".hotel-badge.badge-booking-status")
            self.assertEqual(
                responsive_status.evaluate("el => getComputedStyle(el).backgroundColor"),
                "rgba(96, 165, 250, 0.16)"
            )
            responsive_price = responsive_card.locator(".hotel-card .price")
            self.assertIn("65 EUR", responsive_price.inner_text())
            price_metrics = responsive_price.evaluate("el => ({scrollWidth:el.scrollWidth,clientWidth:el.clientWidth,height:el.getBoundingClientRect().height})")
            self.assertLessEqual(price_metrics["scrollWidth"], price_metrics["clientWidth"] + 1)
            self.assertIn("Free cancellation until the deadline.", responsive_card.inner_text())
            self.page.screenshot(path=str(self.artifacts / f"stay-metadata-expanded-{label}.png"), full_page=True)

    def test_timeline_markers_match_reference_geometry_at_responsive_widths(self):
        expected_colors = {
            "transport": "rgb(167, 139, 250)",
            "food": "rgb(251, 191, 36)",
            "sight": "rgb(52, 211, 153)",
            "work": "rgb(248, 113, 113)",
            "default": "rgb(96, 165, 250)",
        }
        for width, height, label in (
            (1365, 900, "desktop"),
            (768, 1024, "tablet"),
            (390, 844, "mobile"),
        ):
            self.page.set_viewport_size({"width": width, "height": height})
            self.page.goto(self.base_url + "/weather/itinerary.html", wait_until="networkidle")
            card = self.page.locator("#day-day-01")
            card.locator(".day-toggle").click()
            self.page.wait_for_function("""() => {
              const body = document.querySelector("#day-day-01 .day-body");
              const inner = body?.querySelector(".day-body-inner");
              return !!body && !!inner && body.getBoundingClientRect().height > 80 &&
                inner.scrollHeight <= inner.clientHeight + 1 &&
                getComputedStyle(body).opacity === "1";
            }""")
            timeline = card.locator(".timeline")
            self.assertEqual(timeline.locator(".tl-item").count(), 5)
            line = timeline.evaluate("el => { const s = getComputedStyle(el, '::before'); return {width:s.width,left:s.left}; }")
            self.assertEqual(line, {"width": "2px", "left": "4px"})
            expected_dot_size = "10px" if width > 900 else "12px"
            expected_dot_left = "-20px" if width > 900 else "-22px"
            expected_dot_top = "4px" if width > 900 else "3px"
            for kind, color in expected_colors.items():
                dot = timeline.locator(f".tl-dot.{kind}")
                self.assertTrue(dot.is_visible(), kind)
                styles = dot.evaluate("""el => {
                  const s = getComputedStyle(el);
                  return {width:s.width,height:s.height,left:s.left,top:s.top,background:s.backgroundColor};
                }""")
                self.assertEqual(styles, {
                    "width": expected_dot_size,
                    "height": expected_dot_size,
                    "left": expected_dot_left,
                    "top": expected_dot_top,
                    "background": color,
                }, f"Timeline marker style mismatch for {kind} at {width}px")
            items = timeline.locator(".tl-item")
            self.assertEqual(items.first.evaluate("el => getComputedStyle(el).paddingBottom"), "10px")
            self.assertEqual(items.last.evaluate("el => getComputedStyle(el).paddingBottom"), "0px")
            self.page.screenshot(path=str(self.artifacts / f"timeline-markers-{label}.png"), full_page=True)

    def test_seasonal_weather_fallback_updates_inline_and_dialog(self):
        self.page.goto(self.base_url + "/weather/itinerary.html", wait_until="networkidle")
        first_day = self.page.locator("#day-day-01")
        inline = first_day.locator("#weather-inline-day-01")
        self.assertTrue(inline.is_visible())
        self.assertIn("18°C", inline.inner_text())
        first_day.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-01 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 150 &&
            inner.getBoundingClientRect().height > 100 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""", timeout=10000)
        detail = first_day.locator("#weather-detail-day-01")
        self.assertTrue(detail.is_visible())
        self.assertIn("9–18°C", detail.inner_text())
        self.assertIn("seasonal average", detail.inner_text())
        timeline = first_day.locator(".timeline")
        for kind in ("transport", "food", "sight", "work", "default"):
            self.assertTrue(timeline.locator(f".tl-dot.{kind}").is_visible(), kind)
        notes = first_day.locator(".notes-content .note-item")
        self.assertEqual(notes.count(), 2)
        self.assertTrue(notes.nth(0).locator(".note-marker .text-icon-warning").is_visible())
        self.assertTrue(notes.nth(1).locator(".note-marker .text-icon-highlight").is_visible())
        day_task = first_day.locator(".day-task-item")
        self.assertEqual(day_task.count(), 1)
        task_checkbox = day_task.locator("input.day-task-checkbox")
        self.assertFalse(task_checkbox.is_checked())
        task_checkbox.check()
        self.assertTrue(task_checkbox.is_checked())
        self.assertEqual(day_task.locator(".task-text").evaluate("(el) => getComputedStyle(el).textDecorationLine"), "line-through")
        self.page.screenshot(path=str(self.artifacts / "weather-notes-tasks.png"), full_page=True)
        self.page.reload(wait_until="networkidle")
        reloaded_day = self.page.locator("#day-day-01")
        reloaded_day.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-01 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 150 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""")
        reloaded_task = reloaded_day.locator(".day-task-item input.day-task-checkbox")
        self.assertTrue(reloaded_task.is_checked(), "Day-task completion should persist across a full page reload")
        self.assertEqual(reloaded_day.locator(".notes-content .note-item").count(), 2)
        self.assertEqual(
            reloaded_day.locator(".day-task-item .task-text").evaluate("(el) => getComputedStyle(el).textDecorationLine"),
            "line-through",
        )
        self.page.screenshot(path=str(self.artifacts / "weather-notes-tasks-reloaded.png"), full_page=True)
        self.page.locator('.view-btn[data-open-dialog="weather-dialog"]').click()
        self.assertTrue(self.page.locator("#weather-dialog").evaluate("(el) => el.open"))
        card = self.page.locator("#weather-grid .weather-card").first
        self.assertIn("2027-05-14", card.inner_text())
        self.assertIn("9–18°C", card.inner_text())
        self.assertIn("Mild and partly cloudy", card.inner_text())
        self.assertIn("Seasonal reference", card.inner_text())
        self.page.screenshot(path=str(self.artifacts / "weather-seasonal-fallback.png"), full_page=True)

    def test_future_weather_without_fallback_explains_forecast_window(self):
        self.page.goto(self.base_url + "/future-weather/itinerary.html", wait_until="networkidle")
        self.page.locator('.view-btn[data-open-dialog="weather-dialog"]').click()
        card = self.page.locator("#weather-grid .weather-card").first
        self.assertIn("Forecast not yet available for this date.", card.inner_text())
        self.assertNotIn("No weather data configured", card.inner_text())
        self.assertIn("No days with coordinates fall within the 10-day forecast window.", self.page.locator("#weather-status").inner_text())


    def test_live_weather_refresh_updates_inline_detail_and_dialog(self):
        today = date.today()
        tomorrow = today + timedelta(days=1)
        payload = {
            "daily": {
                "time": [today.isoformat(), tomorrow.isoformat()],
                "temperature_2m_min": [11, 12],
                "temperature_2m_max": [22, 24],
                "weather_code": [0, 61],
            },
        }
        requests = []
        def handle(route):
            requests.append(route.request.url)
            route.fulfill(status=200, content_type="application/json", body=json.dumps(payload))
        self.page.route("https://api.open-meteo.com/v1/forecast**", handle)
        self.page.goto(self.base_url + "/live-weather/itinerary.html", wait_until="networkidle")
        self.page.wait_for_function("""() => {
          const status = document.querySelector("#weather-status");
          return status && status.textContent.includes("Forecast updated");
        }""")
        self.assertEqual(len(requests), 1)
        first_day = self.page.locator("#day-day-01")
        self.assertIn("22°C", first_day.locator("#weather-inline-day-01").inner_text())
        first_day.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-01 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 150 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""", timeout=10000)
        detail = first_day.locator("#weather-detail-day-01")
        self.assertIn("11–22°C", detail.inner_text())
        self.assertIn("live forecast", detail.inner_text())
        self.page.locator('.view-btn[data-open-dialog="weather-dialog"]').click()
        card = self.page.locator("#weather-grid .weather-card").first
        self.assertIn("11–22°C", card.inner_text())
        self.assertIn("Live forecast", card.inner_text())
        self.page.screenshot(path=str(self.artifacts / "weather-live-forecast.png"), full_page=True)

    def test_news_empty_state_is_explained_in_sidebar_and_dialog(self):
        response = {"status": "ok", "items": []}
        self.page.route(
            "https://api.rss2json.com/**",
            lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(response)),
        )
        self.page.goto(self.base_url + "/news/itinerary.html", wait_until="networkidle")
        empty_text = "No recent headlines are available."
        self.assertIn(empty_text, self.page.locator("#news-list").inner_text())
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.locator("#menuBtn").click()
        self.page.locator('#menuDropdown [data-open-dialog="news-dialog"]').click()
        self.assertIn(empty_text, self.page.locator("#news-modal-list").inner_text())
        source_link = self.page.locator('#news-dialog a').filter(has_text="Open news source")
        self.assertEqual(source_link.count(), 1)
        link_style = source_link.evaluate("(el) => ({color:getComputedStyle(el).color, decoration:getComputedStyle(el).textDecorationLine})")
        self.assertNotEqual(link_style["color"], "rgb(0, 0, 238)")
        self.assertEqual(link_style["decoration"], "none")
        self.page.screenshot(path=str(self.artifacts / "news-empty-state.png"), full_page=True)

    def test_news_provider_error_has_recoverable_state(self):
        self.page.route(
            "https://api.rss2json.com/**",
            lambda route: route.fulfill(status=503, content_type="application/json", body='{"status":"error"}'),
        )
        self.page.goto(self.base_url + "/news/itinerary.html", wait_until="networkidle")
        error_text = "News feed is temporarily unavailable."
        self.assertIn(error_text, self.page.locator("#news-list").inner_text())
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.locator("#menuBtn").click()
        self.page.locator('#menuDropdown [data-open-dialog="news-dialog"]').click()
        self.assertIn(error_text, self.page.locator("#news-modal-list").inner_text())
        self.page.screenshot(path=str(self.artifacts / "news-error-state.png"), full_page=True)

    def test_news_stale_cache_is_used_when_provider_fails(self):
        requests = []
        self.page.add_init_script("""
          localStorage.setItem("trip:sample-trip:news:v1", JSON.stringify({
            saved_at: Date.now() - 7 * 60 * 60 * 1000,
            items: [{
              title: "Cached transit advisory",
              link: "https://example.com/cached",
              pubDate: "2027-06-22",
              description: "Previously fetched service update"
            }]
          }));
        """)
        def handle(route):
            requests.append(route.request.url)
            route.fulfill(status=503, content_type="application/json", body='{"status":"error"}')
        self.page.route("https://api.rss2json.com/**", handle)
        self.page.goto(self.base_url + "/news/itinerary.html", wait_until="networkidle")
        self.assertIsNotNone(self.page.evaluate("localStorage.getItem('trip:sample-trip:news:v1')"))
        self.assertEqual(len(requests), 1)
        self.assertIn("Cached transit advisory", self.page.locator("#news-list").inner_text())
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.locator("#menuBtn").click()
        self.page.locator('#menuDropdown [data-open-dialog="news-dialog"]').click()
        self.assertIn("Cached transit advisory", self.page.locator("#news-modal-list").inner_text())
        self.page.screenshot(path=str(self.artifacts / "news-stale-cache.png"), full_page=True)

    def test_optional_news_feed_loads_and_uses_local_cache(self):
        requests = []
        response = {
            "status": "ok",
            "items": [
                {"title": "Seoul transit update", "link": "https://example.com/news/1",
                 "pubDate": "2027-06-22", "description": "<p>Line 2 service update</p>"},
                {"title": "Museum opening hours", "link": "https://example.com/news/2",
                 "pubDate": "2027-06-23", "description": "Extended evening hours"},
            ],
        }
        def handle(route):
            requests.append(route.request.url)
            route.fulfill(status=200, content_type="application/json", body=json.dumps(response))
        self.page.route("https://api.rss2json.com/**", handle)
        self.page.goto(self.base_url + "/news/itinerary.html", wait_until="networkidle")
        self.page.wait_for_selector("#news-list .news-item")
        self.assertEqual(self.page.locator("#news-list .news-item").count(), 2)
        self.assertIn("Seoul transit update", self.page.locator("#news-list").inner_text())
        self.assertEqual(self.page.locator("#news-list .news-item a").first.get_attribute("href"), "https://example.com/news/1")
        self.page.evaluate("document.getElementById('news-dialog').showModal()")
        self.assertIn("Museum opening hours", self.page.locator("#news-modal-list").inner_text())
        self.page.reload(wait_until="networkidle")
        self.assertEqual(len(requests), 1, "Fresh RSS cache should prevent a second provider request")

    def test_migrated_seoul_candidate_dashboard_and_guide(self):
        self.assertEqual(self.migration_report["day_count"], 9)
        self.assertEqual(self.migration_report["phase_count"], 4)
        if os.environ.get("CJK_FONT_SOURCE"):
            seoul_manifest = json.loads((self.seoul_output / "build-manifest.json").read_text(encoding="utf-8"))
            self.assertIn("assets/fonts/noto-serif-jp-subset.woff2", seoul_manifest["outputs"])
            self.assertIn("assets/fonts/noto-serif-kr-subset.woff2", seoul_manifest["outputs"])
        self.page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
        seoul_month = self.page.locator("#sidebarCalendar .calendar-month").first
        self.assertEqual(seoul_month.locator(".calendar-cell").count(), 30)
        self.assertEqual(seoul_month.locator(".calendar-outside").count(), 21)
        self.assertEqual(self.page.locator(".day-card").count(), 9)
        first_day_card = self.page.locator(".day-card").first
        phase_color = self.page.locator(".progress-phase").first.evaluate("el => getComputedStyle(el).getPropertyValue('--phase-color').trim()")
        self.assertEqual(first_day_card.evaluate("el => el.style.getPropertyValue('--day-phase-color')"), phase_color)
        self.assertEqual(first_day_card.locator(".day-num-box").evaluate("el => getComputedStyle(el).backgroundColor"), self.page.evaluate("(color) => { const el = document.createElement('div'); el.style.color = color; document.body.append(el); const value = getComputedStyle(el).color; el.remove(); return value; }", phase_color))
        self.assertIn("approx. 150 000 KRW / night", self.page.content())
        self.assertIn("Breakfast", self.page.content())
        labels = self.page.locator(".progress-phase .phase-label")
        self.assertEqual(labels.count(), 4)
        self.assertIn("Arrival", labels.all_text_contents())
        self.assertIn("Palaces", labels.all_text_contents())
        self.assertTrue(labels.first.is_visible())
        day_blocks = self.page.locator(".progress-phase .day-block")
        self.assertEqual(self.page.locator(".progress-strip > .progress-phases > .progress-phase").count(), 4)
        self.assertEqual(self.page.locator(".progress-strip > .progress-phases > .progress-phases").count(), 0)
        self.assertEqual(day_blocks.count(), 9)
        self.assertTrue(day_blocks.first.is_visible())
        self.assertEqual(day_blocks.first.evaluate("el => getComputedStyle(el.parentElement).flexDirection"), "row")
        self.assertTrue(day_blocks.first.get_attribute("aria-label").startswith("Day 1:"))
        first_target = day_blocks.first.get_attribute("data-day-target")
        day_blocks.first.click()
        first_card = self.page.locator(f"#day-{first_target}")
        self.assertTrue(first_card.evaluate("(el) => el.classList.contains('expanded')"))
        first_card.locator(".day-toggle").click()
        self.assertFalse(first_card.evaluate("(el) => el.classList.contains('expanded')"))
        self.page.wait_for_function(
            "(selector) => { const el = document.querySelector(selector); return el && getComputedStyle(el).opacity === '0' && el.getBoundingClientRect().height <= 2; }",
            arg=f"#day-{first_target} .day-body",
        )
        hotel_day = self.page.locator('.day-block[data-day-target="day-02"]')
        hotel_day.click()
        hotel_card = self.page.locator("#day-day-02")
        self.assertIn("Fictional — replace with your booking", hotel_card.inner_text())
        poi_entries = hotel_card.locator(".poi-entry")
        self.assertEqual(poi_entries.count(), 3)
        first_poi_link = poi_entries.first.locator("a.poi-link")
        self.assertIn("Incheon International Airport", first_poi_link.inner_text())
        self.assertIn("google.com/maps/search/?api=1", first_poi_link.get_attribute("href"))
        self.assertIn("37.4602%2C126.4407", first_poi_link.get_attribute("href"))
        self.assertEqual(first_poi_link.get_attribute("aria-label"), "Open Incheon International Airport in map")
        self.assertEqual(first_poi_link.get_attribute("target"), "_blank")
        self.assertIn("noopener", first_poi_link.get_attribute("rel"))
        self.assertIn("Stay awake until evening", hotel_card.locator(".notes-content").inner_text())
        if not hotel_card.evaluate("(el) => el.classList.contains('expanded')"):
            hotel_card.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-02 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 120 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""")
        self.page.screenshot(path=str(self.artifacts / "seoul-expanded-poi-notes.png"), full_page=True)
        for width, height, label in ((768, 1024, "tablet"), (390, 844, "mobile")):
            self.page.set_viewport_size({"width": width, "height": height})
            self.page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
            responsive_card = self.page.locator("#day-day-02")
            responsive_card.locator(".day-toggle").click()
            self.page.wait_for_function("""() => {
              const body = document.querySelector("#day-day-02 .day-body");
              const inner = body?.querySelector(".day-body-inner");
              return !!body && !!inner && body.getBoundingClientRect().height > 120 &&
                inner.scrollHeight <= inner.clientHeight + 1 &&
                getComputedStyle(body).opacity === "1";
            }""")
            responsive_entries = responsive_card.locator(".poi-entry")
            self.assertEqual(responsive_entries.count(), 3)
            for entry in responsive_entries.all():
                map_link = entry.locator("a.poi-link")
                self.assertTrue(map_link.is_visible())
                self.assertTrue(map_link.locator("svg.poi-icon path").is_visible())
                self.assertTrue(entry.locator(".poi-meta").is_visible())
                self.assertEqual(entry.evaluate("el => getComputedStyle(el).flexDirection"), "column")
            if width == 390:
                long_price = responsive_card.locator(".hotel-card .price")
                self.assertIn("approx. 150 000 KRW / night", long_price.inner_text())
                price_metrics = long_price.evaluate("el => ({scrollWidth:el.scrollWidth,clientWidth:el.clientWidth,height:el.getBoundingClientRect().height})")
                self.assertLessEqual(price_metrics["scrollWidth"], price_metrics["clientWidth"] + 1)
                self.assertLessEqual(
                    self.page.evaluate("document.documentElement.scrollWidth"),
                    width,
                    "Long accommodation prices must wrap without mobile page overflow",
                )
            self.assertLessEqual(
                self.page.evaluate("document.documentElement.scrollWidth"),
                width,
                f"POI links must not cause horizontal overflow at {width}px",
            )
            self.page.screenshot(path=str(self.artifacts / f"seoul-poi-{label}.png"), full_page=True)
        self.page.set_viewport_size({"width": 1365, "height": 900})
        self.page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
        hotel_card = self.page.locator("#day-day-02")
        hotel_card.locator(".day-toggle").click()
        self.page.wait_for_function("""() => {
          const body = document.querySelector("#day-day-02 .day-body");
          const inner = body?.querySelector(".day-body-inner");
          return !!body && !!inner && body.getBoundingClientRect().height > 120 &&
            inner.scrollHeight <= inner.clientHeight + 1 &&
            getComputedStyle(body).opacity === "1";
        }""")
        hotel_card.locator(".day-toggle").click()
        self.page.wait_for_function(
            "(selector) => { const el = document.querySelector(selector); return el && getComputedStyle(el).opacity === '0' && el.getBoundingClientRect().height <= 2; }",
            arg="#day-day-02 .day-body",
        )
        self.page.screenshot(path=str(self.artifacts / "seoul-dashboard-desktop.png"), full_page=True)
        self.page.locator('.view-btn[data-open-dialog="overview-dialog"]').click()
        overview = self.page.locator("#overview-dialog")
        self.assertTrue(overview.evaluate("(el) => el.open"))
        overview_phases = overview.locator(".overview-phase")
        self.assertEqual(overview_phases.count(), 4)
        self.assertIn("Arrival", overview_phases.first.locator(".phase-name").inner_text())
        self.assertIn("22.–23.06.", overview_phases.first.locator(".phase-dates").inner_text())
        self.assertIn("Myeongdong", overview_phases.first.locator(".phase-places").inner_text())
        overview_stays = overview.locator(".overview-stay")
        self.assertEqual(overview_stays.count(), 1)
        stay_summary = overview_stays.first.inner_text()
        self.assertIn("Sample hotel Myeongdong", stay_summary)
        self.assertIn("Not recorded", stay_summary)
        self.assertIn("150,000 KRW", stay_summary)
        self.assertNotIn("Unknown", stay_summary)
        self.assertIn("22–30 Jun 2027", overview.inner_text())
        self.assertEqual(
            overview_phases.first.evaluate("(el) => el.style.getPropertyValue('--phase-color')"),
            self.page.locator(".progress-phase").first.evaluate("(el) => getComputedStyle(el).getPropertyValue('--phase-color').trim()")
        )
        self.page.screenshot(path=str(self.artifacts / "seoul-trip-overview.png"), full_page=True)
        self.page.keyboard.press("Escape")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assertEqual(self.page.locator(".filter-row .filter-btn[data-tag]").count(), 6)
        self.assertFalse(self.page.locator(".filter-row").is_visible())
        self.assertEqual(self.page.locator("[data-mobile-filter-toggle]").count(), 0)
        self.page.locator("#menuBtn").click()
        self.assertTrue(self.page.locator("#menuDropdown .menu-item[data-open-dialog='news-dialog']").is_visible())
        self.page.keyboard.press("Escape")
        self.page.evaluate("window.scrollTo(0, 0)")
        self.page.screenshot(path=str(self.artifacts / "seoul-dashboard-mobile.png"), full_page=True)
        self.page.set_viewport_size({"width": 1365, "height": 900})
        contacts_button = self.page.locator('.view-btn[data-open-dialog="contacts-dialog"]')
        contacts_button.click()
        self.assertTrue(self.page.locator("#contacts-dialog").evaluate("(el) => el.open"))
        self.page.keyboard.press("Escape")
        self.assertTrue(contacts_button.evaluate("(el) => document.activeElement === el"))

        def capture_data_dialogs(viewport_label):
            for dialog_id in ("hotels-dialog", "transport-dialog", "contacts-dialog", "links-dialog"):
                if viewport_label == "mobile" and dialog_id in ("transport-dialog", "contacts-dialog"):
                    self.page.locator("#menuBtn").click()
                    trigger = self.page.locator(f'#menuDropdown [data-open-dialog="{dialog_id}"]')
                else:
                    trigger = self.page.locator(f'.view-btn[data-open-dialog="{dialog_id}"]').first
                trigger.click()
                dialog = self.page.locator(f"#{dialog_id}")
                self.assertTrue(dialog.evaluate("(el) => el.open"), dialog_id)
                if dialog_id == "hotels-dialog":
                    self.assertEqual(
                        dialog.locator(".data-section h3").all_text_contents(),
                        ["Accommodation records", "Booked stays"],
                    )
                if dialog_id == "links-dialog":
                    links = dialog.locator(".link-row")
                    self.assertGreater(links.count(), 0)
                    for link_index in range(links.count()):
                        link = links.nth(link_index)
                        self.assertEqual(link.get_attribute("target"), "_blank")
                        self.assertIn("noopener", link.get_attribute("rel") or "")
                        self.assertEqual(
                            link.locator(".external-link-indicator").get_attribute("aria-hidden"),
                            "true",
                        )
                if dialog_id == "transport-dialog":
                    self.assertTrue(all(
                        "→" in title
                        for title in dialog.locator(".data-row strong").all_text_contents()
                    ))
                    self.assertNotIn(
                        "→",
                        [value.strip() for value in dialog.locator(".data-row > span").all_inner_texts()],
                    )
                self.page.screenshot(
                    path=str(self.artifacts / f"seoul-{dialog_id}-{viewport_label}.png"),
                    full_page=False,
                )
                dialog.locator(".dialog-close").click()
                self.assertFalse(dialog.evaluate("(el) => el.open"), dialog_id)

        capture_data_dialogs("desktop")
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.evaluate("window.scrollTo(0, 0)")
        capture_data_dialogs("mobile")
        self.page.set_viewport_size({"width": 1365, "height": 900})
        self.page.locator("#search").fill("DMZ")
        self.assertEqual(self.page.locator("#searchHeader").input_value(), "DMZ")
        self.page.locator("#search").fill("")
        for width in (400, 500, 600, 700, 768, 900, 901, 1365):
            self.page.set_viewport_size({"width": width, "height": 900})
            actual_width = self.page.evaluate("document.documentElement.scrollWidth")
            offenders = self.page.evaluate("""() => Array.from(document.querySelectorAll('body *')).map(el => {
              const r = el.getBoundingClientRect();
              return {tag: el.tagName, id: el.id, className: String(el.className || ''), left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width)};
            }).filter(x => x.right > innerWidth + 1 && x.width > 0).sort((a,b) => b.right-a.right).slice(0, 10)""")
            self.assertLessEqual(actual_width, width, msg=f"Horizontal overflow at {width}px: {actual_width}px; {json.dumps(offenders)}")
            if width == 768:
                header_rects = self.page.evaluate("""() => ['.logo', '.mobile-search-wrapper', '.countdown'].map(selector => {
                  const r = document.querySelector(selector).getBoundingClientRect();
                  return {selector, left: r.left, right: r.right, top: r.top, bottom: r.bottom};
                })""")
                for i, first in enumerate(header_rects):
                    for second in header_rects[i + 1:]:
                        overlaps = first["left"] < second["right"] and first["right"] > second["left"] and first["top"] < second["bottom"] and first["bottom"] > second["top"]
                        self.assertFalse(overlaps, msg=f"Tablet header overlap: {first} / {second}")
            if width in (768, 901):
                first_card = self.page.locator(".day-card").first
                self.assertEqual(first_card.locator(".day-head").evaluate("el => getComputedStyle(el).display"), "grid")
                self.assertLessEqual(first_card.locator(".day-hotel").evaluate("el => el.getBoundingClientRect().width"), 171)
                # The first day may be a flight/arrival day with no accommodation.
                hotel_name = self.page.locator(".day-card .hotel-name").first
                self.assertGreater(self.page.locator(".day-card .hotel-name").count(), 0)
                self.assertEqual(hotel_name.get_attribute("title"), hotel_name.inner_text())
                self.page.screenshot(path=str(self.artifacts / f"seoul-dashboard-{width}.png"), full_page=True)
        self.page.set_viewport_size({"width": 390, "height": 844})
        first_card = self.page.locator(".day-card").first
        self.assertEqual(first_card.locator(".day-head").evaluate("el => getComputedStyle(el).display"), "flex")
        self.assertFalse(first_card.locator(".day-hotel").is_visible())
        first_toggle = self.page.locator(".day-card .day-toggle").first
        first_toggle.focus()
        self.page.keyboard.press("Space")
        self.assertEqual(first_toggle.get_attribute("aria-expanded"), "true")
        self.page.keyboard.press("Enter")
        self.assertEqual(first_toggle.get_attribute("aria-expanded"), "false")
        self.assertTrue(self.page.locator("#news-dialog").get_attribute("aria-labelledby"))
        self.assertTrue(self.page.locator("#weather-dialog").get_attribute("aria-labelledby"))
        overflow = self.page.evaluate("""() => Array.from(document.querySelectorAll('body *')).map(el => {
          const r = el.getBoundingClientRect();
          const s = getComputedStyle(el);
          return {tag: el.tagName, id: el.id, className: String(el.className || ''), right: Math.round(r.right), left: Math.round(r.left), width: Math.round(r.width), scrollWidth: el.scrollWidth, overflowX: s.overflowX};
        }).filter(x => x.right > innerWidth + 1 && x.width > 0).sort((a,b) => b.right-a.right).slice(0, 20)""")
        (self.artifacts / "seoul-mobile-overflow.json").write_text(json.dumps({
            "document_width": self.page.evaluate("document.documentElement.scrollWidth"),
            "viewport_width": self.page.evaluate("window.innerWidth"),
            "offenders": overflow,
        }, indent=2), encoding="utf-8")
        self.assertLessEqual(
            self.page.evaluate("document.documentElement.scrollWidth"),
            self.page.evaluate("window.innerWidth"),
            msg=json.dumps(overflow, ensure_ascii=False),
        )
        self.page.goto(self.base_url + "/seoul/guide.html", wait_until="networkidle")
        self.assertEqual(self.page.locator(".cover-kanji").inner_text(), "서울")
        self.assertEqual(self.page.locator(".overview-phase .dates").first.inner_text(), "Jun 22–23")
        self.assertNotIn("2027-06-22 – 2027-06-23", self.page.locator(".overview-page").inner_text())
        self.assertEqual(
            self.page.locator(".day-card .day-hotel .price").first.inner_text(),
            "approx. 150 000 KRW / night",
        )
        self.assertNotIn("'amount':", "\n".join(self.page.locator(".region-page").all_inner_texts()))
        long_time_label = self.page.locator(".timeline-item-long-time .time").first
        self.assertGreater(long_time_label.evaluate("el => el.getBoundingClientRect().width"), 60)
        self.page.screenshot(path=str(self.artifacts / "seoul-guide-timezone-label.png"), full_page=True)
        pdf = self.page.pdf(format="A4", print_background=True)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(pdf.count(b"/Type /Page"), 5)
        pdf = add_dynamic_toc_page_numbers(pdf)
        toc_text = PdfReader(BytesIO(pdf)).pages[1].extract_text()
        for page_number in (4, 5, 6, 7, 9, 11):
            self.assertRegex(toc_text, rf"(?m)^{page_number}$")
        self.assertNotIn("00", toc_text)
        (self.artifacts / "seoul-guide-a4.pdf").write_bytes(pdf)

    def test_guide_cover_dates_use_editorial_month_format(self):
        self.page.goto(self.base_url + "/guide.html", wait_until="networkidle")
        self.assertEqual(self.page.locator(".cover-dates").inner_text(), "May 14–15, 2027")
        self.page.goto(self.base_url + "/seoul/guide.html", wait_until="networkidle")
        self.assertEqual(self.page.locator(".cover-dates").inner_text(), "June 22–30, 2027")

    def test_service_worker_precache_and_offline_navigation(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller", timeout=10000)
        self.page.reload(wait_until="networkidle")
        self.page.evaluate("() => document.fonts.ready")
        self.assertTrue(self.page.evaluate("() => document.fonts.check('16px Inter')"))
        self.context.set_offline(True)
        self.page.reload(wait_until="domcontentloaded")
        self.assertIn("sample trip", self.page.locator("h1").inner_text().casefold())
        self.page.evaluate("() => document.fonts.ready")
        self.assertTrue(self.page.evaluate("() => document.fonts.check('16px Inter')"))
        self.context.set_offline(False)
        root_cache_keys = self.page.evaluate("() => caches.keys()")
        self.page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
        self.page.wait_for_function(
            "navigator.serviceWorker && navigator.serviceWorker.controller && navigator.serviceWorker.controller.scriptURL.includes('/seoul/')",
            timeout=10000,
        )
        seoul_cache_keys = self.page.evaluate("() => caches.keys()")
        self.assertTrue(any("/seoul/" in key for key in seoul_cache_keys))
        self.assertTrue(all(key in seoul_cache_keys for key in root_cache_keys))
        self.context.set_offline(True)
        self.page.reload(wait_until="domcontentloaded")
        self.assertIn("seoul 2027", self.page.locator("h1").inner_text().casefold())
        self.context.set_offline(False)

if __name__ == "__main__":
    unittest.main()
