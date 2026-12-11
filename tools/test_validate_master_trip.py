"""Unit tests for Master Trip Schema 1.0 semantic validation."""

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from tools.validate_master_trip import ROOT, SCHEMA_PATH, validate_semantics


def sample():
    return {
        "schema_version": "1.0",
        "engine_version": "1.0.0",
        "trip": {"id":"test-trip","title":"Test","start_date":"2027-01-01","end_date":"2027-01-02","timezone":"Asia/Tokyo"},
        "presentation":{"clocks":[],"tags":[{"id":"bike","label":"Bike"}]},
        "phases":[{"id":"phase-a","label":"First","day_ids":["day-1","day-2"]}],
        "days":[
            {"id":"day-1","number":1,"date":"2027-01-01","title":"Arrival","phase_id":"phase-a","tag_ids":["bike"],"timeline":[],"stops":[]},
            {"id":"day-2","number":2,"date":"2027-01-02","title":"Return","phase_id":"phase-a","timeline":[],"stops":[]}
        ],
        "locations":[{"id":"loc-a","name":"Tokyo"}],
        "accommodations":[],"stays":[],"tasks":[],"contacts":[],"transport_segments":[],"links":[],
        "weather":{},"guide":{},"provenance":{}
    }


class SemanticValidationTests(unittest.TestCase):
    def test_valid_minimal_trip(self):
        validate_semantics(sample())

    def test_sample_conforms_to_json_schema(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(sample())

    def test_rejects_duplicate_entity_ids(self):
        data = sample()
        data["locations"].append({"id":"loc-a","name":"Duplicate"})
        with self.assertRaisesRegex(ValueError, "duplicate ID"):
            validate_semantics(data)

    def test_rejects_unassigned_day(self):
        data = sample()
        data["phases"][0]["day_ids"].remove("day-2")
        with self.assertRaisesRegex(ValueError, "phase coverage incomplete"):
            validate_semantics(data)

    def test_rejects_invalid_day_reference(self):
        data = sample()
        data["days"][0]["phase_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "unknown phase"):
            validate_semantics(data)

    def test_rejects_non_contiguous_day_numbers(self):
        data = sample()
        data["days"][1]["number"] = 3
        with self.assertRaisesRegex(ValueError, "continuous sequence"):
            validate_semantics(data)

    def test_rejects_unknown_timezone(self):
        data = sample()
        data["trip"]["timezone"] = "Mars/Olympus"
        with self.assertRaisesRegex(ValueError, "unknown IANA timezone"):
            validate_semantics(data)


if __name__ == "__main__":
    unittest.main()
