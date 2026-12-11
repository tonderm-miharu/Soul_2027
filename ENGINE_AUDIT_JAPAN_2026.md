# Japan 2026 Reference Design System — Audit Draft

**Status:** Audit draft; not approved as Engine 1.0  
**Reference:** `tonderm-miharu/japan2026`, branch `main`  
**Dashboard:** `itinerar.html` (4,961 lines at audit time)  
**Print guide:** `japan-travel-guide.html`

## Product contract

Each trip project contains a versioned local copy of one common engine. Routine itinerary editing changes trip data only. Dashboard and printable guide are generated from the same validated data. Generated HTML is output, never the editing surface.

## Verified dashboard facts

### Document and runtime
- HTML language is `cs`; responsive viewport is configured.
- Dashboard, styles, data and application logic are embedded in one HTML document in the reference.
- PWA metadata is trip-specific; service worker registers as `./sw.js`.
- Print mode expands all day cards before printing and restores the interactive state afterwards.

### Typography
- Body: Inter, system-ui, sans-serif; line-height 1.5; antialiased rendering.
- Inter weights requested: 300, 400, 500, 600, 700.
- Orbitron weight 700; Electrolize regular; Oxanium weights 400 and 600.
- DSEG7 Classic Bold loaded from jsDelivr package `dseg@0.46.0`.
- DSEG7 is used for digital timezone clocks; Electrolize for their labels.
- The reference currently loads several font families remotely. Future local copies must pin exact files/versions and pass screenshot comparison before replacing remote URLs. Family names alone do not guarantee identical typography.

### Core design tokens (`:root`)
| Token | Reference value |
|---|---|
| `--bg` | `#0a0a0a` |
| `--bg-card` | `#141414` |
| `--bg-hover` | `#1a1a1a` |
| `--text` | `#f5f5f5` |
| `--text-dim` | `#b8b8b8` |
| `--text-muted` | `#8a8a8a` |
| `--accent` | `#60a5fa` |
| `--accent-bright` | `#93c5fd` |
| `--red` | `#f87171` |
| `--orange` | `#fbbf24` |
| `--green` | `#34d399` |
| `--purple` | `#a78bfa` |
| `--pink` | `#f472b6` |
| `--cyan` | `#22d3ee` |
| `--border` | `#2a2a2a` |
| `--radius` | `12px` |
| `--radius-sm` | `8px` |

### Responsive rules confirmed
- Desktop progress-strip rules begin at min-width 901px.
- Tablet/mobile progress-strip override at max-width 900px.
- A separate max-width 700px breakpoint exists.
- These are confirmed examples, not yet a complete breakpoint inventory.

### Behavior verified in source
- Sticky header and horizontally scrollable progress strip.
- Progress strip uses phase labels, day blocks and phase-specific colors.
- Calendar is generated from day/date data; clicking a date navigates to and expands its day.
- Filters and search use a shared filtering function.
- Weather uses local storage and a refresh path; initialization calls `refreshWeatherIfStale()`; failures retain climate averages.
- Timezone clocks use Intl with explicit `Asia/Tokyo` and `Europe/Prague` zones in the Japan reference.
- Countdown, progress strip, task rendering, day rendering, news initialization and timezone refresh initialize on page load.
- Print mode expands all `.day-card` and `.day-body` elements.

### Weather architecture
- Reference contains a `WEATHER` data structure and `getWeatherForDay()` / `updateAllWeather()` functions.
- Climate averages are the baseline; live forecast is an enhancement for the near term (16-day window) and cached locally.
- Weather SVGs and weather-code mapping are presentation components and must not be recreated ad hoc.
- Exact climate table, complete code mapping, rendering and cache semantics remain to be transcribed before extraction.

## Printable guide — verified facts
- Separate output: `japan-travel-guide.html`.
- Dedicated editorial layout, distinct from dashboard screen layout.
- Explicit A4 page setup (`@page`) and print-specific CSS.
- Has a cover section and day-level content sections.
- No `@font-face` declaration was found in the guide's inline CSS at the inspected source; actual inherited/system font rules still require inspection.
- Guide remains a first-class generated output from the same trip data.

## Engine invariants
1. Trip content does not contain layout/style implementation.
2. Dashboard and guide are generated from the same validated data.
3. No manual edits to generated HTML.
4. Engine version is explicit in every trip project.
5. Font and icon files are pinned and checksummed.
6. Weather has a static climate fallback; live API is optional enhancement.
7. Offline mode must not depend on Google Fonts or other remote assets.
8. Responsive, functional, visual-regression, print and offline tests are release gates.
9. Engine updates are explicit, controlled migrations.
10. No Engine 1.0 release until reference screenshots and behavior are captured and approved.

## Outstanding audit work
- Inventory DOM/components: header, desktop sidebar, mobile nav, day card, timeline event types, hotel, POI, tasks, modal families, search and filters.
- Extract complete SVG icon inventory and weather-code mappings.
- Transcribe climate data and forecast/cache/fallback semantics.
- Inventory every CSS breakpoint and critical layout dimension.
- Verify font files, licenses, exact versions and checksums; bundle locally.
- Inspect full guide typography, page-break rules, page size, cover and day/chapter structures.
- Inventory PWA manifest and service-worker precache/update behavior.
- Capture approved visual baselines: desktop, tablet, mobile and print-to-PDF.
- Build a neutral sample trip fixture independent of Japan-specific content.
- Define JSON Schema and data migration rules.
- Add browser automation (Playwright or equivalent) for functional and screenshot regression tests.

