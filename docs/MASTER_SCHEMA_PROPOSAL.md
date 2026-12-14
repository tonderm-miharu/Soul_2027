# Master Trip Schema 1.0 — Proposal (not approved)

**Status:** Consolidated Master Schema 1.0 design candidate; ready for final user approval.  
**Reference fixture:** `tonderm-miharu/japan2026`, source commit `3173b220e079ddd99bee845bb7ec4570c0f1fde8`.  
**Scope:** Shared data contract for the interactive itinerary dashboard and the editorial printable guide.  
**Implementation status:** Not started. This document does not authorize engine implementation or migration of Seoul `trip.json`.

## 1. Design principles

1. One canonical, normalized `trip.json` is the source for both outputs.
2. Dashboard and guide are independent renderers over the same validated model; the guide may contain authored editorial material not shown in the dashboard.
3. Generated HTML is build output and must never be manually edited.
4. Trip data is separated from engine/theme/renderer code. Data edits must not change design.
5. Every project pins its own engine version and assets; no runtime network dependency on a central engine.
6. Confirmed facts, options, open questions and tasks are represented explicitly, not inferred from prose.
7. Preserve provenance during import: source file SHA, source constant/section, source day number, original legacy values and migration warnings.
8. Unknown optional fields/extensions should be preserved or explicitly warned about; never silently drop source information.
9. Absence is valid where the reference has no record (e.g. hotel metadata on transit days).
10. A successful parse is not proof of semantic correctness. Validation includes relationships and human review.

## 2. Proposed top-level shape

```json
{
  "schema_version": "1.0",
  "engine_version": "1.0.0",
  "trip": {},
  "presentation": {},
  "phases": [],
  "days": [],
  "locations": [],
  "accommodations": [],
  "stays": [],
  "tasks": [],
  "contacts": [],
  "transport_segments": [],
  "links": [],
  "weather": {},
  "guide": {},
  "provenance": {}
}
```

All entities use stable string IDs. IDs are independent of display names, dates, array order and text. Dates use ISO 8601 local calendar dates (`YYYY-MM-DD`); timed events use local wall time plus an explicit IANA timezone. Money is numeric with ISO currency and explicit price basis.

## 3. Core trip and presentation metadata

- `trip`: title, short title, subtitle, start_date, end_date, timezone, home_timezone, language, country, day_count (derived/validated rather than independently maintained).
- `presentation`: dashboard theme tokens, typography asset references, accent/phase palette, logo/mark and display preferences. The Japan dashboard and editorial guide have distinct intentional typography systems; do not collapse them into one font theme.
- `phases`: stable unique `id`, display `label`, `region_id`, `start_day_id` / `end_day_id` or explicit ordered `day_ids`, color token, optional short description. Repeated display labels are allowed; IDs must be unique.
- `locations`: stable ID, canonical name, optional Japanese name, address, coordinates, timezone, region, map query/URL and optional descriptive metadata. Daily POIs reference a location ID; inline coordinates are accepted by the import adapter then normalized.

## 4. Day and schedule model

Each day has a stable ID and unique sequential `number`, ISO date, weekday (derived), title, subtitle, phase ID, region ID, tags, optional home-office blocks, ordered timeline entries, POI references, accommodation/stay reference, notes and task references.

Timeline entry:
- stable ID, optional local start/end time or display label (the source includes values such as `Daytime`, `Evening`, and empty time);
- text/description;
- optional type/category. Preserve unknown or empty legacy values; do not reject them or coerce them into a guessed category;
- optional location ID, transport reference, status and provenance.

POI/day stops:
- stable ID, location ID, order, optional category, optional planned/actual status and optional display note.
- Map URL resolution order: explicit POI URL, location map URL, then Google Maps search fallback using the location name and trip country. This preserves the Japan dashboard's current fallback for five Roppongi Art Night POIs without dedicated `POI_URLS` keys.

Notes:
- stable ID, text, explicit semantic kind (`info`, `tip`, `warning`, `highlight`, etc.), optional visibility and provenance.
- Legacy CSS classes `warning` and `tip` can map directly; unclassified notes remain `info`. Do not infer semantic type from arbitrary keywords without review.

Tags:
- extensible registry with stable ID, label, icon, color and filter visibility. Unknown tags generate a warning, not data loss. Japan values include `bike`, `car`, `fest`, `flight`, `ho`, `meet`, `onsen`.

