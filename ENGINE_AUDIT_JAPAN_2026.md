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



## 16. Day-card component inventory and interaction details — source inspection

The dashboard's `renderDays()` builds each day card from the `DAYS` record plus parallel day-keyed maps. The rendered card contains these distinct content areas:

1. **Collapsed header**
   - Day/date number and weekday.
   - Display title, with optional `LOCATIONS[day]` override, plus the original title/subtitle.
   - Inline weather icon/temperature when a usable temperature exists.
   - Accommodation name, tag icons and optional price.
   - Expand/collapse affordance.
2. **Weather detail**
   - Icon, temperature range, live-forecast versus average badge, description.
   - For live data only: precipitation probability, wind and humidity.
3. **Program / timeline**
   - Repeating timeline rows with optional time, text and optional note.
   - Observed non-empty timeline `type` values: `transport`, `sight`, `food`, `work`. Empty/omitted type also occurs and must remain valid.
4. **Accommodation**
   - Name, optionally linked through `POI_URLS`.
   - Optional formatted note.
   - Provider badge; payment states rendered include `paid` and `on-site`; on-site amount may be shown in JPY.
   - Optional cancellation deadline, meal badges (`breakfast`, `half-board`), bonus label and price.
5. **Places**
   - Optional list of POIs. Link is taken from `POI_URLS` by display name, otherwise a Google Maps search URL is constructed from the name plus Japan.
   - Clicking calls `openMaps()` with the place query and URL.
   - POI records observed with name and coordinates; coordinates are not directly displayed in this card.
6. **Daily tasks**
   - Optional day-specific checklist from `DAY_TASKS[day]`.
   - Each task is keyed by day number plus array index in the current DOM/local state.
   - Task text is parsed for an icon; completion is persisted in browser localStorage under `japan2026_daytasks`.
7. **Notes & tips**
   - Optional summary from the day-level `note`, plus optional `DAY_NOTES[day]` list.
   - Current styling class is inferred from note text markers/keywords (warning, tip, highlight), not from an explicit semantic type.
   - Text is passed through icon parsing.

**Observed day-card interaction rules**
- Clicking `.day-head` toggles the card's `expanded` class.
- Clicking inside an expanded `.day-body` collapses it, except when the click target is within a link, button, day-task checkbox or POI link.
- Daily task state is loaded from and saved to localStorage; the implementation currently uses day-number/index composite keys.
- The card's search corpus is assembled from title, subtitle and hotel text; tag filters use the `data-tags` attribute.
- Weather is obtained by day number and displayed both in the collapsed header and expanded body.
- The renderer inserts content through HTML template strings. The future engine should preserve the current rendered result while introducing safe, validated data-to-view boundaries.

**Implications for the normalized model**
- Timeline type should be an extensible enum/string with a neutral/unspecified state; do not reject empty types.
- Separate a place's identity from its display name and map URL. Do not key relationships solely by names.
- Accommodation should be a referenced entity with structured payment, provider, meal, cancellation and price fields, rather than a mixture of day strings and `HOTEL_INFO`.
- Day tasks and notes should be part of the day record or linked records with stable IDs. Do not use array position as persistent task identity.
- Notes should carry an explicit semantic kind (e.g. warning/tip/info/highlight) rather than deriving meaning from prose keywords.
- Tag vocabulary observed in the source includes `flight`, `fest`, `ho`, `bike`, `meet`, `onsen` and `car`. Keep tags configurable and define their display/filter metadata centrally.

## 17. Printable guide structure — generated data versus authored editorial

The inspected guide is a separate, static English-language editorial document. Its major page sequence is:
1. Toner-friendly cover.
2. Table of contents.
3. Trip overview.
4. Four feature articles: Onsen, Shimanami Kaido, Sakamoto Ryoma and Aogashima.
5. Seven regional chapters: Osaka, Kyoto, Lake Biwa, Shimanami, Kyushu, Tokyo and Okinawa.
6. Transport reference.
7. Back cover.

**Content suitable for structured generation from the normalized trip data**
- Cover dates and day count (where derived from validated trip dates), plus configurable cover title/kanji/feature labels.
- Region chapter headings, date ranges and ordered day membership.
- Day cards: date/weekday, title/subtitle, accommodation name/price, schedule/timeline and notes.
- Transport reference tables when transport segments are structured.
- Accommodation, contact and booking reference tables when their underlying records and statuses are structured.
- Contents entries and page references only if the print-generation pipeline can calculate final page positions reliably. Otherwise use manually reviewed page references or omit page numbers; never imply they are dynamically correct when they are not.
- Overview statistics and phase timeline only when calculated from explicit data with documented definitions.

**Content that must remain authored editorial content (not inferred from POIs or schedule entries)**
- Feature article prose, narrative framing, quotes and attributions.
- Region introductions and cultural context.
- Culture boxes, practical advice, explanatory sidebars and interpretive text.
- Editorial selection/order of feature stories and their narrative emphasis.
- Cover subtitle and descriptive feature labels, unless deliberately supplied as editorial fields.

**Observed guide component vocabulary**
- Cover ornaments/hanko, Japanese title/kanji and feature labels.
- TOC grouped into Features, Regions, Practical and Cultural Notes.
- Overview statistics and phase timeline.
- Feature hero/category/title/subtitle/body/quote/feature-box.
- Region header with region-specific visual class, kanji, name and date range; region intro and culture boxes.
- Day cards with date block, title block, accommodation/price, schedule timeline and notes with warning/tip variants.
- Hotel spotlights, practical reference tables and back cover.

The guide uses its own editorial typography and page layout (A4 print composition), separate from the dashboard's Inter/Orbitron/Electrolize/Oxanium/DSEG7 visual system. The two outputs can share trip facts and IDs, but should not be forced into one shared visual component system.

## 18. Source snapshot discrepancy — must be resolved before data migration

The current GitHub source inspected in this audit is a coherent older itinerary snapshot, but it does not match the later trip plan recorded in the project context:
- Dashboard `DAYS` begins on 18 September 2026 with Vienna → Taipei; the guide cover says 18 September–9 November 2026 and 53 days.
- The guide's chapter sequence and day-level content describe that same older snapshot (including Kishiwada/Danjiri, Kyoto, Lake Biwa, Shimanami, Kyushu, Tokyo/Izu and Okinawa).
- Later confirmed trip planning has a different start date and a different itinerary structure.

This is a provenance/version issue, not a design issue. Before using Japan 2026 as the canonical **data** fixture or migrating any itinerary content, identify the intended authoritative final data source/version. Until then, this repository snapshot is valid evidence for visual design, component inventory and interaction behavior only. Do not silently merge it with later itinerary facts from conversation history.



## 19. Dashboard navigation, filters and secondary views — source inspection

**Navigation surfaces identified**
- Modal entry points: Links, Calendar, Tasks, Overview and News.
- Secondary view entry points: Hotels, Contacts and Transport.
- Additional modal elements exist for News, Tasks, Contacts, Hotels, Transport, Calendar, Links and Overview.
- Desktop and mobile task containers are rendered from the same task dataset.
- Desktop/mobile search inputs are synchronized. The search clear control is updated alongside the synchronized value.

**Filters**
- Filter tags exposed in the inspected source: `ho`, `car`, `bike`, `onsen`, `meet`.
- Filtering is OR-based across active tags: a day is shown if it contains at least one active tag.
- Search is applied after tag filtering and checks the rendered card's text content.
- Calendar cells are dimmed based on tag filters; the calendar does not receive the text-search query.
- Flight/festival tags are used for day-card icons/data, but are not exposed as filter buttons in the inspected filter set.

