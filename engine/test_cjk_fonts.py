"""Regression tests for guide-specific CJK font subsetting and staging integration."""
import json
import tempfile
import unittest
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from engine.build import ROOT, build
from engine.cjk_fonts import JP_RANGES, _in_ranges, extract_guide_text, generate_cjk_subsets
from engine.model import build_model, guide_context
from engine.renderers.guide import render_guide


def _glyph_name(codepoint: int) -> str:
    return f"uni{codepoint:04X}" if codepoint <= 0xFFFF else f"u{codepoint:05X}"


def _make_test_jp_font(path: Path, codepoints: set[int]) -> None:
    glyph_order = [".notdef"] + [_glyph_name(value) for value in sorted(codepoints)]
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(glyph_order)
    builder.setupCharacterMap({value: _glyph_name(value) for value in codepoints})
    glyphs = {}
    for name in glyph_order:
        pen = TTGlyphPen(None)
        pen.moveTo((40, 0))
        pen.lineTo((520, 0))
        pen.lineTo((520, 700))
        pen.lineTo((40, 700))
        pen.closePath()
        glyphs[name] = pen.glyph()
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({name: (600, 0) for name in glyph_order})
    builder.setupHorizontalHeader(ascent=850, descent=-150)
    builder.setupNameTable({
        "familyName": "Noto Serif JP Test",
        "styleName": "Regular",
        "uniqueFontIdentifier": "Noto Serif JP Test Regular",
        "fullName": "Noto Serif JP Test Regular",
        "psName": "NotoSerifJPTest-Regular",
    })
    builder.setupOS2(sTypoAscender=850, sTypoDescender=-150, usWinAscent=850, usWinDescent=150)
    builder.setupPost()
    builder.setupMaxp()
    font = builder.font
    font.recalcTimestamp = False
    font["head"].created = 3660681600
    font["head"].modified = 3660681600
    builder.save(path)


class CjkFontSubsetTests(unittest.TestCase):
    def test_extract_guide_text_ignores_script_and_styles(self):
        value = extract_guide_text("<main>日本語 &amp; 旅</main><style>.x{content:'秘密'}</style><script>hidden()</script>")
        self.assertIn("日本語", value)
        self.assertIn("& 旅", value)
        self.assertIn("文化", value)
        self.assertNotIn("秘密", value)
        self.assertNotIn("hidden", value)

    def test_subset_is_woff2_deterministic_and_keeps_license(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.ttf"
            license_file = root / "OFL.txt"
            license_file.write_text("Test license", encoding="utf-8")
            html = "<main>日本語 文化</main>"
            text = extract_guide_text(html)
            codepoints = {ord(char) for char in text if _in_ranges(ord(char), JP_RANGES)}
            _make_test_jp_font(source, codepoints)
            first = generate_cjk_subsets(html, source, license_file, root / "one")
            second = generate_cjk_subsets(html, source, license_file, root / "two")
            jp_first = root / "one" / "noto-serif-jp-subset.woff2"
            jp_second = root / "two" / "noto-serif-jp-subset.woff2"
            self.assertEqual(jp_first.read_bytes(), jp_second.read_bytes())
            self.assertEqual(jp_first.read_bytes()[:4], b"wOF2")
            self.assertEqual((root / "one" / "noto-serif-cjk-OFL.txt").read_text(encoding="utf-8"), "Test license")
            self.assertEqual({path.name for path in first}, {path.name for path in second})
            self.assertNotIn("noto-serif-kr-subset.woff2", {path.name for path in first})
            subset_font = TTFont(jp_first)
            try:
                cmap = subset_font.getBestCmap()
                self.assertTrue(all(value in cmap for value in codepoints))
            finally:
                subset_font.close()

    def test_missing_guide_glyph_fails_instead_of_silent_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.ttf"
            license_file = root / "OFL.txt"
            license_file.write_text("Test license", encoding="utf-8")
            _make_test_jp_font(source, {ord("日"), ord("本"), *[ord(char) for char in "文化概要目次旅"]})
            with self.assertRaisesRegex(ValueError, "missing"):
                generate_cjk_subsets("<main>日本語</main>", source, license_file, root / "fonts")

    def test_build_integrates_subset_into_guide_manifest_and_offline_precache(self):
        trip_path = ROOT / "schema" / "master-trip.example.json"
        data = json.loads(trip_path.read_text(encoding="utf-8"))
        guide_html = render_guide(guide_context(build_model(data)))
        guide_text = extract_guide_text(guide_html)
        codepoints = {ord(char) for char in guide_text if _in_ranges(ord(char), JP_RANGES)}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.ttf"
            license_file = root / "OFL.txt"
            license_file.write_text("Test license", encoding="utf-8")
            _make_test_jp_font(source, codepoints)
            output = root / "staging"
            build(trip_path, output, cjk_font_source=source, cjk_font_license=license_file)
            font_path = output / "assets" / "fonts" / "noto-serif-jp-subset.woff2"
            self.assertTrue(font_path.is_file())
            self.assertTrue((output / "assets" / "fonts" / "noto-serif-cjk-OFL.txt").is_file())
            guide = (output / "guide.html").read_text(encoding="utf-8")
            self.assertIn("font-family:'Noto Serif JP'", guide)
            self.assertIn("./assets/fonts/noto-serif-jp-subset.woff2", guide)
            worker = (output / "service-worker.js").read_text(encoding="utf-8")
            self.assertIn("./assets/fonts/noto-serif-jp-subset.woff2", worker)
            manifest = json.loads((output / "build-manifest.json").read_text(encoding="utf-8"))
            self.assertIn("assets/fonts/noto-serif-jp-subset.woff2", manifest["outputs"])
            self.assertEqual(manifest["cjk_fonts"]["generated"]["noto-serif-jp-subset.woff2"], __import__("hashlib").sha256(font_path.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
