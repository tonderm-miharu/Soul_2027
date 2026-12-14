"""Read-only canonical build model shared by dashboard and guide renderers."""
from __future__ import annotations

from copy import deepcopy
from typing import Any


def index_by_id(rows: list[dict]) -> dict[str, dict]:
    return {row["id"]: row for row in rows}


def build_model(data: dict[str, Any]) -> dict[str, Any]:
    """Resolve canonical references into renderer-friendly view data.

    The input is never mutated. All IDs and source collections remain available
    alongside resolved objects so renderers can preserve provenance and links.
    """
    source = deepcopy(data)
    locations = index_by_id(source.get("locations", []))
    accommodations = index_by_id(source.get("accommodations", []))
    stays = index_by_id(source.get("stays", []))
    tasks = index_by_id(source.get("tasks", []))
    transports = index_by_id(source.get("transport_segments", []))
    phases = index_by_id(source.get("phases", []))
    regions = index_by_id(source.get("guide", {}).get("regions", []))
    contacts = source.get("contacts", [])
    links = source.get("links", [])

    resolved_days = []
    for day in sorted(source.get("days", []), key=lambda item: item["number"]):
        stay = stays.get(day.get("stay_id"))
        accommodation = accommodations.get(stay.get("accommodation_id")) if stay else None
        timeline = []
        for entry in day.get("timeline", []):
            segment = transports.get(entry.get("transport_segment_id"))
            location = locations.get(entry.get("location_id"))
            timeline.append({**entry, "location": location, "transport_segment": segment})
        stops = [
            {**stop, "location": locations.get(stop.get("location_id"))}
            for stop in sorted(day.get("stops", []), key=lambda item: item.get("order", 0))
        ]
        day_tasks = [tasks[task_id] for task_id in day.get("task_ids", [])]
        day_location = locations.get(day.get("location_id"))
        overnight_location = (
            locations.get(accommodation.get("location_id"))
            if accommodation and accommodation.get("location_id")
            else None
        ) or day_location
        resolved_days.append({
            **day,
            "location": day_location,
            "overnight_location": overnight_location,
            "weather_location": locations.get(day.get("weather_location_id")),
            "stay": stay,
            "accommodation": accommodation,
            "phase": phases.get(day.get("phase_id")),
            "region": regions.get(day.get("region_id")),
            "timeline": timeline,
            "stops": stops,
            "tasks": day_tasks,
        })

    resolved_transports = [
        {**segment,
         "from_location": locations.get(segment.get("from_location_id")),
         "to_location": locations.get(segment.get("to_location_id"))}
        for segment in source.get("transport_segments", [])
    ]

    resolved_day_by_id = {day["id"]: day for day in resolved_days}
    resolved_phases = []
    for phase in sorted(source.get("phases", []), key=lambda item: item.get("order", 0)):
        phase_days = [resolved_day_by_id[day_id] for day_id in phase.get("day_ids", [])]
        resolved_phases.append({**phase, "days": phase_days})

    return {
        "schema_version": source["schema_version"],
        "engine_version": source["engine_version"],
        "trip": source["trip"],
        "presentation": source.get("presentation", {}),
        "phases": resolved_phases,
        "days": resolved_days,
        "locations": source.get("locations", []),
        "accommodations": source.get("accommodations", []),
        "stays": source.get("stays", []),
        "tasks": source.get("tasks", []),
        "contacts": contacts,
        "transport_segments": source.get("transport_segments", []),
        "resolved_transports": resolved_transports,
        "links": links,
        "weather": source.get("weather", {}),
        "news": source.get("news", {}),
        "guide": source.get("guide", {}),
        "provenance": source.get("provenance", {}),
        "indexes": {
            "locations": locations,
            "accommodations": accommodations,
            "stays": stays,
            "tasks": tasks,
            "transport_segments": transports,
            "phases": phases,
            "regions": regions,
        },
    }


def dashboard_context(model: dict[str, Any]) -> dict[str, Any]:
    """Stable input contract for the interactive dashboard renderer."""
    return {
        "trip": model["trip"],
        "presentation": model["presentation"],
        "phases": model["phases"],
        "days": model["days"],
        "locations": model["locations"],
        "tasks": model["tasks"],
        "stays": model["stays"],
        "accommodations": model["accommodations"],
        "contacts": model["contacts"],
        "transport_segments": model["resolved_transports"],
        "links": model["links"],
        "weather": model["weather"],
        "news": model.get("news", {}),
    }


def guide_context(model: dict[str, Any]) -> dict[str, Any]:
    """Stable input contract for the editorial print-guide renderer."""
    guide = model["guide"]
    return {
        "trip": model["trip"],
        "presentation": model["presentation"],
        "cover": guide.get("cover", {}),
        "toc": guide.get("toc", {}),
        "overview": guide.get("overview", {}),
        "features": guide.get("features", []),
        "regions": guide.get("regions", []),
        "hotel_spotlights": guide.get("hotel_spotlights", []),
        "reference_sections": guide.get("reference_sections", []),
        "back_cover": guide.get("back_cover", {}),
        "days": model["days"],
        "phases": model["phases"],
        "locations": model["locations"],
        "accommodations": model["accommodations"],
        "stays": model["stays"],
        "transport_segments": model["transport_segments"],
        "links": model["links"],
    }