**Calendar**
- Calendar month definitions are hardcoded to September, October and November 2026, with a partial first and last month.
- It builds a date-to-day lookup from `DAYS`, renders Monday-first weekday headings, marks weekends/today and applies a special Home Office class.
- Clicking a populated date closes the calendar modal, scrolls to the corresponding day card and expands it.
- Sidebar and modal calendars are rendered separately from the same function.
- The Home Office visual fraction is inferred from a timeline text containing `HOME OFFICE` and a narrowly matched time range. It defaults to eight hours when the time cannot be parsed.

**Secondary view data and coupling**
- Hotels are derived from day records and `HOTEL_INFO`, but price totals are parsed from display strings (EUR). Provider/payment/meal/cancellation badges are assembled in the view separately from the day card.
- Contacts are rendered from a separate `CONTACTS` array with name, display date, note and optional day number.
- Transport is a static HTML view with manually authored routes, dates, times, booking labels and providers. It is not generated from the day timeline or a structured transport dataset.
- The current view set therefore duplicates accommodation and transport facts across the day cards, side views and printable guide.

**Countdown and timezone**
- Countdown start date and trip duration are hardcoded in the function; it animates a three-digit rolling display and stops displaying after the configured trip window.
- Timezone clocks are hardcoded to `Asia/Tokyo` and `Europe/Prague`, updated every second.
- These should become trip configuration values, with an explicit optional display timezone pair and a configurable countdown target.

## 20. Tag and icon semantics — observed vocabulary

The day-card tag icon renderer contains these explicit tag-to-icon mappings:
- `ho`: text mark “HO”.
- `car`: car.
- `bike`: bicycle.
- `onsen`: hot spring.
- `meet`: person/contact.
- `flight`: airplane.
- `fest`: star/festival marker.

Only the subset `ho`, `car`, `bike`, `onsen`, `meet` is exposed in the filter controls. The other mapped tags still render as day metadata/icons.

The timeline dot styling maps `transport`, `food`, `sight`, and `work`; unknown or empty values produce the neutral/no-extra-class treatment.

The text-content icon parser uses a separate icon vocabulary from day tags. The source defines dedicated SVGs for operational reminder concepts (including flight, car, phone, card, laundry, bag, package, note, ticket, fuel, person and food, with further entries in the same object). These are inline presentation tokens embedded in reminder/note text, not structured task categories. Master Template should represent task category/icon explicitly rather than depending on emoji/text parsing, while retaining a migration adapter for existing strings.

## 21. Additional architecture and reliability implications

- `renderHotels()` duplicates booking badge logic from the day card and parses a numeric total out of formatted price text. Normalize amounts/currencies and create one reusable booking-status presentation mapping.
- `renderContacts()` depends on a separate array; contact status is currently embedded in free-text notes (e.g. confirmed/proposal). Model meeting status explicitly.
- `renderTransport()` is manually authored HTML, so the same flight can be represented independently in the day timeline, transport view and guide reference table. A single `transport_segments[]` source should feed all three.
- The Home Office card gradient and calendar stripe are calculated by parsing timeline prose. Store structured work blocks or an explicit duration instead of matching the literal phrase `HOME OFFICE`.
- The calendar, countdown, progress strip and auto-scroll each embed trip-specific date/day assumptions. Derive these from trip metadata and actual day records.
- The one-second timezone interval is presentation-only and should be started/stopped safely by the page lifecycle; it should not be coupled to itinerary rendering.
- The print action opens the separate guide HTML in a new tab; it does not print the dashboard itself. The guide remains an independent output.

These findings are based on static source inspection only; no browser interaction or cross-device test is claimed.


## 22. Printable guide — repeated components, reference tables and print behavior

Further inspection of the guide source confirms these implementation details:

**Page and print model**
- The guide is a single static HTML document with inline CSS and content. Its print page is explicitly A4 with 10 mm margins.
- Major editorial sections use page-break-after declarations (cover, contents, overview and chapter/feature boundaries). The CSS uses both legacy `page-break-inside: avoid` and modern `break-inside: avoid` on selected components.
- The print stylesheet begins at approximately line 762 in the inspected source. It changes screen presentation for print; it does not calculate a live table of contents or page numbers.
- The guide's cover uses `height: 100vh`; contents and overview use viewport-height minimum/height behavior. Browser print engines can interpret viewport units and page breaks differently, so PDF output needs cross-browser regression tests rather than assuming CSS declarations guarantee one intended page.
- There is no evidence in the inspected source of an automated pagination/page-number pipeline. TOC page references must therefore be treated as authored/manual, not dynamically guaranteed.

**Repeated day and editorial components**
- Day cards repeat a consistent structure: date block (day number/month/weekday), title/subtitle, accommodation name/price, schedule timeline and notes.
- Timeline rows use a time label and text; labels may be descriptive periods such as “Morning” or empty, not only clock times.
- Notes use modifier classes such as `warning` and `tip`; plain notes are the default. These classes are explicit in the guide markup, unlike the dashboard's keyword-derived note styling.
- Hotel spotlights are standalone editorial blocks inserted between day cards/within regional chapters. They contain authored title and prose, and should not be inferred automatically from an accommodation record.
- Culture boxes and feature boxes are separate editorial callouts with their own semantic styling. Keep them authored in the guide's editorial data, not generated from day notes.
- Region chapters use region-specific header classes and authored introductions; dates and day membership can be data-driven, but chapter intro and cultural framing remain editorial.

**Reference tables**
- The closing practical section includes a transport schedule built as a static HTML table. The inspected table has distinct columns for date, route, time, flight and airline; other transport types and reference material are separately authored rather than derived from one structured transport source.
- Contacts and useful links are also represented as static reference content near the end of the guide. The dashboard has separate contacts/links data, so these facts can diverge unless the normalized model provides one canonical record and the guide adds only editorial grouping/labels.
- Reference tables are a strong candidate for generation from structured flight, ferry, rental-car, contact and link records. Column definitions should be output-specific and omit inapplicable fields rather than forcing every transport mode into a flight-shaped row.

**Design and asset implications**
- Guide fonts are requested through a Google Fonts CSS import: Inter, Playfair Display, Noto Serif JP and JetBrains Mono. This is a network dependency and is not equivalent to the dashboard's font set.
- The source inspected here does not establish that the fonts are locally bundled or licensed for redistribution. Before pinning local font files into a project, identify exact font files/versions and verify their respective licenses and required notices.
- The editorial palette and typography are distinct from the dashboard system. Shared tokens should be limited to project identity/brand values where deliberate; do not unify the two typography systems or force the dashboard's neon/digital visual language into the print guide.

**Implementation consequences**
- Keep the guide as a separate output renderer/template sharing normalized trip facts and stable IDs with the dashboard.
- Model editorial page sequence, feature articles, region introductions, hotel spotlights, callouts and back-cover content as explicit authored guide content.
- Generate day cards and practical tables from normalized records, but preserve their output-specific layouts.
- Treat TOC page references as manual/reviewed until a reliable PDF pagination mechanism exists.
- Include print-to-PDF tests for A4 page count, clipping, orphan headings, broken cards/tables, font fallback and page-break consistency in the release gate.

## 23. Rechecking itinerary provenance against repository planning documents

The repository contains more than the two HTML outputs. The following planning sources were inspected:
- `KONSOLIDOVANY_ITINERAR.md` — explicitly identifies the trip as 18 September–9 November 2026 and starts with Vienna → Taipei → Kansai; it is consistent with the older HTML snapshot.
- `ADJUSTED_MASTER_PLAN.md` — likewise describes 18 September–9 November 2026 (53 days), and its planning notes align with the same route, including the October Izu road trip.
- `CLAUDE.md` — describes the dashboard as a 53-day 18 September–9 November trip and documents implementation details, offline behavior and data structures. It also labels the Izu road trip as final and Hachijojima/Aogashima as abandoned.
- `ROZVRH.xlsx` is present in the repository and is described by `CLAUDE.md` as the source spreadsheet for schedule/hotels, but its workbook contents have not yet been inspected in this audit.

