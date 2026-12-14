"""End-to-end validation of the real Noto CJK source through guide, PDF and offline cache."""
import json
import os
import tempfile
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from playwright.sync_api import sync_playwright

from engine.build import build

ROOT = Path(__file__).resolve().parents[1]


def _embedded_font_report(pdf_bytes: bytes) -> list[dict[str, object]]:
    reader = PdfReader(BytesIO(pdf_bytes))
    report = []
    for page_number, page in enumerate(reader.pages, start=1):
        resources = page.get("/Resources")
        if not resources:
            continue
        fonts = resources.get("/Font")
        if not fonts:
            continue
        for resource_name, reference in fonts.items():
            font = reference.get_object()
            base_name = str(font.get("/BaseFont", ""))
            candidates = [font]
            for descendant in font.get("/DescendantFonts", []):
                candidates.append(descendant.get_object())
            embedded = False
            embedded_kind = None
            for candidate in candidates:
                descriptor = candidate.get("/FontDescriptor")
                if descriptor:
                    descriptor = descriptor.get_object()
                    for key in ("/FontFile", "/FontFile2", "/FontFile3"):
                        if descriptor.get(key):
                            embedded = True
                            embedded_kind = key
                            break
                if candidate.get("/Subtype") == "/Type3" and candidate.get("/CharProcs"):
                    embedded = True
                    embedded_kind = "/CharProcs"
            report.append({
                "page": page_number,
                "resource": str(resource_name),
                "base_font": base_name,
                "embedded": embedded,
                "embedded_kind": embedded_kind,
                "charproc_count": len(candidate.get("/CharProcs", {})) if candidate.get("/CharProcs") else 0,
            })
    return report


