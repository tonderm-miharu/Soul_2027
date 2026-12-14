"""Data-driven A4 editorial guide renderer, styled from the pinned Japan 2026 reference."""
from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path
from typing import Any


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _date(value: Any, fmt: str) -> str:
    try:
        return date.fromisoformat(str(value)).strftime(fmt)
    except (TypeError, ValueError):
        return ""


def _cover_date_label(start: Any, end: Any) -> str:
    try:
        first = date.fromisoformat(str(start))
        last = date.fromisoformat(str(end))
    except (TypeError, ValueError):
        return f"{start or ''} – {end or ''}".strip(" –")
    if first.year == last.year and first.month == last.month:
        return f"{first.strftime('%B')} {first.day}–{last.day}, {last.year}"
    if first.year == last.year:
        return f"{first.strftime('%B')} {first.day} – {last.strftime('%B')} {last.day}, {last.year}"
    return f"{first.strftime('%B')} {first.day}, {first.year} – {last.strftime('%B')} {last.day}, {last.year}"


def _money_label(value: Any) -> str:
    if isinstance(value, dict):
        override = value.get("display_override")
        if override:
            return str(override)
        amount = value.get("amount")
        currency = value.get("currency")
        if amount is not None and currency:
            try:
                amount_label = f"{float(amount):g}"
            except (TypeError, ValueError):
                amount_label = str(amount)
            return f"{amount_label} {currency}"
        return ""
    return "" if value is None else str(value)


def _render_blocks(blocks: list[dict[str, Any]]) -> str:
    rendered = []
    for block in blocks:
        kind = block.get("type", "paragraph")
        value = _e(block.get("text", ""))
        if kind == "heading":
            rendered.append(f'<h3>{value}</h3>')
        elif kind == "quote":
            rendered.append(
                f'<div class="feature-quote"><p>{value}</p>'
                f'<cite>{_e(block.get("attribution", ""))}</cite></div>'
            )
        elif kind == "list":
            rendered.append('<ul>' + "".join(f'<li>{_e(item)}</li>' for item in block.get("items", [])) + '</ul>')
        elif kind == "callout":
            title = _e(block.get("title", ""))
            css = "culture-box" if block.get("kind", "info") in {"info", "highlight"} else "feature-box"
            rendered.append(f'<div class="{css}"><h4>{title}</h4><p>{value}</p></div>')
        elif kind == "table":
            rows = block.get("rows", [])
            rendered.append('<table class="ref-table">' + "".join(
                '<tr>' + "".join(f'<td>{_e(cell)}</td>' for cell in row) + '</tr>'
                for row in rows
            ) + '</table>')
        else:
            rendered.append(f'<p>{value}</p>')
    return "".join(rendered)


def _render_timeline_item(item: dict[str, Any]) -> str:
    time_label = str(item.get("time_label", ""))
    modifier = " timeline-item-long-time" if len(time_label) > 12 else ""
    return (
        f'<div class="timeline-item{modifier}"><span class="time">{_e(time_label)}</span>'
        f'<span class="text">{_e(item.get("text", ""))}</span></div>'
    )


def _render_day(day: dict[str, Any]) -> str:
    day_date = str(day.get("date", ""))
    location = day.get("location") or {}
    accommodation = day.get("accommodation") or {}
    stay = day.get("stay") or {}
    date_main = _date(day_date, "%d")
    date_month = _date(day_date, "%b")
    weekday = _date(day_date, "%A")
    timeline = "".join(_render_timeline_item(item) for item in day.get("timeline", []))
    note_parts = []
    for note in day.get("notes", []):
        if isinstance(note, dict):
            if note.get("visibility", "both") not in {"guide", "both"}:
                continue
            kind = note.get("kind", "info")
            css_kind = "warning" if kind == "warning" else "tip" if kind in {"tip", "highlight", "reminder"} else ""
            value = note.get("text", note.get("content", ""))
        else:
            css_kind = ""
            value = note
        note_parts.append(f'<div class="note-item {css_kind}">{_e(value)}</div>')
    for stop in day.get("stops", []):
        place = (stop.get("location") or {}).get("name", "")
        if place:
            note_parts.append(f'<div class="note-item tip">{_e(place)}</div>')
    notes = "".join(note_parts)
    subtitle = day.get("subtitle", "")
    hotel_name = accommodation.get("name", "")
    price = (
        _money_label(stay.get("price_label"))
        or _money_label(accommodation.get("price_label"))
        or _money_label(stay.get("price"))
        or _money_label(accommodation.get("price"))
    )
    return (
        '<div class="day-card">'
        '<div class="day-header">'
        f'<div class="day-date-block"><div class="day-date-main">{_e(date_main)}</div>'
        f'<div class="day-date-month">{_e(date_month)}</div><div class="day-dow">{_e(weekday)}</div></div>'
        f'<div class="day-title-block"><h3>{_e(day.get("title", ""))}</h3>'
        + (f'<div class="subtitle">{_e(subtitle)}</div>' if subtitle else "")
        + '</div>'
        + (f'<div class="day-hotel"><div class="name">{_e(hotel_name)}</div>'
           f'<div class="price">{_e(price or stay.get("booking_status", ""))}</div></div>' if hotel_name or price else "")
        + '</div><div class="day-body">'
        + (f'<div class="day-timeline"><h4>Schedule</h4>{timeline}</div>' if timeline else "")
        + (f'<div class="day-notes"><h4>Notes</h4>{notes}</div>' if notes else "")
        + '</div></div>'
    )