This cross-check strengthens the conclusion that the repository's Markdown planning documents and HTML outputs form one internally consistent 18 September snapshot. It does **not** reconcile that snapshot with the later 25 September itinerary recorded in the conversation context. The spreadsheet remains an uninspected possible source of additional provenance, not proof of a later version.

**Provenance rule:** do not choose a canonical itinerary source based solely on filename or recency assumptions. Inspect the workbook and, if needed, compare its dates/day count/major route against the Markdown and HTML. Even after that, obtain the user's explicit confirmation of which source should be the design reference and which should be the authoritative trip-data fixture. The Japan visual reference can be audited independently of the final trip data.


## 24. Additional guide variant found in the Japan repository

The repository tree contains a second printable-guide file, `japan-travel-guide-full.html` (94,338 characters in the fetched source; blob SHA `056bf1df47c7160d446dd8abcb1bcc068f8788d2`). It is not the same document as `japan-travel-guide.html` (182,196 characters; blob SHA `bdd22b32b25a2f8c1115f724106f1273976ca514`).

Initial source comparison shows:
- Both documents describe the 18 September–9 November, 53-day itinerary, not the later 25 September itinerary.
- The full variant has a different editorial composition: light cover, stats page, phase headers, highlights cards, compact day cards with accommodation/tag sidebar, and appended summary tables/checklists.
- It uses Inter, Noto Serif JP and Playfair Display, while the other guide additionally uses JetBrains Mono and has a darker TOC/overview and feature-article structure.
- The full variant contains its own static hard-deadline, luggage-shipping and trip-phase tables, plus a pre-departure checklist. These are separate static facts and can drift from both the dashboard and the other guide.
- The existence of two printable guides means the audit must not treat the repository as having one unambiguous canonical guide output. The project needs an explicit choice of which guide is the visual gold standard, or whether the two represent distinct output formats.

The full variant was only inspected at source level for its structure and selected content; no browser rendering or PDF comparison was performed.


## 25. Canonical 53-day reference confirmed by the user

The user explicitly confirmed that the **53-day Japan 2026 version (18 September–9 November 2026)** is the reference to use. This resolves the prior provenance question for the Master Template reference dataset. The later 25 September itinerary remembered from subsequent planning must not be merged into this fixture.

The repository README identifies `itinerar.html` as the interactive dashboard, `japan-travel-guide.html` as the magazine-style guide opened by the PDF button, and `ROZVRH.xlsx` as the schedule/hotel spreadsheet. Therefore:
- Dashboard visual/interaction reference: `itinerar.html`.
- Primary guide visual reference: `japan-travel-guide.html` (the README explicitly identifies this file as the PDF-button target).
- `japan-travel-guide-full.html` is an additional guide variant, not the README-designated primary guide.
- Canonical trip data fixture: 53-day version represented by the repository's itinerary and planning documents. The workbook remains a potentially useful source for cross-checking structured dates/hotels, but its binary contents have not yet been inspected.

## 26. Repository documentation and runtime inconsistencies

The README, CLAUDE.md and runtime files are not perfectly synchronized:
- README describes weather as static regional/monthly averages with optional live data from OpenWeatherMap.
- CLAUDE.md documents Open-Meteo as the live provider, with a 16-day forecast cap, 24-hour cache and CC-BY 4.0 attribution.
- The inspected `sw.js` excludes `api.open-meteo.com` and `api.rss2json.com` from caching, consistent with the CLAUDE.md description, not the README's OpenWeatherMap wording.
- The README lists phase day counts/periods that do not visibly account for every day as a continuous 53-day sequence (e.g. Osaka I starts Sep 19 while the trip begins Sep 18; Shimanami is Oct 6–7 while Oct 4–5 are not shown in that phase table). The full itinerary/HTML day records, not this abbreviated README table, must be used for exact day-to-phase mapping.
- CLAUDE.md labels itself as development guidance and gives detailed runtime behavior; README is product documentation and appears partly stale. Neither should override inspected source code when describing actual runtime behavior.

**Implementation consequence:** use the live source code as evidence of current behavior, preserve the 53-day user-confirmed reference, and create one checked-in technical specification generated/validated against the actual engine so README, developer notes and runtime configuration cannot silently diverge. Treat weather provider, forecast window, attribution and cache behavior as explicit versioned engine configuration.

## 27. PWA source review — additional release requirements

The inspected manifest declares standalone display, dashboard start URL, dark theme/background and SVG/192/512 PNG icons. The inspected service worker uses cache `japan2026-v8`, precaches the dashboard, primary guide, luggage-forwarding sheet, manifest, icons and remote font assets, then deletes other cache names on activation.

Observed design decisions worth preserving:
- Cache assets individually, so one unavailable optional asset does not reject the entire install.
- Keep live APIs network-only so an offline cached response cannot be mistaken for fresh forecast/news data.
- Use network-first with cached fallback for ordinary GET resources, and cached dashboard fallback for navigation.
- Do not cache Google Maps requests.
- Bump the cache version when the asset manifest changes.

Risks and test requirements:
- The font CSS and DSEG font are remote resources in the precache list; offline installation must verify that the actual font files, not merely CSS responses, are available.
- A successful service-worker install event does not prove every asset was cached because individual failures are caught and logged.
- Activation deletes all other cache names under the origin, not only prior versions of this project. A reusable engine should namespace cache names to the project and engine.
- The service worker does not provide a custom offline fallback for every missing asset; only navigation has an explicit dashboard fallback.
- The source does not establish current browser/iOS install reliability. Test desktop Chromium, iOS Safari Add to Home Screen, update lifecycle, airplane-mode reload, offline navigation and stale-cache migration before release.
- The separate guide and luggage sheet must remain reachable offline, not just the dashboard.

No browser/PWA runtime test was performed during this source audit.


## 28. Comparative data-model audit: Japan source vs Seoul pilot

This section is based on the inspected Japan `itinerar.html` data block (including `TASKS`, `POI_URLS`, `DAYS`, `LOCATIONS`, `HOTEL_INFO`, `DAY_TASKS`, `DAY_NOTES`, `CONTACTS`) and Seoul `trip.json` plus `itinerary_data.py`.

### Japan source model (observed)
- `DAYS[]` is a flat chronological list. Each record has a sequential `day`, localized date string, weekday abbreviation, title, subtitle, region key, tags, hotel name, display price, optional cancellation date, POIs with name and coordinates, timeline entries with free-text time/text and optional type/note, and optional single note.
- Hotel identity and display text are embedded in every day. Booking/payment/provider/meals/JPY due/bonus are stored separately in `HOTEL_INFO`, keyed by day number. Display location/sleeping place is separately stored in `LOCATIONS`, also keyed by day number.
- POI coordinates are embedded per day; map destinations are held in a separate global `POI_URLS` dictionary keyed by place display name. This creates name-coupling and duplicate place records across days.
- Main tasks live in `TASKS[]`; per-day tasks and operational notes are separate day-number keyed arrays in `DAY_TASKS` and `DAY_NOTES`. A task may have a due date distinct from the event date described in its text. Task status has legacy forms: `priority: done` and/or `done: true`; user-completion state is also stored in browser localStorage.
- Contacts are separate records with a display date, day number and free-text note. Confirmation/proposal/potential status is embedded in the note string.
- Region membership is repeated in each day via `region`; progress phases, colors, date labels and summary phase descriptions are also separately authored.
- Weather defaults are region/month keyed, while a live forecast location is inferred from day POIs in the legacy implementation.
- Transport overview is separately authored as HTML and is not guaranteed to match timeline transport entries.

