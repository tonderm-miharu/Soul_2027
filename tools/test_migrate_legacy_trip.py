"""Regression tests for the read-only legacy Seoul migration adapter."""
import copy
import json
import unittest
from pathlib import Path

from tools.migrate_legacy_trip import migrate

ROOT = Path(__file__).resolve().parents[1]


class LegacyMigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_path = ROOT / "trip.json"
        cls.source_bytes = cls.source_path.read_bytes()
        cls.source = json.loads(cls.source_bytes.decode("utf-8"))
        cls.canonical, cls.report = migrate(cls.source, cls.source_bytes, Path("trip.json"))

    def test_rich_hotel_details_survive_later_name_only_days(self):
        self.assertEqual(len(self.canonical["stays"]), 1)
        stay = self.canonical["stays"][0]
        self.assertEqual(stay["price"]["amount"], 150000)
        self.assertEqual(stay["price"]["currency"], "KRW")
        self.assertEqual(stay["price"]["display_override"], "approx. 150 000 KRW / night")
        self.assertEqual(stay["meal_plan"], "Breakfast")
        self.assertIn("Fictional — replace with your booking", stay["room_notes"])

    def test_hotel_stay_dates_cover_the_consecutive_sample_days(self):
        stay = self.canonical["stays"][0]
        self.assertEqual(stay["check_in"], "2027-06-23")
        self.assertEqual(stay["check_out"], "2027-06-30")
        self.assertEqual(stay["booking_status"], "unknown")
        self.assertEqual(stay["payment_status"], "unknown")

    def test_legacy_med_priority_is_normalized_to_medium(self):
        source = copy.deepcopy(self.source)
        source["tasks"].append({
            "id": "medium-priority", "text": "Medium-priority sample task", "priority": "med"
        })
        raw = json.dumps(source, ensure_ascii=False).encode("utf-8")
        canonical, _ = migrate(source, raw, Path("trip.json"))
        task = next(item for item in canonical["tasks"] if item["id"] == "task-medium-priority")
        self.assertEqual(task["priority"], "medium")

    def test_repeated_hotel_name_is_split_when_stay_dates_are_not_contiguous(self):
        source = copy.deepcopy(self.source)
        for chapter in source["chapters"]:
            for day in chapter["days"]:
                if day["date"] == "2027-06-25":
                    day.pop("hotel", None)
        raw = json.dumps(source, ensure_ascii=False).encode("utf-8")
        canonical, _ = migrate(source, raw, Path("trip.json"))
        self.assertEqual(len(canonical["stays"]), 2)
        first, second = canonical["stays"]
        self.assertEqual((first["check_in"], first["check_out"]), ("2027-06-23", "2027-06-25"))
        self.assertEqual((second["check_in"], second["check_out"]), ("2027-06-26", "2027-06-30"))
        day_25 = next(day for day in canonical["days"] if day["date"] == "2027-06-25")
        self.assertNotIn("stay_id", day_25)

    def test_migration_preserves_source_and_reports_sample_warnings(self):
        self.assertEqual(self.source_path.read_bytes(), self.source_bytes)
        self.assertEqual(self.report["day_count"], 9)
        self.assertTrue(any("fictional" in warning.casefold() for warning in self.report["warnings"]))

    def test_migration_preserves_all_top_level_legacy_fields(self):
        self.assertEqual(self.report["unmapped_top_level_fields"], [])


if __name__ == "__main__":
    unittest.main()