@unittest.skipUnless(
    os.environ.get("CJK_FONT_SOURCE") and os.environ.get("CJK_FONT_LICENSE"),
    "real upstream CJK source font is supplied by the CI workflow",
)
class RealCjkFontEndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.output = cls.root / "site"
        source = Path(os.environ["CJK_FONT_SOURCE"])
        license_file = Path(os.environ["CJK_FONT_LICENSE"])
        build(
            ROOT / "schema" / "master-trip.example.json",
            cls.output,
            cjk_font_source=source,
            cjk_font_license=license_file,
        )
        cls.manifest = json.loads((cls.output / "build-manifest.json").read_text(encoding="utf-8"))
        handler = partial(SimpleHTTPRequestHandler, directory=str(cls.output))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.artifacts = Path(os.environ.get("BROWSER_ARTIFACT_DIR", cls.root))
        cls.artifacts.mkdir(parents=True, exist_ok=True)
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "browser"):
            cls.browser.close()
            cls.playwright.stop()
            cls.server.shutdown()
            cls.server.server_close()
            cls.thread.join(timeout=3)
        cls.temp.cleanup()

    def test_real_font_loads_embeds_in_pdf_and_is_precached_offline(self):
        font_relative = "assets/fonts/noto-serif-jp-subset.woff2"
        font_path = self.output / font_relative
        self.assertTrue(font_path.is_file(), "The real Japanese subset must be generated")
        self.assertEqual(font_path.read_bytes()[:4], b"wOF2")
        self.assertIn(font_relative, self.manifest["outputs"])
        self.assertFalse((self.output / "assets/fonts/noto-serif-kr-subset.woff2").exists(), "Do not emit a redundant KR subset when the guide has no Hangul")
        self.assertIn(font_relative, self.manifest["asset_sha256"])
        self.assertEqual(
            self.manifest["cjk_fonts"]["source_sha256"],
            __import__("hashlib").sha256(Path(os.environ["CJK_FONT_SOURCE"]).read_bytes()).hexdigest(),
        )
        license_copy = self.output / "assets/fonts/noto-serif-cjk-OFL.txt"
        self.assertTrue(license_copy.is_file())
        self.assertIn("SIL OPEN FONT LICENSE Version 1.1", license_copy.read_text(encoding="utf-8"))

        context = self.browser.new_context()
        page = context.new_page()
        font_responses = []
        page.on("response", lambda response: font_responses.append({
            "url": response.url, "status": response.status
        }) if response.url.endswith("noto-serif-jp-subset.woff2") else None)
        try:
            page.goto(self.base_url + "/guide.html", wait_until="networkidle")
            loaded = page.evaluate("""async () => {
              const faces = await document.fonts.load('400 16px "Noto Serif JP"', '旅文化概要目次');
              await document.fonts.ready;
              return {
                check: document.fonts.check('400 16px "Noto Serif JP"', '旅文化概要目次'),
                faces: faces.map(face => ({family: face.family, status: face.status})),
                kanji: [...document.querySelectorAll('.kanji')].map(node => node.textContent).join('')
              };
            }""")
            self.assertTrue(loaded["check"], loaded)
            self.assertTrue(
                any(face["family"] == "Noto Serif JP" and face["status"] == "loaded" for face in loaded["faces"]),
                loaded,
            )
            self.assertTrue(loaded["kanji"], "The guide should contain real Japanese editorial labels")
            self.assertTrue(
                any(item["status"] == 200 for item in font_responses),
                f"Expected a successful local WOFF2 response, got {font_responses}",
            )
            page.screenshot(path=str(self.artifacts / "cjk-guide-font-loaded.png"), full_page=True)
            pdf_bytes = page.pdf(format="A4", print_background=True)
            pdf_path = self.artifacts / "cjk-guide-real-font.pdf"
            pdf_path.write_bytes(pdf_bytes)
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            pdf_text = "\n".join(item.extract_text() or "" for item in pdf_reader.pages)
            self.assertRegex(pdf_text, r"[ぁ-ヿ一-龯]")
            font_report = _embedded_font_report(pdf_bytes)
            # Chromium may convert WOFF2 glyphs to embedded Type 3 PDF char procedures,
            # which have no /BaseFont or /FontDescriptor name. Their vector CharProcs
            # are the embedded glyph outlines; the loaded Noto face and Japanese text
            # assertions above establish which source face produced them.
            noto_embedded = [
                item for item in font_report
                if item["embedded_kind"] == "/CharProcs" and item["charproc_count"] > 0
            ]
            self.assertTrue(
                noto_embedded,
                f"Expected an embedded Noto Serif JP PDF font; font resources: {font_report}",
            )

            page.goto(self.base_url + "/itinerary.html", wait_until="networkidle")
            page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller !== null")
            cache_state = page.evaluate("""async () => {
              await navigator.serviceWorker.ready;
              const url = new URL('./assets/fonts/noto-serif-jp-subset.woff2', location.href).href;
              const response = await caches.match(url);
              return {url, cached: !!response, status: response?.status ?? null};
            }""")
            self.assertTrue(cache_state["cached"], cache_state)
            self.assertEqual(cache_state["status"], 200)
            context.set_offline(True)
            offline_result = page.evaluate("""async () => {
              const response = await fetch('./assets/fonts/noto-serif-jp-subset.woff2');
              const bytes = await response.arrayBuffer();
              return {ok: response.ok, status: response.status, bytes: bytes.byteLength};
            }""")
            self.assertTrue(offline_result["ok"], offline_result)
            self.assertGreater(offline_result["bytes"], 0, offline_result)
            (self.artifacts / "cjk-font-e2e-report.json").write_text(
                json.dumps({
                    "font_load": loaded,
                    "font_responses": font_responses,
                    "pdf_pages": len(pdf_reader.pages),
                    "pdf_fonts": font_report,
                    "noto_embedded_fonts": noto_embedded,
                    "offline_cache": cache_state,
                    "offline_fetch": offline_result,
                    "subset_bytes": font_path.stat().st_size,
                    "source_sha256": self.manifest["cjk_fonts"]["source_sha256"],
                }, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