## 5. Accommodation, stays and money

Separate an accommodation entity (hotel/ryokan/hostel/other property) from a stay (specific date range/booking) and from a day display label. A flight or airport-transit label such as `In-flight` is not a hotel booking.

Accommodation entity:
- stable ID, name, address/location, coordinates, website/map/provider URLs, contact details.

Stay:
- stable ID, accommodation ID, check-in/check-out dates, booking status, provider, booking reference (sensitive; do not include unless explicitly needed), payment status, meal plan, cancellation deadline/policy, room/booking notes and source provenance.

Money:
- `amount`, `currency`, `basis` (`per_night`, `total`, `per_person`, `unknown`), optional tax/fee inclusion and display override.
- Keep `legacy_price_text` during migration until the amount, currency and basis are confirmed. Never parse ambiguous strings into canonical monetary values without review.
- Day price display and stay totals must not be double-counted.

## 6. Tasks, contacts, transport and links

Tasks have stable ID, title/text, status (`open`, `in_progress`, `done`, `cancelled`), priority as a separate field, optional due date/time, category, day/phase/location references, URL and provenance. Legacy `priority: 'done'` and `done: true` map to status `done`; original values are retained in provenance. Canonical tasks require explicit IDs. Import-generated IDs require review and then become permanent.

Contacts have stable ID, name, organization/role, communication details, relevant dates, related day/phase IDs, status and notes. Confirmation status is structured, not embedded only in prose.

Transport segments are first-class entities and are referenced by timeline entries and/or days. Support flights, rail, bus, ferry, rental car, bicycle and local transit with mode-specific fields: route endpoints, operator, service/flight/train number, local departure/arrival date-times, booking state, price/currency, URL and notes. Guide transport tables are rendered from these records with mode-appropriate columns; do not force all transport into a flight-shaped row.

Links have stable ID, label, URL, category, related entity IDs, status and optional editorial grouping. Retain standalone map links even when not referenced by a daily POI until their purpose is checked.

## 7. Weather model

- Trip-level provider/configuration, attribution, forecast horizon and cache policy.
- Explicit weather location/coordinates for each day or region; do not derive it from the first POI.
- Regional/month seasonal defaults as structured records (icon key, description, min/max temperature and any other fields actually present).
- Live forecast is optional enhancement. Failure must not prevent startup or guide generation.
- Preserve Japan reference behavior: Open-Meteo forecast plus 24-hour cache and regional/month baseline fallback. Do not silently replace it with Seoul's historical archive API.
- Provider attribution/licensing and API terms must be rechecked before engine implementation.

## 8. Editorial guide model

The printable guide contains both data-driven repeated components and authored editorial content. Proposed structure:

- `guide.cover`: Japanese title/kanji, subtitle, date label, day-count display, feature labels, hanko/ornament tokens.
- `guide.toc`: ordered sections and entries with references to feature/region/reference content. Page numbers remain explicitly manual/reviewed until a reliable PDF pagination pipeline exists.
- `guide.overview`: authored intro/summary and optional explicitly defined statistics. Derived counts (days, regions, stays) must be calculated from canonical data. Estimates such as `~300 Km by Bike` must be marked editorial/estimated, not represented as exact computed values.
- `guide.features[]`: stable ID, category, title, subtitle, lead, ordered rich-text blocks (paragraphs, headings, quotes, lists, callouts), quote attribution and optional related locations/days.
- `guide.regions[]`: phase/region reference, chapter title, kanji, date display, optional six-digit hex color fallback, authored intro, ordered culture boxes/callouts and day membership. Existing reference themes are derived from semantic region IDs and the pinned stylesheet; do not store CSS class names as trip data. The 7 regional chapter intros and their cultural framing remain authored prose.
- `guide.hotel_spotlights[]`: separately authored editorial blocks linked to accommodation IDs where known. Do not infer these from stay records.
- `guide.reference_sections[]`: authored tables and practical notes. Transport schedule rows should be data-driven from transport segments; other reference tables can remain authored until normalized.
- `guide.back_cover`: quote, attribution and closing mark.

Rich text should use a constrained, safe block schema (paragraph, heading, quote, list, callout, table) rather than raw HTML. Renderer controls all markup and CSS. Avoid storing CSS classes as semantic content.

## 9. Japan guide audit — observed inventory

