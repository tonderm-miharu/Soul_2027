"""Build an offline itinerary and its print companion (Python 3.10+)."""

import argparse
import base64
import hashlib
import json
import re
import struct
import sys
import zlib
from datetime import date
from html import escape as h
from pathlib import Path
from string import Template
from urllib.parse import urlsplit

from itinerary_data import normalize_trip

BASE = Path(__file__).resolve().parent
PALETTE = ('#824121', '#206456', '#49477d', '#315780', '#803744')
WEEKDAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
ICON_SIZES = (180, 192, 512)
PNG_MAGIC = b'\x89PNG\r\n\x1a\n'


def text(obj, key, where, required=False):
    value = obj.get(key, '')
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f'{where}.{key}: expected non-empty text' if required else f'{where}.{key}: expected text')
    return value.strip()


def items(obj, key, where, kind=dict):
    value = obj.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, kind) for item in value):
        expected = 'objects' if kind is dict else 'text entries'
        raise ValueError(f'{where}.{key}: expected a list of {expected}')
    return value


def color(obj, key, default, where):
    value = text(obj, key, where) if key in obj else default
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value, flags=re.ASCII):
        raise ValueError(f'{where}.{key}: expected a hex colour such as #a3263f')
    return value.lower()


def luminance(value):
    rgb = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return sum(x * weight for x, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def format_date(value):
    return f'{short_date(value)} {value.year}'


def short_date(value):
    return f'{value.day} {MONTHS[value.month - 1]}'


def date_range(first, last):
    if first == last:
        return format_date(first)
    start = short_date(first) if first.year == last.year else format_date(first)
    return f'{start} – {format_date(last)}'


def link_list(links, where):
    rows = []
    for ix, link in enumerate(links, 1):
        loc = f'{where}.links[{ix}]'
        label = text(link, 'label', loc, required=True)
        url = text(link, 'url', loc, required=True)
        parsed = urlsplit(url)
        if (parsed.scheme not in ('https', 'http') or not parsed.hostname or parsed.username is not None
                or re.search(r'[\s\x00-\x1f\x7f\\]', url)):
            raise ValueError(f'{loc}.url: use a full public https:// or http:// URL')
        rows.append(f'<li><a href="{h(url)}">{h(label)}</a></li>')
    return '<ul class="link-list">' + ''.join(rows) + '</ul>' if rows else ''


def day_card(day, when, number, where):
    subtitle = text(day, 'subtitle', where)
    schedule = []
    for ix, entry in enumerate(items(day, 'schedule', where), 1):
        loc = f'{where}.schedule[{ix}]'
        time = h(text(entry, 'time', loc)) or '—'
        task = h(text(entry, 'text', loc, required=True))
        schedule.append(f'<li><span class="time">{time}</span><span>{task}</span></li>')
    notes = ''.join(f'<li>{h(note.strip())}</li>' for note in items(day, 'notes', where, str) if note.strip())
    hotel = text(day, 'hotel', where)
    links = link_list(items(day, 'links', where), where)
    sections = []
    if schedule:
        sections.append(f'<section><h4>Schedule</h4><ol class="timeline">{"".join(schedule)}</ol></section>')
    if hotel:
        sections.append(f'<section><h4>Accommodation</h4><p>{h(hotel)}</p></section>')
    if notes:
        sections.append(f'<section><h4>Notes</h4><ul class="notes">{notes}</ul></section>')
    if links:
        sections.append(f'<section><h4>Links</h4>{links}</section>')
    body = f'<div class="day-body">{"".join(sections)}</div>' if sections else ''
    title = h(text(day, 'title', where, required=True))
    extra = f'<p class="day-subtitle">{h(subtitle)}</p>' if subtitle else ''
    return f'''<article class="day-card" id="den-{number}">
        <header class="day-header">
            <time class="day-date" datetime="{when.isoformat()}"><strong>{short_date(when)}</strong><small>{WEEKDAYS[when.weekday()]}</small></time>
            <div><h3>{title}</h3>{extra}</div>
        </header>{body}
    </article>'''


def render(trip, template, styles, cover_icon, icon_version):
    title = text(trip, 'title', 'trip', required=True)
    short_name = text(trip, 'short_name', 'trip') or title
    subtitle = text(trip, 'subtitle', 'trip')
    accent = color(trip, 'accent', '#a3263f', 'trip')
    if (luminance('#fffdf9') + 0.05) / (luminance(accent) + 0.05) < 4.5:
        raise ValueError('trip.accent: choose a darker colour for readable text on the light background')
    highlights = ''.join(f'<li>{h(item.strip())}</li>' for item in items(trip, 'highlights', 'trip', str) if item.strip())
    toc, chapters, dates = [], [], []
    for ci, chapter in enumerate(items(trip, 'chapters', 'trip'), 1):
        where = f'trip.chapters[{ci}]'
        chapter_title = h(text(chapter, 'title', where, required=True))
        intro = text(chapter, 'intro', where)
        intro_html = f'<p class="chapter-intro">{h(intro)}</p>' if intro else ''
        chapter_color = color(chapter, 'color', PALETTE[(ci - 1) % len(PALETTE)], where)
        chapter_ink = '#fff' if luminance(chapter_color) <= 0.179 else '#000'
        cards, day_links, chapter_dates = [], [], []
        for di, day in enumerate(items(chapter, 'days', where), 1):
            loc = f'{where}.days[{di}]'
            raw_date = text(day, 'date', loc, required=True)
            try:
                when = date.fromisoformat(raw_date)
                if when.isoformat() != raw_date:
                    raise ValueError()
            except ValueError:
                raise ValueError(f'{loc}.date: expected a valid date in YYYY-MM-DD format') from None
            if dates and when <= dates[-1]:
                raise ValueError(f'{loc}.date: days must be in chronological order, without duplicate dates')
            dates.append(when)
            chapter_dates.append(when)
            number = len(dates)
            day_title = h(text(day, 'title', loc, required=True))
            cards.append(day_card(day, when, number, loc))
            day_links.append(f'<li><a href="#den-{number}"><small>{short_date(when)}</small> {day_title}</a></li>')
        if not chapter_dates:
            raise ValueError(f'{where}.days: each stage must have at least one day')
        span = date_range(chapter_dates[0], chapter_dates[-1])
        toc.append(f'<li><a href="#kapitola-{ci}"><span>{chapter_title}</span><small>{span}</small></a><ul class="toc-days">{"".join(day_links)}</ul></li>')
        chapters.append(f'''<section class="chapter" id="kapitola-{ci}">
        <header class="chapter-header" style="--chapter:{chapter_color};--chapter-ink:{chapter_ink}">
            <p class="eyebrow">Stage {ci:02}</p><h2>{chapter_title}</h2><p>{span}</p>
        </header>
        <div class="chapter-content">{intro_html}{''.join(cards)}</div>
    </section>''')
    features = []
    for ix, feature in enumerate(items(trip, 'features', 'trip'), 1):
        where = f'trip.features[{ix}]'
        heading = h(text(feature, 'title', where, required=True))
        paragraphs = ''.join(f'<p>{h(p.strip())}</p>' for p in items(feature, 'paragraphs', where, str) if p.strip())
        features.append(f'<article class="feature"><h3>{heading}</h3>{paragraphs}</article>')
    links = link_list(items(trip, 'links', 'trip'), 'trip')
    features_html = links_html = ''
    if features:
        toc.append('<li><a href="#tipy">Travel tips</a></li>')
        features_html = f'<section class="supplement" id="tipy"><h2>Travel tips</h2>{"".join(features)}</section>'
    if links:
        toc.append('<li><a href="#odkazy">Useful links</a></li>')
        links_html = f'<section class="supplement" id="odkazy"><h2>Useful links</h2>{links}</section>'
    if dates:
        cover_meta = f'<p class="cover-meta"><span>{date_range(dates[0], dates[-1])}</span><strong>Days planned: {len(dates)}</strong></p>'
    else:
        cover_meta = '<p class="cover-meta">The itinerary is in preparation.</p>'
    html = template.substitute(
        title=h(title), short_name=h(short_name), accent=accent, icon_version=icon_version, cover_icon=cover_icon,
        styles=f'{styles}\n:root {{ --accent: {accent}; }}',
        subtitle=f'<p class="cover-subtitle">{h(subtitle)}</p>' if subtitle else '',
        cover_meta=cover_meta,
        highlights=f'<ul class="highlights">{highlights}</ul>' if highlights else '',
        toc=f'<ol class="toc-list">{"".join(toc)}</ol>' if toc else '<p>No stages yet.</p>',
        chapters='\n'.join(chapters), features=features_html, links=links_html,
    )
    return html


def png_chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def default_icon(size, accent):
    """Draw a trail mark: overlapping mountain contours and a small sun."""
    bg = tuple(int(accent[i:i + 2], 16) for i in (1, 3, 5))
    segments = [(29, 66, 44, 43), (44, 43, 53, 56), (49, 62, 62, 45), (62, 45, 74, 66), (31, 73, 72, 73)]
    lines = [(a, b, c - a, d - b, (c - a) ** 2 + (d - b) ** 2) for a, b, c, d in segments]
    rows = bytearray()
    edge = 100 / size
    for y in range(size):
        rows.append(0)  # PNG row filter: none
        for x in range(size):
            xx, yy = (x + 0.5) * edge, (y + 0.5) * edge
            distance = ((xx - 66) ** 2 + (yy - 31) ** 2) ** 0.5 - 4 if 60 < xx < 72 and 25 < yy < 37 else 99
            if 24 < xx < 79 and 38 < yy < 78:
                for a, b, dx, dy, length in lines:
                    t = min(1, max(0, ((xx - a) * dx + (yy - b) * dy) / length))
                    distance = min(distance, ((xx - a - t * dx) ** 2 + (yy - b - t * dy) ** 2) ** 0.5 - 1.8)
            opacity = min(1, max(0, 0.5 - distance / edge))
            rows.extend(round(c + (255 - c) * opacity) for c in bg)
    data = struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)
    return PNG_MAGIC + png_chunk(b'IHDR', data) + png_chunk(b'IDAT', zlib.compress(rows, 9)) + png_chunk(b'IEND', b'')