### Seoul pilot model (observed)
- `trip.json` nests days under `chapters[]`; each chapter carries title, label, intro and color.
- Day records use ISO dates, title/location/subtitle, tags, day coordinates, schedule, places, hotel, notes, links and day tasks.
- Hotel data is mostly inline as a string or object; places and coordinates are duplicated per day; daily tasks are nested in days.
- Global tasks, transport, contacts, links, clocks, highlights and weather flags are top-level.
- `itinerary_data.py` normalizes and validates this structure, but it does not yet enforce a full referential model for shared places/accommodations. It derives missing task IDs from text hashes, defaults priority, restricts tags and timeline types to a fixed vocabulary, and accepts both strings and objects for daily tasks.
- Seoul's chapter nesting is convenient for authoring, but it couples day order and phase membership. It also permits the same real-world place and hotel to be repeated with potentially divergent coordinates or details.

### Recommended Master Template model (design proposal, not yet implemented)

Use a normalized, ID-linked source model with flat chronological days and separate ordered phases. This avoids requiring a chapter nesting structure while preserving editorial grouping in both renderers.

**Trip metadata**
- `trip.id`, `title`, `short_title`, `subtitle`, `start_date`, `end_date`, `language`, `display_locale`, `time_zone`, `home_time_zone`, `currency`, `theme`, `features`.
- Explicit start/end dates and time zones; no date parsing from localized display strings and no hardcoded Japan/Tokyo assumptions.

**Phases**
- `phases[]`: stable `id`, `title`, `label`, `start_date`, `end_date`, `order`, `color`, optional `intro`, optional `summary_places[]`.
- Days reference `phase_id`. Phase date spans must be checked against day membership; transfer/travel phases are valid and need not be hidden.

**Days**
- `days[]`: stable `id`, `date` (ISO), `phase_id`, `title`, `subtitle`, `display_location`, `tags[]`, optional `weather_location_id`, `accommodation_stay_id`, `timeline[]`, `place_ids[]`, `notes[]`, `task_ids[]`.
- Preserve source order explicitly. Sequential day numbers are derived at render time from sorted dates, not treated as durable identifiers.
- Timeline items preserve `time_label` as arbitrary text (e.g. “Morning”, “All day”, “~15:00”, “08:30–09:45”, or empty), `text`, optional `type`, `note`, and optional explicit start/end timestamps only when known. Do not force all legacy time labels into machine-parsed times.
- Timeline type must permit unknown/legacy values or preserve the original value alongside a normalized display category. Do not silently drop empty or unrecognized values.
- Notes have explicit `kind` (plain, warning, tip, highlight, logistics, etc.) and text. Legacy notes without reliable semantics remain `plain`; do not infer a warning solely from keywords.

**Places and map links**
- `places[]`: stable `id`, `name`, optional `category`, `coordinates` ([latitude, longitude]), `map_url`, `address`, `notes`.
- A day references place IDs. If the same named place has different source coordinates, flag a migration conflict for review rather than silently selecting one.
- Preserve exact existing map URLs, including Google Maps CID URLs and Maps short links. Do not regenerate them from names.
- A day-level `weather_location_id` is independent of its first POI; weather coordinates are explicit.

**Accommodation and stays**
- `accommodations[]`: stable `id`, `name`, `address`, `map_url`, `provider`, booking/reference metadata where supplied.
- `stays[]`: stable `id`, `accommodation_id`, `check_in`, `check_out`, `booking_status`, `payment_status`, `price_amount`, `price_currency`, `amount_due`, `amount_due_currency`, `provider`, `cancellation_deadline`, `meals[]`, `bonus`, `notes`.
- A day references a stay, not a free-text hotel string. One stay can cover multiple days. Preserve day-specific display labels/location overrides separately.
- Legacy prices such as “58 EUR”, “¥10,700”, “35,640 (6 nights)” and “–” need a migration review when the currency/amount meaning is ambiguous. Never parse an amount from prose without storing the original source string.

**Tasks and operational reminders**
- Global `tasks[]` with stable `id`, `title`, `description`, `due_date`, `due_time`, `time_zone`, `status` (open/done/cancelled), `priority`, `category`, `related_day_ids[]`, `related_place_ids[]`, `related_stay_ids[]`, optional `event_date`, `source_text`.
- Daily operational reminders are represented as tasks or as explicitly typed day notes, not an unrelated parallel array.
- Preserve distinction between task due date and event date. A booking task may be due days before the event.
- Completion state should be stored separately from immutable trip content (local device state or an explicitly chosen sync mechanism); source fixture should not mix `priority: done` with user checkbox state.
- Stable IDs are required. Do not hash task text to invent IDs because copy edits would change identity.

**Transport**
- `transport_segments[]`: stable `id`, `date`, `mode`, `origin_place_id`, `destination_place_id`, `departure_time`, `arrival_time`, `provider`, `service_number`, `booking_status`, `booking_reference` only if supplied, `price_amount`, `price_currency`, `notes`, `url`.
- Keep transport segments separate from timeline rows. A timeline row may reference a transport segment, but need not: it can also describe generic movement or a transfer without a confirmed service.
- Generate dashboard transport overview and guide reference tables from this one dataset. Preserve static authored sections only where they are genuinely editorial.

**Contacts**
- `contacts[]`: stable `id`, `name`, `date_or_date_range`, optional `time`, `status` (confirmed/proposed/tentative/cancelled/unknown), `related_day_ids[]`, `notes`, optional `url`.
- Keep status structured; do not encode it only in emojis or note prose.

**Weather**
- `weather.config`: provider, forecast horizon, cache duration, attribution, units, request batching policy.
- `weather.locations[]` and `weather.seasonal_defaults[]`: explicit location/region/month values. Preserve the Japan seasonal-default fallback as the baseline unless a separately approved engine upgrade changes it.
- Weather is optional and its failure must never block itinerary rendering.

**Editorial guide content**
- Separate `editorial.guide` data: language, cover text, overview copy/stat definitions, feature articles, region introductions, hotel spotlights, callouts, reference-page ordering, back-cover content.
- Editorial prose and page sequence are not inferred from day data. Dates/day cards and factual reference tables are generated from normalized records.
- TOC page numbers remain manual/reviewed until a tested PDF pagination pipeline exists.

### Migration rules and loss-prevention gates

1. Preserve an immutable copy of the original Japan source files and record their Git commit/blob SHAs as migration provenance.
2. Build an extraction report before transformation: counts of days, timeline rows, POIs, unique map URLs, accommodation labels, hotel-info entries, tasks, day tasks, day notes, contacts, phases and transport records.
3. Give every migrated record a stable ID. Keep a source locator such as `source_file`, `source_symbol`, `source_day_number`, `source_array_index` and original text where useful.
4. Keep original free text in `source_text` whenever parsing into structured fields. Parsing must be reversible or flagged for manual review.
5. Detect and report duplicate names with conflicting coordinates, duplicate dates, missing phase membership, orphan day tasks, hotel metadata without a matching stay, missing map URL matches and transport facts duplicated only in static HTML.
6. Do not drop blank timeline types, free-form time labels, optional notes, unknown tags, display strings, legacy status markers or map URL variants. Unsupported values must be preserved and reported.
7. Validate exact day count = 53, first date = 2026-09-18, last date = 2026-11-09, all dates unique and consecutive where the source indicates a daily itinerary, and all days assigned to exactly one phase.
8. Compare generated dashboard and guide facts against the source: dates, titles, phase membership, day order, timeline text/order, POI names/coordinates/URLs, accommodation/stay assignment, price display, notes, tasks, contacts and transport.
9. Keep an explicit migration exceptions file. No unresolved high-severity discrepancy can pass the migration gate.
10. Do not make any visual or interaction changes during the data migration. Visual regression and functional regression are separate acceptance gates.

