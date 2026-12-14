"""End-to-end validation of the real Noto CJK source through guide, PDF and offline cache."""
import copy
import json
import os
import shutil
import tempfile
import threading
import unittest
from datetime import date, timedelta
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont
from pypdf import PdfReader
from playwright.sync_api import sync_playwright

from engine.build import build
from engine.cjk_fonts import HANGUL_RANGES, JP_RANGES, KR_RANGES, _in_ranges, extract_guide_text

ROOT = Path(__file__).resolve().parents[1]


def _make_japanese_stress_trip(path: Path) -> None:
    """Create an eight-day/two-region fixture with substantial Japanese text."""
    data = json.loads((ROOT / "schema" / "master-trip.example.json").read_text(encoding="utf-8"))
    data["trip"]["title"] = "関西文化紀行：京都・奈良・大阪"
    data["trip"]["end_date"] = "2027-05-21"
    data["guide"]["cover"]["title_local"] = "関西の旅"
    data["guide"]["cover"]["subtitle"] = "古都の歴史、寺社、食文化と街歩き"
    data["guide"]["overview"]["highlights"] = [
        "京都の寺社と町家を歩き、古都の歴史と日々の暮らしに触れる。",
        "奈良公園の鹿と東大寺の大仏、春日大社の森をゆっくり巡る。",
        "大阪の商店街と市場で、地元の食文化や季節の味を楽しむ。",
        "公共交通機関と徒歩を組み合わせ、混雑を避けて移動する。",
        "朝の静かな庭園、夕暮れの川辺、夜の街並みを写真に収める。",
        "旅先で出会う人々の話を聞き、地域ごとの文化や習慣を学ぶ。",
    ]
    data["locations"][0]["name"] = "京都市内・東山・祇園"
    data["locations"].append({
        "id": "nara-osaka",
        "name": "奈良公園・大阪市内",
        "timezone": "Asia/Tokyo",
    })
    titles = [
        "京都駅から東山の寺社と石畳の路地を散策する",
        "清水寺、二年坂、三年坂と伝統的な町家を訪ねる",
        "嵐山の竹林、渡月橋、天龍寺の庭園をゆっくり巡る",
        "錦市場で京料理と和菓子、季節の食材を味わう",
        "奈良公園の鹿と東大寺の大仏、歴史ある寺院を訪ねる",
        "春日大社の参道と若草山から古都の景色を眺める",
        "大阪城公園と中之島の建築、川沿いの遊歩道を歩く",
        "黒門市場と道頓堀で大阪の食文化と夜景を楽しむ",
    ]
    events = [
        "京都駅に到着後、荷物を預けて東山の寺社と石畳の路地を散策する。",
        "境内の歴史的建造物を見学し、庭園の配置や建築の細部を観察する。",
        "地元の食堂で季節の料理を味わい、商店街の小さな店を訪ねる。",
        "夕暮れの鴨川沿いを歩き、橋や町並みの写真をゆっくり撮影する。",
        "朝の静かな参道を歩き、地域の歴史や文化について案内板を読む。",
        "公共交通機関を利用して次の地区へ移動し、混雑状況に合わせて順路を調整する。",
        "市場で旬の食材や和菓子を見て、地元の人々の暮らしに触れる。",
        "夜の街並みを散策し、翌日の移動経路と営業時間を確認する。",
    ]
    time_labels = ["Morning", "Late morning", "Afternoon", "Evening"]
    days = []
    first_date = date(2027, 5, 14)
    for index, title in enumerate(titles):
        phase_id = "kyoto" if index < 4 else "nara-osaka"
        location_id = "valley" if index < 4 else "nara-osaka"
        day = copy.deepcopy(data["days"][0])
        day["id"] = f"day-{index + 1:02d}"
        day["number"] = index + 1
        day["date"] = (first_date + timedelta(days=index)).isoformat()
        day["title"] = title
        day["phase_id"] = phase_id
        day["location_id"] = location_id
        day["weather_location_id"] = location_id
        day["timeline"] = [
            {
                "id": f"event-{index + 1:02d}-{slot + 1:02d}",
                "time_label": time_labels[slot],
                "text": events[(index * 2 + slot) % len(events)],
            }
            for slot in range(4)
        ]
        day["stops"] = [{
            "id": f"stop-{index + 1:02d}",
            "location_id": location_id,
            "order": 0,
        }]
        day["notes"] = []
        day["task_ids"] = []
        day["tag_ids"] = []
        days.append(day)
    data["days"] = days
    data["tasks"] = []
    data["phases"] = [
        {
            "id": "kyoto", "label": "Kyoto", "day_ids": [day["id"] for day in days[:4]],
            "color": "#60a5fa", "order": 0,
        },
        {
            "id": "nara-osaka", "label": "Nara & Osaka", "day_ids": [day["id"] for day in days[4:]],
            "color": "#22c55e", "order": 1,
        },
    ]
    data["guide"]["regions"] = [
        {
            "id": "guide-kyoto", "phase_id": "kyoto", "title": "京都：寺社、庭園、町家と食文化",
            "day_ids": [day["id"] for day in days[:4]],
        },
        {
            "id": "guide-nara-osaka", "phase_id": "nara-osaka", "title": "奈良・大阪：歴史、建築、市場と街歩き",
            "day_ids": [day["id"] for day in days[4:]],
        },
    ]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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
        stress_trip = cls.root / "japanese-stress-trip.json"
        _make_japanese_stress_trip(stress_trip)
        build(
            stress_trip,
            cls.output,
            cjk_font_source=source,
            cjk_font_license=license_file,
        )
        seoul_candidate = os.environ.get("SEOUL_CANDIDATE_DIR")
        if seoul_candidate:
            cls.seoul_output = cls.output / "seoul"
            shutil.copytree(Path(seoul_candidate), cls.seoul_output)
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

    @unittest.skipUnless(os.environ.get("SEOUL_CANDIDATE_DIR"), "migrated Seoul candidate is supplied by the CI workflow")
    def test_migrated_seoul_guide_uses_real_japanese_and_korean_subsets(self):
        manifest = json.loads((self.seoul_output / "build-manifest.json").read_text(encoding="utf-8"))
        guide_html = (self.seoul_output / "guide.html").read_text(encoding="utf-8")
        guide_text = extract_guide_text(guide_html)
        required_jp = {ord(char) for char in guide_text if _in_ranges(ord(char), JP_RANGES)}
        required_kr = {ord(char) for char in guide_text if _in_ranges(ord(char), KR_RANGES)}
        hangul = {ord(char) for char in guide_text if _in_ranges(ord(char), HANGUL_RANGES)}
        self.assertIn("서울", guide_text)
        self.assertTrue(hangul, "The Seoul candidate must exercise Hangul glyph coverage")

        font_files = {
            "jp": self.seoul_output / "assets/fonts/noto-serif-jp-subset.woff2",
            "kr": self.seoul_output / "assets/fonts/noto-serif-kr-subset.woff2",
        }
        for language, font_path in font_files.items():
            self.assertTrue(font_path.is_file(), f"The real Noto {language.upper()} subset must be generated")
            self.assertEqual(font_path.read_bytes()[:4], b"wOF2")
            subset_font = TTFont(font_path)
            try:
                cmap = subset_font.getBestCmap() or {}
                required = required_jp if language == "jp" else required_kr
                self.assertTrue(required.issubset(cmap), f"Every required {language.upper()} glyph must be present")
            finally:
                subset_font.close()
            relative = str(font_path.relative_to(self.seoul_output)).replace("\\", "/")
            self.assertIn(relative, manifest["outputs"])
            self.assertIn(relative, manifest["asset_sha256"])
            self.assertIn(font_path.name, manifest["cjk_fonts"]["generated"])

        context = self.browser.new_context()
        page = context.new_page()
        font_responses = []
        page.on("response", lambda response: font_responses.append({
            "url": response.url, "status": response.status
        }) if "noto-serif-" in response.url and response.url.endswith(".woff2") else None)
        try:
            page.goto(self.base_url + "/seoul/guide.html", wait_until="networkidle")
            loaded = page.evaluate("""async () => {
              const jp = await document.fonts.load('400 16px "Noto Serif JP"', '文化概要目次');
              const kr = await document.fonts.load('400 16px "Noto Serif KR"', '서울');
              await document.fonts.ready;
              return {
                jp_check: document.fonts.check('400 16px "Noto Serif JP"', '文化概要目次'),
                kr_check: document.fonts.check('400 16px "Noto Serif KR"', '서울'),
                jp_faces: jp.map(face => ({family: face.family, status: face.status})),
                kr_faces: kr.map(face => ({family: face.family, status: face.status}))
              };
            }""")
            self.assertTrue(loaded["jp_check"], loaded)
            self.assertTrue(loaded["kr_check"], loaded)
            self.assertTrue(any(face["family"] == "Noto Serif JP" and face["status"] == "loaded" for face in loaded["jp_faces"]), loaded)
            self.assertTrue(any(face["family"] == "Noto Serif KR" and face["status"] == "loaded" for face in loaded["kr_faces"]), loaded)
            self.assertTrue(all(item["status"] == 200 for item in font_responses), font_responses)
            self.assertTrue(any("noto-serif-jp-subset.woff2" in item["url"] for item in font_responses), font_responses)
            self.assertTrue(any("noto-serif-kr-subset.woff2" in item["url"] for item in font_responses), font_responses)
            page.screenshot(path=str(self.artifacts / "seoul-guide-jp-kr-fonts-loaded.png"), full_page=True)
            pdf_bytes = page.pdf(format="A4", print_background=True)
            pdf_path = self.artifacts / "seoul-guide-jp-kr-fonts.pdf"
            pdf_path.write_bytes(pdf_bytes)
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            pdf_text = "\n".join(item.extract_text() or "" for item in pdf_reader.pages)
            self.assertIn("서울", pdf_text)
            self.assertRegex(pdf_text, r"[ぁ-ヿ一-龯]")
            self.assertTrue(all((item.extract_text() or "").strip() for item in pdf_reader.pages))
            font_report = _embedded_font_report(pdf_bytes)
            system_cjk_fallbacks = [item for item in font_report if "WenQuanYi" in item["base_font"]]
            self.assertFalse(system_cjk_fallbacks, f"Seoul guide must not rely on a system CJK fallback: {system_cjk_fallbacks}")
            embedded_outlines = [item for item in font_report if item["embedded_kind"] == "/CharProcs" and item["charproc_count"] > 0]
            self.assertTrue(embedded_outlines, f"Expected embedded CJK glyph outlines: {font_report}")

            page.goto(self.base_url + "/seoul/itinerary.html", wait_until="networkidle")
            page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller !== null")
            cache_state = page.evaluate("""async () => {
              await navigator.serviceWorker.ready;
              const names = ['noto-serif-jp-subset.woff2', 'noto-serif-kr-subset.woff2'];
              const items = await Promise.all(names.map(async name => {
                const url = new URL('./assets/fonts/' + name, location.href).href;
                const response = await caches.match(url);
                return {name, url, cached: !!response, status: response?.status ?? null};
              }));
              return items;
            }""")
            self.assertTrue(all(item["cached"] and item["status"] == 200 for item in cache_state), cache_state)
            context.set_offline(True)
            offline_result = page.evaluate("""async () => {
              const names = ['noto-serif-jp-subset.woff2', 'noto-serif-kr-subset.woff2'];
              return await Promise.all(names.map(async name => {
                const response = await fetch('./assets/fonts/' + name);
                const bytes = await response.arrayBuffer();
                return {name, ok: response.ok, status: response.status, bytes: bytes.byteLength};
              }));
            }""")
            self.assertTrue(all(item["ok"] and item["status"] == 200 and item["bytes"] > 0 for item in offline_result), offline_result)
            (self.artifacts / "seoul-cjk-font-e2e-report.json").write_text(
                json.dumps({
                    "font_load": loaded,
                    "font_responses": font_responses,
                    "pdf_pages": len(pdf_reader.pages),
                    "pdf_fonts": font_report,
                    "system_cjk_fallback_fonts": system_cjk_fallbacks,
                    "offline_cache": cache_state,
                    "offline_fetch": offline_result,
                    "subset_bytes": {language: path.stat().st_size for language, path in font_files.items()},
                    "required_jp_glyphs": len(required_jp),
                    "required_kr_glyphs": len(required_kr),
                    "hangul_glyphs": len(hangul),
                    "source_sha256": manifest["cjk_fonts"]["source_sha256"],
                }, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        finally:
            context.close()

    def test_real_font_loads_embeds_in_pdf_and_is_precached_offline(self):
        font_relative = "assets/fonts/noto-serif-jp-subset.woff2"
        font_path = self.output / font_relative
        self.assertTrue(font_path.is_file(), "The real Japanese subset must be generated")
        self.assertEqual(font_path.read_bytes()[:4], b"wOF2")
        guide_html = (self.output / "guide.html").read_text(encoding="utf-8")
        required_glyphs = {ord(char) for char in extract_guide_text(guide_html) if _in_ranges(ord(char), JP_RANGES)}
        subset_font = TTFont(font_path)
        try:
            subset_cmap = subset_font.getBestCmap() or {}
            self.assertTrue(required_glyphs.issubset(subset_cmap), "Every CJK glyph in the final guide must be present in the generated subset")
            self.assertGreater(len(required_glyphs), 80, "Stress fixture should exercise a substantial Japanese glyph set")
        finally:
            subset_font.close()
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
            cover_layout = page.evaluate("""() => {
              const cover = document.querySelector('.cover').getBoundingClientRect();
              const container = document.querySelector('.cover-features').getBoundingClientRect();
              const children = [...document.querySelectorAll('.cover-feature')].map(node => {
                const rect = node.getBoundingClientRect();
                return {left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom};
              });
              return {
                cover: {left: cover.left, right: cover.right},
                container: {left: container.left, right: container.right, width: container.width},
                children,
                rows: [...new Set(children.map(item => Math.round(item.top)))].length
              };
            }""")
            self.assertGreaterEqual(cover_layout["container"]["left"], cover_layout["cover"]["left"] + 10, cover_layout)
            self.assertLessEqual(cover_layout["container"]["right"], cover_layout["cover"]["right"] - 10, cover_layout)
            self.assertTrue(all(item["left"] >= cover_layout["container"]["left"] - 1 and item["right"] <= cover_layout["container"]["right"] + 1 for item in cover_layout["children"]), cover_layout)
            self.assertGreaterEqual(cover_layout["rows"], 2, cover_layout)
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
            self.assertIn("京都", pdf_text)
            self.assertIn("奈良", pdf_text)
            self.assertGreaterEqual(len(pdf_reader.pages), 6, "The multi-region stress guide should exercise several A4 pages")
            self.assertTrue(all((item.extract_text() or "").strip() for item in pdf_reader.pages), "No A4 page should be blank")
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
            system_cjk_fallbacks = [item for item in font_report if "WenQuanYi" in item["base_font"]]
            self.assertFalse(
                system_cjk_fallbacks,
                f"Japanese guide text should use the generated Noto subset rather than a system CJK fallback: {system_cjk_fallbacks}",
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
                    "cover_features_layout": cover_layout,
                    "font_responses": font_responses,
                    "pdf_pages": len(pdf_reader.pages),
                    "pdf_fonts": font_report,
                    "noto_embedded_fonts": noto_embedded,
                    "system_cjk_fallback_fonts": system_cjk_fallbacks,
                    "offline_cache": cache_state,
                    "offline_fetch": offline_result,
                    "subset_bytes": font_path.stat().st_size,
                    "required_cjk_glyphs": len(required_glyphs),
                    "guide_days": 8,
                    "guide_regions": 2,
                    "source_sha256": self.manifest["cjk_fonts"]["source_sha256"],
                }, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