## Evidence boundary

This is an evidence-based audit draft, not a claim that the full reference has been reverse-engineered. Only the facts explicitly marked verified above are confirmed. Outstanding items must not be represented as implemented or approved.


## 7. Additional component inventory — source inspection

### Dashboard header and navigation
The reference header includes:
- Sticky header wrapper and horizontal progress strip.
- Japan mark/logo and trip title.
- Countdown.
- Search controls (desktop and mobile variants).
- Timezone clocks (desktop sidebar and mobile header variants).
- Filters for Home Office, rental car, bike, onsen and meeting days.
- Actions/views for Tasks, Hotels, Links, Calendar, Contacts, Transport, Weather, Summary and PDF/print.
- Mobile dropdown menu with News and secondary navigation items.
The progress strip is phase-aware and uses per-phase colors; phase names and color mapping must become trip data/theme tokens rather than remain Japan-specific constants.

### Dashboard content regions
The HTML source confirms a main content region with a desktop sidebar. The sidebar contains timezone display and trip-specific reference content. Day cards are rendered from a JavaScript data array; each day has a date, region, POIs and timeline content. Forecast location is currently derived from the first POI's coordinates. The engine data model must make the forecast location explicit or define a deterministic location-selection rule, rather than relying on POI ordering.

### Modal and secondary views
The navigation exposes distinct secondary views for:
- Calendar
- Tasks
- Hotels
- Contacts
- Transport
- Weather
- Summary/overview
- Links
- News
These must be treated as reusable engine modules. Their visibility and content should be driven by trip data and feature configuration, not hardcoded Japan-specific markup/content.

### Weather source details — confirmed
- Icon set: sun, partly cloudy, cloudy, rain, snow, storm, fog and flight.
- Seasonal baseline data is stored in `WEATHER_DEFAULTS`, keyed by region and month.
- Live cache key in Japan reference: `japan2026_weather`; freshness window: 24 hours.
- Forecast horizon: 16 days.
- Forecast endpoint: Open-Meteo forecast API; daily fields include weather code, max/min temperature, precipitation probability, max wind speed and mean relative humidity.
- WMO weather codes are explicitly mapped to SVG icon and English description, including clear/cloudy/fog/drizzle/rain/snow/showers/thunderstorm codes.
- When no valid fresh live cache exists, `getWeatherForDay()` returns the region/month seasonal default; unknown region/month falls back to Tokyo October.
- Forecast requests are grouped by unique coordinates taken from the first POI of each day; timezone is Asia/Tokyo.
- This is the actual Japan 2026 behavior. It differs from the later Seoul implementation's historical 1991–2020 archive approach. Master Template must preserve the Japan behavior unless a deliberate, documented engine-version change is approved.

### Print guide typography and page design — confirmed
- Guide language is English (`lang="en"`), unlike the dashboard's Czech (`lang="cs"`).
- Guide imports Inter (300–700), Playfair Display (regular/medium/semibold and italic regular), Noto Serif JP (400/500/600) and JetBrains Mono (400/500).
- Body: Inter, 9pt, line-height 1.5.
- Japanese title/kanji elements use Noto Serif JP; editorial titles and selected headings use Playfair Display; code/technical details use JetBrains Mono where specified.
- A4 page with 10 mm page margins.
- Editorial palette includes `--aka: #c41e3a`, `--kuro: #1a1a1a`, `--shiro: #ffffff`, `--hai: #f5f5f5`, `--border: #e0e0e0`, plus region colors.
- Guide has a toner-friendly cover, table of contents, trip overview, feature articles, region/day sections, practical transport reference and back cover.
- The guide contains trip-specific editorial content and page references; these cannot simply be copied as static markup. The future guide generator needs reusable templates and generated TOC/page references or a carefully specified alternative.

## 8. Architecture decisions implied by the reference

1. Keep dashboard and printable guide as separate presentation targets, but render both from one normalized trip data model.
2. Keep the visual design system separate from trip-specific content such as phase names, phase colors, title, dates, time zones, links and feature articles.
3. Weather baseline is a region/month table with explicit trip-defined regions; forecast remains optional enhancement. Do not silently substitute Seoul's historical archive implementation for the Japan reference.
4. Location for forecast must be an explicit day-level field or a documented selection rule; do not make it depend on incidental POI array order.
5. The guide requires its own editorial schema for feature articles, culture notes, practical reference tables and chapter intros, in addition to day-by-day itinerary data.
6. Locale and timezone must be trip configuration, not hardcoded values (`cs`, `en`, Prague and Tokyo are Japan-specific defaults, not global assumptions).

## 9. Remaining audit gaps — still not approved
- Full CSS breakpoint inventory and component dimensions.
- Full DOM and class inventory for day cards, timeline event variants, hotel cards, POIs, notes, tasks, tags, maps and all modal contents.
- Full JavaScript event/action inventory and state transitions for every secondary view.
- Exact weather CSS styles and all climate values, including validation of regional coverage.
- Exact SVG icon inventory beyond weather and the header/filter examples.
- PWA manifest metadata, icon asset provenance, service worker cache behavior and update lifecycle need to be adapted from source assets and tested in a browser.
- Full print guide component inventory and all page-break rules; page numbering and TOC references must be data-driven.
- Font asset licensing, pinning and local hosting; no local replacement until visual equivalence is proven.
- Browser-based baseline screenshots and print-to-PDF comparisons.