### Compatibility decision for the Seoul pilot

The existing Seoul `trip.json` shape is an authoring format, not the final normalized Master Template schema. It may be migrated through a compatibility adapter:
- `chapters[].days[]` -> flat `days[]` plus `phases[]` and `phase_id`.
- `day.schedule[]` -> `day.timeline[]`, preserving free-form `time` values and `type`.
- `day.places[]` -> global `places[]` plus `place_ids[]`; duplicate/conflicting records are reported.
- `day.hotel` -> accommodation/stay records; shared consecutive stays are deduplicated only when source facts agree.
- `trip.transport[]` -> `transport_segments[]`.
- `trip.tasks[]` and `day.tasks[]` -> global tasks with related day IDs.
- `trip.contacts[]`, `trip.links[]`, clocks and weather config -> normalized top-level records/config.
- Existing Seoul-specific fields such as `highlights[]`, chapter `intro` and day `location` must be preserved; do not discard them merely because they are not in Japan's legacy dashboard schema.

The compatibility adapter should be tested on a copy of Seoul data before any pilot migration. The existing `trip.json` must remain untouched until the adapter output is reviewed and approved.


## 29. Japan 2026 extraction inventory (source-level counts)

A lightweight structural count was run against the current fetched `japan2026/itinerar.html` source (blob SHA `4dc3211ab2a03691b71fa966e3a019b2fbc55f5a`, 275,228 characters). These are lexical/source counts, not yet a validated normalized-data export:

| Source structure | Count observed |
|---|---:|
| `DAYS` day records | 53 |
| Timeline rows inside `DAYS` | 285 |
| POI rows inside `DAYS` | 235 |
| Global `TASKS` records | 26 |
| `POI_URLS` dictionary entries matched by URL pattern | 232 |
| `DAY_TASKS` day-key blocks | 28 |
| `DAY_NOTES` day-key blocks | 53 |
| `CONTACTS` records | 8 |

Notes:
- The README describes 231 verified Google Maps links, while a lexical count of `POI_URLS` entries matched 232. This must be reconciled in a parser-backed extraction report (e.g. possible non-POI or duplicate entry); do not silently force either count.
- 235 day-level POI rows vs 232 global map URL entries is expected to be possible because POIs repeat across days and not every place necessarily has a map URL. It still needs a match/missing-link report.
- 28 day-task blocks means not every day has a separate `DAY_TASKS` entry; the 53 day-note blocks indicate one day-note key per day in this source.
- The 26 global task records include records with legacy completion markers and records with no due date. Completion and due-date semantics need explicit migration handling.
- These counts are an initial inventory, not acceptance proof. The final extractor must parse JavaScript data safely, emit exact per-record counts and source locations, and produce a deterministic JSON output plus an exception report.


## 30. Schema edge cases verified against source and Seoul validator

### Additional Japan source checks
A source-level scan of the current Japan dashboard confirms:
- Tag values actually used in `DAYS`: `bike`, `car`, `fest`, `flight`, `ho`, `meet`, `onsen`.
- Timeline `type` values: `transport`, `food`, `sight`, `work`, and the empty string. The empty value is intentional in a number of timeline rows and must remain valid.
- `LOCATIONS` contains all 53 day keys.
- `HOTEL_INFO` contains 50 day keys (2–51); days 1, 52 and 53 have no hotel metadata. This is not a missing-data error: these days use plane/airport/return labels or no hotel.
- The progress-strip `phases` array has 9 entries but only 8 unique IDs: `transit` is used for both the inbound day 1 and outbound days 52–53. A normalized model must assign unique phase IDs, e.g. `outbound-transit` and `return-transit`, while retaining the visible label `FLT`. It must not key phases solely by the legacy `id`.
- Day numbers 1–53 occur exactly once in the scanned `DAYS` block.

### Important limitations in Seoul's current `itinerary_data.py`
The existing validator is useful but is not a lossless adapter:
- It only accepts timeline types `transport`, `food`, `sight`, `work`; an empty type from Japan would be rejected rather than preserved.
- It only accepts tag values from a fixed tuple that does not include Japan's `fest`; it also does not include all possible project-specific tags by design.
- Global task priority accepts only `high` and `med`. Japan uses `priority: 'done'` as a legacy completion marker and also has `done: true`; current normalizer does not preserve either completion form in its normalized task output.
- Missing task IDs are generated from a SHA-256 hash of task text. This is deterministic but not a stable identity across text edits; the Master Template must require explicit stable IDs and report missing IDs during migration.
- Daily tasks accept strings or objects, but normalized output contains only ID/text/optional date/priority. Any extra daily-task fields would be discarded.
- Hotel `price`, `note`, `provider` and `meals` are normalized as strings. This is compatible with the sample but does not model amount/currency or multiple meal/booking states as typed fields.
- The current normalizer retains only a selected subset of top-level fields. New fields must be explicitly carried through; do not assume arbitrary source JSON properties survive normalization.
- The current schema is intentionally Seoul-oriented (chapters, day-local places, day-local hotel, highlights). It should remain supported through an import adapter, not be treated as the canonical storage schema.

### Refined model decisions
1. Phase IDs must be unique, even where display labels repeat. A phase has a required unique `id`; days reference that ID.
2. Timeline type should be optional and open-ended. A known display category can be derived for rendering, but the original type value (including empty or unknown) must be retained.
3. Tags should be extensible strings with a project-defined tag registry (label, icon, filter visibility, color); validation should warn on unknown tags, not silently reject or delete them.
4. Task status and priority are separate fields. Map legacy `priority: 'done'` and `done: true` to `status: 'done'`; keep actual priority separate. Preserve original values in migration provenance.
5. The canonical task record must include an explicit ID. Import adapters may propose an ID once (with source locator) but must emit a migration warning and require approval before the ID becomes canonical.
6. Missing accommodation metadata for a day is valid. Day display label, accommodation entity and stay record are separate concepts; an airport/plane label is not an accommodation booking.
7. Price display strings and structured monetary values coexist during migration: retain `legacy_price_text` until amount, currency, per-night/total semantics and taxes are confirmed.
8. The migration report must explicitly reconcile README's 231 map-link statement with the 232 lexical `POI_URLS` count. Do not treat either number as a verified final total until parsed extraction classifies every entry.

### Next technical deliverable
Before writing canonical `trip.json`, implement a read-only extractor/report that:
- reads the original source at a pinned commit;
- extracts each named JS constant using a parser or a tightly scoped, tested data-block parser (never broad regex substitution across the full HTML);
- emits a deterministic intermediate JSON plus a machine-readable exception report;
- records source commit/blob SHA and source locator for each record;
- verifies counts and relationships, including the duplicate phase ID and intentionally absent hotel metadata;
- makes no edits to the Japan source or Seoul `trip.json`.

The extractor is a migration tool, not the future runtime engine. The final JSON Schema and Seoul adapter should be based on its output and reviewed exceptions.


## 31. Read-only extractor added (execution still pending)

Added `tools/extract_japan_2026.py` to the Seoul repository. It is designed to:
- read a local copy of the Japan dashboard HTML without modifying it;
- extract only the eight literal data constants `TASKS`, `POI_URLS`, `DAYS`, `LOCATIONS`, `HOTEL_INFO`, `DAY_TASKS`, `DAY_NOTES` and `CONTACTS`;
- parse a deliberately limited JavaScript literal subset (objects, arrays, strings, numbers, booleans and null), ignoring comments and refusing executable expressions;
- verify the source Git blob SHA against the pinned Japan source revision;
- write a complete intermediate JSON report and a separate exceptions JSON report;
- check the 53-day count, day-number sequence, first/last dates and orphan day-keyed metadata.

