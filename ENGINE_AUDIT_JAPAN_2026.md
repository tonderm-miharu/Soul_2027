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


## 10. Detailed responsive, interaction and PWA inventory

### Dashboard breakpoints found in source
The dashboard contains these media-query ranges (the list below is a source inventory, not a claim that every rule has been visually regression-tested):
- `min-width: 901px`
- `max-width: 900px`
- `min-width: 600px`
- `max-width: 600px`
- `max-width: 700px`
- `min-width: 601px and max-width: 900px`
- `max-width: 500px`
- `max-width: 400px`
- `print`

The most important layout transition is at 900/901px: desktop sidebar and full view navigation give way to a compact mobile/tablet header, hidden sidebar, reduced filter set and dropdown navigation. Additional 700/600/500/400px rules fine-tune compact controls and layout. The 601–900px tablet range has its own explicit rule. Exact CSS declarations remain in the reference source and should be carried over as component-level styles rather than simplified into a generic breakpoint system without screenshot comparison.

### JavaScript function inventory
Source declarations include:
- Date/task/weather: `getToday`, `dayToDate`, `readWeatherCache`, `getWeatherForDay`, `updateAllWeather`, `refreshWeatherIfStale`.
- Day rendering and content formatting: `getDayBoxStyle`, `getTagIcon`, `formatHotelNote`, `parseTextWithIcons`, `getDotClass`, `getHoClass`, `renderDays`.
- Maps/providers/news: `openMaps`, `openProviderApp`, `getProviderBadge`, `categorizeNews`, `timeAgo`, `fetchNews`, `renderNewsSidebar`, `renderNewsModal`, `updateNewsBadge`, `initNews`, `openNewsModal`, `closeNewsModal`.
- Secondary views: `renderTasks`, `renderHotels`, `renderContacts`, `renderTransport`, `renderCalendar`.
- Navigation/state: `handleSearch`, `setupSearchClear`, `applyFilters`, `updateCountdown`, `renderProgressStrip`, `scrollToToday`, `updateTimezone`.
- Print: `printItinerary`.

### Interaction and persistence inventory
- Click, input, beforeprint and afterprint event listeners are used throughout the page.
- Search exists in desktop and mobile header controls; the values are synchronized.
- Filters and search share `applyFilters()`.
- Progress-strip day blocks navigate to and expand the matching day card.
- Calendar cells navigate to the corresponding day and close the calendar modal.
- View buttons open Hotels, Contacts and Transport; action buttons trigger Weather refresh and open the printable guide.
- Modal overlays close on outside click; explicit close buttons are supported. The source also has a mobile content-tap close behavior with exceptions for links, buttons, inputs, task rows and calendar days.
- Task completion state is stored in localStorage under `japan2026_tasks` and `japan2026_daytasks`.
- Weather cache is stored separately under `japan2026_weather`.
- Countdown uses a rolling digit animation; timezone clocks are updated every second using Intl time zones Asia/Tokyo and Europe/Prague.
- Startup renders progress strip, tasks and days, initializes news, countdown and weather refresh, then scrolls to the current day when within trip dates.
- Print-related beforeprint/afterprint handlers temporarily expand all day cards and restore the interactive state afterwards.

### PWA metadata and offline behavior
- Dashboard links `manifest.json`, `icon.svg`, `icon-180.png`; manifest includes SVG, 192px and 512px icons.
- Manifest: standalone display, start URL `./itinerar.html`, trip-specific name/description, dark theme/background colors.
- Service worker cache name in inspected source: `japan2026-v8`.
- Cached assets include dashboard, printable guide, luggage-forwarding page, manifest, icons and remote font stylesheets/font file.
- Install caches each asset independently with `Promise.all`; an individual asset failure is logged and does not reject the entire install.
- Activate deletes older caches and claims clients; install calls `skipWaiting()`.
- Fetch strategy is network-first with cache fallback. Successful GET responses are cached. Open-Meteo and rss2json live API requests are network-only, so offline cached responses are not mistaken for fresh data. Google Maps requests are excluded. Navigation fallback serves the cached dashboard.
- Service worker registration failure is silently ignored by the page.
- This is source-level verification only; browser install/update/offline behavior still needs practical testing on desktop and iOS.

## 11. Guide component inventory and data coupling

The inspected `japan-travel-guide.html` has the following major component families:
- Cover: Japanese title, subtitle, dates, trip-day count, feature labels, hanko/corner ornaments.
- Table of contents: grouped sections and page references.
- Dark overview page: phase timeline and trip statistics.
- Feature pages: category, title, subtitle, hero, quote, body and attribution.
- Region pages: region title, kanji, dates, intro and content.
- Day cards: date/day header, timeline, hotel and notes.
- Culture callouts and hotel spotlights.
- Reference pages/tables and back cover.

The guide contains only a print media query plus A4 page settings; it does not have a separate responsive-screen layout system comparable to the dashboard. Page-break declarations include page-break-after for major editorial pages, avoid-break rules for headings/cards/callouts and print-specific break-inside protection for day cards, feature boxes, culture boxes and hotel spotlights.

**Important architecture finding:** the inspected guide is a separately authored HTML document containing its own editorial structure and trip-specific content. The dashboard separately contains trip-specific JavaScript arrays and static secondary-view markup. The current reference is therefore a visual/behavioral gold standard, but it is not yet a unified data-driven application. Master Template 1.0 must deliberately introduce a normalized source data model and generators; it must not pretend that the existing two HTML documents already share one data source.