Primary reference is `japan-travel-guide.html` (blob SHA `bdd22b32b25a2f8c1115f724106f1273976ca514`). It is a static editorial HTML document, `lang="en"`, with no inline JavaScript and no anchor elements. It imports Google Fonts remotely.

Observed structure:
| Component | Count |
|---|---:|
| Cover | 1 |
| TOC | 1 |
| Journey overview | 1 |
| Feature articles | 4 |
| Regional chapters | 7 |
| Day cards | 53 |
| Timeline rows | 249 |
| Note rows | 225 |
| Culture boxes | 4 |
| Feature boxes | 4 |
| Hotel spotlights | 6 |
| Practical reference page | 1 |
| Reference tables | 5 |
| Back cover | 1 |

Feature articles: The Art of Onsen; Shimanami Kaido; Sakamoto Ryoma; Aogashima.  
Regional chapters: Osaka; Kyoto; Lake Biwa; Shimanami; Kyushu; Tokyo; Okinawa.

The guide uses Inter, Playfair Display, Noto Serif JP and JetBrains Mono; A4 page size with 10 mm margins. Its design system is separate from the dashboard's dark UI. It has static TOC page numbers and editorial statistics, so pagination and estimates require explicit editorial review.

## 10. Migration rules and confirmed edge cases

1. 53 day numbers occur exactly once; source period is 18 Sep–9 Nov 2026.
2. The 9 legacy phase records cover all 53 days exactly once, but legacy ID `transit` is reused for inbound and outbound sections. Migration creates unique IDs while retaining the visible `FLT` label.
3. 50 hotel metadata records; days 1, 52 and 53 have none. This is valid.
4. 28 daily-task blocks; 25 days have no separate day-task block. This is valid.
5. 53 day-location records and 53 day-note records.
6. 235 POI rows / 219 unique names. Five names in the Roppongi Art Night day lack explicit POI_URLS entries; current dashboard safely falls back to Google Maps search. Preserve fallback.
7. 18 map URL keys are not referenced by daily POIs. Keep as standalone links until reviewed.
8. Timeline type may be missing/empty; preserve it.
9. Japan uses `fest` tag; Seoul's current validator did not accept it. Registry must be extensible.
10. Legacy task completion may be stored in `done` or `priority: 'done'`; normalize to status, preserve provenance.
11. Region date labels in editorial HTML are display copy and may overlap at boundaries; canonical day-to-phase membership, not printed date-range text, determines membership.
12. The guide and dashboard are independently authored today. Do not claim that they already share one source model.

## 11. Validation gates before Engine 1.0 implementation

### Structural
- JSON schema validation; stable IDs; uniqueness; referential integrity; ISO dates/timezones; enum/extension policy.
- Exactly one day per day number; no missing or duplicated trip dates unless explicitly allowed.
- Phase day coverage exact; phase IDs unique.
- No orphaned references except explicitly allowed optional references.
- Money values have currency and basis; ambiguous legacy strings remain unparsed.

### Migration
- Compare source/extracted counts and day-by-day records.
- Reconcile all 235 POI rows and 232 map keys; preserve intentional fallback/standalone links.
- Compare dashboard and guide dates/titles/hotels/schedules/notes for all 53 days; produce a field-level difference report, not only count equality.
- Editorial content inventory and manual approval for authored prose, quotes and estimates.
- Provenance for each migrated entity and warning report for unresolved mappings.

### Rendering/release
- Dashboard and guide built from same fixture.
- Visual screenshot regression at desktop, tablet and mobile against Japan reference; exact viewport/browser/font setup recorded.
- Print/PDF comparison at A4, page breaks and TOC page references reviewed.
- Functional interaction tests for filters, search, calendar, task persistence, modals, weather failure/cache, clocks, progress navigation and print.
- PWA tests: install/update/offline/reload/cache migration on desktop Chromium and iOS Safari.
- Local pinned fonts/assets with license and checksum; no unreviewed remote dependencies.
- All automated tests pass and human review signs off. No claim of pixel identity without screenshot comparison.

## 12. Open decisions requiring user approval

- Whether the schema should use one `location` entity for POIs, transport endpoints and hotel addresses, or separate typed entities with a shared geographic base.
- Whether tasks are canonical global entities referenced by days, or day-local tasks that can optionally be promoted globally.
- Which editorial guide blocks are required in every future trip versus optional modules.
- Whether guide page references remain manual or a PDF toolchain will calculate them.
- Whether to retain dashboard-local task completion in localStorage or persist trip task status in `trip.json` (recommended: do not write user progress into generated source data; use a separate local state store).
- Exact canonical IDs and date/time treatment for transport segments spanning midnight/timezones.
- Which guide reference tables beyond transport should be structured data versus authored tables.

