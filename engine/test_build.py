"""Tests for deterministic and failure-safe staging builds."""
import json
import tempfile
import unittest
from pathlib import Path

from engine.build import build, ROOT


class StagingBuildTests(unittest.TestCase):
    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "staging"
            build(ROOT / "schema" / "master-trip.example.json", output)
            first = {path.relative_to(output).as_posix(): path.read_bytes() for path in output.rglob("*") if path.is_file()}
            build(ROOT / "schema" / "master-trip.example.json", output)
            second = {path.relative_to(output).as_posix(): path.read_bytes() for path in output.rglob("*") if path.is_file()}
            self.assertEqual(first, second)
            manifest = json.loads((output / "build-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["build_kind"], "renderer-foundation-staging")
            self.assertEqual(manifest["parity_status"], "dashboard_parity_in_progress_a4_reviewed")
            self.assertEqual(manifest["renderers"]["dashboard"], "foundation")
            self.assertIn("itinerary.html", manifest["outputs"])
            self.assertIn("guide.html", manifest["outputs"])
            self.assertIn("assets/fonts/inter.woff2", manifest["outputs"])
            self.assertIn("assets/fonts/oxanium.woff2", manifest["outputs"])
            self.assertIn("assets/fonts/PlayfairDisplay[wght].ttf", manifest["outputs"])
            self.assertIn("assets/fonts/JetBrainsMono[wght].ttf", manifest["outputs"])
            self.assertIsNone(manifest["cjk_fonts"])
            self.assertIn("assets/icons/travel-itinerary.svg", manifest["outputs"])
            self.assertEqual(len(manifest["asset_sha256"]["assets/fonts/inter.woff2"]), 64)
            self.assertTrue((output / "itinerary.html").is_file())
            self.assertTrue((output / "guide.html").is_file())
            self.assertTrue((output / "service-worker.js").is_file())
            self.assertTrue((output / "manifest.webmanifest").is_file())
            self.assertTrue((output / "assets/fonts/inter.woff2").is_file())
            self.assertTrue((output / "assets/fonts/inter-OFL.txt").is_file())
            self.assertTrue((output / "assets/icons/travel-itinerary.svg").is_file())
            worker = (output / "service-worker.js").read_text(encoding="utf-8")
            dashboard = (output / "itinerary.html").read_text(encoding="utf-8")
            manifest = json.loads((output / "manifest.webmanifest").read_text(encoding="utf-8"))
            self.assertIn("trip-engine:", worker)
            self.assertIn("startsWith(\"trip-engine:\" + SCOPE + \":\")", worker)
            self.assertIn("await cache.addAll", worker)
            self.assertIn("./assets/fonts/inter.woff2", worker)
            self.assertIn("Response.error()", worker)
            self.assertIn('navigator.serviceWorker.register("./service-worker.js")', dashboard)
            self.assertEqual(manifest["start_url"], "./itinerary.html")
            self.assertEqual(manifest["icons"][0]["src"], "./assets/icons/travel-itinerary.svg")
            self.assertIn("./assets/icons/travel-itinerary.svg", worker)

    def test_invalid_input_does_not_replace_previous_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "staging"
            build(ROOT / "schema" / "master-trip.example.json", output)
            before = {path.relative_to(output).as_posix(): path.read_bytes() for path in output.rglob("*") if path.is_file()}
            invalid = Path(directory) / "invalid.json"
            invalid.write_text('{"schema_version":"invalid"}', encoding="utf-8")
            with self.assertRaises(Exception):
                build(invalid, output)
            after = {path.relative_to(output).as_posix(): path.read_bytes() for path in output.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_build_refuses_docs_output(self):
        with self.assertRaisesRegex(ValueError, "outside docs"):
            build(ROOT / "schema" / "master-trip.example.json", ROOT / "docs")


if __name__ == "__main__":
    unittest.main()