## 12. New implementation risks / decisions to preserve
- The source uses hardcoded trip start/end assumptions and phase/day arrays in rendering logic; these must be configuration/data fields in the engine.
- The calendar month grid is manually configured for September–November 2026; the engine should generate month grids from trip dates.
- Weather uses the first POI's coordinates for a day; the future schema should expose a designated weather coordinate/location.
- News is fetched from NHK via rss2json; the engine should make feed/provider optional and isolate it from core rendering.
- Local task completion is browser-local via localStorage. The engine should document that this state is device/browser-specific unless a sync layer is deliberately added.
- Guide content includes authored editorial prose; this is not derivable from daily POI/event records and needs its own optional editorial content schema.
- The current service worker includes remote font URLs in its cache list. A future pinned local asset bundle is preferable, but changing font delivery is a visual regression risk and should be handled as a separately tested engine change.


## 13. Normalized day-data shape — observed in Japan reference

The dashboard's `DAYS` array currently uses these recurring fields:
- `day`: sequential day number.
- `dow`: abbreviated weekday.
- `date`: formatted date string (currently `d.m.yyyy`).
- `title`, `subtitle`: day heading and secondary heading.
- `region`: phase/region identifier.
- `tags`: array used by filters and day styling.
- `hotel`, `price`, optional `cancel`, optional `note`.
- `pois`: array of named places, generally with `coords` as latitude/longitude.
- `timeline`: array of entries with optional `time`, `text`, `type`, optional `note`.

Other trip-specific arrays/maps exist separately:
- `TASKS`: task ID, optional due date, text, priority and optional initial done state.
- `DAY_TASKS`: day-number keyed automatic reminders.
- `DAY_NOTES`: day-number keyed notes/checklists.
- `POI_URLS`: place-name keyed Google Maps destinations.
- `HOTEL_INFO`: day-number keyed provider/payment/meals information.
- `CONTACTS`: contact name, when and note.
- `LOCATIONS`: day-number keyed display title overrides.
- `WEATHER_DEFAULTS`: region/month climate baseline.
- `phases`: progress-strip groups with IDs, labels and explicit day-number arrays.

This confirms the current implementation's data is split across multiple parallel maps, some keyed by day number and others by display name. Master Template should consolidate these into stable IDs and explicit relationships. A hotel booking should be a hotel/accommodation entity referenced by one or more days; a POI should have a stable ID and optional map URL/coordinates; timeline entries should be structured records; tasks should have their own IDs and due dates; phases should define date ranges or day membership without duplicating manually maintained arrays.

## 14. Current data-coupling and reliability observations

These are source-level findings, not claims about observed browser failures:
- Dashboard date handling mixes formatted date strings with manually embedded trip dates in countdown, progress-strip, calendar and scroll-to-today functions.
- Calendar months and phase day membership are hardcoded independently from `DAYS`; changing trip dates requires coordinated code edits today.
- Accommodation summary derives rows from daily `hotel` strings and `HOTEL_INFO` keyed by day number; it totals values parsed from price strings. A normalized model should use numeric amounts, currency codes and explicit booking status/provider.
- Transport summary is authored as static HTML inside `renderTransport()`, separate from the day timeline. It can therefore drift from the itinerary and should be generated from structured transport segments.
- Contact list is separate structured data, while some meeting reminders are also duplicated in tasks and day notes. The new schema should support linked contacts/meetings and avoid accidental duplication while retaining the current display.
- Task completion is stored in localStorage. The task renderer reads localStorage JSON directly; unlike weather cache parsing, this path has no protective parse wrapper in the inspected function. A new engine should tolerate malformed or unavailable storage.
- The task overdue comparison uses `new Date().toISOString()` (UTC date), while trip dates and display are local/trip timezone concepts. A new engine should define the trip-local date explicitly.
- `DAY_TASKS` and `DAY_NOTES` duplicate day-number keyed content outside `DAYS`. These should become optional day subfields or referenced records.
- Weather coordinates currently come from `d.pois[0]`; the schema should not make a forecast location dependent on the order of POIs.
- Some presentation labels and UI copy are Czech, while the guide is English. UI locale, guide locale and timezone should be independently configurable.

## 15. Proposed normalized schema — draft only, not implemented

A possible conceptual structure for review:
- `trip`: stable trip ID, title, start/end dates, locale settings, timezone(s), currency defaults, theme ID and feature flags.
- `phases[]`: stable ID, label, date range, order and accent token.
- `days[]`: stable ID, date, phase ID, title, subtitle, tags, weather location ID, accommodation reference, timeline[], POI references, notes and day tasks.
- `places[]`: stable ID, name, category, coordinates, map URL and optional address.
- `accommodations[]`: stable ID, name, address/place reference, booking provider, booking status, payment status, price amount/currency, cancellation deadline, meals and notes.
- `transport_segments[]`: stable ID, mode, origin/destination place IDs, date/time, provider, booking status, price and notes.
- `tasks[]`: stable ID, title, due date/timezone, priority, status, related day/place/booking IDs and notes.
- `contacts[]`: stable ID, name, contact context/date and linked days/tasks.
- `weather`: regional monthly climate defaults plus optional forecast configuration and designated location references.
- `editorial`: guide language, cover copy, intro, contents sections, feature articles, region introductions, culture callouts, reference tables and closing page.
- `assets`: pinned local font/icon/image references with hashes and licenses/attributions.
- `engine`: explicit version and asset manifest/checksums.

This is a draft model derived from fields actually present in the source; it is not yet a final JSON Schema. Validation rules, optionality, migration strategy and sample fixture still need to be designed and reviewed before implementation.
