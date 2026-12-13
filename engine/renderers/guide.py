"""Data-driven A4 editorial guide renderer."""
from __future__ import annotations

import html
from typing import Any


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _render_blocks(blocks: list[dict[str, Any]]) -> str:
    rendered = []
    for block in blocks:
        kind = block.get("type", "paragraph")
        text = _e(block.get("text", ""))
        if kind == "heading":
            level = min(4, max(2, int(block.get("level", 2))))
            rendered.append(f'<h{level}>{text}</h{level}>')
        elif kind == "quote":
            rendered.append(f'<blockquote><p>{text}</p><cite>{_e(block.get("attribution", ""))}</cite></blockquote>')
        elif kind == "list":
            rendered.append('<ul>' + "".join(f'<li>{_e(item)}</li>' for item in block.get("items", [])) + '</ul>')
        elif kind == "callout":
            rendered.append(
                f'<aside class="callout callout-{_e(block.get("kind", "info"))}">'
                f'<strong>{_e(block.get("title", ""))}</strong><p>{text}</p></aside>'
            )
        elif kind == "table":
            rows = block.get("rows", [])
            rendered.append('<table>' + "".join(
                '<tr>' + "".join(f'<td>{_e(cell)}</td>' for cell in row) + '</tr>'
                for row in rows
            ) + '</table>')
        else:
            rendered.append(f'<p>{text}</p>')
    return "".join(rendered)


