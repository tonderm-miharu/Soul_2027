"""Initial data-driven interactive dashboard renderer.

This is the first renderer foundation, not yet a Japan 2026 parity release.
"""
from __future__ import annotations

import calendar
import html
import json
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlsplit


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _format_date_range(start: Any, end: Any) -> str:
    try:
        first = date.fromisoformat(str(start))
        last = date.fromisoformat(str(end))
    except (TypeError, ValueError):
        return " — ".join(part for part in (str(start or ""), str(end or "")) if part)
    if first.year == last.year and first.month == last.month:
        return f"{first.day}–{last.day} {last.strftime('%b %Y')}"
    if first.year == last.year:
        return f"{first.day} {first.strftime('%b')} – {last.day} {last.strftime('%b %Y')}"
    return f"{first.strftime('%d %b %Y')} – {last.strftime('%d %b %Y')}"


def _json_script(value: Any) -> str:
    # Prevent a user-authored string from terminating the script element.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _safe_http_url(value: Any) -> str:
    """Accept only absolute HTTP(S) links; reject executable and malformed schemes."""
    raw = str(value or "").strip()
    try:
        parsed = urlsplit(raw)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            return ""
        if parsed.username is not None or parsed.password is not None:
            return ""
        return raw
    except ValueError:
        return ""


def _map_url(location: dict[str, Any]) -> str:
    explicit = _safe_http_url(location.get("map_url"))
    if explicit:
        return explicit
    query = location.get("map_query") or location.get("address")
    coordinates = location.get("coordinates") or {}
    if not query and isinstance(coordinates, dict):
        latitude = coordinates.get("latitude")
        longitude = coordinates.get("longitude")
        if isinstance(latitude, (int, float)) and isinstance(longitude, (int, float)):
            query = f"{latitude},{longitude}"
    if not query:
        query = location.get("name")
    return "https://www.google.com/maps/search/?" + urlencode({"api": "1", "query": str(query)}) if query else ""


def _render_stop(stop: dict[str, Any]) -> str:
    location = stop.get("location") or {}
    name = location.get("name") or "Stop"
    category = stop.get("category", "")
    status = stop.get("status", "")
    map_href = _map_url(location)
    reference_href = _safe_http_url(stop.get("url"))
    metadata = " · ".join(part for part in (category, status.replace("_", " ").title() if status else "") if part)
    notes = [value for value in (stop.get("note"), location.get("description")) if value]
    map_icon = (
        '<svg class="poi-icon" viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 1 1 18 0z"/>'
        '<circle cx="12" cy="10" r="3"/></svg>'
    )
    if map_href:
        map_action = (
            f'<a class="poi-link" href="{_e(map_href)}" target="_blank" rel="noopener noreferrer" '
            f'title="Open {_e(name)} in map" aria-label="Open {_e(name)} in map">'
            f'{map_icon}<span>{_e(name)}</span><small>Map ↗</small></a>'
        )
    else:
        map_action = (
            f'<span class="poi-link poi-link-static">{map_icon}<span>{_e(name)}</span></span>'
        )
    actions = (
        f'<a href="{_e(reference_href)}" target="_blank" rel="noopener noreferrer" class="poi-detail-link">Details ↗</a>'
        if reference_href else ""
    )
    return (
        '<div class="poi-entry">'
        + map_action
        + (f'<small class="poi-meta">{_e(metadata)}</small>' if metadata else "")
        + "".join(f'<small class="poi-note">{_e(note)}</small>' for note in notes)
        + actions + '</div>'
    )


def _render_note(note: Any) -> str:
    if isinstance(note, dict):
        if note.get("visibility", "both") not in {"dashboard", "both"}:
            return ""
        kind = note.get("kind", "info")
        if kind not in {"info", "tip", "warning", "highlight", "reminder", "other"}:
            kind = "info"
        value = note.get("text", note.get("content", ""))
    else:
        kind = "info"
        value = note
    css_kind = kind if kind in {"warning", "tip", "highlight", "reminder"} else ""
    icon_class = "text-icon-warning" if kind == "warning" else "text-icon-highlight" if kind in {"tip", "highlight", "reminder"} else ""
    icon_paths = {
        "warning": '<path d="M12 3 2.8 19h18.4L12 3z"/><path d="M12 9v4m0 3h.01"/>',
        "tip": '<path d="M9 18h6m-5 3h4m-2-19a7 7 0 00-4 12.75c.6.4 1 1 1 1.75h6c0-.75.4-1.35 1-1.75A7 7 0 0012 2z"/>',
        "highlight": '<path d="m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9L12 3z"/>',
        "reminder": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
        "other": '<circle cx="12" cy="12" r="2"/>',
    }
    icon = f'<svg class="text-icon {icon_class}" viewBox="0 0 24 24" aria-hidden="true">{icon_paths.get(kind, icon_paths["info"])}</svg>'
    return (
        f'<div class="note-item {css_kind}"><span class="note-marker">{icon}</span>'
        f'<span class="note-text">{_e(value)}</span></div>'
    )


def _tag_icon_svg(icon: Any, tag_id: str = "") -> str:
    raw_icon = str(icon or "")
    if raw_icon and any(ord(char) > 127 for char in raw_icon):
        return f'<span class="tag-emoji" aria-hidden="true">{_e(raw_icon)}</span>'
    key = str(icon or tag_id).casefold().replace("_", "-")
    if any(word in key for word in ("bike", "cycle")):
        path = '<circle cx="5.5" cy="17.5" r="3.5"/><circle cx="18.5" cy="17.5" r="3.5"/><path d="M15 6h-3l-3 6h6l-3-6M5.5 17.5L9 12l3 5.5h6.5l-4-7"/>'
    elif "car" in key:
        path = '<path d="M5 17h14l1-5-2-5H6l-2 5 1 5zM4 12h16M7 17v2M17 17v2"/><circle cx="7.5" cy="15" r="1"/><circle cx="16.5" cy="15" r="1"/>'
    elif any(word in key for word in ("flight", "plane", "air")):
        path = '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 00-3 0V9l-8 5v2l8-2.5v5.5l-2 1.5v1.5l3.5-1 3.5 1v-1.5l-2-1.5v-5.5l8 2.5z"/>'
    elif "train" in key or "rail" in key:
        path = '<rect x="5" y="3" width="14" height="16" rx="3"/><path d="M8 19l-2 3M16 19l2 3M8 7h8M8 12h.01M16 12h.01M9 16h6"/>'
    elif any(word in key for word in ("onsen", "bath", "spa")):
        path = '<path d="M3 12h18M5 12v5a3 3 0 003 3h8a3 3 0 003-3v-5M7 9c-1-1 1-2 0-3M12 9c-1-1 1-2 0-3M17 9c-1-1 1-2 0-3"/>'
    elif any(word in key for word in ("work", "office", "home")):
        path = '<rect x="3" y="5" width="18" height="13" rx="2"/><path d="M8 21h8M12 18v3"/>'
    elif any(word in key for word in ("meet", "people", "friend", "event")):
        path = '<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a6 6 0 0112 0v1M16 5a3 3 0 010 6M18 14a5 5 0 013 5v1"/>'
    elif any(word in key for word in ("food", "meal", "restaurant")):
        path = '<path d="M6 3v7M3 3v4a3 3 0 006 0V3M6 10v11M16 3v18M16 3c3 2 4 5 4 8h-4"/>'
    else:
        path = '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1116 0z"/><circle cx="12" cy="10" r="2.5"/>'
    return f'<svg class="tag-icon" viewBox="0 0 24 24" fill="none" stroke="#d1d5db" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'


def _weather_icon_svg(description: Any, region_id: str = "") -> str:
    """Small inline SVG weather icon; no remote icon or font dependency."""
    value = str(description or "").casefold()
    if region_id == "transit" or "flight" in value:
        kind = "flight"
    elif any(word in value for word in ("thunder", "storm", "hail")):
        kind = "storm"
    elif any(word in value for word in ("snow", "sleet")):
        kind = "snow"
    elif any(word in value for word in ("rain", "drizzle", "shower")):
        kind = "rain"
    elif any(word in value for word in ("fog", "mist")):
        kind = "fog"
    elif "partly" in value or "variable" in value:
        kind = "partly"
    elif any(word in value for word in ("cloud", "overcast")):
        kind = "cloudy"
    elif any(word in value for word in ("sun", "clear")):
        kind = "sun"
    else:
        kind = "partly"
    paths = {
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
        "partly": '<path d="M12 2v2M4.93 4.93l1.41 1.41M2 12h2"/><circle cx="12" cy="10" r="4"/><path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/>',
        "cloudy": '<path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/>',
        "rain": '<path d="M16 13v8M8 13v8M12 15v8"/><path d="M20 16.58A5 5 0 0018 7h-1.26A8 8 0 104 15.25"/>',
        "snow": '<path d="M20 17.58A5 5 0 0018 8h-1.26A8 8 0 104 16.25"/><path d="M8 20h.01M12 21h.01M16 20h.01M12 17h.01"/>',
        "storm": '<path d="M19 16.9A5 5 0 0018 7h-1.26a8 8 0 10-11.62 9"/><path d="M13 11l-4 6h5l-1 5"/>',
        "fog": '<path d="M4 14h16M4 10h16M4 18h16"/>',
        "flight": '<path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 00-3 0V9l-8 5v2l8-2.5v5.5l-2 1.5v1.5l3.5-1 3.5 1v-1.5l-2-1.5v-5.5l8 2.5z"/>'
    }
    return f'<svg class="weather-icon wi-{kind}" viewBox="0 0 24 24" aria-hidden="true">{paths[kind]}</svg>'