Important status distinction:
- The script has been committed, but it has **not yet been executed against the actual Japan source file**. No extracted JSON, exception report, parser test result or migration validation is claimed at this stage.
- The script currently covers the eight constants listed above. It does not yet extract the progress-strip phase definitions, weather defaults, static transport HTML, editorial guide content or all external assets. These require separate extraction/reconciliation work.
- The expected source SHA is a Git blob SHA (not a raw-file SHA); the extractor computes the Git blob object hash before comparing.
- Before treating the tool as reliable, run it against the pinned source and a small set of synthetic fixtures (escaped quotes, Unicode, comments, trailing commas, nested objects, and deliberate non-literal expressions). Any parser failure must stop the extraction rather than yield partial data as if complete.

The next step is to make the pinned source available in a controlled local/CI workspace, run the extractor and its fixtures, inspect every reported exception, and only then freeze the canonical schema.


## 32. CI execution path and extractor correction

Added `.github/workflows/japan-extraction.yml`. It checks out the Seoul pilot and the Japan source, compiles the Python extractor, runs it against the Japan dashboard, and uploads the two JSON reports as a workflow artifact. The workflow is read-only with respect to the Japan repository; it only reads that checkout.

A source review caught and corrected a defect in the Git-blob SHA calculation: the separator must be a single NUL byte (`b"\\0"` in Python source), not the two-character sequence backslash-zero. The corrected expression is now committed.

Execution status remains unverified. The available GitHub workflow-run lookup returned no run for the extractor commits, so I cannot report a successful CI run or parser output. The workflow file and script are committed, but no claim is made that the workflow executed. Before using its output, confirm a successful Actions run and inspect the artifact; if Actions are disabled or unavailable, run the documented command in a local Python 3 environment with the exact Japan source file.

A further limitation to address before schema freeze: the current script extracts only the eight listed constants and its date checks intentionally target the confirmed 53-day canonical version (18 September–9 November 2026). It does not yet include source line/offset provenance per individual record, phase definitions, weather defaults, guide editorial blocks, or a full relationship audit. Those remain explicit outstanding tasks.


## 33. First successful canonical extraction