def render_guide(context: dict[str, Any]) -> str:
    trip = context["trip"]
    regions = context.get("regions", [])
    days = context.get("days", [])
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
                if not isinstance(n, dict) or n.get("visibility", "both") in {"guide", "both"}
            )
            cards.append(
                f'<article class="day"><div class="day-no">{int(day.get("number", 0)):02d}</div>'
                f'<div><p class="date">{_e(day.get("date", ""))} · {_e(location.get("name", ""))}</p>'
                f'<h3>{_e(day.get("title", ""))}</h3><ul>{timeline}{notes}</ul></div></article>'
            )
        chapters.append(
            f'<section class="chapter" id="{_e(region.get("id"))}"><p class="eyebrow">REGION</p>'
            f'<h2>{_e(region.get("title", region.get("id", "")))}</h2>'
            f'{("<p>"+_e(region.get("intro", ""))+"</p>") if region.get("intro") else ""}'
            f'{_render_blocks(region.get("callouts", []))}{"".join(cards)}</section>'
        )

    cover = context.get("cover", {})
    title = _e(cover.get("title", trip.get("title", "Travel guide")))
    local_title = _e(cover.get("title_local", ""))
    subtitle = _e(cover.get("subtitle", trip.get("subtitle", "")))
    overview = context.get("overview", {})
    highlights = overview.get("highlights", [])
    statistics = overview.get("statistics", [])
    stats_html = "".join(
        f'<div class="stat"><strong>{_e(item.get("value", ""))}</strong><span>{_e(item.get("label", ""))}</span></div>'
        for item in statistics
    )
    features = "".join(
        f'<section class="feature" id="{_e(item.get("id"))}"><p class="eyebrow">{_e(item.get("category", "FEATURE"))}</p>'
        f'<h2>{_e(item.get("title", ""))}</h2><p class="lead">{_e(item.get("lead", ""))}</p>'
        f'<p class="subtitle">{_e(item.get("subtitle", ""))}</p>{_render_blocks(item.get("blocks", []))}</section>'
        for item in context.get("features", [])
    )
    toc_sections = context.get("toc", {}).get("sections", [])
    if not toc_sections:
        # Keep the editorial guide structure predictable for every trip. Page
        # numbers remain blank unless explicitly authored; the renderer never
        # guesses pagination that can vary with content and print engines.
        toc_sections = (
            [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""}
             for item in context.get("features", [])]
            + [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""}
               for item in context.get("regions", [])]
            + [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""}
               for item in context.get("hotel_spotlights", [])]
            + [{"target_id": item.get("id", ""), "label": item.get("title", ""), "page": ""}
               for item in context.get("reference_sections", [])]
        )
    toc = ""
    if toc_sections:
        toc = '<section class="chapter toc" id="contents"><p class="eyebrow">CONTENTS</p><h2>Contents</h2><ol>' + "".join(
            f'<li><a href="#{_e(item.get("target_id", ""))}">{_e(item.get("label", ""))}</a>'
            f'<span>{_e(item.get("page", ""))}</span></li>'
            for item in toc_sections
        ) + '</ol></section>'
    hotel_sections = "".join(
        f'<section class="chapter" id="{_e(item.get("id"))}"><p class="eyebrow">STAY</p>'
        f'<h2>{_e(item.get("title", ""))}</h2>{_render_blocks(item.get("blocks", []))}</section>'
        for item in context.get("hotel_spotlights", [])
    )
    reference_sections = "".join(
        f'<section class="chapter" id="{_e(item.get("id"))}"><p class="eyebrow">REFERENCE</p>'
        f'<h2>{_e(item.get("title", ""))}</h2><p>{_e(item.get("intro", ""))}</p>'
        f'{_render_blocks(item.get("blocks", []))}</section>'
        for item in context.get("reference_sections", [])
    )
    back = context.get("back_cover", {})
    back_cover = ""
    if back.get("quote") or back.get("closing_mark"):
        back_cover = (
            f'<section class="back-cover"><blockquote>{_e(back.get("quote", ""))}</blockquote>'
            f'<p>{_e(back.get("attribution", ""))}</p><strong>{_e(back.get("closing_mark", ""))}</strong></section>'
        )
    intro = _e(overview.get("intro", ""))
    phases = context.get("phases", [])
    days_by_id = {day["id"]: day for day in days}
    phase_rows = []
    for phase in phases:
        phase_days = [days_by_id[day_id] for day_id in phase.get("day_ids", []) if day_id in days_by_id]
        if not phase_days:
            continue
        places = []
        for day in phase_days:
            name = (day.get("location") or {}).get("name", "")
            if name and name not in places:
                places.append(name)
        phase_rows.append(
            f'<article class="overview-phase"><span class="phase-dot" style="background:{_e(phase.get("color", "#c41e3a"))}"></span>'
            f'<div class="phase-info"><strong>{_e(phase.get("label", phase.get("id", "")))}</strong>'
            f'<small>{_e(phase_days[0].get("date", ""))} – {_e(phase_days[-1].get("date", ""))}</small></div>'
            f'<p class="phase-places">{_e(" · ".join(places))}</p></article>'
        )
    total_places = len({(day.get("location") or {}).get("id") or (day.get("location") or {}).get("name") for day in days if (day.get("location") or {}).get("id") or (day.get("location") or {}).get("name")})
    overview_page = (
        f'<section class="overview-page"><header class="section-header"><span class="kanji">旅程概要</span><h2>Journey Overview</h2></header>'
        f'<div class="overview-stats"><div class="stat-box"><strong class="value">{len(days)}</strong><span class="label">Days</span></div>'
        f'<div class="stat-box"><strong class="value">{len(phases)}</strong><span class="label">Regions</span></div>'
        f'<div class="stat-box"><strong class="value">{total_places}</strong><span class="label">Places</span></div>'
        f'<div class="stat-box"><strong class="value">{len(context.get("stays", []))}</strong><span class="label">Stays</span></div></div>'
        f'<div class="overview-timeline">{"".join(phase_rows)}</div></section>'
    )
    return f"""<!doctype html><html lang="{_e(trip.get("language", "en"))}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Travel guide</title><style>
@font-face{{font-family:Inter;src:url('./assets/fonts/inter.woff2') format('woff2');font-style:normal;font-weight:100 900;font-display:swap}}
@font-face{{font-family:Inter;src:url('./assets/fonts/inter-latin-ext.woff2') format('woff2');font-style:normal;font-weight:100 900;font-display:swap;unicode-range:U+0100-024F,U+1E00-1EFF,U+20A0-20CF,U+2C60-2C7F,U+A720-A7FF}}
@font-face{{font-family:'Playfair Display';src:url('./assets/fonts/PlayfairDisplay[wght].ttf') format('truetype');font-style:normal;font-weight:400 700;font-display:swap}}
@font-face{{font-family:'Playfair Display';src:url('./assets/fonts/PlayfairDisplay-Italic[wght].ttf') format('truetype');font-style:italic;font-weight:400 700;font-display:swap}}
@font-face{{font-family:'JetBrains Mono';src:url('./assets/fonts/JetBrainsMono[wght].ttf') format('truetype');font-style:normal;font-weight:400 700;font-display:swap}}
:root{{--aka:#c41e3a;--kuro:#1a1a1a;--shiro:#fff;--hai:#f5f5f5;--border:#e0e0e0}}
@page{{size:A4;margin:10mm}}*{{box-sizing:border-box}}body{{margin:0;color:#242424;background:#eee;font:9pt/1.5 Inter,Arial,sans-serif}}
main{{max-width:210mm;margin:auto;background:#fff;padding:0 17mm 18mm}}.cover{{min-height:277mm;page-break-after:always;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;border:3px solid var(--aka);position:relative;padding:20mm 14mm;margin:0 -17mm 18mm}}
.cover-corner{{position:absolute;width:20mm;height:20mm;border:2px solid var(--aka)}}.cover-corner.tl{{top:5mm;left:5mm;border-right:0;border-bottom:0}}.cover-corner.tr{{top:5mm;right:5mm;border-left:0;border-bottom:0}}.cover-corner.bl{{bottom:5mm;left:5mm;border-right:0;border-top:0}}.cover-corner.br{{bottom:5mm;right:5mm;border-left:0;border-top:0}}
.jp{{font:600 54pt 'Noto Serif JP','Yu Mincho','Hiragino Mincho ProN','Noto Serif CJK JP','MS Mincho',serif;letter-spacing:.15em;color:var(--aka);line-height:1.15}}.cover-line{{width:30mm;height:2px;background:var(--aka);margin:12mm auto 6mm}}h1{{font:400 34pt 'Playfair Display',Georgia,serif;line-height:1.1;margin:8mm 0 5mm;color:var(--kuro)}}.subtitle{{font:400 12pt 'Playfair Display',Georgia,serif;letter-spacing:.18em;text-transform:uppercase;color:#666}}.cover-intro{{max-width:125mm;margin:14mm auto 0;color:#555}}.cover-date{{margin-top:18mm;font:500 10pt 'JetBrains Mono',monospace;letter-spacing:.12em;color:#555}}.highlights{{display:flex;gap:8mm;flex-wrap:wrap;justify-content:center;margin-top:16mm;color:#777;font-size:8pt;text-transform:uppercase;letter-spacing:.12em}}
.overview-page{{page-break-after:always;break-after:page;min-height:257mm;margin:0 -17mm 18mm;padding:14mm;background:linear-gradient(180deg,#1a1a1a 0%,#252525 100%);color:#fff}}
.section-header{{text-align:center;margin-bottom:10mm;padding-bottom:7mm;border-bottom:1px solid rgba(255,255,255,.2)}}
.section-header .kanji{{font:12pt 'Noto Serif JP',serif;color:var(--aka);letter-spacing:6px}}
.section-header h2{{font:400 28pt 'Playfair Display',Georgia,serif;margin-top:2mm;color:#fff}}
.overview-stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5mm;margin-bottom:12mm}}
.stat-box{{min-width:0;text-align:center;padding:7mm 3mm;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1)}}
.stat-box .value{{display:block;font:600 30pt 'Noto Serif JP',Georgia,serif;color:var(--aka);line-height:1}}
.stat-box .label{{display:block;margin-top:3mm;font-size:7pt;text-transform:uppercase;letter-spacing:1.5px;color:#aaa}}
.overview-timeline{{display:flex;flex-direction:column;gap:3mm}}
.overview-phase{{display:grid;grid-template-columns:4mm 32mm minmax(0,1fr);gap:5mm;align-items:start;padding:4mm 0;border-bottom:1px solid rgba(255,255,255,.1)}}
.phase-dot{{width:3mm;height:3mm;border-radius:50%;margin-top:2mm}}
.phase-info strong{{display:block;font:500 12pt 'Playfair Display',Georgia,serif;color:#fff}}
.phase-info small{{display:block;margin-top:1mm;font-size:7pt;color:#999}}
.phase-places{{font-size:8pt;color:#bbb;line-height:1.6}}
.chapter{{padding:10mm 0;break-inside:auto;break-before:page;page-break-before:always}}.toc{{min-height:257mm;break-after:page;page-break-after:always}}.feature{{min-height:257mm;padding:14mm 0;break-before:page;page-break-before:always;break-after:page;page-break-after:always}}.feature>.eyebrow{{font-size:7pt;letter-spacing:2px;color:var(--aka);text-transform:uppercase}}.feature>h2{{font:400 28pt "Playfair Display",Georgia,serif;color:var(--kuro);margin:8mm 0 6mm;padding-bottom:4mm;border-bottom:1px solid var(--border)}}.feature>.lead{{font:400 15pt/1.5 "Playfair Display",Georgia,serif;color:#555;margin:0 0 5mm}}.feature>.subtitle{{font-size:8pt;letter-spacing:.14em;color:#888;text-transform:uppercase;margin-bottom:10mm}}
.chapter>.eyebrow{{font-size:7pt;letter-spacing:2px;color:var(--aka);text-transform:uppercase;margin-bottom:2mm}}
.chapter>h2{{font:400 24pt 'Playfair Display',Georgia,serif;color:var(--kuro);margin:0 0 6mm;padding-bottom:3mm;border-bottom:1px solid var(--border)}}
.chapter>p:not(.eyebrow){{font-size:9pt;line-height:1.7;color:#555;margin:0 0 5mm}}
.day{{display:grid;grid-template-columns:14mm 1fr;gap:5mm;padding:5mm;border:1px solid #ddd;margin-bottom:5mm;break-inside:avoid;background:#fff}}.day-no{{font:20pt Georgia,serif;color:#9b7652}}.date{{font-size:7pt;letter-spacing:.1em;color:#777;text-transform:uppercase;margin:0}}h3{{font-size:12pt;margin:1mm 0 2mm}}ul{{margin:2mm 0;padding-left:5mm}}li{{margin:1mm 0}}.highlights{{display:flex;gap:8mm;flex-wrap:wrap;margin-top:12mm;color:#6b5b4b}}.stat{{display:inline-grid;margin:5mm 8mm 0 0}}.stat strong{{font:20pt Georgia,serif}}.stat span{{font-size:7pt;color:#777}}.lead{{font-size:13pt}}.callout{{padding:5mm;border-left:3px solid #9b7652;background:#f5f1eb;margin:5mm 0}}blockquote{{font:italic 15pt Georgia,serif;color:#65533f}}cite{{font-size:8pt}}table{{border-collapse:collapse;width:100%}}td{{border:1px solid #ddd;padding:2mm}}.toc{{background:#1a1a1a;color:#fff;padding:16mm;margin:0 -17mm}}.toc h2{{color:#fff}}.toc li{{display:flex;justify-content:space-between;border-bottom:1px dotted #555;padding:3mm 0;color:#ddd}}.toc a{{color:inherit;text-decoration:none}}.back-cover{{min-height:220mm;display:flex;flex-direction:column;justify-content:center;text-align:center;page-break-before:always}}footer{{margin-top:15mm;font-size:7pt;color:#888}}
@media screen{{main{{box-shadow:0 3px 25px #0002;margin:20px auto}}}}@media print{{body{{background:white}}main{{padding:0;max-width:none}}}}
</style></head><body><main><section class="cover"><span class="cover-corner tl"></span><span class="cover-corner tr"></span><span class="cover-corner bl"></span><span class="cover-corner br"></span><div class="jp">{local_title}</div><div class="cover-line"></div><h1>{title}</h1><div class="subtitle">{subtitle}</div><p class="cover-intro">{intro}</p><div class="highlights">{"".join(f"<span>{_e(item)}</span>" for item in highlights)}</div><div class="cover-date">{_e(cover.get("date_label", f'{trip.get("start_date","")} — {trip.get("end_date","")}'))}</div></section>{toc}{overview_page}{features}{"".join(chapters)}{hotel_sections}{reference_sections}{back_cover}</main></body></html>"""
