"""Initial data-driven A4 editorial guide renderer."""
from __future__ import annotations

import html
from typing import Any


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def render_guide(context: dict[str, Any]) -> str:
    trip = context["trip"]
    guide = context
    regions = guide.get("regions", [])
    days = guide.get("days", [])
    by_id = {day["id"]: day for day in days}
    chapters = []
    for region in regions:
        cards = []
        for day_id in region.get("day_ids", []):
            day = by_id.get(day_id)
            if not day:
                continue
            location = day.get("location") or {}
            timeline = "".join(
                f'<li><b>{_e(item.get("time_label", ""))}</b> {_e(item.get("text", ""))}</li>'
                for item in day.get("timeline", [])
            )
            notes = "".join(
                f'<li>{_e(n.get("text", n.get("content", "")) if isinstance(n, dict) else n)}</li>'
                for n in day.get("notes", [])
            )
            cards.append(
                f'<article class="day"><div class="day-no">{int(day.get("number", 0)):02d}</div>'
                f'<div><p class="date">{_e(day.get("date", ""))} · {_e(location.get("name", ""))}</p>'
                f'<h3>{_e(day.get("title", ""))}</h3><ul>{timeline}{notes}</ul></div></article>'
            )
        chapters.append(
            f'<section class="chapter"><p class="eyebrow">REGION</p><h2>{_e(region.get("title", region.get("id", "")))}</h2>'
            f'{("<p>"+_e(region.get("intro", ""))+"</p>") if region.get("intro") else ""}'
            f'{"".join(cards)}</section>'
        )
    cover = guide.get("cover", {})
    title = _e(cover.get("title", trip.get("title", "Travel guide")))
    local_title = _e(cover.get("title_local", ""))
    subtitle = _e(cover.get("subtitle", trip.get("subtitle", "")))
    overview = guide.get("overview", {})
    highlights = overview.get("highlights", [])
    return f"""<!doctype html><html lang="{_e(trip.get("language", "en"))}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Travel guide</title><style>
@page{{size:A4;margin:10mm}}*{{box-sizing:border-box}}body{{margin:0;color:#242424;background:#eee;font:9pt/1.55 Inter,Arial,sans-serif}}
main{{max-width:210mm;margin:auto;background:#fff;padding:18mm 17mm}}.cover{{min-height:255mm;display:flex;flex-direction:column;justify-content:center;page-break-after:always;border-bottom:2px solid #222}}
.jp{{font:24pt Georgia,serif;letter-spacing:.15em;color:#777}}h1{{font:36pt Georgia,serif;line-height:1.1;margin:16mm 0 5mm}}.subtitle{{font-size:12pt;color:#777}}.eyebrow{{font-size:7pt;letter-spacing:.2em;color:#8a6d4b}}.chapter{{page-break-before:always}}h2{{font:25pt Georgia,serif;margin:0 0 12mm}}.day{{display:grid;grid-template-columns:14mm 1fr;gap:5mm;padding:5mm 0;border-top:1px solid #ddd;break-inside:avoid}}.day-no{{font:20pt Georgia,serif;color:#9b7652}}.date{{font-size:7pt;letter-spacing:.1em;color:#777;text-transform:uppercase;margin:0}}h3{{font-size:12pt;margin:1mm 0 2mm}}ul{{margin:2mm 0;padding-left:5mm}}li{{margin:1mm 0}}.highlights{{display:flex;gap:8mm;flex-wrap:wrap;margin-top:12mm;color:#6b5b4b}}footer{{margin-top:15mm;font-size:7pt;color:#888}}
@media screen{{main{{box-shadow:0 3px 25px #0002;margin:20px auto}}}}@media print{{body{{background:white}}main{{padding:0;max-width:none}}}}
</style></head><body><main><section class="cover"><div class="jp">{local_title}</div><h1>{title}</h1><div class="subtitle">{subtitle}</div><div class="highlights">{"".join(f"<span>{_e(item)}</span>" for item in highlights)}</div><footer>{_e(trip.get("start_date",""))} — {_e(trip.get("end_date",""))}</footer></section>{"".join(chapters)}</main></body></html>"""


