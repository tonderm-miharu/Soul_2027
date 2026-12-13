"""Read-only adapter from the legacy Seoul trip format to Master Trip Schema 1.0."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-") or "item"


def coords(value: Any) -> dict[str, float] | None:
    if isinstance(value, (list, tuple)) and len(value) == 2:
        try:
            return {"latitude": float(value[0]), "longitude": float(value[1])}
        except (TypeError, ValueError):
            return None
    return None


def migrate(source: dict[str, Any], raw: bytes, source_path: Path) -> tuple[dict, dict]:
    chapters = source.get("chapters", [])
    days_source = [day for chapter in chapters for day in chapter.get("days", [])]
    if not days_source:
        raise ValueError("Legacy source has no chapter days")
    day_ids = {day["date"]: f"day-{i:02d}" for i, day in enumerate(days_source, 1)}
    phase_ids = {i: f"phase-{i + 1:02d}-{slug(ch.get('label') or ch['title'])}" for i, ch in enumerate(chapters)}
    phase_for_day = {day["date"]: phase_ids[i] for i, ch in enumerate(chapters) for day in ch.get("days", [])}

    locations: dict[str, dict] = {}

    def add_location(name: str, coordinates: Any = None) -> str:
        name = str(name or "Unspecified location").strip()
        identifier = "loc-" + slug(name)
        if identifier not in locations:
            locations[identifier] = {"id": identifier, "name": name, "timezone": "Asia/Seoul"}
        parsed = coords(coordinates)
        if parsed and not locations[identifier].get("coordinates"):
            locations[identifier]["coordinates"] = parsed
        return identifier

    phases, regions = [], []
    for i, chapter in enumerate(chapters):
        pid = phase_ids[i]
        label = chapter.get("label") or chapter["title"]
        ids = [day_ids[day["date"]] for day in chapter.get("days", [])]
        phases.append({
            "id": pid, "label": label, "day_ids": ids,
            "color": ["#f59e0b", "#8b5cf6", "#06b6d4", "#10b981", "#ef4444", "#3b82f6"][i % 6],
            "description": chapter.get("intro", ""), "order": i,
        })
        regions.append({
            "id": "region-" + slug(label), "phase_id": pid, "title": chapter["title"],
            "intro": chapter.get("intro", ""), "day_ids": ids,
        })

    raw_tags = sorted({tag for day in days_source for tag in day.get("tags", [])})
    tag_info = {
        "flight": ("Flight", "plane"), "ho": ("Home office", "home"),
        "meet": ("Tour / meeting", "meet"), "bike": ("Cycling", "bike"),
        "onsen": ("Spa / sauna", "onsen"), "car": ("Car", "car"),
    }
    tags = [{"id": tag, "label": tag_info.get(tag, (tag.title(), "tag"))[0],
             "icon": tag_info.get(tag, ("", "tag"))[1], "filter_visible": True} for tag in raw_tags]

    hotel_groups_by_name: dict[str, list[dict[str, Any]]] = {}
    day_stay: dict[str, str] = {}
    for day in days_source:
        hotel = day.get("hotel")
        if not hotel:
            continue
        details = hotel if isinstance(hotel, dict) else {"name": hotel}
        name = str(details.get("name") or hotel).strip()
        day_date = date.fromisoformat(day["date"])
        groups = hotel_groups_by_name.setdefault(name, [])
        if groups and day_date.toordinal() == date.fromisoformat(groups[-1]["dates"][-1]).toordinal() + 1:
            group = groups[-1]
        else:
            group = {"dates": [], "details": {}}
            groups.append(group)
        group["dates"].append(day["date"])
        group["details"].update({
            key: value for key, value in details.items()
            if value not in (None, "")
        })

    accommodations, stays = [], []
    for name, groups in hotel_groups_by_name.items():
        accommodation_id = "accom-" + slug(name)
        accommodations.append({
            "id": accommodation_id, "name": name,
            "location_id": add_location(name), "type": "hotel",
        })
        for group_index, group in enumerate(groups, 1):
            dates = group["dates"]
            details = group["details"]
            stay_id = "stay-" + slug(name) + (f"-{group_index:02d}" if group_index > 1 else "")
            stay = {
                "id": stay_id, "accommodation_id": accommodation_id,
                "check_in": min(dates),
                "check_out": date.fromordinal(date.fromisoformat(max(dates)).toordinal() + 1).isoformat(),
                "booking_status": "unknown", "payment_status": "unknown",
            }
            if details.get("meals"):
                stay["meal_plan"] = str(details["meals"])
            notes = [str(details[k]) for k in ("note", "payment") if details.get(k)]
            if notes:
                stay["room_notes"] = " | ".join(notes)
            price = str(details.get("price", ""))
            match = re.search(r"([0-9][0-9 ,.]*?)\s*(KRW|EUR|USD|CZK)", price, re.I)
            if match:
                stay["price"] = {
                    "amount": float(re.sub(r"[ ,]", "", match.group(1))),
                    "currency": match.group(2).upper(), "basis": "per_night",
                    "display_override": price,
                }
            stays.append(stay)
            for day_date in dates:
                day_stay[day_date] = stay_id

    tasks, day_task_ids = [], {day["date"]: [] for day in days_source}
    for task in source.get("tasks", []):
        item = {
            "id": "task-" + slug(task["id"]), "text": task["text"],
            "status": "done" if task.get("done") is True or task.get("priority") == "done" else "open",
        }
        if task.get("date"):
            item["due_date"] = task["date"]
        priority = {"med": "medium"}.get(task.get("priority"), task.get("priority"))
        if priority in {"low", "medium", "high", "urgent"}:
            item["priority"] = priority
        tasks.append(item)
    for day in days_source:
        for i, task in enumerate(day.get("tasks", []), 1):
            if isinstance(task, str):
                task = {"text": task}
            tid = "task-" + slug(task.get("id") or f"{day_ids[day['date']]}-{i}")
            tasks.append({
                "id": tid, "text": task["text"],
                "status": "done" if task.get("done") is True or task.get("priority") == "done" else "open",
                "day_id": day_ids[day["date"]],
            })
            day_task_ids[day["date"]].append(tid)

    canonical_days = []
    for number, day in enumerate(days_source, 1):
        did = day_ids[day["date"]]
        location_id = add_location(day.get("location", "Unspecified location"), day.get("coords"))
        timeline, home_office = [], []
        for i, entry in enumerate(day.get("schedule", []), 1):
            label = str(entry.get("time", "")).strip()
            timeline_item = {
                "id": f"{did}-timeline-{i:02d}", "time_label": label,
                "text": entry.get("text", ""), "type": entry.get("type", "other"),
                "status": "planned",
            }
            if entry.get("note"):
                timeline_item["description"] = entry["note"]
            timeline.append(timeline_item)
            if entry.get("type") == "work":
                match = re.search(r"([0-2]\d:[0-5]\d)\s*[–-]\s*([0-2]\d:[0-5]\d)", label)
                office = {"note": entry.get("note") or entry.get("text", "")}
                if match:
                    office.update({"start": match.group(1), "end": match.group(2)})
                home_office.append(office)
        stops = []
        for i, place in enumerate(day.get("places", []), 1):
            stops.append({
                "id": f"{did}-stop-{i:02d}",
                "location_id": add_location(place.get("name", "Place"), place.get("coords")),
                "order": i - 1, "category": "Place", "status": "planned",
            })
        notes = []
        for i, note in enumerate(day.get("notes", []), 1):
            text = str(note)
            kind = "warning" if any(word in text.casefold() for word in ("closed", "overlap", "passport", "security", "quiet", "check")) else "info"
            notes.append({"id": f"{did}-note-{i:02d}", "text": text, "kind": kind, "visibility": "both"})
        record = {
            "id": did, "number": number, "date": day["date"], "title": day["title"],
            "subtitle": day.get("subtitle", ""), "phase_id": phase_for_day[day["date"]],
            "location_id": location_id, "weather_location_id": location_id,
            "tag_ids": [tag for tag in day.get("tags", []) if tag in raw_tags],
            "timeline": timeline, "stops": stops, "notes": notes,
            "task_ids": day_task_ids[day["date"]],
            "provenance": {"legacy_chapter": next(ch["title"] for ch in chapters if day in ch.get("days", []))},
        }
        if day["date"] in day_stay:
            record["stay_id"] = day_stay[day["date"]]
        if home_office:
            record["home_office"] = home_office
        canonical_days.append(record)

    transport = []
    for i, item in enumerate(source.get("transport", []), 1):
        parts = re.split(r"\s*(?:→|->)\s*", str(item.get("route", "")), maxsplit=1)
        mode = {"flight": "flight", "train": "rail", "bus": "bus", "ferry": "ferry", "bike": "bicycle"}.get(str(item.get("type", "")).casefold(), "other")
        record = {
            "id": f"transport-{i:02d}", "mode": mode,
            "from_location_id": add_location(parts[0] if parts else "Origin"),
            "to_location_id": add_location(parts[1] if len(parts) > 1 else (parts[0] if parts else "Destination")),
            "notes": " · ".join(part for part in (str(item.get("date", "")), str(item.get("time", ""))) if part),
        }
        if item.get("url"):
            record["url"] = item["url"]
        transport.append(record)

    contacts = []
    for i, item in enumerate(source.get("contacts", []), 1):
        record = {"id": "contact-" + slug(item.get("name", f"contact-{i}")), "name": item.get("name", "")}
        if item.get("detail"):
            record["notes"] = item["detail"]
        if item.get("url"):
            record["url"] = item["url"]
        contacts.append(record)

    links = [{"id": f"link-{i:02d}", "label": item["label"], "url": item["url"], "category": "Travel information"}
             for i, item in enumerate(source.get("links", []), 1)]
    for day in days_source:
        for i, item in enumerate(day.get("links", []), 1):
            links.append({
                "id": f"{day_ids[day['date']]}-link-{i:02d}",
                "label": item.get("label", "Day reference"),
                "url": item.get("url", ""),
                "category": "Day reference",
                "related_entity_ids": [day_ids[day["date"]]],
            })
    features = [{
        "id": "feature-" + slug(item.get("title", f"feature-{i}")),
        "category": "TRAVEL NOTES", "title": item.get("title", ""),
        "blocks": [{"type": "paragraph", "text": p} for p in item.get("paragraphs", [])],
    } for i, item in enumerate(source.get("features", []), 1)]

    trip = {
        "id": source.get("id", "migrated-trip"), "title": source.get("title", "Travel itinerary"),
        "short_title": source.get("short_name", ""), "subtitle": source.get("subtitle", ""),
        "start_date": min(d["date"] for d in days_source), "end_date": max(d["date"] for d in days_source),
        "timezone": "Asia/Seoul", "home_timezone": "Europe/Vienna",
        "language": "en", "country": "South Korea",
    }
    warnings = [
        "Source itinerary labels itself as a sample itinerary; review all content before treating it as a confirmed personal plan.",
        "The sample hotel is explicitly marked fictional in the source; booking status remains unknown.",
        "Legacy transport rows contain descriptive time text, not exact departure/arrival datetimes; no timestamps or booking status were inferred.",
        "Coordinates were carried over from source records and have not been independently geocoded or verified.",
    ]
    canonical = {
        "schema_version": "1.0", "engine_version": "1.0.0", "trip": trip,
        "presentation": {
            "theme": {"accent": source.get("accent", "#60a5fa"), "tokens": {}},
            "clocks": source.get("clocks", []), "tags": tags,
        },
        "phases": phases, "days": canonical_days, "locations": list(locations.values()),
        "accommodations": accommodations, "stays": stays, "tasks": tasks,
        "contacts": contacts, "transport_segments": transport, "links": links,
        "weather": {
            "enabled": bool(source.get("weather", False)), "provider": "open-meteo",
            "attribution": "Open-Meteo", "forecast_days": 16, "cache_hours": 24,
            "fallback": {"strategy": "none", "defaults": []},
        },
        "guide": {
            "cover": {"title_local": "서울", "subtitle": trip["subtitle"], "feature_labels": source.get("highlights", [])},
            "overview": {"highlights": source.get("highlights", [])},
            "features": features, "regions": regions,
        },
        "provenance": {
            "source_repository": "tonderm-miharu/Soul_2027",
            "source_file": source_path.as_posix(),
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "legacy_fields": {"source_top_level_keys": sorted(source)},
            "transformations": [
                {"entity_type": "phase", "description": "Legacy chapters became canonical phases and guide regions."},
                {"entity_type": "day", "description": "Chapter days became canonical day records."},
                {"entity_type": "timeline", "description": "Schedule entries became timeline entries; original time labels were preserved verbatim."},
                {"entity_type": "location", "description": "Places became stop records and normalized location entities."},
                {"entity_type": "stay", "description": "Hotel strings/details became accommodation and stay records; booking confirmation was not inferred."},
                {"entity_type": "task", "description": "Tasks, contacts, transport records, links and editorial features were mapped to canonical collections."},
                {"entity_type": "home_office", "description": "Work schedule entries were retained in timeline and home-office fields only where an explicit time range existed."},
            ],
            "warnings": [
                {"code": "sample_source", "message": warnings[0], "severity": "warning"},
                {"code": "fictional_accommodation", "message": warnings[1], "severity": "warning"},
                {"code": "incomplete_transport_timestamps", "message": warnings[2], "severity": "warning"},
                {"code": "unverified_coordinates", "message": warnings[3], "severity": "warning"},
            ],
        },
    }
    report = {
        "source": source_path.as_posix(), "source_sha256": canonical["provenance"]["source_sha256"],
        "trip_id": trip["id"], "day_count": len(canonical_days), "phase_count": len(phases),
        "location_count": len(locations), "task_count": len(tasks),
        "transport_segment_count": len(transport), "accommodation_count": len(accommodations),
        "warnings": warnings,
        "unmapped_top_level_fields": sorted(set(source) - {
            "title", "short_name", "subtitle", "accent", "id", "weather", "clocks",
            "highlights", "tasks", "transport", "contacts", "chapters", "features", "links",
        }),
    }
    return canonical, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    canonical, report = migrate(json.loads(raw.decode("utf-8")), raw, args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(canonical, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Migrated {report['day_count']} days into {args.output}")
    for warning in report["warnings"]:
        print(f"WARNING: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
