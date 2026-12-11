"""Validate Master Trip Schema 1.0 and cross-entity invariants."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schema" / "master-trip.schema.json"
ENTITY_COLLECTIONS = (
    "phases", "days", "locations", "accommodations", "stays", "tasks",
    "contacts", "transport_segments", "links",
)


def fail(message: str) -> None:
    raise ValueError(message)


def unique_ids(rows: list[dict], collection: str) -> set[str]:
    found: set[str] = set()
    for index, row in enumerate(rows):
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier:
            fail(f"{collection}[{index}].id: missing stable ID")
        if identifier in found:
            fail(f"{collection}: duplicate ID {identifier!r}")
        found.add(identifier)
    return found


def valid_timezone(value: str, where: str) -> None:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        fail(f"{where}: unknown IANA timezone {value!r}")


def unique_nested_ids(rows: list[dict], where: str) -> set[str]:
    found: set[str] = set()
    for index, row in enumerate(rows):
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier:
            fail(f"{where}[{index}].id: missing stable ID")
        if identifier in found:
            fail(f"{where}: duplicate ID {identifier!r}")
        found.add(identifier)
    return found


def validate_semantics(data: dict) -> None:
    ids_by_collection = {
        name: unique_ids(data.get(name, []), name)
        for name in ENTITY_COLLECTIONS
    }
    days = data.get("days", [])
    phases = data.get("phases", [])
    day_ids = ids_by_collection["days"]
    phase_ids = ids_by_collection["phases"]
    location_ids = ids_by_collection["locations"]
    accommodation_ids = ids_by_collection["accommodations"]
    stay_ids = ids_by_collection["stays"]
    task_ids = ids_by_collection["tasks"]
    transport_ids = ids_by_collection["transport_segments"]
    known_ids = set().union(*ids_by_collection.values())

    presentation = data.get("presentation", {})
    tags = presentation.get("tags", [])
    tag_ids = unique_nested_ids(tags, "presentation.tags")
    guide = data.get("guide", {})
    guide_regions = guide.get("regions", [])
    guide_region_ids = unique_nested_ids(guide_regions, "guide.regions")
    feature_ids = unique_nested_ids(guide.get("features", []), "guide.features")
    spotlight_ids = unique_nested_ids(guide.get("hotel_spotlights", []), "guide.hotel_spotlights")
    reference_ids = unique_nested_ids(guide.get("reference_sections", []), "guide.reference_sections")

    trip = data["trip"]
    start = date.fromisoformat(trip["start_date"])
    end = date.fromisoformat(trip["end_date"])
    if end < start:
        fail("trip.end_date must not precede trip.start_date")

    previous_date = None
    seen_numbers = set()
    day_by_id = {}
    for day in days:
        where = f"days[{day['id']}]"
        current = date.fromisoformat(day["date"])
        if previous_date and current <= previous_date:
            fail(f"{where}.date: days must be in chronological order without duplicates")
        previous_date = current
        if day["number"] in seen_numbers:
            fail(f"{where}.number: duplicate day number {day['number']}")
        seen_numbers.add(day["number"])
        day_by_id[day["id"]] = day
        for nested_key in ("timeline", "stops", "notes"):
            unique_nested_ids(day.get(nested_key, []), f"{where}.{nested_key}")
        if day.get("region_id") and day["region_id"] not in guide_region_ids:
            fail(f"{where}.region_id: unknown guide region {day['region_id']!r}")
        if day["phase_id"] not in phase_ids:
            fail(f"{where}.phase_id: unknown phase {day['phase_id']!r}")
        for key in ("location_id", "weather_location_id"):
            if day.get(key) and day[key] not in location_ids:
                fail(f"{where}.{key}: unknown location {day[key]!r}")
        if day.get("stay_id") and day["stay_id"] not in stay_ids:
            fail(f"{where}.stay_id: unknown stay {day['stay_id']!r}")
        for task_id in day.get("task_ids", []):
            if task_id not in task_ids:
                fail(f"{where}.task_ids: unknown task {task_id!r}")
        for stop in day.get("stops", []):
            if stop["location_id"] not in location_ids:
                fail(f"{where}.stops[{stop['id']}]: unknown location {stop['location_id']!r}")
        for entry in day.get("timeline", []):
            if entry.get("location_id") and entry["location_id"] not in location_ids:
                fail(f"{where}.timeline[{entry['id']}]: unknown location {entry['location_id']!r}")
            if entry.get("transport_segment_id") and entry["transport_segment_id"] not in transport_ids:
                fail(f"{where}.timeline[{entry['id']}]: unknown transport segment {entry['transport_segment_id']!r}")
    if days:
        if min(seen_numbers) != 1 or seen_numbers != set(range(1, len(days) + 1)):
            fail("days.number must be a continuous sequence starting at 1")
        if days[0]["date"] != trip["start_date"] or days[-1]["date"] != trip["end_date"]:
            fail("trip start_date/end_date must match the first and last itinerary day")

    phase_day_ids: set[str] = set()
    for phase in phases:
        if phase.get("region_id") and phase["region_id"] not in guide_region_ids:
            fail(f"phases[{phase['id']}].region_id: unknown guide region {phase['region_id']!r}")
        for day_id in phase["day_ids"]:
            if day_id not in day_ids:
                fail(f"phases[{phase['id']}].day_ids: unknown day {day_id!r}")
            if day_id in phase_day_ids:
                fail(f"day {day_id!r} belongs to more than one phase")
            phase_day_ids.add(day_id)
            if day_by_id[day_id]["phase_id"] != phase["id"]:
                fail(f"day {day_id!r} phase_id does not match phase membership")
    if phase_day_ids != day_ids:
        missing = sorted(day_ids - phase_day_ids)
        fail(f"phase coverage incomplete; unassigned days: {', '.join(missing)}")

    for location in data.get("locations", []):
        if location.get("timezone"):
            valid_timezone(location["timezone"], f"locations[{location['id']}].timezone")
    valid_timezone(trip["timezone"], "trip.timezone")
    if trip.get("home_timezone"):
        valid_timezone(trip["home_timezone"], "trip.home_timezone")
    for clock in data.get("presentation", {}).get("clocks", []):
        valid_timezone(clock["time_zone"], f"presentation.clocks[{clock['label']}].time_zone")

    for stay in data.get("stays", []):
        if stay["accommodation_id"] not in accommodation_ids:
            fail(f"stays[{stay['id']}].accommodation_id: unknown accommodation")
        check_in = date.fromisoformat(stay["check_in"])
        check_out = date.fromisoformat(stay["check_out"])
        if check_out <= check_in:
            fail(f"stays[{stay['id']}]: check_out must be after check_in")

    for accommodation in data.get("accommodations", []):
        if accommodation.get("location_id") and accommodation["location_id"] not in location_ids:
            fail(f"accommodations[{accommodation['id']}].location_id: unknown location")

    for task in data.get("tasks", []):
        for key, valid in (("day_id", day_ids), ("phase_id", phase_ids), ("location_id", location_ids)):
            if task.get(key) and task[key] not in valid:
                fail(f"tasks[{task['id']}].{key}: unknown reference {task[key]!r}")

    for contact in data.get("contacts", []):
        if contact.get("day_id") and contact["day_id"] not in day_ids:
            fail(f"contacts[{contact['id']}].day_id: unknown day")

    for segment in data.get("transport_segments", []):
        for key in ("from_location_id", "to_location_id"):
            if segment[key] not in location_ids:
                fail(f"transport_segments[{segment['id']}].{key}: unknown location")
        for endpoint in ("departure", "arrival"):
            if endpoint in segment:
                valid_timezone(segment[endpoint]["timezone"], f"transport_segments[{segment['id']}].{endpoint}.timezone")
                datetime.fromisoformat(segment[endpoint]["local_datetime"])

    for link in data.get("links", []):
        for related in link.get("related_entity_ids", []):
            if related not in known_ids:
                fail(f"links[{link['id']}]: unknown related entity {related!r}")

    for day in days:
        for tag_id in day.get("tag_ids", []):
            if tag_id not in tag_ids:
                fail(f"days[{day['id']}].tag_ids: unregistered tag {tag_id!r}")

    for region in guide_regions:
        if region.get("phase_id") and region["phase_id"] not in phase_ids:
            fail(f"guide.regions[{region['id']}].phase_id: unknown phase")
        for day_id in region.get("day_ids", []):
            if day_id not in day_ids:
                fail(f"guide.regions[{region['id']}].day_ids: unknown day")
    for feature in guide.get("features", []):
        for day_id in feature.get("related_day_ids", []):
            if day_id not in day_ids:
                fail(f"guide.features[{feature['id']}].related_day_ids: unknown day {day_id!r}")
        for location_id in feature.get("related_location_ids", []):
            if location_id not in location_ids:
                fail(f"guide.features[{feature['id']}].related_location_ids: unknown location {location_id!r}")

    for spotlight in guide.get("hotel_spotlights", []):
        if spotlight.get("accommodation_id") and spotlight["accommodation_id"] not in accommodation_ids:
            fail(f"guide.hotel_spotlights[{spotlight['id']}]: unknown accommodation")

    for section in guide.get("reference_sections", []):
        for segment_id in section.get("transport_segment_ids", []):
            if segment_id not in transport_ids:
                fail(f"guide.reference_sections[{section['id']}].transport_segment_ids: unknown transport segment {segment_id!r}")

    for default in data.get("weather", {}).get("fallback", {}).get("defaults", []):
        region_id = default["region_id"]
        if region_id not in guide_region_ids:
            fail(f"weather.fallback.defaults: unknown guide region {region_id!r}")


def validate_file(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda error: list(map(str, error.absolute_path)))
    if errors:
        lines = []
        for error in errors[:50]:
            location = ".".join(map(str, error.absolute_path)) or "<root>"
            lines.append(f"{location}: {error.message}")
        fail("JSON Schema validation failed:\n" + "\n".join(lines))
    validate_semantics(data)
    print(f"Valid Master Trip Schema 1.0: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trip", nargs="?", type=Path, default=ROOT / "trip.json")
    args = parser.parse_args()
    try:
        validate_file(args.trip)
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
