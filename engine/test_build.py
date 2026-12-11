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
            first = {
                path.name: path.read_bytes()
                for path in output.iterdir()
            }
            build(ROOT / "schema" / "master-trip.example.json", output)
            second = {
                path.name: path.read_bytes()
                for path in output.iterdir()
            }
            self.assertEqual(first, second)
            manifest = json.loads((output / "build-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["build_kind"], "canonical-renderer-model-staging")
            self.assertEqual(manifest["renderers"]["dashboard"], "pending")
            self.assertIn("build-model.json", manifest["outputs"])
            self.assertTrue((output / "build-model.json").is_file())

    def test_invalid_input_does_not_replace_previous_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "staging"
            build(ROOT / "schema" / "master-trip.example.json", output)
            before = {
                path.name: path.read_bytes()
                for path in output.iterdir()
            }
            invalid = Path(directory) / "invalid.json"
            invalid.write_text('{"schema_version":"invalid"}', encoding="utf-8")
            with self.assertRaises(Exception):
                build(invalid, output)
            after = {
                path.name: path.read_bytes()
                for path in output.iterdir()
            }
            self.assertEqual(before, after)

    def test_build_refuses_docs_output(self):
        with self.assertRaisesRegex(ValueError, "outside docs"):
            build(ROOT / "schema" / "master-trip.example.json", ROOT / "docs")


if __name__ == "__main__":
    unittest.main()
