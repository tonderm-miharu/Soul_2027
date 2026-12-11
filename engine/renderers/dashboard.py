"""Initial data-driven interactive dashboard renderer.

This is the first renderer foundation, not yet a Japan 2026 parity release.
"""
from __future__ import annotations

import html
import json
from typing import Any


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _json_script(value: Any) -> str:
    # Prevent a user-authored string from terminating the script element.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render_dashboard(context: dict[str, Any]) -> str:
    trip = context["trip"]
    days = context["days"]
    tags = context.get("presentation", {}).get("tags", [])
    tasks = context.get("tasks", [])
    theme = context.get("presentation", {}).get("theme", {})
    tokens = theme.get("tokens", {}) if isinstance(theme, dict) else {}
    accent = theme.get("accent", tokens.get("accent", "#60a5fa"))
    day_cards = []
    for day in days:
        location = day.get("location") or {}
        stay = day.get("stay") or {}
        accommodation = day.get("accommodation") or {}
        timeline = "".join(
            '<li><time>' + _e(item.get("time_label", "")) + '</time><span>' +
            _e(item.get("text", "")) + '</span></li>'
            for item in day.get("timeline", [])
        )
        notes = "".join('<li>' + _e(n.get("text", n.get("content", "")) if isinstance(n, dict) else n) + '</li>' for n in day.get("notes", []))
        stops = "".join(
            '<li>' + _e((stop.get("location") or {}).get("name", stop.get("title", "Stop"))) + '</li>'
            for stop in day.get("stops", [])
        )
        tags_text = " ".join(day.get("tag_ids", []))
        day_cards.append(
            f'<article class="day-card" data-search="{_e(" ".join([day.get("title",""), location.get("name",""), tags_text])) .lower()}" data-tags="{_e(tags_text)}">'
            f'<button class="day-toggle" aria-expanded="false"><span class="day-number">{int(day.get("number", 0)):02d}</span>'
            f'<span class="day-heading"><strong>{_e(day.get("title", "Untitled day"))}</strong>'
            f'<small>{_e(day.get("date", ""))} · {_e(location.get("name", ""))}</small></span>'
            f'<span class="day-meta">{_e(accommodation.get("name", ""))}</span><span aria-hidden="true">＋</span></button>'
            f'<div class="day-details" hidden><div><h3>Schedule</h3><ul>{timeline or "<li>No schedule entries.</li>"}</ul></div>'
            f'<div><h3>Stops & notes</h3><ul>{stops}{notes}</ul></div>'
            f'<p class="stay">{_e(stay.get("booking_status", ""))}</p></div></article>'
        )

    task_items = "".join(
        f'<label class="task"><input type="checkbox" data-task-id="{_e(task.get("id"))}">'
        f'<span>{_e(task.get("text", ""))}</span></label>'
        for task in tasks
    )
    tag_buttons = '<button class="filter active" data-tag="all">All days</button>' + "".join(
        f'<button class="filter" data-tag="{_e(tag.get("id"))}">{_e(tag.get("label", tag.get("id")))}</button>'
        for tag in tags if isinstance(tag, dict)
    )
    payload = _json_script({"trip_id": trip.get("id", "trip"), "tasks": [t.get("id") for t in tasks]})
    title = _e(trip.get("title", "Trip itinerary"))
    dates = _e(f'{trip.get("start_date", "")} — {trip.get("end_date", "")}')
    return f"""<!doctype html>
<html lang="{_e(trip.get("language", "en"))}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0a0a0a"><title>{title} · Itinerary</title>
<style>
:root{{--bg:#0a0a0a;--card:#141414;--hover:#1a1a1a;--text:#f5f5f5;--dim:#b8b8b8;--muted:#8a8a8a;--accent:{_e(accent)};--border:#2a2a2a;--radius:12px}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 Inter,system-ui,sans-serif}}
header{{position:sticky;top:0;z-index:5;background:#0a0a0aeF;backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}}
.header-inner{{max-width:1100px;margin:auto;padding:18px 22px;display:flex;align-items:center;gap:18px;flex-wrap:wrap}}
.brand{{font-weight:800;font-size:20px;letter-spacing:.02em;margin-right:auto}}.brand span{{color:var(--accent)}}
.trip-dates{{color:var(--muted);font-size:12px}}input[type=search]{{background:var(--card);border:1px solid var(--border);color:var(--text);border-radius:9px;padding:11px 13px;min-width:min(280px,80vw)}}
main{{max-width:1100px;margin:28px auto;padding:0 22px}}.intro{{padding:24px 0 20px}}h1{{font-size:clamp(28px,5vw,44px);line-height:1.1;margin:0 0 8px}}.sub{{color:var(--muted)}}
.filters{{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 24px}}button{{font:inherit;cursor:pointer}}.filter{{background:var(--card);color:var(--dim);border:1px solid var(--border);padding:7px 13px;border-radius:99px}}.filter.active{{background:var(--accent);border-color:var(--accent);color:#07111f}}
.day-list{{display:grid;gap:10px}}.day-card{{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden}}.day-toggle{{display:flex;align-items:center;gap:16px;width:100%;padding:16px;background:transparent;color:inherit;border:0;text-align:left}}.day-toggle:hover{{background:var(--hover)}}.day-number{{font:700 22px/1 Oxanium,system-ui;color:var(--accent);min-width:34px}}.day-heading{{display:grid;gap:3px;flex:1}}.day-heading small,.day-meta{{color:var(--muted);font-size:12px}}.day-details{{padding:0 22px 20px 68px;display:grid;grid-template-columns:1fr 1fr;gap:20px}}.day-details h3{{font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:var(--accent)}}.day-details ul{{padding-left:18px;color:var(--dim)}}.day-details li{{margin:6px 0}}.day-details time{{color:var(--accent);display:inline-block;min-width:88px;font-variant-numeric:tabular-nums}}.stay{{color:var(--muted);font-size:12px}}
.panel{{margin-top:30px;padding:20px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius)}}.panel h2{{margin-top:0}}.task{{display:flex;gap:10px;padding:8px 0;color:var(--dim)}}.task input{{accent-color:var(--accent)}}footer{{max-width:1100px;margin:35px auto;padding:0 22px 30px;color:var(--muted);font-size:12px}}
[hidden]{{display:none!important}}@media(max-width:650px){{.header-inner{{padding:13px 16px}}main{{padding:0 14px}}.day-meta{{display:none}}.day-details{{padding-left:18px;grid-template-columns:1fr}}.trip-dates{{display:none}}}}
@media print{{header{{position:static}}.filters,.panel{{display:none}}.day-details{{display:grid!important}}.day-toggle{{padding:9px}}body{{background:white;color:#111}}.day-card{{break-inside:avoid;border-color:#ccc}}}}
</style></head>
<body>
<header><div class="header-inner"><div class="brand">{title}<span> / TRIP</span></div><div class="trip-dates">{dates}</div><input id="search" type="search" placeholder="Search days, places, tags…" aria-label="Search itinerary"></div></header>
<main><section class="intro"><h1>{title}</h1><div class="sub">{dates} · {_e(len(days))} days</div></section>
<nav class="filters" aria-label="Filter days">{tag_buttons}</nav>
<section class="day-list" id="days" aria-label="Daily itinerary">{''.join(day_cards) or '<p>No days in this trip yet.</p>'}</section>
<section class="panel"><h2>Important tasks</h2>{task_items or '<p class="sub">No tasks.</p>'}</section></main>
<footer>Generated from canonical trip data · Engine {_e(context.get("engine_version", ""))}</footer>
<script id="trip-data" type="application/json">{payload}</script>
<script>
(()=>{{const cfg=JSON.parse(document.getElementById('trip-data').textContent);const key='trip:'+cfg.trip_id+':tasks';
const cards=[...document.querySelectorAll('.day-card')];const search=document.getElementById('search');
document.querySelectorAll('.day-toggle').forEach(btn=>btn.addEventListener('click',()=>{{const panel=btn.nextElementSibling;const open=btn.getAttribute('aria-expanded')==='true';btn.setAttribute('aria-expanded',String(!open));panel.hidden=open;}}));
function apply(){{const q=search.value.trim().toLowerCase();const tag=document.querySelector('.filter.active')?.dataset.tag||'all';cards.forEach(card=>{{const matchText=card.dataset.search.includes(q);const matchTag=tag==='all'||card.dataset.tags.split(' ').includes(tag);card.hidden=!(matchText&&matchTag);}});}}
search.addEventListener('input',apply);document.querySelectorAll('.filter').forEach(btn=>btn.addEventListener('click',()=>{{document.querySelectorAll('.filter').forEach(b=>b.classList.toggle('active',b===btn));apply();}}));
let saved={{}};try{{saved=JSON.parse(localStorage.getItem(key)||'{{}}')}}catch(e){{}}document.querySelectorAll('[data-task-id]').forEach(input=>{{input.checked=!!saved[input.dataset.taskId];input.addEventListener('change',()=>{{saved[input.dataset.taskId]=input.checked;try{{localStorage.setItem(key,JSON.stringify(saved));}}catch(e){{}}}});}});
}})();
</script></body></html>"""