A successful GitHub Actions run completed on 11 December 2026:
- Workflow run: [#48797674358](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48797674358)
- Result: `success`
- Japan source commit pinned in the workflow: `3173b220e079ddd99bee845bb7ec4570c0f1fde8`
- Source file Git blob SHA: `4dc3211ab2a03691b71fa966e3a019b2fbc55f5a`, matching the expected SHA exactly.
- Artifact: `japan-2026-extraction`, artifact ID `16527888220`, containing `japan-2026-extracted.json` and `japan-2026-exceptions.json`.

Successful extraction counts:
| Constant | Records |
|---|---:|
| TASKS | 26 |
| POI_URLS | 232 |
| DAYS | 53 |
| LOCATIONS | 53 |
| HOTEL_INFO | 50 |
| DAY_TASKS | 28 |
| DAY_NOTES | 53 |
| CONTACTS | 8 |

Additional checks on the downloaded artifact:
- 53 day records, numbered 1–53.
- First day: 18.9.2026; last day: 9.11.2026.
- 235 POI rows and 285 timeline rows inside the day records.
- Exception report is an empty JSON array (`[]`).
- The two JSON files were downloaded from the Actions artifact and inspected; source SHA and expected SHA match.

The first two workflow runs failed: first because the workflow attempted to check out `main` even though the Japan repository's default branch is `master`; next due to numeric JavaScript object keys not being accepted by the literal parser. The workflow now checks out the immutable source commit and the parser preserves numeric object keys as their JavaScript string property names. The successful run demonstrates extraction of the eight configured constants, not yet full migration completeness or correctness of every cross-reference. The phase definitions, weather defaults, guide editorial content, source locations per record and detailed POI/map-link reconciliation remain outstanding.


## 34. Phase/weather extraction, parser tests and relationship audit

Expanded the read-only extractor to include:
- `phases` (9 progress-strip phase records);
- `WEATHER_ICONS` (8 SVG icon definitions);
- `WEATHER_DEFAULTS` (8 regional default-weather records).

The weather defaults refer to `WEATHER_ICONS.<name>`. The parser now supports only explicitly whitelisted symbolic member references, resolves those against the extracted icon map, and converts the resulting SVG back to a stable icon key in the JSON data. Other executable or unresolved references remain rejected.

Added `tools/test_extract_japan_2026.py` and made CI run nine unit tests before extracting the source. Tests cover nested literals, trailing commas, numeric object keys, Unicode, escaped apostrophes, comments, whitelisted symbolic references, unresolved references, executable expressions, duplicate keys and duplicate declarations. GitHub Actions run #48798190017 completed successfully; all 9 tests passed and the expanded extraction succeeded.

A subsequent relationship-audit run also completed successfully:
- Workflow run: [#48798357371](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48798357371)
- Artifact: `japan-2026-extraction`, ID `16527804071`
- Extracted data now includes `relationship_audit`.

Relationship findings from the downloaded artifact:
- 235 POI rows across 53 days, 219 distinct POI names.
- Five distinct day POI names have no key in `POI_URLS`: 21_21 DESIGN SIGHT, Mori Art Museum, National Art Center Tokyo, Roppongi Hills, Tokyo Midtown.
- Eighteen `POI_URLS` keys are not referenced by the daily POI lists. These may be legacy, hotel, area or other reference links; do not delete or reclassify without source review.
- `DAY_TASKS` exists for 28 days; the other 25 days have no daily task block. This is valid absence, not an extraction failure.
- `HOTEL_INFO` exists for 50 days; days 1, 52 and 53 have no hotel metadata, consistent with the previously inspected flight/transit days.
- `LOCATIONS` and `DAY_NOTES` each cover all 53 days.
- Nine phase records assign all 53 days exactly once. The ID `transit` is reused for inbound day 1 and outbound days 52–53. This is a confirmed source design issue for normalization: preserve the visible `FLT` label, but assign unique canonical IDs such as `inbound-transit` and `outbound-transit`.

The five POI names without map URLs and eighteen unused map URL keys are now explicit reconciliation items, not assumed errors. The next step is to trace them back to the source HTML and guide, classify whether they are intentional omissions or stale/standalone links, and then add record-level source locators. No changes have been made to Japan source data or Seoul `trip.json`.


### POI/map-link source trace

The five daily POI names without an explicit `POI_URLS` entry all occur in the Tokyo Roppongi Art Night day (day 44). The dashboard renderer explicitly falls back to a Google Maps search URL when a POI key is missing:
`POI_URLS[poi.name] || https://www.google.com/maps/search/?api=1&query=...`.
Therefore these five entries are not broken links in the current dashboard; they are deliberate or at least safely handled omissions. Preserve the fallback behavior in the new engine and do not invent five hand-maintained URLs as part of extraction.

The 18 unused map URL keys include hotel names, optional locations/areas and other destinations that are not in the 53 daily POI arrays. Their exact intended use is not established by this comparison alone. Retain them as standalone named map links during migration until their relationships to hotel/reference/guide sections are checked; do not discard them as dead data.


## 35. Source verification correction and guide/schema completion

**Correction to section 33/34:** the Roppongi Art Night POIs are on **day 44 (31 October 2026)**, not day 41. The earlier section 34 reference to day 41 was an incorrect inference from a raw HTML string position. The extracted JSON was inspected directly and identifies day 44 as `Tokyo – Halloween + Art Night`. The five names without explicit map URL keys are exactly:
- Roppongi Hills
- Tokyo Midtown
- National Art Center Tokyo
- Mori Art Museum
- 21_21 DESIGN SIGHT

The current dashboard renderer uses a Google Maps search fallback for these entries, so no missing-link defect is present.

The extracted exception report is **not empty**: it contains one medium-severity warning, `DUPLICATE_PHASE_IDS`, because `transit` is reused by phase record 1 (day 1) and phase record 9 (days 52–53). The earlier user-facing summary saying “0 exceptions” was inaccurate; the extraction succeeded because the workflow fails only on high-severity exceptions. Keep this warning visible until the canonical phase IDs are normalized.

Primary guide source inspection:
- `japan-travel-guide.html` blob SHA: `bdd22b32b25a2f8c1115f724106f1273976ca514`.
- Static editorial HTML, English document, no inline JavaScript, no anchor elements, remote Google Fonts import.
- Inventory: 1 cover, 1 TOC, 1 overview, 4 feature articles, 7 regional chapters, 53 day cards, 249 timeline rows, 225 note rows, 4 culture boxes, 4 feature boxes, 6 hotel spotlights, 1 practical reference page, 5 tables, 1 back cover.
- The guide's four feature articles are Onsen, Shimanami Kaido, Sakamoto Ryoma and Aogashima.
- The seven region chapters are Osaka, Kyoto, Lake Biwa, Shimanami, Kyushu, Tokyo and Okinawa.
- Day cards repeat structured date/title/subtitle/hotel/price/schedule/notes information, but are statically authored and not linked to the dashboard's data.
- The TOC includes manual page references; the overview contains manually authored summary metrics, including an approximate cycling-distance figure. These should not be silently treated as computed facts.
- Editorial prose, quotations, regional introductions, cultural callouts and hotel spotlights are authored content. They must be preserved as editorial blocks rather than synthesized from itinerary records.
- Practical transport reference tables are a mixture of structured rows and editorial notes; transport rows should be reconciled with dashboard data before normalization.

A schema proposal was added at `docs/MASTER_SCHEMA_PROPOSAL.md`. It defines a single normalized source model, stable IDs, provenance, day/timeline/POI/tag/task/stay/transport/weather entities, and a separate authored guide model. It also documents migration rules, validation gates and open decisions. It is explicitly a proposal and does not approve implementation.

The schema proposal is based on the verified Japan sources, but the following work remains before a final schema can be approved:
1. Field-level reconciliation of all 53 dashboard day records against the 53 guide day cards (dates, titles, hotels, price, schedule and notes), including a machine-readable difference report.
2. Trace the 18 map URL keys not referenced by daily POIs to their exact guide/reference usage; preserve them meanwhile.
3. Reconcile all five guide transport tables with dashboard transport/timeline records and classify which reference tables are editorial-only.
4. Add record-level source locators to the extractor output (constant name, array/object path and source line/offset) and harden JavaScript string escape handling with tests against actual source literals.
5. Review and approve the open schema decisions in `docs/MASTER_SCHEMA_PROPOSAL.md`.

No changes were made to the Japan reference files or Seoul `trip.json`; no engine implementation has started.


## 36. First automated dashboard ↔ guide comparison

Added `tools/compare_japan_guide.py`, a dependency-free HTMLParser-based read-only comparator. CI run [#48799519494](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48799519494) completed successfully and confirmed:
- 53 guide day cards;
- 53 dashboard day records;
- all 53 days paired by document order;
- 203 literal field differences reported by the initial comparator.

The initial differences include clearly editorial variants rather than proven itinerary contradictions. Examples:
- dashboard title `VIE → TPE` vs guide title `Vienna → Taipei`;
- dashboard subtitle `CI 064` vs guide subtitle `Departure day — CI 064 overnight`;
- dashboard accommodation display `On plane` vs guide `In-flight`;
- dashboard `Bus Most SNP → VIE` vs guide `Bus Most SNP → Vienna Airport`.

Other differences include schedule row counts (e.g. day 2: 7 dashboard timeline entries vs 6 guide entries) and note counts. These require day-by-day review to distinguish editorial compression/expansion from omitted or changed itinerary facts. The 203 count is a literal comparison count, not a count of 203 confirmed errors.

The first run's comparator step succeeded, but its artifact upload path contained a literal escaped newline, so only the extracted JSON was included in the uploaded artifact. The workflow path was corrected in commit `ae25b405777757caa7d8e229f4a7642e76675cf6`; a follow-up run with corrected artifact packaging has not yet been confirmed. Do not claim the guide-diff JSON artifact was downloaded or independently inspected until that rerun is confirmed.

The comparator is an initial audit tool, not yet a release gate. It currently compares text-normalized title/subtitle/hotel/timeline content and note counts; it does not yet semantically reconcile dates, prices, booking details, transport tables, or editorially rewritten descriptions. The comparison report must be improved before interpreting all differences.


## 37. Date-keyed guide comparison — verified report

The comparator was corrected and CI run [#48800713821](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48800713821) completed successfully. The uploaded artifact contains all three files: extracted data, exception report and `japan-2026-guide-diff.json`.

**Coverage**
- Dashboard: 53 days.
- Printable guide: 53 day cards.
- Matched by day-of-month + month: 53.
- Missing guide cards: 0.
- Extra guide cards: 0.

**Content inventory totals**
| Field | Dashboard | Guide | Net difference |
|---|---:|---:|---:|
| Timeline entries | 285 | 249 | 36 fewer in guide |
| Daily notes | 305 | 225 | 80 fewer in guide |

The order-preserving comparison reports 42 dashboard-only timeline candidates and 6 guide-only timeline candidates; 83 dashboard-only note candidates and 3 guide-only note candidates. It also pairs many entries as near/reworded (155 timeline pairs, 202 note pairs). These are *review candidates*, not confirmed omissions: the guide deliberately editorializes, condenses and adds descriptive context. The net totals are more robust than the row-level alignment, but do not tell us which omitted details matter.

Examples of useful operational details present in dashboard but not found in guide text:
- Day 14: teamLab Biovortex ticket confirmation and entry window; luggage-forwarding instruction for Hotel Sambancho; coin-locker note.
- Day 29: half-board dinner/check-in deadline at the Unzen accommodation.
- Day 42: Kousuke meeting time/place and monjayaki timing.
- Day 44–45: optional Roppongi Art Night overnight plan, late Halloween start and next-day early flight warning.
- Day 46: exact flight connection details and home-office start note.
These examples should be reviewed for whether the printable guide is expected to retain operational reminders or intentionally remain a curated editorial guide.

Hotel display differences are limited and mostly editorial:
- Day 1: dashboard says `On plane`, guide says `In-flight`.
- Days 14, 27, 29, 38–40, 43–45: guide appends meal-plan wording (breakfast/half-board) absent from the dashboard's collapsed hotel label.
- Days 52–53: transit/home display labels differ.
No accommodation booking was inferred from these display labels.

## 38. Five practical reference tables — trace against dashboard model

The primary guide contains five tables (all static HTML; no hyperlinks are embedded in the guide's table links):
1. **Flights:** 8 flight legs. Flight numbers and legs are represented in dashboard day timelines across days 1–2, 36, 46, 49 and 52. The guide splits the two day-46 legs into separate table rows; dashboard has both flight legs in one day's timeline. The table adds structured departure/arrival time, airline and flight number fields not modeled as first-class transport records in the dashboard.
2. **Rental cars:** 4 rental blocks (Kumamoto, Mishima/Izu, Miyakojima, Okinawa). Dashboard day tags and timeline entries show the relevant car-use periods; the guide table consolidates them into booking blocks with pickup/return times, rental company and notes. Those booking details are not consistently represented as structured dashboard data.
3. **Ferries/buses:** 3 rows (Yawatahama–Beppu, Yufuin–Kumamoto, Kumamoto–Shimabara). The first and third have corresponding explicit global tasks; the guide adds timetable/operator or booking detail. These should become transport segments, with task status linked rather than duplicating the route as free text.
4. **Meetings:** 8 people/appointments. The names and dates correspond to the 8 dashboard `CONTACTS` records, but the guide presents a richer table with location/status/Keigo columns. The dashboard contact objects currently use `name`, `when`, `day`, `note`.
5. **Useful links:** 5 named links. These are a separate reference list and should become stable `links` records rather than be forced into POI URLs or daily timeline entries.

This confirms the proposed schema needs explicit transport segments, contact appointment fields and a general links collection. The printable guide must not be populated only from daily timeline text if the aim is to preserve all booking-level transport details.

## 39. Map URL key classification — current findings

Of the 18 `POI_URLS` keys not used by daily POIs:
- 9 match an accommodation name used in daily hotel labels: CANDEO Hotels Fukuyama, APA Nagasaki Dejima, Welina Hotel Dotonbori, Hotel The Cube Naha, Smile Hotel Miyakojima, Container House Villa, Hotel Grateful Takachiho, Hotel Sambancho and JISCO Hotel.
- 9 are general/optional place or area links: Mt. Fuji World Heritage Centre, Kawazu Loop Bridge, Shimokitazawa, Kichijoji, Inokashira Park, Tokyo, Kawazu Seven Waterfalls, Fuji Five Lakes and Tsukishima.
The distinction is provisional: matching a hotel display name establishes a likely accommodation-map use, not proof of a direct renderer reference. Keep all 18 links as standalone records until the source UI/reference usage is traced.

## 40. Current CI state and remaining audit work

The latest successful workflow is [#48800713821](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48800713821). It ran the literal extractor, the existing 9 parser unit tests, date-keyed dashboard/guide comparison and uploaded all reports.

Still required before schema approval:
1. Human classification of dashboard-only timeline/note candidates into operationally essential, optional, editorially condensed and obsolete.
2. Exact source-usage trace for the 18 map links and a final reconciliation of README's stated 231 map links vs 232 extracted keys.
3. Record-level source locators and expanded JavaScript escape tests in the extractor.
4. A semantic reconciliation of the guide's transport, accommodation and contact tables against the dashboard records.
5. Review of the schema's open design decisions.

No engine implementation or Seoul `trip.json` migration has started.


## 41. Extractor provenance and JavaScript string handling

The read-only extractor now emits exact source offsets and line ranges for all 11 extracted constant declarations. It additionally emits per-day locators for all 53 `DAYS` records using the source object's `day` number. Verified from artifact of successful CI run [#48801362249](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48801362249):
- 11/11 constants have source locators.
- 53/53 day records have a `DAYS[day=N]` path, byte/string offset and source line.
- Day 44 locator resolves to source line 2906 in the pinned dashboard file.
- The extraction counts remain unchanged and source SHA remains pinned/verified.

The JavaScript string decoder was hardened to support common ECMAScript escapes while preserving literal Unicode: newline, carriage return, tab, backspace, form feed, vertical tab, null, escaped quotes/backslashes/slashes, hex escapes, four-digit Unicode escapes, code-point escapes and line continuations. Legacy octal escapes are rejected explicitly. The lexer was adjusted to recognize escaped line continuations.

The test suite now contains 12 tests. The first test runs exposed incorrect test fixture escaping and a lexer limitation for line continuations; both were corrected. The successful run #48801362249 confirms the updated suite and extraction pass. This does not establish that every possible JavaScript expression is supported: the extractor intentionally remains a strict literal-only subset and fails closed on executable syntax.

**Provenance limitation:** constant-level locators cover all extracted groups, but individual record-level locators are currently emitted only for the 53 day records. Other arrays/maps (tasks, POI URL entries, hotel metadata, notes, contacts, phases and weather defaults) still have constant-level locators only. Extend record locators for these groups before declaring record-level provenance complete.

## 42. Remaining source/reference limitations

- README contains two statements claiming 231 verified Google Maps links; the pinned `POI_URLS` constant contains 232 unique keys. The source parser's count is deterministic, but the documentation discrepancy remains unresolved; do not silently change the README or discard one key.
- `ROZVRH.xlsx` exists in the pinned Japan repository. The GitHub text-fetch endpoint rejects it as non-UTF-8; it has not yet been decoded or inspected as a workbook. Therefore it has not been used to validate hotel prices, booking statuses or day-by-day source details.
- The 18 unused map keys are provisionally classified as 9 accommodation-name matches and 9 general/optional location matches. Matching a hotel label is not proof of renderer usage; all 18 must be retained until exact code usage is traced.
- The 5 guide reference tables have been inventoried and their record families mapped, but detailed row-by-row field reconciliation is still required (particularly rental company/pickup details, ferry/bus operator/times and the useful-link table).


## 43. Seoul pilot mapping and recommended schema decisions

Added two review documents:
- `docs/SEOUL_2027_MIGRATION_MAP.md`: maps the current Seoul pilot's 9 nested day records, 4 chapters, 8 global tasks, 3 transport records and 2 contacts to the proposed normalized model. It records compatibility issues such as mixed hotel string/object shapes, nested and global tasks, fixed tag validation and sparse transport/contact fields.
- `docs/MASTER_SCHEMA_DECISION_RECOMMENDATIONS.md`: proposes defaults for the currently open schema decisions (shared locations, global task identity, optional editorial modules, manual TOC page numbers, separate local user state, timezone-aware transport, separate accommodation/stay records, extensible tags, and distinct phases vs editorial chapters).

These are design artifacts only. They do not change Seoul's current trip data, templates, build output or deployed site. The open decisions remain subject to user review and approval.


## 44. Audit scope closure and Master Schema 1.0 design consolidation

The user confirmed the priorities for closing the reference audit:
- The `ROZVRH.xlsx` workbook is not required for the architecture decision and is excluded from the remaining audit scope.
- Detailed classification of dashboard-only notes and guide omissions is not required for schema design.
- Tracing unused map URL records is not required for schema design.
- The audit should focus on capturing and applying the reference schema principles, then move toward completion.

Accordingly, the following items are explicitly **not release blockers for Master Schema 1.0 design approval**:
- Inspection of `ROZVRH.xlsx`.
- Semantic classification of editorially omitted or shortened daily notes.
- Reconciliation of unused map URL records and the README 231/232 documentation count.

These source details must not be silently discarded if a later trip migration touches them. They are simply outside the architecture approval gate and can be preserved or handled as migration-specific provenance/warnings.

The consolidated schema decisions are now recorded in:
- `docs/MASTER_SCHEMA_PROPOSAL.md` — consolidated Master Schema 1.0 design candidate and normative ownership boundaries.
- `docs/MASTER_SCHEMA_DECISION_RECOMMENDATIONS.md` — decision record aligned with the consolidated candidate.
- `docs/SEOUL_2027_MIGRATION_MAP.md` — read-only compatibility map for the Seoul pilot.

The architectural conclusions retained from the reference audit are:
1. One canonical normalized trip data model feeds both the interactive dashboard and printable editorial guide.
2. Dashboard and guide are independent renderers; authored guide prose remains separate from operational itinerary facts.
3. Each trip project carries a pinned, local engine version and assets; no central runtime dependency.
4. Days, phases, locations, tasks, accommodations/stays, transport segments, contacts and links have stable identities and explicit references.
5. Presentation configuration and renderer implementation are separate from trip facts.
6. User interaction state is local and separate from canonical trip data.
7. Weather has explicit location references, seasonal fallback and optional live data.
8. Generated outputs are never manually edited; data-only updates are validated and rebuilt.
9. Structural, functional, responsive visual, print and offline/PWA checks are release gates.

**Current status:** reference audit scope is closed for the purpose of defining the Master Schema. The consolidated design is ready for explicit user approval. No engine implementation, Seoul `trip.json` migration or published-output change has been started by this closure.