def load_icons(accent):
    icons = {}
    for size in ICON_SIZES:
        name = f'icon-{size}.png'
        custom = BASE / 'icons' / name
        if custom.is_file():
            data = custom.read_bytes()
            header = PNG_MAGIC + struct.pack('>I4sII', 13, b'IHDR', size, size)
            if not data.startswith(header):
                raise ValueError(f'icons/{name}: expected a PNG file measuring {size} × {size}')
        else:
            data = default_icon(size, accent)
        icons[name] = data
    return icons


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def build(demo=False):
    source = BASE / ('trip.example.json' if demo else 'trip.json')
    target = BASE / ('preview' if demo else 'docs')
    trip = json.loads(source.read_text(encoding='utf-8-sig'))
    if not isinstance(trip, dict):
        raise ValueError(f'{source.name}: expected a JSON object at the top level')
    data = normalize_trip(trip)
    accent = color(trip, 'accent', '#a3263f', 'trip')
    icons = load_icons(accent)
    icon_version = hashlib.sha256(b''.join(icons.values())).hexdigest()[:12]
    def read(name):
        return (BASE / name).read_text(encoding='utf-8')

    sw_template = read('sw-template.js')
    cover_icon = 'data:image/png;base64,' + base64.b64encode(icons['icon-192.png']).decode('ascii')
    # Escape '<' so a text value cannot close the JSON script element.
    embedded = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    itinerary = Template(read('itinerary-template.html')).substitute(
        title=h(data['title']), short_name=h(data['short_name']), icon_version=icon_version,
        logo=cover_icon, styles=read('fonts/fonts.css') + '\n' + read('itinerary.css'),
        data=embedded, script=read('itinerary.js'),
    )
    print_trip = {**trip, 'chapters': [
        {**phase, 'days': [{**day, 'hotel': day['hotel']['name'] if day['hotel'] else ''} for day in phase['days']]}
        for phase in data['chapters']
    ]}
    guide = render(print_trip, Template(read('guide-template.html')), read('guide.css'), cover_icon, icon_version)
    manifest = {
        'id': './', 'name': data['title'], 'short_name': data['short_name'], 'lang': 'en-GB',
        'start_url': './itinerar.html', 'scope': './', 'display': 'standalone',
        'background_color': '#0a0a0a', 'theme_color': '#0a0a0a',
        'icons': [{'src': f'./icon-{size}.png?v={icon_version}', 'sizes': f'{size}x{size}', 'type': 'image/png'}
                  for size in (192, 512)],
    }
    index = ('<!doctype html><html lang="en-GB"><meta charset="utf-8">'
             '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
             '<meta http-equiv="refresh" content="0;url=./itinerar.html">'
             f'<title>{h(data["title"])}</title><a href="./itinerar.html">Open itinerary</a></html>\n')
    files = {'index.html': index.encode(), 'itinerar.html': itinerary.encode(), 'pruvodce.html': guide.encode(),
             'manifest.webmanifest': json_text(manifest).encode(), **icons}
    fonts = BASE / 'fonts'
    font_paths = sorted(fonts.glob('*.woff2'))
    for path in font_paths + sorted(fonts.glob('*-OFL.txt')):
        files[f'fonts/{path.name}'] = path.read_bytes()
    paths = ['./index.html', './itinerar.html', './pruvodce.html', './manifest.webmanifest',
             *(f'./{name}?v={icon_version}' for name in icons),
             *(f'./fonts/{path.name}' for path in font_paths)]
    version = hashlib.sha256(b'\0'.join(files.values()) + sw_template.encode()).hexdigest()[:16]
    files['sw.js'] = sw_template.replace('__VERSION__', version).replace('__ASSETS__', json.dumps(paths)).encode()
    files['.nojekyll'] = b''
    target.mkdir(exist_ok=True)
    for name, data in files.items():
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f'Built: {target.name}/itinerar.html (print guide: {target.name}/pruvodce.html)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo', action='store_true', help='build trip.example.json into preview/ without touching docs/')
    args = parser.parse_args()
    try:
        build(args.demo)
    except (ValueError, OSError) as error:
        print(f'Build failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
