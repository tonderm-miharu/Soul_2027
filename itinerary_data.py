"""Validate and normalize the data shared by the itinerary and print guide."""

import re
from datetime import date
from hashlib import sha256
from urllib.parse import urlsplit

# Phase colours in the order of the original dashboard, including transit.
PHASE_COLORS = ('#f59e0b', '#8b5cf6', '#06b6d4', '#ec4899', '#ef4444', '#3b82f6', '#10b981', '#34d399')
TAGS = ('ho', 'car', 'bike', 'onsen', 'meet', 'flight')


def text(obj, key, where, required=False):
    value = obj.get(key, '')
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f'{where}.{key}: expected {"non-empty " if required else ""}text')
    return value.strip()


def items(obj, key, where, kind=dict):
    value = obj.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, kind) for item in value):
        expected = 'objects' if kind is dict else 'text entries'
        raise ValueError(f'{where}.{key}: expected a list of {expected}')
    return value


def color(obj, key, default, where):
    value = text(obj, key, where) if key in obj else default
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise ValueError(f'{where}.{key}: expected a hex colour such as #a3263f')
    return value.lower()


def iso_date(obj, key, where, required=False):
    value = text(obj, key, where, required)
    if value:
        try:
            if date.fromisoformat(value).isoformat() == value:
                return value
        except ValueError:
            pass
        raise ValueError(f'{where}.{key}: expected a valid date in YYYY-MM-DD format')
    return ''


def url(obj, where, required=False):
    value = text(obj, 'url', where, required)
    if value:
        parsed = urlsplit(value)
        if (parsed.scheme not in ('https', 'http') or not parsed.hostname or parsed.username is not None
                or re.search(r'[\s\x00-\x1f\x7f\\]', value)):
            raise ValueError(f'{where}.url: use a full public https:// or http:// URL')
    return value


def coordinates(obj, where):
    value = obj.get('coords')
    if value is not None and (not isinstance(value, list) or len(value) != 2 or
                              any(type(n) not in (int, float) or not -limit <= n <= limit
                                  for n, limit in zip(value, (90, 180)))):
        raise ValueError(f'{where}.coords: expected [latitude, longitude]')
    return value


def choice(obj, key, where, allowed, default=''):
    value = text(obj, key, where) or default
    if value and value not in allowed:
        raise ValueError(f'{where}.{key}: allowed values: {", ".join(allowed)}')
    return value


def entries(obj, key, where):
    return [(entry, f'{where}.{key}[{index}]') for index, entry in enumerate(items(obj, key, where), 1)]


def links(obj, where):
    return [{'label': text(row, 'label', at, True), 'url': url(row, at, True),
             'description': text(row, 'description', at)} for row, at in entries(obj, 'links', where)]


def tasks(obj, where, daily=False):
    rows = []
    used = set()
    for index, raw in enumerate(items(obj, 'tasks', where, (dict, str) if daily else dict), 1):
        at = f'{where}.tasks[{index}]'
        row = {'text': raw} if isinstance(raw, str) else raw
        title = text(row, 'text', at, True)
        key = text(row, 'id', at) or sha256(title.encode()).hexdigest()[:16]
        if key in ('__proto__', 'constructor', 'prototype') or key in used:
            raise ValueError(f'{at}.id: IDs must be unique and cannot be reserved names')
        used.add(key)
        rows.append({'id': key, 'text': title, 'date': iso_date(row, 'date', at),
                     'priority': choice(row, 'priority', at, ('high', 'med'), 'med')})
    return rows


def hotel(row, where):
    raw = row.get('hotel')
    if isinstance(raw, str):
        raw = {'name':raw} if raw.strip() else None
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError(f'{where}.hotel: expected a hotel name or an object')
    at = f'{where}.hotel'
    return {**{k: text(raw, k, at, k == 'name') for k in ('name', 'price', 'note', 'provider', 'meals')},
            'payment': choice(raw, 'payment', at, ('paid', 'on-site')), 'cancel': iso_date(raw, 'cancel', at), 'url': url(raw, at)}


def normalize_trip(raw):
    where = 'trip'
    title = text(raw, 'title', where, True)
    weather = raw.get('weather', False)
    if not isinstance(weather, bool):
        raise ValueError('trip.weather: expected true or false')
    clocks = [{'label': text(row, 'label', at, True), 'time_zone': text(row, 'time_zone', at, True)}
              for row, at in entries(raw, 'clocks', where)]
    # Python on Windows may not have IANA timezone data. Syntax check here;
    # Intl in the browser handles the actual conversion and rejects unknown zones.
    if len(clocks) > 2 or any(not re.fullmatch(r'(?:UTC|[a-zA-Z_+-]+(?:/[a-zA-Z0-9_+\-]+)+)', clock['time_zone']) for clock in clocks):
        raise ValueError('trip.clocks: set up to two clocks with time zones such as Europe/Prague or UTC')
    phases, prev, number = [], '', 0
    for index, (chapter, loc) in enumerate(entries(raw, 'chapters', where)):
        phase = {**{k: text(chapter, k, loc, k == 'title') for k in ('title', 'label', 'intro')},
                 'color': color(chapter, 'color', PHASE_COLORS[index] if index < len(PHASE_COLORS) else '#aab1bc', loc), 'days': []}
        for day, at in entries(chapter, 'days', loc):
            dt = iso_date(day, 'date', at, True)
            if dt <= prev:
                raise ValueError(f'{at}.date: days must be in chronological order, without duplicate dates')
            number, prev = number + 1, dt
            tags = items(day, 'tags', at, str)
            if any(tag not in TAGS for tag in tags):
                raise ValueError(f'{at}.tags: allowed values: {", ".join(TAGS)}')
            schedule = [{**{k: text(row, k, pos, k == 'text') for k in ('time', 'text', 'note')},
                         'type':choice(row, 'type', pos, ('transport', 'food', 'sight', 'work'))}
                        for row, pos in entries(day, 'schedule', at)]
            places = [{'name': text(row, 'name', pos, True), 'url': url(row, pos), 'coords': coordinates(row, pos)}
                      for row, pos in entries(day, 'places', at)]
            phase['days'].append({**{k: text(day, k, at, k == 'title') for k in ('title', 'subtitle', 'location')},
                                  'date':dt, 'number':number, 'tags':list(dict.fromkeys(tags)), 'schedule':schedule,
                                  'places':places, 'hotel':hotel(day, at), 'notes':items(day, 'notes', at, str),
                                  'links':links(day, at), 'tasks':tasks(day, at, True), 'coords':coordinates(day, at)})
        if not phase['days']:
            raise ValueError(f'{loc}.days: each stage must have at least one day')
        phases.append(phase)
    transport = [{**{k: text(row, k, at, k == 'route') for k in ('route', 'time', 'type')},
                  'date':iso_date(row, 'date', at, True), 'url':url(row, at)} for row, at in entries(raw, 'transport', where)]
    contacts = [{'name':text(row, 'name', at, True), 'detail':text(row, 'detail', at), 'url':url(row, at)}
                for row, at in entries(raw, 'contacts', where)]
    return {'id':text(raw, 'id', where) or title, 'title':title, 'short_name':text(raw, 'short_name', where) or title,
            'chapters':phases, 'tasks':tasks(raw, where), 'links':links(raw, where), 'contacts':contacts,
            'transport':sorted(transport, key=lambda row: row['date']), 'clocks':clocks, 'weather':weather}