def render_guide(context: dict[str, Any]) -> str:
    trip = context["trip"]
    regions = context.get("regions", [])
    days = context.get("days", [])
    by_id = {day["id"]: day for day in days}
    features_data = context.get("features", [])
    hotel_data = context.get("hotel_spotlights", [])
    reference_data = context.get("reference_sections", [])
    phases = context.get("phases", [])
    overview = context.get("overview", {})
    cover = context.get("cover", {})
    reference_css_path = Path(__file__).resolve().parents[1] / "assets" / "japan2026-guide.css"
    reference_css = reference_css_path.read_text(encoding="utf-8")
    reference_region_themes = set(
        re.findall(r"\.region-header\.([A-Za-z][A-Za-z0-9_-]*)", reference_css)
    )

    features = "".join(
        f'<div class="feature-page" id="{_e(item.get("id"))}">'
        f'<div class="feature-hero"><div class="feature-category">{_e(item.get("category", "FEATURE"))}</div>'
        f'<h1 class="feature-title">{_e(item.get("title", ""))}</h1>'
        f'<p class="feature-subtitle">{_e(item.get("subtitle", ""))}</p></div>'
        f'<div class="feature-body"><p class="lead">{_e(item.get("lead", ""))}</p>'
        f'{_render_blocks(item.get("blocks", []))}</div></div>'
        for item in features_data
    )

    region_chapters = []
    used_hotels = set()
    for region in regions:
        region_days = [by_id[day_id] for day_id in region.get("day_ids", []) if day_id in by_id]
        if not region_days:
            continue
        first = region_days[0].get("date", "")
        last = region_days[-1].get("date", "")
        dates = region.get("date_label") or (
            f'{_date(first, "%b %d")} – {_date(last, "%b %d")}' if first and last else ""
        )
        theme_name = str(region.get("theme_class") or str(region.get("id", "")).replace("region-", ""))
        theme = _e(theme_name)
        # Recognize themes from the pinned stylesheet itself, not a trip-specific list.
        # Unknown/custom classes fall back to the canonical region color.
        header_style = "" if theme_name in reference_region_themes else (
            f' style="background:{_e(region.get("color", "#334155"))}"'
        )
        local_name = region.get("title_local") or region.get("kanji") or ""
        cards = "".join(_render_day(day) for day in region_days)
        callouts = _render_blocks(region.get("callouts", []))
        region_hotels = []
        for hotel in hotel_data:
            if hotel.get("region_id") == region.get("id"):
                used_hotels.add(hotel.get("id"))
                region_hotels.append(
                    f'<div class="hotel-spotlight"><h5>{_e(hotel.get("title", ""))}</h5>'
                    f'{_render_blocks(hotel.get("blocks", []))}</div>'
                )
        region_chapters.append(
            f'<div class="region-page" id="{_e(region.get("id"))}">'
            f'<div class="region-header {theme}"{header_style}><div class="region-title-block">'
            f'<div class="region-kanji">{_e(local_name)}</div><div class="region-name">{_e(region.get("title", region.get("id", "")))}</div>'
            f'</div><div class="region-dates">{_e(dates)}</div></div>'
            f'<div class="region-content">'
            + (f'<p class="region-intro">{_e(region.get("intro", ""))}</p>' if region.get("intro") else "")
            + callouts + cards + "".join(region_hotels)
            + '</div></div>'
        )

    remaining_hotels = "".join(
        f'<div class="hotel-spotlight" id="{_e(item.get("id"))}"><h5>{_e(item.get("title", ""))}</h5>'
        f'{_render_blocks(item.get("blocks", []))}</div>'
        for item in hotel_data if item.get("id") not in used_hotels
    )
    reference_sections = "".join(
        f'<div class="reference-page" id="{_e(item.get("id"))}">'
        f'<div class="section-header"><div class="kanji">{_e(item.get("title_local", item.get("kanji", "")))}</div>'
        f'<h2>{_e(item.get("title", ""))}</h2></div>'
        + (f'<p>{_e(item.get("intro", ""))}</p>' if item.get("intro") else "")
        + _render_blocks(item.get("blocks", []))
        + '</div>'
        for item in reference_data
    )

    statistics = overview.get("statistics", [])
    stats_html = "".join(
        f'<div class="stat-box"><div class="value">{_e(item.get("value", ""))}</div>'
        f'<div class="label">{_e(item.get("label", ""))}</div></div>'
        for item in statistics
    )
    if not stats_html:
        total_places = len({
            (day.get("location") or {}).get("id") or (day.get("location") or {}).get("name")
            for day in days
            if (day.get("location") or {}).get("id") or (day.get("location") or {}).get("name")
        })
        stats_html = (
            f'<div class="stat-box"><div class="value">{len(days)}</div><div class="label">Days</div></div>'
            f'<div class="stat-box"><div class="value">{len(regions)}</div><div class="label">Regions</div></div>'
            f'<div class="stat-box"><div class="value">{total_places}</div><div class="label">Places</div></div>'
            f'<div class="stat-box"><div class="value">{len(context.get("stays", []))}</div><div class="label">Stays</div></div>'
        )
    phase_rows = []
    for phase in phases:
        phase_days = [by_id[day_id] for day_id in phase.get("day_ids", []) if day_id in by_id]
        if not phase_days:
            continue
        places = []
        for day in phase_days:
            name = (day.get("location") or {}).get("name", "")
            if name and name not in places:
                places.append(name)
        first_date_text = str(phase_days[0].get("date", ""))
        last_date_text = str(phase_days[-1].get("date", ""))
        try:
            first_date = date.fromisoformat(first_date_text)
            last_date = date.fromisoformat(last_date_text)
            if first_date.year == last_date.year and first_date.month == last_date.month:
                phase_date_label = f"{first_date.strftime('%b')} {first_date.day}–{last_date.day}"
            else:
                phase_date_label = f"{first_date.strftime('%b %d')} – {last_date.strftime('%b %d')}"
        except ValueError:
            phase_date_label = f"{first_date_text} – {last_date_text}"
        phase_rows.append(
            f'<div class="overview-phase"><div class="phase-dot" style="background:{_e(phase.get("color", "#c41e3a"))}"></div>'
            f'<div class="phase-info"><div class="name">{_e(phase.get("label", phase.get("id", "")))}</div>'
            f'<div class="dates">{_e(phase_date_label)}</div></div>'
            f'<div class="phase-places">{_e(" · ".join(places))}</div></div>'
        )
    overview_page = (
        '<div class="overview-page"><div class="section-header"><div class="kanji">概要</div>'
        '<h2>Journey Overview</h2></div>'
        f'<div class="overview-stats">{stats_html}</div>'
        f'<div class="overview-timeline">{"".join(phase_rows)}</div></div>'
    )

    explicit_toc = context.get("toc", {}).get("sections", [])
    if explicit_toc:
        groups = {}
        for item in explicit_toc:
            group = item.get("group", item.get("category", "Practical"))
            groups.setdefault(group, []).append(item)
    else:
        groups = {
            "Features": [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""} for item in features_data],
            "Regions": [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""} for item in regions],
            "Practical": (
                [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""} for item in hotel_data]
                + [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""} for item in reference_data]
            )
        }
    def render_toc_item(item: dict[str, Any]) -> str:
        target_id = str(item.get("target_id", ""))
        target = f' href="#{_e(target_id)}"' if target_id else ""
        label = _e(item.get("label", ""))
        page = item.get("page")
        if page not in (None, ""):
            page_html = f'<span class="toc-page-explicit">{_e(page)}</span>'
        elif target_id:
            # The duplicate internal link is a print-PDF anchor whose rectangle
            # is used by engine.pdf to place the resolved destination page number.
            page_html = (
                f'<a class="toc-page-number"{target} aria-hidden="true" tabindex="-1">'
                '<span>&nbsp;</span></a>'
            )
        else:
            page_html = '<span class="toc-page-explicit"></span>'
        return (
            f'<div class="toc-item"><a{target}><span>{label}</span></a>'
            f'{page_html}</div>'
        )

    toc_sections = "".join(
        f'<div class="toc-section"><h3>{_e(group)}</h3>'
        + "".join(render_toc_item(item) for item in items)
        + '</div>'
        for group, items in groups.items() if items
    )
    toc = (
        '<div class="toc-page" id="contents"><div class="toc-header"><div class="kanji">目次</div><h2>Contents</h2></div>'
        f'<div class="toc-grid">{toc_sections}</div></div>'
        if toc_sections else ""
    )

    title = _e(cover.get("title", trip.get("title", "Travel guide")))
    local_title = _e(cover.get("title_local") or trip.get("title_local") or "旅")
    subtitle = _e(cover.get("subtitle", trip.get("subtitle", "")))
    date_label = _e(cover.get("date_label") or _cover_date_label(trip.get("start_date"), trip.get("end_date")))
    highlights = overview.get("highlights", [])
    cover_features = "".join(f'<div class="cover-feature">{_e(item)}</div>' for item in highlights)
    cover_feature_layout = "cover-features-grid" if len(highlights) > 3 else "cover-features-compact"
    cover_html = (
        '<div class="cover"><div class="cover-corner tl"></div><div class="cover-corner tr"></div>'
        '<div class="cover-corner bl"></div><div class="cover-corner br"></div>'
        f'<div class="cover-hanko"><span>旅</span></div><div class="cover-kanji">{local_title}</div>'
        f'<div class="cover-subtitle">{subtitle}</div><div class="cover-line"></div>'
        f'<div class="cover-dates">{date_label}</div><div class="cover-days">{len(days)} Days</div>'
        f'<div class="cover-features {cover_feature_layout}">{cover_features}</div></div>'
    )

    back = context.get("back_cover", {})
    back_cover = ""
    if back.get("quote") or back.get("closing_mark"):
        back_cover = (
            '<div class="back-cover">'
            + (f'<p class="quote">"{_e(back.get("quote", ""))}"</p>' if back.get("quote") else "")
            + (f'<p class="attribution">— {_e(back.get("attribution", ""))}</p>' if back.get("attribution") else "")
            + f'<div class="logo">{_e(back.get("closing_mark", ""))}</div></div>'
        )

    # Keep CJK glyphs on the generated local Noto subset while Latin text continues
    # to use the reference's Inter/Playfair/JetBrains families. The pinned CSS file
    # itself remains byte-for-byte unchanged.
    cjk_fallbacks = "'Noto Serif JP', 'Noto Serif KR', 'Noto Serif CJK JP', 'Noto Serif CJK KR'"
    reference_css = reference_css.replace("'Inter', sans-serif", f"'Inter', {cjk_fallbacks}, sans-serif")
    reference_css = reference_css.replace("'Playfair Display', serif", f"'Playfair Display', {cjk_fallbacks}, serif")
    reference_css = reference_css.replace("'JetBrains Mono', monospace", f"'JetBrains Mono', {cjk_fallbacks}, monospace")
    return f"""<!doctype html><html lang="{_e(trip.get("language", "en"))}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Travel guide</title><style>{reference_css}\n/* Engine print-PDF TOC page-number anchor; pinned reference CSS remains untouched. */\n.toc-item .toc-page-number {{ color:var(--aka); display:inline-block; min-width:24px; text-align:right; text-decoration:none; }}\n.toc-item .toc-page-number span {{ color:transparent; }}\n/* Keep variable-length cover highlights inside the A4 page without editing the pinned reference CSS. */\n.cover-features {{ left:45px; right:45px; width:auto; gap:8px 18px; text-align:left; }}\n.cover-features-grid {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); align-items:start; }}\n.cover-features-compact {{ display:flex; flex-wrap:wrap; justify-content:center; align-items:start; gap:8px 30px; }}\n.cover-features-compact .cover-feature {{ min-width:0; max-width:45%; }}\n.cover-feature {{ min-width:0; padding-left:8px; font-size:6pt; letter-spacing:1px; line-height:1.35; overflow-wrap:anywhere; }}\n/* Long local/home-timezone labels need more room than the pinned reference's 60px time column. */\n.timeline-item-long-time {{ grid-template-columns:104px minmax(0,1fr); }}\n.timeline-item-long-time .time {{ font-size:7pt; line-height:1.35; overflow-wrap:break-word; }}\n</style></head><body>
{cover_html}{toc}{overview_page}{features}{"".join(region_chapters)}{remaining_hotels}{reference_sections}{back_cover}
</body></html>"""
