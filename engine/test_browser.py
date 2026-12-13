"""Chromium integration tests for generated itinerary and guide outputs."""
import os
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
from engine.build import build
ROOT = Path(__file__).resolve().parents[1]

class BrowserIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.output = Path(cls.temp.name) / "site"
        build(ROOT / "schema" / "master-trip.example.json", cls.output)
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

    def test_calendar_navigation_search_filter_and_task_state(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.page.locator('[data-open-dialog="calendar-dialog"]').click()
        self.assertTrue(self.page.locator("#calendar-dialog").evaluate("(el) => el.open"))
        self.page.locator('[data-day-target="day-01"]').click()
        self.assertFalse(self.page.locator("#calendar-dialog").evaluate("(el) => el.open"))
        self.assertEqual(self.page.locator("#day-day-01 .day-toggle").get_attribute("aria-expanded"), "true")
        self.page.locator("#search").fill("text that cannot match")
        self.assertTrue(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        self.page.locator("#search").fill("")
        self.page.locator('.filter[data-tag="all"]').click()
        self.assertFalse(self.page.locator("#day-day-01").evaluate("(el) => el.hidden"))
        self.page.locator('[data-open-dialog="tasks-dialog"]').click()
        self.assertTrue(self.page.locator("#tasks-dialog").evaluate("(el) => el.open"))
        self.page.locator('[data-task-id="task-map"]').check()
        self.page.reload(wait_until="networkidle")
        self.assertTrue(self.page.locator('[data-task-id="task-map"]').is_checked())
        for view in ("hotels", "transport", "contacts", "links"):
            self.page.locator(f'[data-open-dialog="{view}-dialog"]').click()
            self.assertTrue(self.page.locator(f"#{view}-dialog").evaluate("(el) => el.open"))
            self.page.keyboard.press("Escape")
            self.assertFalse(self.page.locator(f"#{view}-dialog").evaluate("(el) => el.open"))

    def test_print_mode_restores_day_state(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        card = self.page.locator(".day-card").first
        toggle = card.locator(".day-toggle")
        toggle.click()
        self.assertEqual(toggle.get_attribute("aria-expanded"), "true")
        self.page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        self.assertFalse(card.locator(".day-details").evaluate("(el) => el.hidden"))
        self.page.evaluate("window.dispatchEvent(new Event('afterprint'))")
        self.assertEqual(toggle.get_attribute("aria-expanded"), "true")
        self.assertFalse(card.locator(".day-details").evaluate("(el) => el.hidden"))
        self.page.screenshot(path=str(self.artifacts / "dashboard-desktop.png"), full_page=True)

    def test_mobile_layout_and_a4_guide_pdf(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.page.screenshot(path=str(self.artifacts / "dashboard-mobile.png"), full_page=True)
        self.page.goto(self.base_url + "/guide.html", wait_until="networkidle")
        pdf = self.page.pdf(format="A4", print_background=True)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 10000)
        self.assertGreaterEqual(pdf.count(b"/Type /Page"), 3)
        (self.artifacts / "guide-a4.pdf").write_bytes(pdf)

    def test_service_worker_precache_and_offline_navigation(self):
        self.page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
        self.page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller", timeout=10000)
        self.page.reload(wait_until="networkidle")
        self.page.evaluate("() => document.fonts.ready")
        self.assertTrue(self.page.evaluate("() => document.fonts.check('16px Inter')"))
        self.context.set_offline(True)
        self.page.reload(wait_until="domcontentloaded")
        self.assertIn("Sample trip", self.page.locator("h1").inner_text())
        self.page.evaluate("() => document.fonts.ready")
        self.assertTrue(self.page.evaluate("() => document.fonts.check('16px Inter')"))
        self.context.set_offline(False)

if __name__ == "__main__":
    unittest.main()