No engine implementation or Seoul trip-data migration should begin until the consolidated design is explicitly approved.


## 13. Consolidated v1.0 decisions

The following defaults resolve the design choices listed in section 12. They are the recommended normative contract for Master Schema 1.0; they do not authorize implementation by themselves.

| Topic | Master Schema 1.0 decision |
|---|---|
| Geographic identity | Use one shared `locations[]` collection. POIs, day locations, accommodation addresses, transport endpoints and weather locations reference location IDs. Accommodation, transport and POI remain separate typed domain entities. |
| Day structure | Store days as one top-level ordered `days[]` collection. Each day has a stable ID, sequential day number, ISO date and explicit phase/region references. Do not nest the canonical day records inside chapters. |
| Operational phases vs guide regions | Keep `phases[]` and `guide.regions[]` separate. A phase controls itinerary grouping/progress; a guide region controls editorial chapter title, intro, callouts and chapter order. They may reference each other. |
| Tasks | Use one canonical global `tasks[]` collection with stable IDs. Days and phases reference task IDs. A task can be day-specific without being a duplicate day-local object. Status and priority are separate fields. |
| Task completion | Store completion and other mutable UI state outside canonical `trip.json`, in project-local browser storage keyed by trip ID and task ID. The source itinerary remains unchanged by user interaction. |
| Accommodation | Separate `accommodations[]` (property), `stays[]` (booking/date range) and day-level display labels. Transit/flight labels never imply a stay. |
| Transport | Use first-class `transport_segments[]` with mode-specific fields. Departure and arrival are local date-times with explicit IANA timezones. Timeline entries and guide tables reference the same transport segment instead of copying route facts. |
| Contacts and links | Use canonical `contacts[]` and `links[]` collections with stable IDs. Appointment/status details are structured only when supported by source data; otherwise preserve authored notes. |
| Presentation ownership | Theme, fonts/assets, clocks, filters, icons and display options belong to `presentation` (including clock labels and IANA zones). They are not trip facts. |
| Editorial guide | Guide modules are optional and separately authored. Repeated day/transport/accommodation facts reference canonical entities; features, regional prose, quotes, callouts, hotel spotlights and editorial advice remain authored guide content. |
| TOC pagination | Page references remain manually reviewed in v1.0. No automatic page-number calculation is assumed. |
| Weather | Weather configuration is optional; each day/phase uses an explicit weather location reference. Seasonal defaults remain the fallback and live forecasts are optional. Weather failure must not break rendering. |
| Tags and extensions | Use an extensible project tag registry. Unknown tags/optional fields are preserved and reported as warnings, not silently discarded or allowed to change layout. |
| Provenance | Imported entities retain source identity, source locator where available, original values and approved transformation notes. Provenance is not consumed by renderers. |

### Canonical ownership boundaries

- `trip.json` owns canonical trip facts and authored guide content.
- The pinned engine owns validation, rendering, interactions and build behavior.
- `presentation` owns visual configuration and asset references, not renderer code.
- Generated HTML/PDF is build output only.
- Project-local browser state owns task completion, expanded/collapsed cards, filters and last-selected view.
- Migration tooling owns source mapping, provenance and exception reports.

### Required build/release contract

A project is publishable only when:
1. Its `schema_version` and pinned `engine_version` are declared and supported.
2. Structural validation, stable-ID uniqueness, date ordering and reference integrity pass.
3. The dashboard and printable guide build from the same canonical trip data.
4. A data-only change does not modify engine code, theme assets or renderer templates.
5. Functional, responsive visual-regression, A4 print and offline/PWA checks pass for the pinned engine release.
6. Any intentional visual/behavioral deviation from the Japan reference is explicitly documented and approved.

### Migration scope boundary

The Japan 2026 source audit and Seoul 2027 migration map establish the architectural principles and representative legacy shapes. They do not require every editorial difference, unused reference link or historical note to be normalized before the schema can be approved. Such details are handled during a specific trip migration, with source preservation and warnings where necessary.

### Approval

This document is now the consolidated design candidate. The remaining gate is user approval of Master Schema 1.0. Until that approval, do not create the engine, migrate Seoul `trip.json`, or change published project outputs.