def render_dashboard(context: dict[str, Any]) -> str:
    trip = context["trip"]
    days = context["days"]
    tags = context.get("presentation", {}).get("tags", [])
    tasks = context.get("tasks", [])
    phases = context.get("phases", [])
    clocks = context.get("presentation", {}).get("clocks", [])
    accommodations = context.get("accommodations", [])
    locations = context.get("locations", [])
    stays = context.get("stays", [])
    contacts = context.get("contacts", [])
    transports = context.get("transport_segments", [])
    links = context.get("links", [])
    weather = context.get("weather", {}) or {}
    weather_enabled = bool(weather.get("enabled"))
    weather_defaults = ((weather.get("fallback") or {}).get("defaults") or [])
    theme = context.get("presentation", {}).get("theme", {})
    tokens = theme.get("tokens", {}) if isinstance(theme, dict) else {}
    accent = theme.get("accent", tokens.get("accent", "#60a5fa"))
    tags_by_id = {tag.get("id"): tag for tag in tags if isinstance(tag, dict)}
    phase_colors = {str(phase.get("id")): phase.get("color", accent) for phase in phases if isinstance(phase, dict)}
    day_cards = []
    for day in days:
        location = day.get("location") or {}
        stay = day.get("stay") or {}
        accommodation = day.get("accommodation") or {}

        timeline_rows = []
        for item in day.get("timeline", []):
            kind = item.get("type", "")
            if kind not in {"transport", "food", "sight", "work"}:
                kind = "default"
            time_label = item.get("time_label") or item.get("start_time", "")
            if item.get("end_time") and item.get("end_time") != time_label:
                time_label = f'{time_label}–{item.get("end_time")}' if time_label else item.get("end_time")
            status = item.get("status", "")
            timeline_rows.append(
                f'<div class="tl-item"><span class="tl-dot {kind}"></span>'
                f'<div class="tl-time">{_e(time_label)}</div><div class="tl-text">{_e(item.get("text", ""))}</div>'
                + (f'<div class="tl-note">{_e(item.get("description"))}</div>' if item.get("description") else "")
                + (f'<div class="tl-note">{_e(status.replace("_", " ").title())}</div>' if status else "")
                + '</div>'
            )
        timeline = "".join(timeline_rows)
        notes = "".join(
            _render_note(note) for note in day.get("notes", [])
            if not isinstance(note, dict) or note.get("visibility", "both") in {"dashboard", "both"}
        )
        stops = "".join(_render_stop(stop) for stop in day.get("stops", []))

        day_tag_items = []
        for tag_id in day.get("tag_ids", []):
            tag = tags_by_id.get(tag_id)
            if not tag:
                continue
            label = tag.get("label", tag_id)
            icon = tag.get("icon", "")
            color = tag.get("color", "")
            safe_color = color if isinstance(color, str) and len(color) == 7 and color.startswith("#") and all(ch in "0123456789abcdefABCDEF" for ch in color[1:]) else ""
            style = f' style="--tag-color:{_e(safe_color)}"' if safe_color else ""
            day_tag_items.append(
                f'<span class="tag-box" title="{_e(label)}"{style}>{_tag_icon_svg(icon, tag_id)}</span>'
            )
        day_tags_html = "".join(day_tag_items)
        tags_text = " ".join(day.get("tag_ids", []))
        visible_note_text = [
            note.get("text", note.get("content", "")) if isinstance(note, dict) else note
            for note in day.get("notes", [])
            if not isinstance(note, dict) or note.get("visibility", "both") in {"dashboard", "both"}
        ]
        search_terms = [
            day.get("title", ""), day.get("subtitle", ""), day.get("date", ""),
            location.get("name", ""), tags_text,
            " ".join(tag.get("label", "") for tag in (tags_by_id.get(tag_id, {}) for tag_id in day.get("tag_ids", []))),
            accommodation.get("name", "")
        ]
        search_terms.extend((stop.get("location") or {}).get("name", "") for stop in day.get("stops", []))
        search_terms.extend(item.get("text", "") for item in day.get("timeline", []))
        search_terms.extend(visible_note_text)
        day_search = " ".join(str(term) for term in search_terms if term).casefold()

        day_number = int(day.get("number", 0))
        day_id = _e(day.get("id"))
        day_phase_color = phase_colors.get(str(day.get("phase_id", "")), accent)
        stay_status = str(stay.get("booking_status", "") or "").strip()
        stay_provider = str(stay.get("provider", "") or "").strip()
        stay_payment_status = str(stay.get("payment_status", "") or "").strip()
        stay_price = stay.get("price") if isinstance(stay.get("price"), dict) else {}
        stay_price_label = stay_price.get("display_override", "")
        if not stay_price_label and stay_price.get("amount") is not None and stay_price.get("currency"):
            stay_price_label = f'{stay_price["amount"]:g} {stay_price["currency"]}'
        stay_meal_plan = str(stay.get("meal_plan", "") or "").strip()
        stay_cancellation_deadline = str(stay.get("cancellation_deadline", "") or "").strip()
        stay_cancellation_policy = str(stay.get("cancellation_policy", "") or "").strip()
        stay_room_notes = str(stay.get("room_notes", "") or "").strip()
        stay_note_class = "hotel-note hotel-note-warning" if "fictional" in stay_room_notes.casefold() else "hotel-note"
        stay_note_html = f'<p class="{stay_note_class}">{_e(stay_room_notes)}</p>' if stay_room_notes else ""
        stay_badges = []
        provider_classes = {
            "trip": "badge-trip", "agoda": "badge-agoda", "booking": "badge-booking",
            "japanican": "badge-japanican", "ikyu": "badge-ikyu", "revolut": "badge-revolut",
            "hotelweb": "badge-hotelweb", "klook": "badge-klook",
        }
        if stay_provider:
            provider_class = provider_classes.get(stay_provider.casefold(), "")
            stay_badges.append(
                f'<span class="hotel-badge {_e(provider_class)}">{_e(stay_provider)}</span>'
            )
        if stay_status and stay_status != "unknown":
            stay_badges.append(
                f'<span class="hotel-badge badge-booking-status">{_e(stay_status.replace("_", " ").title())}</span>'
            )
        payment_labels = {
            "paid": ("badge-paid", "Paid"),
            "pay_on_site": ("badge-onsite", "On-site"),
            "deposit_paid": ("badge-onsite", "Deposit paid"),
            "unpaid": ("", "Unpaid"),
        }
        if stay_payment_status in payment_labels:
            payment_class, payment_label = payment_labels[stay_payment_status]
            stay_badges.append(
                f'<span class="hotel-badge {_e(payment_class)}">{_e(payment_label)}</span>'
            )
        meal_key = stay_meal_plan.casefold().replace("_", "-")
        if meal_key:
            meal_class, meal_label = {
                "breakfast": ("badge-breakfast", "Breakfast"),
                "half-board": ("badge-halfboard", "Half board"),
            }.get(meal_key, ("", stay_meal_plan))
            stay_badges.append(
                f'<span class="hotel-badge {_e(meal_class)}">{_e(meal_label)}</span>'
            )
        if stay_cancellation_deadline:
            stay_badges.append(
                f'<span class="hotel-badge badge-cancel">Cancel by {_e(stay_cancellation_deadline)}</span>'
            )
        stay_badges_html = f'<div class="hotel-badges">{"".join(stay_badges)}</div>' if stay_badges else ""
        stay_cancellation_html = (
            f'<p class="hotel-note">{_e(stay_cancellation_policy)}</p>'
            if stay_cancellation_policy else ""
        )
        try:
            day_date = date.fromisoformat(day.get("date", ""))
            day_date_label = day_date.strftime("%d.%m")
            weekday_label = day_date.strftime("%a")
            weather_month = day_date.month
        except (TypeError, ValueError):
            day_date_label = str(day.get("date", ""))
            weekday_label = ""
            weather_month = 0
        weather_location = day.get("weather_location") or location
        weather_region = weather_location.get("region_id") or day.get("region_id") or ""
        weather_fallback = next((
            item for item in weather_defaults
            if item.get("region_id") == weather_region and item.get("month") == weather_month
        ), None)
        weather_inline = ""
        weather_detail = ""
        if weather_enabled:
            inline_icon = _weather_icon_svg(
                weather_fallback.get("description", "") if weather_fallback else "",
                weather_region
            ) if weather_fallback else ""
            inline_temp = (
                f'{round(weather_fallback["max_temp_c"])}°C'
                if weather_fallback and weather_fallback.get("max_temp_c") is not None else ""
            )
            weather_inline = (
                f'<span class="weather-inline" id="weather-inline-{day_id}" data-weather-day="{day_id}" '
                f'title="{_e(weather_fallback.get("description", "Weather forecast") if weather_fallback else "Weather forecast")}">'
                f'{inline_icon}<span class="weather-inline-temp">{_e(inline_temp)}</span></span>'
            )
            if weather_fallback:
                low = weather_fallback.get("min_temp_c")
                high = weather_fallback.get("max_temp_c")
                temp_label = f'{round(low)}–{round(high)}°C' if low is not None and high is not None else "Seasonal outlook"
                weather_detail = (
                    f'<div class="weather-detail" id="weather-detail-{day_id}" data-weather-detail="{day_id}">'
                    f'<span class="weather-detail-icon">{_weather_icon_svg(weather_fallback.get("description", ""), weather_region)}</span>'
                    f'<div class="weather-detail-info"><div class="weather-detail-temp">{_e(temp_label)} '
                    f'<span class="weather-badge weather-avg">seasonal average</span></div>'
                    f'<div class="weather-detail-desc">{_e(weather_fallback.get("description", "Seasonal outlook"))}</div></div></div>'
                )
            else:
                weather_detail = f'<div class="weather-detail" id="weather-detail-{day_id}" data-weather-detail="{day_id}" hidden></div>'
        day_hotel = (
            '<div class="day-hotel">'
            + (f'<span class="hotel-name" title="{_e(accommodation.get("name", ""))}">{_e(accommodation.get("name", ""))}</span>' if accommodation.get("name") else "")
            + (
                '<div class="day-hotel-row">'
                + (f'<div class="day-hotel-icons">{day_tags_html}</div>' if day_tags_html else "")
                + (f'<span class="hotel-price">{_e(stay_price_label)}</span>' if stay_price_label else "")
                + '</div>'
                if day_tags_html or stay_price_label else ""
            )
            + '</div>'
        )
        day_title_line = str(day.get("title", "Untitled day") or "Untitled day")
        if day.get("subtitle"):
            day_title_line += f' – {day.get("subtitle")}'
        day_tasks = [
            task for task in tasks
            if task.get("day_id") == day.get("id") or day.get("id") in task.get("day_ids", [])
        ]
        day_tasks_html = "".join(
            f'<label class="day-task-item"><input class="day-task-checkbox" type="checkbox" data-task-id="{_e(task.get("id"))}" data-default-done="{str(task.get("status", "open") == "done").lower()}"{" disabled" if task.get("status") == "cancelled" else ""}>'
            f'<span class="task-text">{_e(task.get("text", ""))}</span></label>'
            for task in day_tasks
        )
        day_box_class = "day-num-box weekend" if weekday_label in {"Sat", "Sun"} else "day-num-box"
        day_notes_html = f'<div class="notes-content">{notes}</div>' if notes else ""
        day_stops_html = f'<div class="poi-list">{stops}</div>' if stops else '<p class="empty-detail">No places listed.</p>'
        day_timeline_html = f'<div class="timeline">{timeline}</div>' if timeline else '<p class="empty-detail">No schedule entries.</p>'
        day_cards.append(
            f'<article id="day-{day_id}" class="day-card" data-phase="{_e(day.get("phase_id", ""))}" style="--day-phase-color:{_e(day_phase_color)}" data-search="{_e(day_search)}" data-tags="{_e(tags_text)}">'
            f'<div class="day-head day-toggle" role="button" tabindex="0" aria-expanded="false" aria-controls="details-{day_id}">'
            f'<div class="{day_box_class}"><span class="day-n">{_e(day_date_label)}</span><span class="day-dow">{_e(weekday_label)}</span></div>'
            f'<div class="day-info"><h3>{_e(location.get("name") or day.get("title", "Untitled day"))}{weather_inline}</h3>'
            f'<p>{_e(day_title_line)}</p>'
            + '</div>'
            + day_hotel
            + '<span class="expand-btn" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></span></div>'
            + f'<div id="details-{day_id}" class="day-body"><div class="day-body-inner">'
            + (f'<div class="mobile-tags">{day_tags_html}</div>' if day_tags_html else "")
            + weather_detail
            + '<div class="detail-grid">'
            + f'<section class="detail-section"><div class="detail-title">Schedule</div>{day_timeline_html}</section>'
            + f'<section class="detail-section"><div class="detail-title">Places</div>{day_stops_html}</section>'
            + '</div>'
            + (f'<section class="detail-section notes-section"><div class="detail-title">Notes</div>{day_notes_html}</section>' if notes else "")
            + (
                f'<section class="detail-section"><div class="detail-title">Accommodation</div>'
                f'<div class="hotel-card"><div><div class="name">{_e(accommodation.get("name", ""))}</div>'
                f'{stay_badges_html}{stay_note_html}{stay_cancellation_html}</div>'
                + (f'<div class="price">{_e(stay_price_label)}</div>' if stay_price_label else "")
                + '</div></section>'
                if accommodation.get("name") else ""
            )
            + (f'<section class="detail-section"><div class="detail-title">Tasks</div><div class="day-tasks">{day_tasks_html}</div></section>' if day_tasks_html else "")
            + '</div></div></article>'
        )

    days_by_date: dict[date, dict[str, Any]] = {}
    for day in days:
        try:
            days_by_date[date.fromisoformat(day.get("date", ""))] = day
        except (TypeError, ValueError):
            continue
    month_keys = sorted({(day_date.year, day_date.month) for day_date in days_by_date})
    calendar_parts = []
    weekdays = "".join(f'<span class="calendar-header">{label}</span>' for label in ("M", "T", "W", "T", "F", "S", "S"))
    for year, month in month_keys:
        month_days = calendar.monthrange(year, month)[1]
        offset = date(year, month, 1).weekday()
        cells = ['<span class="calendar-day empty calendar-empty" aria-hidden="true"></span>'] * offset
        for day_number in range(1, month_days + 1):
            day_date = date(year, month, day_number)
            day = days_by_date.get(day_date)
            weekend = " weekend" if day_date.weekday() >= 5 else ""
            if day is None:
                cells.append(
                    f'<span class="calendar-day calendar-cell calendar-outside{weekend}" '
                    f'aria-label="{day_date.isoformat()}: no itinerary entry"><strong>{day_number}</strong></span>'
                )
                continue
            day_id = _e(day.get("id"))
            day_title = _e(day.get("title", "Day"))
            day_location = _e((day.get("location") or {}).get("name", ""))
            day_phase_color = _e(phase_colors.get(str(day.get("phase_id", "")), accent))
            cells.append(
                f'<a class="calendar-day calendar-cell{weekend}" style="--day-phase-color:{day_phase_color}" href="#day-{day_id}" '
                f'data-day-target="{day_id}" data-date="{day_date.isoformat()}" '
                f'title="{day_title} · {day_location}" aria-label="{day_date.isoformat()}: {day_title}, {day_location}">'
                f'<strong>{day_number}</strong></a>'
            )
        calendar_parts.append(
            f'<section class="calendar-month"><h3>{_e(calendar.month_name[month])} {year}</h3>'
            f'<div class="calendar-grid">{weekdays}{"".join(cells)}</div></section>'
        )
    calendar_items = "".join(calendar_parts)
    task_status_counts = {status: sum(1 for task in tasks if task.get("status", "open") == status) for status in ("open", "in_progress", "done", "cancelled")}
    task_summary = (
        '<div class="task-overview-summary" role="status" aria-label="Task progress" aria-live="polite" aria-atomic="true">'
        + "".join(
            f'<div><strong data-task-count="{status}">{task_status_counts[status]}</strong><span>{label}</span></div>'
            for status, label in (("open", "Open"), ("in_progress", "In progress"), ("done", "Done"), ("cancelled", "Cancelled"))
        )
        + "</div>"
        if tasks else ""
    )
    priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
    dated_tasks = sorted(
        [task for task in tasks if task.get("due_date")],
        key=lambda task: (task.get("due_date", ""), priority_order.get(task.get("priority", "medium"), 2), task.get("text", "").casefold()),
    )
    undated_tasks = sorted(
        [task for task in tasks if not task.get("due_date")],
        key=lambda task: (priority_order.get(task.get("priority", "medium"), 2), task.get("text", "").casefold()),
    )
    def render_task_group(items: list[dict[str, Any]], heading: str) -> str:
        if not items:
            return ""
        rows = []
        for task in items:
            status = task.get("status", "open")
            priority = task.get("priority", "medium")
            due = task.get("due_date", "")
            metadata = " · ".join(part for part in (task.get("category", ""), due, priority.replace("_", " ").title()) if part)
            description = f'<small>{_e(task.get("description"))}</small>' if task.get("description") else ""
            task_url = _safe_http_url(task.get("url"))
            link = f'<a href="{_e(task_url)}" target="_blank" rel="noopener noreferrer">Open reference ↗</a>' if task_url else ""
            disabled = " disabled" if status == "cancelled" else ""
            rows.append(
                f'<label class="task task-{_e(priority)}" data-canonical-status="{_e(status)}">'
                f'<input type="checkbox" data-task-id="{_e(task.get("id"))}" data-default-done="{str(status == "done").lower()}"{disabled}>'
                f'<span class="task-content"><strong>{_e(task.get("text", ""))}</strong>'
                f'<small class="task-meta">{_e(metadata or status.replace("_", " ").title())}</small>{description}{link}</span></label>'
            )
        return f'<section class="task-group"><h3>{_e(heading)}</h3>{"".join(rows)}</section>'
    task_items = task_summary + render_task_group(dated_tasks, "By date") + render_task_group(undated_tasks, "No fixed date")
    tag_buttons = '<button class="filter-btn active" data-tag="all" data-filter="all"><span class="filter-text">All</span></button>' + "".join(
        f'<button class="filter-btn" data-tag="{_e(tag.get("id"))}" data-filter="{_e(tag.get("id"))}" title="{_e(tag.get("label", tag.get("id")))}">'
        f'{_tag_icon_svg(tag.get("icon", ""), str(tag.get("id", "")))}<span class="filter-text">{_e(tag.get("label", tag.get("id")))}</span></button>'
        for tag in tags if isinstance(tag, dict)
    )
    phase_groups = []
    for phase_index, phase in enumerate(phases):
        phase_days = []
        for day in phase.get("days", []):
            day_id = str(day.get("id", ""))
            day_date = str(day.get("date", ""))
            day_number = day.get("number", "")
            day_title = str(day.get("title", ""))
            phase_days.append(
                f'<button type="button" class="day-block" data-day-target="{_e(day_id)}" '
                f'data-day-date="{_e(day_date)}" aria-label="{_e("Day " + str(day_number) + ": " + day_title)}" '
                f'title="{_e(day_date + " · " + day_title)}">{_e(day_number)}</button>'
            )
        phase_groups.append(
            ( '<div class="phase-separator" aria-hidden="true"></div>' if phase_index else "" )
            + f'<div class="progress-phase" data-phase="{_e(phase.get("id"))}" style="--phase-color:{_e(phase.get("color", accent))}">'
            + f'<span class="phase-label">{_e(phase.get("label", phase.get("id", "")))}</span>'
            + f'<div class="phase-days">{"".join(phase_days)}</div></div>'
        )
    phase_strip = "".join(phase_groups)
    clock_items = "".join(
        f'<div class="tz-block" data-timezone="{_e(clock.get("time_zone", ""))}">'
        f'<span class="tz-label">{_e(clock.get("label", "Time"))}</span><span class="tz-time">--:--</span></div>'
        for clock in clocks
    )
    news_config = context.get("news", {}) or {}
    news_title = _e(news_config.get("title", "Trip News"))
    news_url = _safe_http_url(news_config.get("source_url"))
    news_feed_url = _safe_http_url(news_config.get("feed_url"))
    news_api_url = _safe_http_url(news_config.get("api_url", "https://api.rss2json.com/v1/api.json"))
    if news_api_url and urlsplit(news_api_url).scheme != "https":
        news_api_url = ""
    news_enabled = bool(news_config.get("enabled") and news_feed_url and news_api_url)
    news_placeholder = "Loading headlines…" if news_enabled else "News is optional and is not configured for this trip."
    news_sidebar = (
        f'<section class="sidebar-news" id="sidebarNews"><div class="sidebar-news-header">'
        f'<span aria-hidden="true">▤</span>{news_title}<span class="sidebar-news-badge" id="news-badge"></span></div>'
        f'<div class="news-list" id="news-list"><div class="news-offline">{news_placeholder}</div></div>'
        + (f'<a href="{_e(news_url)}" target="_blank" rel="noopener noreferrer" class="news-more">Open news source ↗</a>' if news_url else "")
        + '</section>'
    )
    hotel_rows = []
    for item in accommodations:
        website = _safe_http_url(item.get("website"))
        map_href = _safe_http_url(item.get("map_url"))
        actions = []
        if website:
            actions.append(f'<a href="{_e(website)}" target="_blank" rel="noopener noreferrer">Website ↗</a>')
        if map_href:
            actions.append(f'<a href="{_e(map_href)}" target="_blank" rel="noopener noreferrer">Map ↗</a>')
        hotel_rows.append(
            f'<article class="data-row"><strong>{_e(item.get("name", ""))}</strong>'
            f'<span>{_e(item.get("type", ""))} · {_e(item.get("phone", ""))}</span>'
            + (f'<span class="data-actions">{" · ".join(actions)}</span>' if actions else "")
            + '</article>'
        )
    hotel_items = "".join(hotel_rows)
    accommodation_by_id = {item.get("id"): item for item in accommodations}
    stay_items = "".join(
        f'<article class="data-row"><strong>{_e((accommodation_by_id.get(item.get("accommodation_id")) or {}).get("name", "Accommodation"))}</strong>'
        f'<span>{_e(item.get("check_in", ""))} → {_e(item.get("check_out", ""))}</span>'
        f'<span>Booking: {_e(item.get("booking_status", "unknown"))} · Payment: {_e(item.get("payment_status", "unknown"))}</span></article>'
        for item in stays
    )
    contact_rows = []
    for item in contacts:
        actions = []
        if item.get("phone"):
            actions.append(f'<a href="tel:{_e(item.get("phone"))}">Call</a>')
        if item.get("email"):
            actions.append(f'<a href="mailto:{_e(item.get("email"))}">Email</a>')
        contact_url = _safe_http_url(item.get("url"))
        if contact_url:
            actions.append(f'<a href="{_e(contact_url)}" target="_blank" rel="noopener noreferrer">Website ↗</a>')
        contact_rows.append(
            f'<article class="data-row"><strong>{_e(item.get("name", ""))}</strong>'
            f'<span>{_e(item.get("role", item.get("organization", "")))}</span>'
            + (f'<span>{_e(item.get("phone", ""))} · {_e(item.get("email", ""))}</span>' if item.get("phone") or item.get("email") else "")
            + (f'<span class="data-actions">{" · ".join(actions)}</span>' if actions else "")
            + (f'<small>{_e(item.get("notes", ""))}</small>' if item.get("notes") else "")
            + '</article>'
        )
    contact_items = "".join(contact_rows)
    transport_rows = []
    for item in transports:
        origin = item.get("from_location") or {}
        destination = item.get("to_location") or {}
        ticket_url = _safe_http_url(item.get("url"))
        departure_label = (item.get("departure") or {}).get("local_datetime", "")
        arrival_label = (item.get("arrival") or {}).get("local_datetime", "")
        actions = []
        for label, place in (("Origin map", origin), ("Destination map", destination)):
            map_href = _map_url(place)
            if map_href:
                actions.append(f'<a href="{_e(map_href)}" target="_blank" rel="noopener noreferrer">{label} ↗</a>')
        if ticket_url:
            actions.append(f'<a href="{_e(ticket_url)}" target="_blank" rel="noopener noreferrer">Booking ↗</a>')
        transport_rows.append(
            f'<article class="data-row"><strong>{_e(item.get("mode", "").replace("_", " ").title())}: {_e(origin.get("name", item.get("from_location_id", "")))} → {_e(destination.get("name", item.get("to_location_id", "")))}</strong>'
            f'<span>{_e(item.get("operator", ""))} {_e(item.get("service_number", ""))}</span>'
            + (f'<span>{_e(departure_label)} → {_e(arrival_label)}</span>' if departure_label or arrival_label else "")
            + (f'<span>{_e(item.get("booking_status", "").replace("_", " ").title())}</span>' if item.get("booking_status") else "")
            + (f'<small>{_e(item.get("notes", ""))}</small>' if item.get("notes") else "")
            + (f'<span class="data-actions">{" · ".join(actions)}</span>' if actions else "")
            + '</article>'
        )
    transport_items = "".join(transport_rows)
    link_rows = []
    for item in links:
        safe_url = _safe_http_url(item.get("url"))
        content = f'<strong>{_e(item.get("label", ""))}</strong><span>{_e(item.get("category", ""))} · {_e(item.get("description", ""))}</span>'
        if safe_url:
            link_rows.append(f'<a class="data-row link-row" href="{_e(safe_url)}" target="_blank" rel="noopener noreferrer">{content}<span class="external-link-indicator" aria-hidden="true">↗</span></a>')
        else:
            link_rows.append(f'<article class="data-row">{content}<small>Link unavailable: only HTTP(S) links are supported.</small></article>')
    link_items = "".join(link_rows)
    unique_locations = {((day.get("location") or {}).get("id") or (day.get("location") or {}).get("name")) for day in days if (day.get("location") or {}).get("id") or (day.get("location") or {}).get("name")}
    phase_summaries = []
    for phase in phases:
        phase_days = sorted(phase.get("days", []), key=lambda item: item.get("date", ""))
        phase_dates = []
        for phase_day in phase_days:
            try:
                phase_dates.append(date.fromisoformat(phase_day.get("date", "")))
            except (TypeError, ValueError):
                continue
        date_label = ""
        if phase_dates:
            first_date, last_date = phase_dates[0], phase_dates[-1]
            first_label = first_date.strftime("%d.") if first_date.month == last_date.month else first_date.strftime("%d.%m.")
            date_label = f"{first_label}–{last_date.strftime('%d.%m.')}"
        date_meta = " · ".join(part for part in (date_label, f"{len(phase_days)} days" if phase_days else "") if part)
        phase_places = []
        for phase_day in phase_days:
            place = (phase_day.get("location") or {}).get("name", "")
            if place and place not in phase_places:
                phase_places.append(place)
        color = str(phase.get("color", accent))
        safe_color = color if len(color) == 7 and color.startswith("#") and all(ch in "0123456789abcdefABCDEF" for ch in color[1:]) else accent
        phase_summaries.append(
            f'<div class="overview-phase" style="--phase-color:{_e(safe_color)}">'
            '<div class="phase-bar" aria-hidden="true"></div>'
            f'<div class="phase-info"><div class="phase-name">{_e(phase.get("label", phase.get("id", "")))}</div>'
            f'<div class="phase-dates">{_e(date_meta)}</div></div>'
            f'<div class="phase-places">{_e(", ".join(phase_places))}</div></div>'
        )
    phase_summaries_html = "".join(phase_summaries)
    accommodations_by_id = {str(item.get("id")): item for item in accommodations if item.get("id")}
    locations_by_id = {str(item.get("id")): item for item in locations if item.get("id")}
    stay_summary_rows = []
    for stay in stays:
        accommodation = accommodations_by_id.get(str(stay.get("accommodation_id", "")), {})
        location = locations_by_id.get(str(accommodation.get("location_id", "")), {})
        name = accommodation.get("name") or stay.get("accommodation_id") or "Accommodation"
        check_in = str(stay.get("check_in", ""))
        check_out = str(stay.get("check_out", ""))
        try:
            first = date.fromisoformat(check_in)
            last = date.fromisoformat(check_out)
            if first.year == last.year and first.month == last.month:
                date_label = f"{first.strftime('%b')} {first.day}–{last.day}"
            else:
                date_label = f"{first.strftime('%b')} {first.day} – {last.strftime('%b')} {last.day}"
        except (TypeError, ValueError):
            date_label = " – ".join(part for part in (check_in, check_out) if part)
        raw_booking_status = str(stay.get("booking_status") or "").strip().casefold()
        booking_status = "Not recorded" if raw_booking_status == "unknown" else raw_booking_status.replace("_", " ").title()
        raw_payment_status = str(stay.get("payment_status") or "").strip().casefold()
        payment_status = "" if raw_payment_status in {"", "unknown"} else raw_payment_status.replace("_", " ").title()
        location_label = str(location.get("name") or "").strip()
        if location_label.casefold() == str(name).strip().casefold():
            location_label = ""
        meta = " · ".join(part for part in (date_label, location_label, payment_status) if part)
        price = stay.get("price") or {}
        price_label = ""
        if isinstance(price, dict) and price.get("amount") is not None and price.get("currency"):
            try:
                numeric_amount = float(price["amount"])
                amount_label = f"{numeric_amount:,.0f}" if numeric_amount.is_integer() else f"{numeric_amount:,.2f}".rstrip("0").rstrip(".")
            except (TypeError, ValueError):
                amount_label = str(price["amount"])
            price_label = f"{amount_label} {price['currency']}"
            if price.get("basis"):
                price_label += f" · {str(price['basis']).replace('_', ' ')}"
        stay_summary_rows.append(
            '<article class="overview-stay"><div class="overview-stay-main">'
            f'<strong>{_e(name)}</strong><small>{_e(meta)}</small></div>'
            + (f'<span class="overview-stay-status">{_e(booking_status)}</span>' if booking_status else "")
            + (f'<small class="overview-stay-price">{_e(price_label)}</small>' if price_label else "")
            + '</article>'
        )
    stay_summary_html = "".join(stay_summary_rows) or '<p class="sub">No stays recorded.</p>'
    overview_stats = (
        f'<div class="overview-stats"><div><strong>{len(days)}</strong><span>Days</span></div>'
        f'<div><strong>{len(phases)}</strong><span>Phases</span></div>'
        f'<div><strong>{len(unique_locations)}</strong><span>Places</span></div>'
        f'<div><strong>{len(stays)}</strong><span>Stays</span></div></div>'
        f'<section class="overview-section"><h3>Task status</h3><div class="overview-status">'
        f'<span>{task_status_counts["open"]} open</span><span>{task_status_counts["in_progress"]} in progress</span>'
        f'<span>{task_status_counts["done"]} done</span><span>{task_status_counts["cancelled"]} cancelled</span></div></section>'
        f'<section class="overview-section"><h3>Journey phases</h3><div class="overview-timeline">{phase_summaries_html or "<p>No phases defined.</p>"}</div></section>'
        f'<section class="overview-section"><h3>Accommodation</h3><div class="overview-stays">{stay_summary_html}</div></section>'
    )
    weather_days = [
        {
            "id": day.get("id"), "date": day.get("date"),
            "title": day.get("title", ""),
            "region_id": ((day.get("weather_location") or {}).get("region_id") or day.get("region_id") or ""),
            "location": (day.get("weather_location") or {}).get("name", ""),
            "coordinates": (day.get("weather_location") or {}).get("coordinates")
        } for day in days
    ]
    reference_css = (Path(__file__).resolve().parents[1] / "assets" / "japan2026-dashboard.css").read_text(encoding="utf-8")
    payload = _json_script({
        "trip_id": trip.get("id", "trip"), "start_date": trip.get("start_date", ""),
        "end_date": trip.get("end_date", ""),
        "tasks": [t.get("id") for t in tasks],
        "weather": weather, "weather_days": weather_days,
        "news": {
            "enabled": news_enabled, "feed_url": news_feed_url,
            "api_url": news_api_url,
            "cache_hours": max(1, min(168, int(news_config.get("cache_hours", 6) or 6))),
            "max_items": max(1, min(12, int(news_config.get("max_items", 5) or 5))),
        }
    })
    title = _e(trip.get("title", "Trip itinerary"))
    dates = _e(_format_date_range(trip.get("start_date", ""), trip.get("end_date", "")))
    return f"""<!doctype html>
<html lang="{_e(trip.get("language", "en"))}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0a0a0a"><title>{title} · Itinerary</title>
<style>
@font-face{{font-family:Inter;src:url('./assets/fonts/inter.woff2') format('woff2');font-style:normal;font-weight:100 900;font-display:swap}}
@font-face{{font-family:Inter;src:url('./assets/fonts/inter-latin-ext.woff2') format('woff2');font-style:normal;font-weight:100 900;font-display:swap;unicode-range:U+0100-024F,U+1E00-1EFF,U+20A0-20CF,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:Oxanium;src:url('./assets/fonts/oxanium.woff2') format('woff2');font-style:normal;font-weight:400 600;font-display:swap}}
@font-face{{font-family:Oxanium;src:url('./assets/fonts/oxanium-latin-ext.woff2') format('woff2');font-style:normal;font-weight:400 600;font-display:swap;unicode-range:U+0100-024F,U+1E00-1EFF,U+20A0-20CF,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:Orbitron;src:url('./assets/fonts/orbitron.woff2') format('woff2');font-style:normal;font-weight:700;font-display:swap}}
@font-face{{font-family:Electrolize;src:url('./assets/fonts/electrolize.woff2') format('woff2');font-style:normal;font-weight:400;font-display:swap}}
@font-face{{font-family:DSEG7;src:url('./assets/fonts/DSEG7Classic-Bold.woff2') format('woff2');font-style:normal;font-weight:700;font-display:swap}}
:root{{--bg:#0a0a0a;--card:#141414;--hover:#1a1a1a;--text:#f5f5f5;--dim:#b8b8b8;--muted:#8a8a8a;--accent:{_e(accent)};--border:#2a2a2a;--radius:12px}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 Inter,system-ui,sans-serif}}
header{{position:sticky;top:0;z-index:5;background:#0a0a0aeF;backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}}
.header-inner{{max-width:1100px;margin:auto;padding:18px 22px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}}
.brand{{font-family:Orbitron,Inter,system-ui,sans-serif;font-weight:700;font-size:18px;letter-spacing:.02em;margin-right:auto}}.brand span{{color:var(--accent)}}
.trip-dates{{color:var(--muted);font-size:12px}}input[type=search]{{background:var(--card);border:1px solid var(--border);color:var(--text);border-radius:9px;padding:11px 13px;min-width:min(280px,80vw)}}
main{{max-width:1100px;margin:28px auto;padding:0 22px}}.intro{{padding:24px 0 20px}}h1{{font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 8px}}.sub{{color:var(--muted)}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 24px}}button{{font:inherit;cursor:pointer}}.filter{{background:var(--card);color:var(--dim);border:1px solid var(--border);padding:7px 13px;border-radius:99px}}.filter.active{{background:var(--accent);border-color:var(--accent);color:#07111f}}
.day-list{{display:grid;gap:10px}}.day-card{{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;transition:border-color .18s,background .18s}}.day-card:hover{{border-color:#3a3a3a}}.day-toggle{{display:flex;align-items:center;gap:15px;width:100%;min-height:78px;padding:14px 16px;background:transparent;color:inherit;border:0;text-align:left}}.day-toggle:hover{{background:var(--hover)}}.day-toggle:focus-visible{{outline:2px solid var(--accent);outline-offset:-3px}}.day-num-box{{display:grid;place-items:center;align-content:center;gap:4px;min-width:54px;min-height:58px;background:var(--hover);border-radius:8px;color:var(--accent);flex-shrink:0}}.day-n{{font:700 18px/1 Oxanium,system-ui;font-variant-numeric:tabular-nums}}.day-dow{{font:600 9px/1 Inter,system-ui;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}}.day-info{{display:grid;gap:3px;flex:1;min-width:0}}.day-info h3{{font-size:15px;line-height:1.3;margin:0;color:var(--text)}}.day-info p{{font-size:11px;margin:0;color:var(--muted)}}.day-info small,.day-subtitle{{color:var(--muted);font-size:11px}}.day-subtitle{{font-style:italic}}.day-tags{{display:flex;gap:6px;align-items:center;flex-wrap:wrap}}.day-tag{{display:inline-flex;align-items:center;gap:5px;padding:5px 8px;border:1px solid var(--border);border-radius:99px;color:var(--tag-color,var(--dim));font-size:10px;white-space:nowrap}}.day-tag-icon{{font-size:12px}}.day-hotel{{display:grid;gap:2px;max-width:145px;text-align:right}}.day-hotel strong{{font-size:11px;color:var(--text);font-weight:600}}.day-hotel small{{font-size:9px;color:var(--muted)}}.expand-icon{{color:var(--muted);font-size:18px;transition:transform .18s}}.day-toggle[aria-expanded="true"] .expand-icon{{transform:rotate(45deg)}}.day-details{{padding:18px 22px 20px 80px;display:grid;grid-template-columns:1fr 1fr;gap:22px;border-top:1px solid var(--border)}}.detail-section{{min-width:0}}.day-details h3{{font-size:10px;text-transform:uppercase;letter-spacing:.14em;color:var(--accent);margin:0 0 12px;padding-bottom:7px;border-bottom:1px solid var(--border)}}.day-details ul{{padding:0;margin:0;list-style:none;color:var(--dim)}}.day-details li{{margin:0}}.poi-list{{display:grid;gap:10px}}.stop-item{{display:grid;gap:3px;padding:8px 0;border-bottom:1px solid var(--border)}}.stop-item strong{{font-size:12px;color:var(--text)}}.stop-item small{{color:var(--muted);font-size:11px;line-height:1.45}}.stop-actions{{display:flex;gap:10px;flex-wrap:wrap}}.note-item{{padding:5px 0 5px 12px;position:relative;color:var(--dim);font-size:11px}}.note-item:before{{content:"›";position:absolute;left:0;color:var(--accent)}}.note-warning{{color:#fca5a5}}.note-warning:before{{color:#ef4444}}.note-tip{{color:#86efac}}.note-tip:before{{color:#22c55e}}.note-highlight{{color:var(--text);font-weight:600}}.stay{{grid-column:1/-1;color:var(--muted);font-size:11px}}
 .progress-strip{{display:flex;gap:8px;overflow-x:auto;padding:10px 0 4px;margin:0 0 18px}}.phase{{flex:1;min-width:110px;text-align:left;background:var(--card);color:var(--dim);border:1px solid var(--border);border-top:3px solid var(--phase-color);border-radius:8px;padding:8px 10px}}.phase span,.phase i{{display:block}}.phase span{{font-size:12px;font-weight:700}}.phase i{{font-size:10px;color:var(--muted);font-style:normal}}.clocks{{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0 16px}}.clock{{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:7px 11px;min-width:100px}}.clock small,.clock strong{{display:block}}.clock small{{font-size:10px;color:var(--muted)}}.clock strong{{font:700 17px DSEG7,Oxanium,system-ui;font-variant-numeric:tabular-nums}}.data-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:9px}}.data-section+.data-section{{margin-top:14px}}.data-section>h3{{margin:0 0 8px;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}}.data-row{{display:grid;gap:3px;padding:12px;background:var(--hover);border:1px solid var(--border);border-radius:8px;color:var(--dim);font-size:12px;text-decoration:none;overflow-wrap:anywhere}}.data-row strong{{color:var(--text);font-size:14px}}.data-actions,.stop-actions{{display:flex;gap:10px;flex-wrap:wrap}}.data-actions a,.stop-actions a{{color:var(--accent);font-size:11px;text-decoration:none}}.data-actions a:hover,.stop-actions a:hover{{text-decoration:underline}}.stop-item{{margin:8px 0}}.stop-item strong,.stop-item small,.stop-item .stop-actions{{display:block}}.stop-item small{{color:var(--muted);font-size:11px}}.link-row{{position:relative;padding-right:32px}}.external-link-indicator{{position:absolute;right:12px;top:10px;color:var(--accent);font-size:13px;font-weight:700}}.link-row:hover{{border-color:var(--accent)}}.link-row:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}.quick-nav{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 18px}}.quick-nav button{{background:var(--card);color:var(--dim);border:1px solid var(--border);border-radius:8px;padding:8px 12px}}dialog{{width:min(760px,calc(100% - 28px));max-height:82vh;overflow:auto;background:var(--card);color:var(--text);border:1px solid var(--border);border-radius:14px;padding:20px}}dialog::backdrop{{background:#000b}}.dialog-head{{display:flex;align-items:center;justify-content:space-between;gap:12px;position:sticky;top:-20px;background:var(--card);padding:2px 0 12px}}.dialog-close{{background:transparent;color:var(--dim);border:1px solid var(--border);border-radius:8px;padding:6px 10px}}.calendar-list{{display:grid;gap:20px}}.calendar-month h3{{font-size:14px;color:var(--text);margin:0 0 8px;padding-bottom:7px;border-bottom:1px solid var(--border)}}.calendar-grid{{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}}.calendar-header{{text-align:center;color:var(--muted);font-size:11px;padding:3px}}
.calendar-cell.selected{{border-color:var(--accent);background:#26313e;outline:2px solid var(--accent);outline-offset:1px}}
.calendar-cell.selected strong{{color:#fff}}
.calendar-cell.today.selected{{outline:2px solid #fff;box-shadow:0 0 0 3px var(--accent)}}.calendar-empty{{min-height:32px}}.calendar-cell{{position:relative;min-width:0;min-height:32px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:3px 1px;background:var(--hover);border:1px solid var(--border);border-radius:5px;color:var(--text);text-decoration:none;overflow:hidden}}
.calendar-cell::after{{content:"";position:absolute;left:5px;right:5px;bottom:2px;height:2px;border-radius:3px;background:var(--day-phase-color,var(--border));opacity:.95}}.calendar-cell strong{{font-size:11px;color:var(--accent)}}.calendar-cell.calendar-outside{{color:var(--muted);background:transparent;border-color:transparent;cursor:default}}.calendar-cell.calendar-outside strong{{color:var(--muted);font-weight:400}}.calendar-cell.calendar-outside::after{{display:none}}.calendar-cell.weekend{{background:#20242b}}.calendar-cell.calendar-outside.weekend{{background:transparent}}.calendar-cell.today{{outline:2px solid #fff;outline-offset:1px}}.calendar-cell:focus-visible{{outline:2px solid var(--accent);outline-offset:1px}}.calendar-cell:hover{{border-color:var(--accent);background:#242a33}}.calendar-cell.calendar-outside:hover{{border-color:transparent;background:transparent}}@media(max-width:520px){{.calendar-grid{{gap:3px}}.calendar-cell,.calendar-empty{{min-height:36px}}.calendar-cell strong{{font-size:12px}}}}.weather-icon{{width:20px;height:20px;fill:none;stroke:var(--wi-color,#fbbf24);stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}}.wi-sun{{--wi-color:#f59e0b}}.wi-partly{{--wi-color:#d8c08a}}.wi-cloudy,.wi-fog{{--wi-color:var(--muted)}}.wi-rain{{--wi-color:#60a5fa}}.wi-snow{{--wi-color:#93c5fd}}.wi-storm{{--wi-color:#a78bfa}}.wi-flight{{--wi-color:var(--dim)}}.weather-inline{{display:inline-flex;align-items:center;gap:5px;margin-left:7px;vertical-align:middle;color:var(--dim);font-size:11px;font-weight:600;white-space:nowrap}}.weather-inline-temp{{color:var(--text)}}.weather-detail{{display:flex;align-items:center;gap:14px;padding:12px;background:var(--hover);border:1px solid var(--border);border-radius:8px;margin-bottom:14px;grid-column:1/-1}}.weather-detail-icon .weather-icon{{width:42px;height:42px}}.weather-detail-info{{display:grid;gap:3px}}.weather-detail-temp{{font-size:18px;font-weight:700}}.weather-detail-desc{{font-size:11px;color:var(--muted)}}.weather-badge{{font-size:9px;padding:3px 6px;border-radius:4px;background:var(--hover);color:var(--muted);font-weight:500;vertical-align:middle}}.weather-live{{background:#064e3b;color:#6ee7b7}}.weather-avg{{background:#303030;color:#bbb}}.weather-toolbar{{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}}.weather-toolbar button{{background:var(--hover);color:var(--dim);border:1px solid var(--border);border-radius:8px;padding:7px 11px}}.weather-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:8px;margin-top:12px}}.weather-card{{display:grid;gap:4px;padding:12px;background:var(--hover);border:1px solid var(--border);border-radius:8px}}.weather-card strong{{color:var(--text)}}.weather-card small,.weather-status{{color:var(--muted);font-size:11px}}.weather-temp{{font-size:19px;color:var(--accent);font-weight:700}}.weather-live{{color:#34d399}}.overview-stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}}.overview-stats div{{background:var(--hover);padding:14px;border-radius:8px}}.overview-stats strong,.overview-stats span{{display:block}}.overview-stats strong{{font-size:24px;color:var(--accent)}}.overview-stats span{{font-size:11px;color:var(--muted)}}.panel{{margin-top:30px;padding:20px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)}}.panel h2{{margin-top:0}}.task{{display:flex;gap:10px;align-items:flex-start;padding:10px 0;color:var(--dim);border-bottom:1px solid var(--border)}}.task input{{accent-color:var(--accent);margin-top:4px}}.task-content{{display:grid;gap:3px;min-width:0}}.task-content strong{{font-size:13px;color:var(--text)}}.task-content small,.task-content a{{font-size:11px;color:var(--muted)}}.task-content a{{width:max-content;color:var(--accent)}}.task-urgent .task-meta,.task-high .task-meta{{color:#fbbf24}}.task-group h3,.overview-section h3{{font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--accent)}}.task-group+.task-group{{margin-top:18px}}.task-overview-summary{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:4px 0 16px}}.task-overview-summary div{{display:grid;gap:4px;padding:10px 12px;background:var(--hover);border:1px solid var(--border);border-radius:8px}}.task-overview-summary strong{{font-size:20px;line-height:1;color:var(--accent);font-variant-numeric:tabular-nums}}.task-overview-summary span{{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}}.task input:disabled{{opacity:.45;cursor:not-allowed}}.overview-section{{margin-top:18px}}.overview-status{{display:flex;gap:8px;flex-wrap:wrap}}.overview-status span{{padding:6px 9px;background:var(--hover);border:1px solid var(--border);border-radius:7px;color:var(--dim);font-size:12px}}.overview-stays{{display:grid;gap:8px}}.overview-stay{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;padding:10px 12px;background:var(--hover);border:1px solid var(--border);border-radius:8px}}.overview-stay-main{{display:grid;gap:3px;min-width:0}}.overview-stay strong{{font-size:13px;color:var(--text);overflow-wrap:anywhere}}.overview-stay small{{font-size:11px;color:var(--muted)}}.overview-stay-status{{font-size:10px;font-weight:700;color:var(--accent);text-align:right}}.overview-stay-price{{grid-column:1/-1;color:var(--dim);font-size:11px}}.overview-phases{{padding-left:20px;color:var(--dim)}}.overview-phases li{{padding:5px 0}}.overview-phases li span{{float:right;color:var(--muted);font-size:12px}}footer{{max-width:1100px;margin:35px auto;padding:0 22px 30px;color:var(--muted);font-size:12px}}
[hidden]{{display:none!important}}@media(max-width:650px){{.task-overview-summary{{grid-template-columns:repeat(2,minmax(0,1fr))}}.header-inner{{padding:13px 16px}}main{{padding:0 14px}}.day-tags,.day-hotel{{display:none}}.day-number{{min-width:42px;min-height:42px}}.day-n{{font-size:19px}}.day-details{{padding:16px;grid-template-columns:1fr}}.timeline-item{{grid-template-columns:72px minmax(0,1fr)}}.trip-dates{{display:none}}}}
@media print{{header{{position:static}}.quick-nav,.filters,.panel,header input[type=search],dialog{{display:none!important}}.day-details{{display:grid!important}}.day-toggle{{padding:9px;color:#111}}body{{background:white;color:#111}}.day-card{{break-inside:avoid;border-color:#ccc;background:white;color:#111}}.day-heading small,.day-meta{{color:#555}}}}
</style><style>{reference_css}</style>
<style>
/* Engine-specific corrections layered over the pinned reference design tokens. */
/* Keep source links inside native dialogs consistent with the dashboard palette. */
#news-dialog a {{ color:var(--accent); text-decoration:none; }}
#news-dialog a:hover, #news-dialog a:focus-visible {{ text-decoration:underline; }}
/* Match the reference composition: progress strip above the header in one sticky shell. */
.sticky-header {{ position: sticky; top: 0; z-index: 100; }}
.sticky-header > header {{ position: relative; top: auto; z-index: auto; }}
@media (min-width:601px) and (max-width:900px) {{
  .header-top {{ display:grid !important; grid-template-columns:minmax(0,1fr) minmax(180px, 280px); grid-template-areas:"brand countdown" "clocks search"; align-items:center; gap:8px 14px; }}
  .logo {{ grid-area:brand; }}
  .tz-mobile {{ display:flex !important; grid-area:clocks; align-items:center; gap:18px; width:auto; }}
  .tz-mobile .tz-time {{ font-size:23px; }}
  .mobile-search-wrapper {{ display:flex !important; grid-area:search; width:100%; max-width:280px; min-width:0; justify-self:end; margin:0; }}
  .mobile-search {{ width:100% !important; min-width:0 !important; }}
  .countdown {{ grid-area:countdown; justify-self:end; width:auto; margin:0; }}
}}
@media (min-width: 901px) {{
  .search-wrapper {{ display: flex; flex: 0 0 140px !important; width: 140px !important; max-width: 140px !important; min-width: 140px !important; }}
  .nav-search {{ display: block; flex: 0 0 140px !important; width: 140px !important; max-width: 140px !important; min-width: 140px !important; box-sizing: border-box !important; }}
}}
/* Keep the universal filter discoverable on desktop as well as mobile. */
.filter-btn[data-filter="all"] .filter-text {{ display: inline-block !important; }}
/* Carry canonical phase colors into day markers, with a muted weekend treatment. */
.day-card .day-num-box {{
  background-color:var(--day-phase-color,var(--hover)) !important;
  background-image:linear-gradient(135deg,var(--day-phase-color,var(--hover)),color-mix(in srgb,var(--day-phase-color,var(--hover)) 72%,#111827)) !important;
  color:#fff !important;
}}
.day-card .day-num-box.weekend {{
  background-color:#4b5563 !important;
  background-image:linear-gradient(135deg,color-mix(in srgb,var(--day-phase-color,#4b5563) 55%,#4b5563),color-mix(in srgb,var(--day-phase-color,#6b7280) 35%,#6b7280)) !important;
}}
.day-card .day-num-box .day-dow {{ color:rgba(255,255,255,.82) !important; }}
/* Apply each validated canonical tag color to its icon and compact tag frame. */
.day-card .tag-box {{ border-color:var(--tag-color,#505050); }}
.day-card .tag-box .tag-icon {{ stroke:var(--tag-color,#d1d5db); }}
.day-card .tag-box .tag-emoji {{ color:var(--tag-color,inherit); }}
/* Keep the day-card columns aligned like the reference while preserving readable hotel metadata. */
.day-card .day-head {{ display:grid !important; grid-template-columns:54px minmax(0,1fr) minmax(130px,170px) 28px; align-items:center; gap:12px; }}
.day-card .day-hotel {{ min-width:0; max-width:170px; }}
.day-card .hotel-name {{ display:block; max-width:170px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.day-card .day-hotel-row {{ display:flex; align-items:center; justify-content:flex-end; gap:8px; }}
.day-card .day-hotel-icons {{ display:flex; align-items:center; justify-content:flex-end; gap:6px; }}
@media (max-width:600px) {{
  .day-card .day-head {{ display:flex !important; grid-template-columns:none; align-items:flex-start; gap:10px; }}
  .day-card .day-hotel {{ display:none !important; }}
}}
.news-item {{ padding: 8px 0; border-bottom: 1px solid var(--border); display: grid; gap: 4px; }}
.news-item a,.news-item span {{ color: var(--text); font-size: 11px; font-weight: 600; text-decoration: none; }}
.news-item a:hover {{ color: var(--accent); }}
.news-item small,.news-item p {{ color: var(--muted); font-size: 10px; line-height: 1.4; margin: 0; }}
.news-offline {{ color: var(--muted); font-size: 11px; line-height: 1.5; }}
.hotel-note {{ margin: 8px 0 0; color: var(--text-muted); font-size: 11px; line-height: 1.45; }}
.hotel-note-warning {{ color: #fca5a5; }}
/* Long canonical price labels must wrap below the stay details on narrow screens. */
@media (max-width:600px) {{
  .day-card .hotel-card {{ display:flex !important; flex-direction:column; align-items:flex-start; justify-content:flex-start; gap:8px; min-width:0; }}
  .day-card .hotel-card > div {{ min-width:0; max-width:100%; }}
  .day-card .hotel-card .price {{ display:block; width:100%; max-width:100%; min-width:0; white-space:normal !important; overflow-wrap:anywhere !important; word-break:normal !important; text-align:left !important; }}
}}
/* Keep map actions and their canonical metadata grouped as one compact POI entry. */
.day-card .poi-entry {{ display:flex; flex:0 1 auto; flex-direction:column; align-items:flex-start; gap:4px; min-width:0; max-width:100%; }}
.day-card .poi-link {{ display:inline-flex; align-items:center; gap:6px; width:fit-content; max-width:100%; min-width:0; }}
.day-card .poi-link > span:not(.poi-icon) {{ min-width:0; overflow-wrap:anywhere; }}
.day-card .poi-link small {{ flex-shrink:0; font-size:10px; }}
.day-card .poi-icon {{ flex:0 0 14px; width:14px; height:14px; }}
.day-card .poi-meta,.day-card .poi-note {{ display:block; max-width:100%; margin:0; padding:0 10px; color:var(--text-muted); font-size:10px; line-height:1.4; overflow-wrap:anywhere; }}
.day-card .poi-note {{ color:var(--text-dim); }}
.day-card .poi-detail-link {{ display:inline-flex; align-items:center; gap:4px; max-width:100%; padding:0 10px; color:var(--accent-bright); font-size:10px; line-height:1.4; text-decoration:none; overflow-wrap:anywhere; }}
.day-card .poi-detail-link:hover {{ text-decoration:underline; }}
.day-card .poi-link-static {{ cursor:default; }}
.day-card .poi-link-static:hover {{ background:rgba(96,165,250,0.12); color:var(--accent-bright); }}
.day-card .poi-link-static:hover .poi-icon {{ stroke:var(--accent-bright); }}
.hotel-badge.badge-booking-status {{ background: rgba(96,165,250,.16); color: #bfdbfe; }}
.hotel-price {{ color: #34d399 !important; font-size: 10px !important; font-weight: 700; }}
.hotel-meal {{ color: var(--text-muted) !important; font-size: 9px !important; }}
.progress-strip {{ background: #0a0a0a; padding: 6px 12px 8px; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
.progress-strip::-webkit-scrollbar {{ display: none; }}
.progress-phases {{ display: flex !important; align-items: flex-end; justify-content: flex-start; gap: 5px; width: max-content; min-width: 100%; }}
.progress-phase {{ display: flex !important; flex-direction: column; flex: 1 0 auto; min-width: 42px; gap: 2px; }}
.progress-phase .phase-label {{ display: block !important; color: var(--phase-color, var(--accent)) !important; font-size: 9px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; line-height: 1.2; white-space: nowrap; }}
.progress-phase .phase-days {{ display: flex !important; flex-direction: row !important; flex-wrap: nowrap; align-items: stretch; width: 100%; min-width: 0; gap: 2px; flex: 1 1 auto; }}
.progress-phase .day-block {{ appearance: none; -webkit-appearance: none; display: flex; flex: 1 1 14px; align-items: center; justify-content: center; min-width: 14px; height: 22px; padding: 0 2px; border: 0; border-radius: 3px; background: var(--border); color: var(--text-muted); font: 600 9px Inter, system-ui, sans-serif; cursor: pointer; }}
.progress-phase .day-block.complete {{ background: var(--phase-color, var(--accent)); color: #fff; }}
.progress-phase .day-block.current {{ background: var(--accent); color: #fff; box-shadow: 0 0 6px var(--accent); }}
.progress-phase .day-block:hover {{ filter: brightness(1.2); transform: translateY(-1px); }}
.phase-separator {{ width: 4px; flex: 0 0 4px; }}
@media (min-width: 901px) {{
  .progress-strip {{ padding: 7px 20px 10px; }}
  .progress-phases {{ width: 100%; }}
  .progress-phase {{ min-width: 0; flex: 1 1 0; }}
  .progress-phase .day-block {{ height: 22px; min-width: 10px; font-size: 10px; }}
  .phase-separator {{ width: 8px; flex-basis: 8px; }}
}}
@media (max-width: 900px) {{
  .progress-phases {{ min-width: max-content; width: max-content; }}
  .progress-phase {{ flex: 0 0 auto; min-width: 42px; }}
  .progress-phase .day-block {{ flex: 0 0 14px; width: 14px; min-width: 14px; height: 14px; font-size: 8px; }}
  .progress-strip {{ margin-bottom: 12px; }}
}}
.progress-phases {{ display: flex !important; align-items: flex-end; justify-content: flex-start; gap: 6px; min-width: 100%; width: max-content; }}
.progress-phase {{ display: flex !important; flex-direction: column; align-items: stretch; justify-content: flex-start; flex: 1 1 0; min-width: 42px; gap: 2px; padding: 2px 3px; border: 0; border-top: 3px solid var(--phase-color, var(--accent)); border-radius: 0; background: transparent; color: var(--text-dim); text-align: left; }}
.progress-phase .phase-label {{ display: block !important; color: var(--phase-color, var(--accent)) !important; font-size: 9px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; line-height: 1.2; white-space: nowrap; overflow: visible; }}
.progress-phase .phase-days {{ display: flex !important; align-items: center; gap: 2px; flex: 1 1 auto !important; min-width: 0; white-space: normal; }}
.progress-phase .day-block {{ appearance: none; -webkit-appearance: none; display: flex; flex: 1 1 14px; align-items: center; justify-content: center; min-width: 14px; height: 22px; padding: 0 2px; border: 0; border-radius: 3px; background: var(--border); color: var(--text-muted); font: 600 9px Inter, system-ui, sans-serif; cursor: pointer; }}
.progress-phase .day-block:hover {{ filter: brightness(1.2); transform: translateY(-1px); }}
.progress-phase .day-block:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 1px; }}
@media (max-width: 900px) {{
  .progress-strip {{ justify-content: flex-start; }}
  .progress-phases {{ justify-content: flex-start; width: max-content; min-width: max-content; }}
  .progress-phase {{ flex: 0 0 auto; min-width: 42px; }}
  .progress-phase .day-block {{ flex: 0 0 14px; width: 14px; min-width: 14px; height: 14px; font-size: 8px; }}
}}
@media (min-width: 601px) and (max-width: 900px) {{
  .header-inner {{ display: block; padding: 12px 18px; }}
  .header-top {{
    display: grid; grid-template-columns: minmax(0, 1fr) minmax(180px, 280px);
    grid-template-areas: "brand countdown" "clocks search";
    align-items: center; gap: 8px 14px; width: 100%; min-width: 0;
    margin-bottom: 8px;
  }}
  .logo {{ grid-area: brand; min-width: 0; }}
  .tz-mobile {{ display: flex !important; grid-area: clocks; align-items: center; gap: 18px; width: auto; margin: 0; }}
  .tz-mobile .tz-time {{ font-size: 23px; }}
  .mobile-search-wrapper {{ grid-area: search; display: flex; width: 100%; max-width: 280px; min-width: 0; justify-self: end; margin: 0; }}
  .mobile-search {{ display: block; width: 100% !important; min-width: 0 !important; box-sizing: border-box; }}
  .countdown {{ grid-area: countdown; display: block; width: auto; min-width: 0; max-width: 100%; justify-self: end; white-space: nowrap; }}
  .header-nav {{ display: block; width: 100%; min-width: 0; }}
  .filter-row, .filter-buttons {{ display: flex; flex-wrap: wrap; min-width: 0; }}
  .nav-right {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; width: 100%; min-width: 0; margin-top: 8px; }}
  .view-row {{ display: flex; flex-wrap: wrap; min-width: 0; }}
  .search-wrapper {{ display: none !important; }}
}}
@media (max-width: 600px) {{
  /* Match the reference's two-row compact shell: brand/search, then clocks/actions. */
  .header-inner {{ display: grid !important; grid-template-columns: auto minmax(0,1fr); grid-template-areas: "brand search" "clocks actions"; align-items: center; gap: 8px 10px; padding: 10px 14px; }}
  .header-top, .header-nav {{ display: contents !important; }}
  .logo {{ grid-area: brand; min-width: 0; }}
  .logo h1 {{ font-size: 13px; letter-spacing: 1px; white-space: nowrap; }}
  .mobile-search-wrapper {{ grid-area: search; display: flex; width: 100%; max-width: 160px; min-width: 0; margin: 0; justify-self: end; }}
  .mobile-search {{ display: block; width: 100%; max-width: 100%; min-width: 0 !important; box-sizing: border-box; }}
  .tz-mobile {{ grid-area: clocks; display: flex !important; align-items: center; justify-content: flex-start; gap: 9px; width: auto; min-width: 0; margin: 0; }}
  .tz-mobile .tz-block {{ align-items: flex-start; min-width: 0; }}
  .tz-mobile .tz-label {{ margin-bottom: 0; font-size: 7px; letter-spacing: .5px; }}
  .tz-mobile .tz-time {{ font-size: 17px; line-height: 1.2; }}
  .tz-mobile .tz-block:not(:first-child) {{ display: none !important; }}
  .countdown {{ display: none !important; }}
  .nav-buttons {{ grid-area: actions; display: flex !important; flex-wrap: nowrap !important; align-items: center; justify-content: flex-end; gap: 3px; width: 100%; min-width: 0; }}
  .filter-row {{ display: none !important; }}
  .filter-row.mobile-open {{ display: block !important; position: absolute; top: calc(100% - 1px); left: 14px; right: 14px; padding: 8px; background: var(--card); border: 1px solid var(--border); border-radius: 10px; box-shadow: 0 12px 28px #000b; z-index: 20; }}
  .filter-row.mobile-open .filter-buttons {{ display: flex; flex-wrap: wrap; gap: 5px; }}
  .filter-row.mobile-open .filter-btn[data-tag] {{ display: flex !important; }}
  .filter-row.mobile-open .filter-btn .tag-icon {{ display: block; width: 22px; height: 22px; flex-shrink: 0; stroke: #9ca3af; stroke-width: 2; fill: none; }}
  .menu-item[data-mobile-filter-toggle] {{ display: block !important; }}
  .nav-right {{ display: flex !important; flex: 1 1 auto; align-items: center; width: auto; min-width: 0; margin: 0; gap: 0; }}
  .view-row {{ display: flex !important; flex: 1 1 auto; flex-wrap: nowrap; align-items: center; justify-content: flex-end; gap: 3px; min-width: 0; }}
  .view-btn {{ display: none !important; position: relative; width: 32px; height: 32px; min-width: 32px; padding: 4px; justify-content: center; white-space: nowrap; }}
  .view-btn[data-open-dialog="calendar-dialog"],
  .view-btn[data-open-dialog="tasks-dialog"],
  .view-btn[data-open-dialog="hotels-dialog"],
  .view-btn[data-open-dialog="links-dialog"] {{ display: inline-flex !important; }}
  .view-btn[data-open-dialog="calendar-dialog"] span,
  .view-btn[data-open-dialog="tasks-dialog"] span,
  .view-btn[data-open-dialog="hotels-dialog"] span,
  .view-btn[data-open-dialog="links-dialog"] span {{ position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }}
  .view-btn[data-open-dialog="calendar-dialog"]::before {{ content: "▦"; font-size: 17px; line-height: 1; }}
  .view-btn[data-open-dialog="tasks-dialog"]::before {{ content: "☑"; font-size: 17px; line-height: 1; }}
  .view-btn[data-open-dialog="hotels-dialog"]::before {{ content: "▥"; font-size: 17px; line-height: 1; }}
  .view-btn[data-open-dialog="links-dialog"]::before {{ content: "↗"; font-size: 17px; line-height: 1; }}
  .search-wrapper {{ display: none !important; }}
  .menu-container {{ display: flex !important; flex: 0 0 36px !important; width: 36px !important; height: 36px; flex-shrink: 0; margin-left: 2px; }}
  .nav-btn {{ width: 36px; height: 36px; padding: 7px; }}
  .hotel-card .price {{ white-space: nowrap !important; word-break: normal !important; overflow-wrap: normal !important; }}
  .progress-strip {{ margin-bottom: 12px; }}
  main {{ margin-top: 12px; }}
}}
@media (max-width: 900px) {{
  .filter-btn[data-filter="all"] {{ display: flex !important; flex: 0 0 auto; min-width: 42px; justify-content: center; padding: 6px 8px; }}
  .filter-btn[data-filter="all"] .filter-text {{ display: inline-block !important; font-size: 9px; white-space: nowrap; }}
  .filter-btn {{ padding: 6px 8px; }}
  .filter-btn .tag-icon {{ width: 22px; height: 22px; }}
}}
@media (min-width: 901px) and (max-width: 1100px) {{
  .header-nav {{ display: block; min-width: 0; width: 100%; }}
  .nav-buttons {{ display: block; width: 100%; min-width: 0; }}
  .filter-row {{ margin: 0; flex-shrink: 1; }}
  .nav-right {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-start; gap: 8px; width: 100%; min-width: 0; margin: 8px 0 0; }}
  .view-row {{ display: flex; flex-wrap: wrap; min-width: 0; }}
  .view-btn {{ padding: 6px 8px; font-size: 10px; }}
  .search-wrapper {{ display: flex; flex: 1 1 160px; width: auto; max-width: 220px; min-width: 160px; }}
  .nav-search {{ width: 100%; min-width: 0; }}
}}
</style></head>
<body>
<div class="sticky-header">
<nav class="progress-strip" aria-label="Trip phases"><div class="progress-phases">{phase_strip}</div></nav>
<header>
<div class="header-inner">
  <div class="header-top">
    <div class="logo"><svg width="24" height="24" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="#fff" stroke="#ddd" stroke-width="2"/><circle cx="50" cy="50" r="22" fill="#bc002d"/></svg><h1>{title}</h1></div>
    <div class="tz-mobile" id="tzMobile">{clock_items}</div>
    <div class="mobile-search-wrapper"><input type="search" class="mobile-search" id="searchHeader" placeholder="Search…" aria-label="Search itinerary"><button type="button" class="search-clear" aria-label="Clear search">&times;</button></div>
    <span class="countdown" id="countdown">{dates} · {_e(len(days))} days</span>
  </div>
  <div class="header-nav">
    <div class="nav-buttons">
      <div class="filter-row" id="filterRow"><div class="filter-buttons">
        {tag_buttons}
        <button class="filter-btn action-btn" type="button" data-open-dialog="tasks-dialog"><span class="filter-text">Tasks</span></button>
        <button class="filter-btn action-btn" type="button" data-open-dialog="hotels-dialog"><span class="filter-text">Hotels</span></button>
        <button class="filter-btn action-btn" type="button" data-open-dialog="links-dialog"><span class="filter-text">Links</span></button>
      </div></div>
      <div class="nav-right">
        <div class="view-row">
          <button class="view-btn" type="button" data-open-dialog="calendar-dialog"><span>Calendar</span></button>
          <button class="view-btn" type="button" data-open-dialog="tasks-dialog"><span>Tasks</span></button>
          <button class="view-btn" type="button" data-open-dialog="hotels-dialog"><span>Hotels</span></button>
          <button class="view-btn" type="button" data-open-dialog="contacts-dialog"><span>Contacts</span></button>
          <button class="view-btn" type="button" data-open-dialog="transport-dialog"><span>Transport</span></button>
          <button class="view-btn" type="button" data-open-dialog="weather-dialog"><span>Weather</span></button>
          <button class="view-btn view-btn-highlight" type="button" data-open-dialog="overview-dialog"><span>Summary</span></button>
          <button class="view-btn" type="button" id="print-itinerary"><span>PDF</span></button>
          <button class="view-btn" type="button" data-open-dialog="links-dialog"><span>Links</span></button>
        </div>
        <div class="search-wrapper"><input type="search" class="nav-search" id="search" placeholder="Search…" aria-label="Search itinerary"><button type="button" class="search-clear" aria-label="Clear search">&times;</button></div>
      </div>
      <div class="menu-container">
        <button class="nav-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="menuDropdown" aria-label="More actions"><span class="nav-btn-icon">☰</span></button>
        <div class="menu-dropdown" id="menuDropdown">
          <button class="menu-item" type="button" data-mobile-filter-toggle aria-expanded="false" aria-controls="filterRow"><span>Filters</span></button>
          <button class="menu-item" type="button" data-open-dialog="news-dialog"><span>News</span></button>
          <button class="menu-item" type="button" data-open-dialog="contacts-dialog"><span>Contacts</span></button>
          <button class="menu-item" type="button" data-open-dialog="transport-dialog"><span>Transport</span></button>
          <button class="menu-item" type="button" data-open-dialog="weather-dialog"><span>Weather</span></button>
          <button class="menu-item" type="button" id="menu-print"><span>PDF</span></button>
          <button class="menu-item menu-item-highlight" type="button" data-open-dialog="overview-dialog"><span>Summary</span></button>
        </div>
      </div>
    </div>
  </div>
</div>
</header>
</div>
<main>
  <aside class="sidebar">
    <div class="sidebar-timezone">{clock_items}</div>
    <div class="sidebar-calendar" id="sidebarCalendar">{calendar_items or '<p class="news-empty">Calendar is not configured.</p>'}</div>
    {news_sidebar}
  </aside>
  <section class="days" id="days" aria-label="Daily itinerary">{''.join(day_cards) or '<p>No days in this trip yet.</p>'}</section>
</main>
<footer class="app-footer">Generated from canonical trip data · Engine {_e(context.get("engine_version", "1.0.0"))}</footer>

<dialog id="news-dialog" aria-labelledby="news-title"><div class="dialog-head"><h2 id="news-title">{news_title}</h2><button class="dialog-close" type="button">Close</button></div><div class="news-list" id="news-modal-list"><p class="news-offline">{news_placeholder}</p></div>{(f'<p><a href="{_e(news_url)}" target="_blank" rel="noopener noreferrer">Open news source ↗</a></p>') if news_url else ''}</dialog>
<dialog id="weather-dialog" aria-labelledby="weather-title"><div class="dialog-head"><h2 id="weather-title">Weather forecast</h2><button class="dialog-close" type="button">Close</button></div><div class="weather-toolbar"><p class="weather-status" id="weather-status" role="status" aria-live="polite" aria-atomic="true">Seasonal outlook</p><button type="button" id="weather-refresh">Refresh forecast</button></div><div class="weather-grid" id="weather-grid"></div><small>Forecast by <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a> · CC BY 4.0.</small></dialog>
<dialog id="overview-dialog" aria-labelledby="overview-title"><div class="dialog-head"><h2 id="overview-title">Trip overview</h2><button class="dialog-close" type="button">Close</button></div>{overview_stats}<p class="sub">{dates}</p></dialog>
<dialog id="calendar-dialog" aria-labelledby="calendar-title"><div class="dialog-head"><h2 id="calendar-title">Trip calendar</h2><button class="dialog-close" type="button">Close</button></div><div class="calendar-list">{calendar_items or '<p>No days available.</p>'}</div></dialog>
<dialog id="tasks-dialog" aria-labelledby="tasks-title"><div class="dialog-head"><h2 id="tasks-title">Important tasks</h2><button class="dialog-close" type="button">Close</button></div>{task_items or '<p class="sub">No tasks.</p>'}</dialog>
<dialog id="hotels-dialog" aria-labelledby="hotels-title"><div class="dialog-head"><h2 id="hotels-title">Hotels & stays</h2><button class="dialog-close" type="button">Close</button></div><section class="data-section"><h3>Accommodation records</h3><div class="data-grid">{hotel_items or '<p class="sub">No accommodation records.</p>'}</div></section><section class="data-section"><h3>Booked stays</h3><div class="data-grid">{stay_items or '<p class="sub">No stay bookings.</p>'}</div></section></dialog>
<dialog id="transport-dialog" aria-labelledby="transport-title"><div class="dialog-head"><h2 id="transport-title">Transport</h2><button class="dialog-close" type="button">Close</button></div><div class="data-grid">{transport_items or '<p class="sub">No transport segments.</p>'}</div></dialog>
<dialog id="contacts-dialog" aria-labelledby="contacts-title"><div class="dialog-head"><h2 id="contacts-title">Contacts</h2><button class="dialog-close" type="button">Close</button></div><div class="data-grid">{contact_items or '<p class="sub">No contacts.</p>'}</div></dialog>
<dialog id="links-dialog" aria-labelledby="links-title"><div class="dialog-head"><h2 id="links-title">Useful links</h2><button class="dialog-close" type="button">Close</button></div><div class="data-grid">{link_items or '<p class="sub">No links.</p>'}</div></dialog>
<script id="trip-data" type="application/json">{payload}</script>
<script>
(()=>{{
const cfg=JSON.parse(document.getElementById('trip-data').textContent);
const key='trip:'+cfg.trip_id+':tasks';
const taskDialog=document.getElementById('tasks-dialog');
const updateTaskOverview=()=>{{
 if(!taskDialog)return;
 const counts={{open:0,in_progress:0,done:0,cancelled:0}};
 for(const input of taskDialog.querySelectorAll('[data-task-id]')){{
  const original=input.closest('.task')?.dataset.canonicalStatus||'open';
  if(original==='cancelled')counts.cancelled++;
  else if(input.checked)counts.done++;
  else if(original==='in_progress')counts.in_progress++;
  else counts.open++;
 }}
 for(const target of taskDialog.querySelectorAll('[data-task-count]')){{
  const status=target.dataset.taskCount;
  if(Object.prototype.hasOwnProperty.call(counts,status))target.textContent=String(counts[status]);
 }}
}};
const cards=[...document.querySelectorAll('.day-card')];
const searchInputs=[document.getElementById('search'),document.getElementById('searchHeader')].filter(Boolean);
const menuBtn=document.getElementById('menuBtn');
const menuDropdown=document.getElementById('menuDropdown');
let printSnapshot=null;
const preparePrint=()=>{{
 printSnapshot=cards.map(card=>({{card,expanded:card.classList.contains('expanded')}}));
 printSnapshot.forEach(item=>{{item.card.classList.add('expanded');const toggle=item.card.querySelector('.day-toggle');if(toggle)toggle.setAttribute('aria-expanded','true');}});
 document.body.classList.add('printing');
}};
const restoreAfterPrint=()=>{{
 if(!printSnapshot)return;
 printSnapshot.forEach(item=>{{item.card.classList.toggle('expanded',item.expanded);const toggle=item.card.querySelector('.day-toggle');if(toggle)toggle.setAttribute('aria-expanded',String(item.expanded));}});
 printSnapshot=null;document.body.classList.remove('printing');
}};
window.addEventListener('beforeprint',preparePrint);
window.addEventListener('afterprint',restoreAfterPrint);
document.getElementById('print-itinerary')?.addEventListener('click',()=>window.print());
document.getElementById('menu-print')?.addEventListener('click',()=>{{menuDropdown?.classList.remove('open');menuBtn?.setAttribute('aria-expanded','false');window.print();}});
menuBtn?.addEventListener('click',()=>{{const open=!menuDropdown?.classList.contains('open');menuDropdown?.classList.toggle('open',open);menuBtn.setAttribute('aria-expanded',String(open));}});
const mobileFilterItem=document.querySelector('[data-mobile-filter-toggle]');
const mobileFilterRow=document.querySelector('.filter-row');
const closeMobileFilter=()=>{{mobileFilterRow?.classList.remove('mobile-open');mobileFilterItem?.setAttribute('aria-expanded','false');if(window.matchMedia('(max-width: 600px)').matches)menuBtn?.focus();}};
mobileFilterItem?.addEventListener('click',()=>{{const open=!mobileFilterRow?.classList.contains('mobile-open');mobileFilterRow?.classList.toggle('mobile-open',open);mobileFilterItem.setAttribute('aria-expanded',String(open));menuDropdown?.classList.remove('open');menuBtn?.setAttribute('aria-expanded','false');if(open)requestAnimationFrame(()=>document.querySelector('.filter-btn[data-tag="all"]')?.focus());else menuBtn?.focus();}});
document.addEventListener('click',event=>{{if(mobileFilterRow?.classList.contains('mobile-open')&&!mobileFilterRow.contains(event.target)&&!mobileFilterItem?.contains(event.target))closeMobileFilter();}});
document.addEventListener('click',event=>{{if(menuDropdown&&!menuDropdown.contains(event.target)&&event.target!==menuBtn&&!menuBtn?.contains(event.target)){{menuDropdown.classList.remove('open');menuBtn?.setAttribute('aria-expanded','false');}}}});
const newsCfg=cfg.news||{{}};
if(newsCfg.enabled&&newsCfg.feed_url&&newsCfg.api_url){{
 const newsTargets=[document.getElementById('news-list'),document.getElementById('news-modal-list')].filter(Boolean);
 const badge=document.getElementById('news-badge');
 const cacheKey='trip:'+cfg.trip_id+':news:v1';
 const cacheHours=Math.max(1,Number(newsCfg.cache_hours)||6);
 const maxItems=Math.max(1,Math.min(12,Number(newsCfg.max_items)||5));
 const cleanText=value=>String(value??'').replace(/<[^>]*>/g,' ').replace(/\\s+/g,' ').trim();
 const safeLink=value=>{{try{{const u=new URL(value);return ['https:','http:'].includes(u.protocol)?u.href:'';}}catch(e){{return '';}}}};
 const renderNews=items=>{{
  newsTargets.forEach(target=>{{
   target.replaceChildren();
   if(!items.length){{const p=document.createElement('p');p.className='news-offline';p.textContent='No recent headlines are available.';target.appendChild(p);return;}}
   items.forEach(item=>{{
    const article=document.createElement('article');article.className='news-item';
    const link=safeLink(item.link);
    const heading=link?document.createElement('a'):document.createElement('span');
    heading.textContent=cleanText(item.title)||'Untitled headline';
    if(link){{heading.href=link;heading.target='_blank';heading.rel='noopener noreferrer';}}
    article.appendChild(heading);
    const meta=document.createElement('small');meta.textContent=cleanText(item.pubDate||item.author||'');
    if(meta.textContent)article.appendChild(meta);
    const summary=cleanText(item.description||item.content||'');
    if(summary){{const p=document.createElement('p');p.textContent=summary.slice(0,180);article.appendChild(p);}}
    target.appendChild(article);
   }});
  }});
  if(badge)badge.textContent=items.length?String(items.length):'';
 }};
 const readCache=()=>{{try{{const c=JSON.parse(localStorage.getItem(cacheKey)||'null');return c&&Array.isArray(c.items)?c:null;}}catch(e){{return null;}}}};
 const loadNews=async()=>{{
  const cached=readCache();
  if(cached&&Date.now()-cached.saved_at<cacheHours*3600000){{renderNews(cached.items);return;}}
  try{{
   const url=new URL(newsCfg.api_url);url.searchParams.set('rss_url',newsCfg.feed_url);
   const response=await fetch(url.href,{{headers:{{'Accept':'application/json'}}}});
   if(!response.ok)throw new Error('News provider returned '+response.status);
   const data=await response.json();
   if(data.status&&data.status!=='ok')throw new Error('News feed response was not successful');
   const items=(Array.isArray(data.items)?data.items:[]).slice(0,maxItems).map(item=>({{
    title:cleanText(item.title),link:safeLink(item.link),pubDate:cleanText(item.pubDate),description:cleanText(item.description||item.content)
   }})).filter(item=>item.title);
   renderNews(items);
   try{{localStorage.setItem(cacheKey,JSON.stringify({{saved_at:Date.now(),items}}));}}catch(e){{}}
  }}catch(error){{
   if(cached)renderNews(cached.items);
   else newsTargets.forEach(target=>{{target.innerHTML='<p class="news-offline">News feed is temporarily unavailable.</p>'; }});
  }}
 }};
 loadNews();
}}
const weatherCfg=cfg.weather||{{}};
if(weatherCfg.enabled){{
 const weatherGrid=document.getElementById('weather-grid');
 const weatherStatus=document.getElementById('weather-status');
 const cacheKey='trip:'+cfg.trip_id+':weather:v1';
 const weatherDays=cfg.weather_days||[];
 const defaults=((weatherCfg.fallback||{{}}).defaults)||[];
 const forecastHorizon=Math.min(16,Math.max(1,Number(weatherCfg.forecast_days)||16));
 const fallbackFor=day=>{{
   const month=Number((day.date||'').slice(5,7));
   const region=day.region_id||'';
   return defaults.find(item=>item.region_id===region&&item.month===month)||null;
 }};
 const unavailableWeatherReason=day=>{{
   if(!day.coordinates)return 'Location coordinates are not configured.';
   const target=new Date((day.date||'')+'T00:00:00');
   if(Number.isNaN(target.getTime()))return 'A valid date is required for a forecast.';
   const today=new Date();today.setHours(0,0,0,0);
   const daysAhead=Math.floor((target-today)/86400000);
   const horizon=forecastHorizon;
   if(daysAhead<0)return 'The forecast window for this date has passed.';
   if(daysAhead>=horizon)return 'Forecast not yet available for this date.';
   return 'Forecast unavailable; no saved or seasonal data.';
 }};
 const esc=value=>String(value??'').replace(/[&<>"']/g,ch=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[ch]));
 let weatherCache={{}};
 try{{const raw=localStorage.getItem(cacheKey);weatherCache=raw?JSON.parse(raw):{{}};if(!weatherCache||typeof weatherCache!=='object'||Array.isArray(weatherCache))weatherCache={{}};}}catch(e){{weatherCache={{}};}}
 const fresh=entry=>entry&&entry.fetched&&Date.now()-entry.fetched<Math.max(1,Number(weatherCfg.cache_hours||24))*3600000;
 const weatherIcon=code=>{{
   const kind=code===0||code===1?'sun':[2].includes(code)?'partly':[3].includes(code)?'cloudy':[45,48].includes(code)?'fog':[71,73,75,77,85,86].includes(code)?'snow':[95,96,99].includes(code)?'storm':[51,53,55,56,57,61,63,65,66,67,80,81,82].includes(code)?'rain':'partly';
   const paths={{sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',partly:'<path d="M12 2v2M4.93 4.93l1.41 1.41M2 12h2"/><circle cx="12" cy="10" r="4"/><path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/>',cloudy:'<path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/>',fog:'<path d="M4 14h16M4 10h16M4 18h16"/>',rain:'<path d="M16 13v8M8 13v8M12 15v8"/><path d="M20 16.58A5 5 0 0018 7h-1.26A8 8 0 104 15.25"/>',snow:'<path d="M20 17.58A5 5 0 0018 8h-1.26A8 8 0 104 16.25"/><path d="M8 20h.01M12 21h.01M16 20h.01M12 17h.01"/>',storm:'<path d="M19 16.9A5 5 0 0018 7h-1.26a8 8 0 10-11.62 9"/><path d="M13 11l-4 6h5l-1 5"/>'}};
   return '<svg class="weather-icon wi-'+kind+'" viewBox="0 0 24 24" aria-hidden="true">'+paths[kind]+'</svg>';
 }};
 const weatherIconFromDescription=description=>{{
   const value=String(description||'').toLowerCase();const code=value.includes('thunder')||value.includes('storm')?95:value.includes('snow')?71:value.includes('rain')||value.includes('drizzle')||value.includes('shower')?61:value.includes('fog')||value.includes('mist')?45:value.includes('overcast')||value.includes('cloud')?3:value.includes('clear')||value.includes('sun')?0:2;
   return weatherIcon(code);
 }};
 const codeText=code=>({{0:'Clear sky',1:'Mainly clear',2:'Partly cloudy',3:'Overcast',45:'Fog',48:'Rime fog',51:'Light drizzle',53:'Drizzle',55:'Dense drizzle',56:'Freezing drizzle',57:'Dense freezing drizzle',61:'Light rain',63:'Rain',65:'Heavy rain',66:'Freezing rain',67:'Heavy freezing rain',71:'Light snow',73:'Snow',75:'Heavy snow',77:'Snow grains',80:'Rain showers',81:'Showers',82:'Heavy showers',85:'Snow showers',86:'Heavy snow showers',95:'Thunderstorm',96:'Thunderstorm with hail',99:'Thunderstorm with heavy hail'}}[code]||'Variable conditions');
 const renderWeather=()=>{{
   weatherGrid.innerHTML=weatherDays.map(day=>{{
     const live=weatherCache[day.id];const fallback=fallbackFor(day);const data=fresh(live)?live:fallback;
     if(!data)return '<article class="weather-card"><strong>'+esc(day.date)+' · '+esc(day.title)+'</strong><small>'+esc(day.location)+'</small><span class="weather-status">'+esc(unavailableWeatherReason(day))+'</span></article>';
     const temp=live&&fresh(live)?(Math.round(live.min)+'–'+Math.round(live.max)+'°C'):(data.min_temp_c!==undefined&&data.max_temp_c!==undefined?Math.round(data.min_temp_c)+'–'+Math.round(data.max_temp_c)+'°C':'Seasonal');
     return '<article class="weather-card"><strong>'+esc(day.date)+' · '+esc(day.title)+'</strong><small>'+esc(day.location)+'</small><span class="weather-temp">'+esc(temp)+'</span><span>'+esc(live&&fresh(live)?live.description:(data.description||'Seasonal outlook'))+'</span><small class="'+(live&&fresh(live)?'weather-live':'')+'">'+(live&&fresh(live)?'Live forecast':'Seasonal reference')+'</small></article>';
   }}).join('');
   weatherDays.forEach(day=>{{
     const live=weatherCache[day.id];const fallback=fallbackFor(day);const data=fresh(live)?live:fallback;if(!data)return;
     const description=live&&fresh(live)?live.description:(data.description||'Seasonal outlook');
     const low=live&&fresh(live)?Math.round(live.min):data.min_temp_c!==undefined?Math.round(data.min_temp_c):null;
     const high=live&&fresh(live)?Math.round(live.max):data.max_temp_c!==undefined?Math.round(data.max_temp_c):null;
     const range=low!==null&&high!==null?low+'–'+high+'°C':'Seasonal outlook';
     const icon=live&&fresh(live)&&live.code!==undefined?weatherIcon(live.code):weatherIconFromDescription(description);
     const inline=document.getElementById('weather-inline-'+day.id);
     if(inline)inline.innerHTML=icon+(high!==null?'<span class="weather-inline-temp">'+high+'°C</span>':'');
     const detail=document.getElementById('weather-detail-'+day.id);
     if(detail){{detail.hidden=false;detail.innerHTML='<span class="weather-detail-icon">'+icon+'</span><div class="weather-detail-info"><div class="weather-detail-temp">'+esc(range)+' <span class="weather-badge '+(live&&fresh(live)?'weather-live':'weather-avg')+'">'+(live&&fresh(live)?'live forecast':'seasonal average')+'</span></div><div class="weather-detail-desc">'+esc(description)+'</div></div>';}}
   }});
 }};
 const refreshWeather=async()=>{{
   const now=new Date();const eligible=weatherDays.filter(day=>{{
     const date=new Date((day.date||'')+'T00:00:00');const ahead=Math.floor((date-new Date(now.getFullYear(),now.getMonth(),now.getDate()))/86400000);
     return ahead>=0&&ahead<forecastHorizon&&day.coordinates&&Number.isFinite(day.coordinates.latitude)&&Number.isFinite(day.coordinates.longitude);
   }});
   const groups=new Map();eligible.forEach(day=>{{const coords=day.coordinates;const key=coords.latitude.toFixed(4)+','+coords.longitude.toFixed(4);if(!groups.has(key))groups.set(key,{{coords,days:[]}});groups.get(key).days.push(day);}});
   if(!groups.size){{weatherStatus.textContent='No days with coordinates fall within the '+forecastHorizon+'-day forecast window.';return;}}
   if(navigator.onLine===false){{weatherStatus.textContent='Offline · showing seasonal outlook or saved forecast.';renderWeather();return;}}
   weatherStatus.textContent='Updating forecast…';
   try{{
     for(const group of groups.values()){{
       const p=new URLSearchParams({{latitude:String(group.coords.latitude),longitude:String(group.coords.longitude),daily:'weather_code,temperature_2m_max,temperature_2m_min',timezone:'auto',forecast_days:String(forecastHorizon)}});
       const response=await fetch('https://api.open-meteo.com/v1/forecast?'+p.toString(),{{cache:'no-store'}});
       if(!response.ok)throw new Error('Forecast request failed: '+response.status);
       const result=await response.json();const daily=result.daily||{{}};
       group.days.forEach(day=>{{
         const index=(daily.time||[]).indexOf(day.date);if(index<0)return;
         weatherCache[day.id]={{min:daily.temperature_2m_min[index],max:daily.temperature_2m_max[index],code:daily.weather_code[index],description:codeText(daily.weather_code[index]),fetched:Date.now()}};
       }});
     }}
     try{{localStorage.setItem(cacheKey,JSON.stringify(weatherCache));}}catch(e){{}}
     weatherStatus.textContent='Forecast updated · Open-Meteo · '+forecastHorizon+'-day maximum horizon';renderWeather();
   }}catch(error){{
     weatherStatus.textContent='Forecast unavailable · showing seasonal outlook or saved data.';
     renderWeather();
   }}
 }};
 renderWeather();
 const hasStale=weatherDays.some(day=>!fresh(weatherCache[day.id]));
 if(hasStale&&navigator.onLine!==false)refreshWeather();
 document.getElementById('weather-refresh')?.addEventListener('click',refreshWeather);
}}

let lastFocus=null;
document.querySelectorAll('[data-open-dialog]').forEach(button=>button.addEventListener('click',()=>{{
 const dialog=document.getElementById(button.dataset.openDialog);if(!dialog)return;
 lastFocus=button.closest('#menuDropdown')?menuBtn:button;menuDropdown?.classList.remove('open');menuBtn?.setAttribute('aria-expanded','false');dialog.showModal();
}}));
document.querySelectorAll('dialog').forEach(dialog=>{{
 dialog.querySelector('.dialog-close')?.addEventListener('click',()=>dialog.close());
 dialog.addEventListener('click',event=>{{if(event.target===dialog)dialog.close();}});
 dialog.addEventListener('keydown',event=>{{
  if(event.key!=='Tab')return;
  const focusable=[...dialog.querySelectorAll('a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])')]
   .filter(element=>element.getClientRects().length&&getComputedStyle(element).visibility!=='hidden');
  if(!focusable.length){{event.preventDefault();dialog.focus();return;}}
  const first=focusable[0],last=focusable[focusable.length-1],active=document.activeElement;
  if(event.shiftKey&&(active===first||active===dialog||!dialog.contains(active))){{event.preventDefault();last.focus();}}
  else if(!event.shiftKey&&(active===last||!dialog.contains(active))){{event.preventDefault();first.focus();}}
 }});
 dialog.addEventListener('close',()=>requestAnimationFrame(()=>{{const target=lastFocus&&lastFocus.getClientRects().length?lastFocus:menuBtn;target?.focus();}}));
}});
document.querySelectorAll('[data-day-target]').forEach(link=>link.addEventListener('click',event=>{{
 event.preventDefault();
 const id=link.dataset.dayTarget;
 document.querySelectorAll('[data-day-target]').forEach(cell=>{{
   const selected=cell.dataset.dayTarget===id;
   cell.classList.toggle('selected',selected);
   if(selected)cell.setAttribute('aria-current','location');
   else if(cell.getAttribute('aria-current')==='location')cell.removeAttribute('aria-current');
 }});
 document.getElementById('calendar-dialog')?.close();
 const card=document.getElementById('day-'+id);if(card){{card.hidden=false;card.scrollIntoView({{behavior:'smooth',block:'start'}});if(!card.classList.contains('expanded'))card.querySelector('.day-toggle')?.click();}}
}}));
const nowLocal=new Date();const todayKey=nowLocal.getFullYear()+'-'+String(nowLocal.getMonth()+1).padStart(2,'0')+'-'+String(nowLocal.getDate()).padStart(2,'0');
document.querySelectorAll('.day-block[data-day-date]').forEach(block=>{{
 const date=block.dataset.dayDate||'';
 if(date&&date<todayKey)block.classList.add('complete');
 if(date===todayKey){{block.classList.add('current');block.setAttribute('aria-current','date');}}
}});
document.querySelectorAll('.calendar-cell[data-date]').forEach(cell=>{{if(cell.dataset.date===todayKey)cell.classList.add('today');}});
const toggleDay=toggle=>{{
 const card=toggle.closest('.day-card');if(!card)return;
 const open=card.classList.toggle('expanded');toggle.setAttribute('aria-expanded',String(open));
}};
document.querySelectorAll('.day-toggle').forEach(toggle=>{{
 toggle.addEventListener('click',()=>toggleDay(toggle));
 toggle.addEventListener('keydown',event=>{{if(event.key==='Enter'||event.key===' '||event.key==='Space'||event.code==='Space'){{event.preventDefault();toggleDay(toggle);}}}});
}});
const apply=()=>{{
 const q=(document.getElementById('search')?.value||document.getElementById('searchHeader')?.value||'').trim().toLowerCase();
 const tag=document.querySelector('.filter-btn.active')?.dataset.tag||'all';
 cards.forEach(card=>{{const matchText=card.dataset.search.includes(q);const matchTag=tag==='all'||card.dataset.tags.split(' ').includes(tag);card.hidden=!(matchText&&matchTag);}});
}};
searchInputs.forEach(input=>{{
 input.addEventListener('input',()=>{{searchInputs.forEach(other=>{{other.value=input.value;other.parentElement?.classList.toggle('has-value',!!input.value);other.parentElement?.querySelector('.search-clear')?.classList.toggle('visible',!!input.value);}});apply();}});
 input.parentElement?.querySelector('.search-clear')?.addEventListener('click',()=>{{searchInputs.forEach(other=>{{other.value='';other.parentElement?.classList.remove('has-value');other.parentElement?.querySelector('.search-clear')?.classList.remove('visible');}});apply();input.focus();}});
}});
document.querySelectorAll('.filter-btn[data-tag]').forEach(btn=>btn.addEventListener('click',()=>{{document.querySelectorAll('.filter-btn[data-tag]').forEach(other=>other.classList.toggle('active',other===btn));apply();closeMobileFilter();}}));
document.querySelectorAll('[data-phase-target]').forEach(btn=>btn.addEventListener('click',()=>{{
 const target=cards.find(card=>card.dataset.phase===btn.dataset.phaseTarget);
 if(target){{target.hidden=false;target.scrollIntoView({{behavior:'smooth',block:'start'}});if(!target.classList.contains('expanded'))target.querySelector('.day-toggle')?.click();}}
}}));
function updateClocks(){{document.querySelectorAll('.tz-block[data-timezone]').forEach(el=>{{const time=el.querySelector('.tz-time');try{{if(time)time.textContent=new Intl.DateTimeFormat([],{{timeZone:el.dataset.timezone,hour:'2-digit',minute:'2-digit',hour12:false}}).format(new Date());}}catch(e){{if(time)time.textContent='--:--';}}}});}}
updateClocks();setInterval(updateClocks,30000);
const start=cfg.start_date?new Date(cfg.start_date+'T00:00:00'):null;
const end=cfg.end_date?new Date(cfg.end_date+'T00:00:00'):null;
if(start){{const today=new Date();today.setHours(0,0,0,0);const daysLeft=Math.round((start-today)/86400000);const countdown=document.getElementById('countdown');if(countdown&&daysLeft>1)countdown.textContent=daysLeft+' days to go';else if(countdown&&daysLeft===1)countdown.textContent='1 day to go';else if(countdown&&daysLeft===0)countdown.textContent='Starts today';else if(countdown&&end&&today>end)countdown.textContent='Trip completed';else if(countdown)countdown.textContent='Trip in progress';}}
let saved={{}};try{{saved=JSON.parse(localStorage.getItem(key)||'{{}}')}}catch(e){{}}
const taskInputs=[...document.querySelectorAll('[data-task-id]')];
taskInputs.forEach(input=>{{
 const id=input.dataset.taskId;
 input.checked=Object.prototype.hasOwnProperty.call(saved,id)?!!saved[id]:input.dataset.defaultDone==='true';
 input.addEventListener('change',()=>{{
   saved[id]=input.checked;
   taskInputs.filter(other=>other.dataset.taskId===id).forEach(other=>{{other.checked=input.checked;}});
   try{{localStorage.setItem(key,JSON.stringify(saved));}}catch(e){{}}
   updateTaskOverview();
 }});
}});
updateTaskOverview();
}})();
</script></body></html>"""


