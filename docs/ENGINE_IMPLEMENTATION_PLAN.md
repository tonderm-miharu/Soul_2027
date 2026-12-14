# Master Trip Engine 1.0 — implementation architecture

**Status:** Approved implementation plan. Master Schema 1.0 was approved by the project owner on 2026-12-11.  
**Canonical contract:** `schema/master-trip.schema.json`  
**Reference design:** Japan 2026; **pilot:** Seoul 2027.

## 1. Implementation objectives

- Preserve the Japan 2026 dashboard's visual language and interaction model as the reference.
- Produce the interactive dashboard and editorial A4 guide from one normalized trip document.
- Keep every project self-contained with a pinned local engine and assets.
- Make routine itinerary updates data-only.
- Keep the current Seoul 2027 published outputs stable until a migrated build passes the release gates.

## 2. Repository target layout

The engine is copied into each trip repository. A project must build without fetching engine code at runtime.

```text
trip-project/
  trip.json
  schema/
    master-trip.schema.json
  engine/
    ENGINE_VERSION
    build.py
    validate.py
    render/
      dashboard/
      guide/
    runtime/
      itinerary.js
      itinerary.css
      guide.css
      sw-template.js
    assets/
      fonts/
      icons/
    tests/
      fixtures/
      test_validation.py
      test_build.py
  docs/                 # generated output only
  migration/
    source-map.json
    migration-report.json
```

This is the target architecture, not a claim that these directories have already been created. The Japan extraction tools and historical audit documents remain outside the runtime engine.

## 3. Build pipeline

1. Read UTF-8 `trip.json` and the project's pinned engine version.
2. Validate JSON against the pinned Master Schema.
3. Run semantic validation: stable-ID uniqueness, all references, day ordering/numbering, phase coverage, valid timezone identifiers, stay ranges, transport endpoints and tag references.
4. Normalize values into an internal read-only build model. Preserve provenance and unknown extension data; do not let it alter layout.
5. Render dashboard HTML and guide HTML independently from that same model.
6. Generate manifest, icons and service worker with project-scoped cache namespace.
7. Write all outputs to a staging directory.
8. Run output smoke tests; publish/copy to `docs/` only after every required check passes.

A failed build must leave the last known-good `docs/` output untouched.

## 4. Module boundaries

| Module | Responsibility |
|---|---|
| Schema validator | Structural JSON contract and supported schema/engine version checks. |
| Semantic validator | Uniqueness, dates, relationship integrity, timezones and cross-entity rules. |
| Normalizer | Read-only canonical model; legacy adapters are separate from canonical validation. |
| Dashboard renderer | Screen layout, day cards, progress, navigation, calendar, filters, tasks and secondary views. |
| Guide renderer | A4 editorial pages, TOC, region chapters, features, day cards and reference sections. |
| Asset manager | Local pinned fonts/icons, licenses, checksums and manifest. |
| PWA builder | Per-project cache namespace, precache list, offline fallback and update lifecycle. |
| Migration adapter | Source-specific conversion with provenance and exception report; never part of runtime rendering. |
| Test harness | Unit, semantic, functional, screenshot, print and offline/PWA release checks. |

## 5. Versioning and compatibility

- `schema_version` identifies the data contract.
- `engine_version` identifies the exact local renderer/validator implementation.
- Engine releases use semantic versioning. Patch releases fix defects without changing the schema; minor releases add backward-compatible capabilities; major releases require an explicit data migration.
- Each project pins its own engine files and checksums. No CDN or central engine runtime dependency is allowed.
- A build must fail clearly if the declared schema or engine version is unsupported.

## 6. User-state separation

Task completion, expanded/collapsed day cards, filters, current view and other transient preferences live in browser-local storage under a namespace derived from trip ID and task ID. These values never modify `trip.json` or generated HTML. Cross-device sync/export is out of scope for v1.0.

## 7. Security and resilience

- Escape all user-authored strings in HTML and safely serialize embedded JSON.
- Validate external URLs and reject executable URL schemes.
- Treat rich-text guide blocks as structured content, never raw HTML.
- Treat missing optional fields as valid; unknown optional fields are preserved and surfaced as warnings.
- Weather/news and other live services are optional enhancements; failures must not prevent the dashboard or guide from building.
- Service-worker cache names are namespaced by project ID and engine version; activation must not delete unrelated applications' caches.

## 8. Release gates

### Data and build
- JSON Schema validation passes.
- Semantic validation reports zero errors and only reviewed warnings.
- All entity IDs are unique and every required reference resolves.
- Dashboard and guide build from one canonical input.
- Build is deterministic for unchanged input, engine and assets.
- A failed build does not overwrite known-good outputs.

### Reference fidelity and behavior
- Capture Japan reference screenshots at fixed desktop, tablet and mobile viewports.
- Compare header, progress strip, day cards, timeline, POIs, sidebar, filters, modals and navigation.
- Verify search/filter behavior, calendar navigation, task state, clocks, countdown and print expansion.
- Compare A4 guide typography, page breaks, cover, TOC, editorial modules and day cards.

### Offline/PWA
- Desktop Chromium install/update/offline/reload checks.
- iOS Safari Add to Home Screen and offline launch checks.
- Verify every required font and asset is locally available.
- Verify stale cache migration and project-scoped cleanup.

No claim of pixel-identical output is permitted until screenshot comparisons have actually passed.

## 9. Implementation sequence

### Phase A — contract and validator
- Finalize schema definitions and examples.
- Implement structural and semantic validator.
- Add positive and negative fixtures and CI checks.

### Phase B — engine skeleton
- Introduce versioned local engine directory.
- Implement deterministic build/staging and no-overwrite-on-failure behavior.
- Keep existing Seoul pipeline available until the new engine can build a neutral fixture.

### Phase C — reference renderers
- Rebuild dashboard and guide components against the Japan reference.
- Capture and compare visual baselines.
- Complete responsive, print and PWA tests.

### Phase D — Seoul pilot
- Write a read-only migration adapter from current Seoul `trip.json` to Master Schema 1.0.
- Produce migration report and review all unresolved mappings.
- Build candidate outputs to a staging location; do not replace published `docs/` until visual and functional gates pass.
- Switch published outputs only after explicit review of the candidate.

## 10. Current implementation checkpoint

- [x] Master Schema 1.0 approved.
- [x] Canonical JSON Schema file added.
- [x] Canonical example trip added and validated in CI.
- [x] Target engine architecture and release gates documented.
- [x] Schema and semantic validator implemented.
- [x] CI contract tests added.
- [x] Versioned local engine skeleton created (validation and deterministic data-staging checkpoint).
- [ ] Japan reference renderer rebuilt and compared.
- [x] Seoul legacy migration adapter and staging candidate build (candidate remains unapproved; source is explicitly sample data).


### Phase A progress — 2026-12-11

Implemented:
- `schema/master-trip.schema.json` — Draft 2020-12 JSON Schema contract.
- `schema/master-trip.example.json` — minimal representative canonical trip.
- `tools/validate_master_trip.py` — structural JSON Schema validation plus semantic checks for chronological dates, sequential day numbering, phase membership, key entity references, IANA timezone identifiers, stay ranges and related records.
- `tools/test_validate_master_trip.py` — positive fixture and negative semantic tests.
- `requirements-dev.txt` — validation dependency.
- `.github/workflows/master-schema-validation.yml` — CI compilation, unit tests, example validation and schema JSON parse.

CI run [#48808336656](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48808336656) completed successfully. It confirms the current example passes structural and semantic validation and the unit tests pass. This does not yet validate the existing legacy Seoul `trip.json`, which intentionally remains in its pre-migration shape.

Next: harden schema edge cases, then create the local engine skeleton and deterministic staging build before writing the Seoul migration adapter.


### Phase A/B progress — 2026-12-11

Additional validation hardening:
- Nested IDs are checked for uniqueness within each day's timeline, stops and notes.
- Presentation tag IDs and guide region/feature/hotel spotlight/reference section IDs are checked for duplicates.
- Cross-reference checks now include day and phase guide-region links, guide feature day/location references, reference-section transport references and seasonal weather fallback region references.
- Five regression tests cover nested duplicate IDs, duplicate tags and invalid guide/weather references.

Local engine skeleton:
- `engine/ENGINE_VERSION` pins the project-local engine at `1.0.0`.
- `engine/validate.py` is a local copy of the canonical validator; the runtime build does not import from `tools/`.
- `engine/build.py` validates the canonical input, checks the pinned engine version and creates deterministic `trip.canonical.json` and `build-manifest.json` in a staging directory.
- Staging output is kept outside `docs/`; invalid input is rejected before the previous staging build is replaced.
- Dashboard and editorial guide renderers are explicitly marked pending. This checkpoint is a data-validation/staging build, not a rendered trip site.

CI run [#48809056855](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48809056855) completed successfully. It compiled the local engine, ran the semantic and staging tests, validated the example trip and completed a staging-build smoke test.

Next: implement the canonical read-only build model and renderer interfaces, then rebuild the Japan reference dashboard and guide against the model. Seoul migration remains deferred until those renderers and their release gates are ready.


### Shared renderer model checkpoint — 2026-12-11

- `engine/model.py` now builds a read-only, renderer-friendly view model from the validated canonical document.
- Canonical references are resolved for day locations, weather locations, stays/accommodations, phases, guide regions, timeline locations/transport segments, stop locations and day tasks.
- Phase groups reuse the same resolved day view models as the flat itinerary; renderers therefore do not need to independently reconstruct relationships.
- `dashboard_context()` and `guide_context()` expose separate, stable input contracts while sharing the same canonical trip/day data.
- `engine/build.py` now stages both `trip.canonical.json` and `build-model.json`; the manifest hashes both inputs/outputs and identifies this as a renderer-model staging build.
- Added model tests for input immutability, day ordering, resolved phase/day links, accommodation resolution and shared dashboard/guide day data.

CI run [#48809633749](https://github.com/tonderm-miharu/Soul_2027/actions/runs/48809633749) passed the updated engine/model test suite and staging smoke test.

Remaining renderer work is substantial: actual dashboard and editorial HTML rendering, data-driven templates, visual/interaction parity against Japan 2026, A4 print validation and offline packaging. No Seoul migration or published output changes have been made.


### First renderer foundation checkpoint — 2026-12-11

Implemented:
- `engine/renderers/dashboard.py` renders an interactive HTML itinerary from the dashboard context: searchable day cards, tag filters, expandable details and browser-local task completion.
- `engine/renderers/guide.py` renders a separate A4-oriented editorial guide from the guide context, including cover, regional chapters and day entries.
- Both renderers consume the same normalized build model; user-authored text is HTML-escaped and embedded dashboard configuration is serialized safely.
- `engine/build.py` now stages `itinerary.html` and `guide.html` alongside canonical data, build model and manifest. The manifest records output hashes and explicitly marks Japan-reference parity as not yet compared.
- Renderer and build tests cover HTML output, print sizing, local task state, deterministic output and failure-safe staging.

The Japan 2026 dashboard reference was re-inspected at pinned commit `3173b220e079ddd99bee845bb7ec4570c0f1fde8`. Its source contains the established dark visual tokens, responsive layout, search/filter/navigation controls, modal views, task persistence, timezone clocks, countdown, weather/news modules and print behavior. The current renderer is intentionally only a foundation: it does not yet reproduce the complete feature set or pass screenshot/interaction parity checks.

No legacy Seoul data or published `docs/` output was modified. The next checkpoint is systematic component/interaction parity work against fixed Japan reference screenshots, then editorial guide parity and print validation.


### Editorial renderer expansion checkpoint — 2026-12-11

The first editorial renderer now consumes the authored guide structures defined by Master Schema 1.0:
- optional contents list with explicitly authored page references and section anchors;
- editorial feature pages and rich content blocks (paragraph, heading, quote, list, callout and table);
- regional introductions and callouts;
- hotel spotlight pages and reference sections;
- optional back cover content;
- overview introduction, highlights and statistics.

All authored text is HTML-escaped before rendering. The renderer keeps manual TOC page references as authored; it does not attempt to infer print pagination.

Regression tests cover contents anchors, feature rendering, rich-block escaping, reference sections and back-cover text. CI run `48814242261` passed all schema, semantic, renderer and staging-build checks. The renderer remains an initial schema-complete foundation, not a visual replica of the Japan 2026 guide; typography, page composition, pagination and screenshot comparison remain open.


### Japan dashboard parity inventory — pinned reference re-check

The following inventory is extracted from `itinerar.html` at pinned source commit `3173b220e079ddd99bee845bb7ec4570c0f1fde8` (source blob `4dc3211ab2a03691b71fa966e3a019b2fbc55f5a`).

Reference navigation surfaces:
- Dedicated views: hotels, contacts, transport.
- Modal surfaces: links, calendar, tasks, overview, news.
- Header actions: print and weather.
- Core interaction functions include `renderDays`, `handleSearch`, `applyFilters`, `renderProgressStrip`, `renderCalendar`, `renderHotels`, `renderContacts`, `renderTransport`, `renderTasks`, `updateCountdown`, `updateTimezone`, `printItinerary`, and news/weather lifecycle functions.
- Responsive breakpoints present: 400, 500, 600, 601, 700, 900 and 901 px.
- Legacy browser task keys: `japan2026_tasks` and `japan2026_daytasks`. These are reference behavior only; the reusable engine must namespace local state by trip ID and stable task ID rather than reuse those global keys.

Parity status against current renderer:
- Present in foundation: day cards, simple search, tag filtering, expand/collapse, task completion persistence and print stylesheet.
- Not yet implemented: phase progress strip and scroll-to-day navigation, calendar, overview modal, hotel/contact/transport/link views, richer task surfaces, countdown/timezone display, weather, news, map/provider actions, and full print expand/restore behavior.
- Not yet verified: screenshot comparison at desktop/tablet/mobile widths, keyboard/accessibility behavior, modal close semantics, print pagination, offline/PWA behavior.

This inventory is the implementation checklist for the next dashboard renderer iterations. The source feature names are used as traceability labels, not as a mandate to copy the legacy JavaScript architecture.


### Dashboard renderer iteration — phase navigation and trip reference panels

Implemented in the local dashboard renderer:
- Ordered phase strip with phase color, label and day count; selecting a phase scrolls to and expands its first day.
- Timezone clocks driven by the IANA time zones configured in `presentation.clocks`; updates every 30 seconds and degrades to a placeholder for invalid browser timezone support.
- Trip countdown derived from the canonical trip start date.
- Accommodation and stay panels, including check-in/check-out dates, booking status and payment status.
- Transport cards with resolved origin/destination names, operator, service number and local departure/arrival values.
- Contact cards and external useful links with safe target/rel attributes.
- Transport endpoints are resolved in the shared build model; canonical transport records remain unchanged.

Regression coverage now checks phase navigation, timezone clock configuration, countdown presence, stay booking/payment details, resolved transport display, contact cards and external links.

This remains an incremental renderer: no screenshot-based visual parity has been claimed. The calendar, modal surfaces, richer task workflows, weather/news lifecycle, map/provider actions, and full print expand/restore behavior remain open.


### Dashboard renderer iteration — calendar and quick navigation dialogs

Implemented:
- Header quick navigation opens overview, calendar, tasks and useful-links dialogs.
- Overview counts days, phases, tasks and stays from the canonical build context.
- Calendar lists canonical trip days with date, title and location. Selecting a day closes the calendar, scrolls to its day card and expands it.
- Native HTML dialog behavior provides Escape handling, labelled dialog headings, explicit close controls, backdrop click-to-close and focus restoration.
- Task completion remains in trip-ID-namespaced browser storage; the task list is now presented in its own dialog.

Regression tests cover the calendar entries and dialog surfaces/lifecycle wiring. This is incremental functional foundation work, not a visual-parity claim. A month-grid calendar, richer overview, weather/news, map/provider actions, print expand/restore, keyboard audit and screenshot comparison remain open.


### Dashboard renderer iteration — optional weather with seasonal fallback

Implemented from the pinned Japan 2026 dashboard weather behavior:
- Weather remains opt-in through canonical `weather.enabled`; disabled trips do not render the panel or make network requests.
- Per-day seasonal fallback is selected by explicit location region ID and calendar month from `weather.fallback.defaults`.
- When coordinates exist, the dashboard can request daily weather from Open-Meteo for dates inside the configured forecast horizon (capped at 16 days).
- Live results are cached in browser storage under a trip-specific key and expire according to `weather.cache_hours` (24 hours when omitted).
- Network, JSON, storage and offline failures are non-fatal; the dashboard keeps seasonal or previously saved data and does not block startup.
- The renderer identifies Open-Meteo attribution and uses a no-store request for fresh forecasts.

The reference Japan dashboard uses a 16-day Open-Meteo forecast, a 24-hour live cache and regional/month seasonal defaults, with Tokyo October as its historical generic fallback. The Master Schema implementation currently uses only explicitly configured region/month fallback records rather than silently assigning a Tokyo default to unrelated trips. Forecasts require coordinates and are limited to available future dates.

Regression tests cover enabled weather, explicit seasonal fallback, coordinate-backed live forecast wiring and resilience messaging. Weather visual styling and browser-level offline/network tests remain part of later parity validation.


### Dashboard renderer iteration — reversible print mode

Implemented against the Japan reference's before/after print expansion behavior:
- Added a dashboard Print action that invokes the browser print flow.
- Before printing, all day details are temporarily expanded and their prior expanded/collapsed state is snapshotted.
- After printing or cancelling the print dialog, each day is restored to its exact previous state, including its `aria-expanded` and `hidden` values.
- Navigation controls, filters, data panels and dialogs are excluded from the print layout; day cards use a simplified paper-friendly treatment.

Regression tests cover the print action and before/after lifecycle hooks. Browser print-preview and pagination comparison against the Japan reference have not yet been run.


### Staging build iteration — generated offline/PWA package

Implemented a project-scoped offline package in the staging build:
- The builder now emits `service-worker.js` and `manifest.webmanifest` alongside both HTML renderers and canonical data.
- The dashboard links the manifest and registers the worker only on HTTPS when Service Worker support exists.
- The worker precaches the dashboard, printable guide, manifest and canonical trip data as one install transaction. A failed precache deletes the incomplete new cache and does not activate it.
- Cache names are scoped by registration scope, trip ID and engine version. Activation removes only older caches in that same engine/scope namespace and never deletes unrelated origin caches.
- Same-origin navigation is network-first with a cached page/dashboard fallback; explicitly precached assets are cache-first. Third-party requests such as Open-Meteo remain outside service-worker interception.
- The manifest starts at the dashboard in standalone display mode. Icons are not emitted yet, so install artwork and store-quality PWA metadata remain future work.

The offline package is generated only in staging. No published Seoul files or service worker were changed. Tests cover emitted assets, registration, manifest start URL, cache namespace and atomic precache wiring. Browser-level offline install/refresh and cross-project cache-isolation tests remain required before release.


### Dashboard renderer iteration — monthly calendar grid

The dashboard calendar dialog now uses a real month grid rather than a list of date cards:
- Months are derived from actual canonical day dates, so trip length and year boundaries do not rely on hard-coded itinerary ranges.
- Week columns begin Monday, matching the Japan reference calendar.
- Dates without a canonical itinerary day remain blank; only real trip days are clickable.
- Each day cell exposes its date, title and location accessibly; clicking continues to use the existing day navigation and expansion behavior.
- Weekend cells are visually differentiated, and the current local date receives a highlight when it falls inside the trip.

Renderer tests cover month heading, Monday-first weekday labels, real day cells, weekend styling, date metadata and current-day highlighting. Browser screenshot comparison and visual parity remain open.


### Dashboard renderer iteration — operational overview and task management

Implemented:
- The overview now summarizes distinct itinerary places, phases and stays, plus task counts by canonical status.
- Phase names and day counts are listed in journey order.
- Tasks are grouped chronologically by due date, with undated tasks separated below; priority, category, descriptions and optional reference links are displayed.
- Canonical tasks already marked done initialize as checked, while a browser-local user choice takes precedence on subsequent visits.
- Task completion remains namespaced by trip ID and task ID and does not mutate canonical data.

Regression coverage checks the richer overview, task grouping, canonical completion defaults, due dates and reference links. This is a data/interaction enhancement; visual comparison with the Japan dashboard remains open.


### Editorial guide renderer iteration — Japan-inspired cover and overview

Implemented:
- Reworked the A4 cover toward the pinned Japan guide's toner-friendly red frame, corner marks, Japanese title typography, editorial title and restrained date treatment.
- Added a dedicated dark journey-overview page with counts for days, phases, distinct places and stays.
- The overview timeline derives each phase's date range and unique day locations from the shared canonical build model; phase colors remain presentation metadata.
- The shared guide context now exposes the same ordered phase records used by the dashboard.
- Updated print typography to use the reference font families and a dark contents treatment.

Automated renderer/model tests cover the added phase context and overview content. Exact typography and page pagination still require browser/PDF visual comparison; remote Google Fonts also remain a known offline limitation until locally licensed font assets are pinned.


### Dashboard calendar date handling hardening

The current-day highlight now constructs its date key from the browser's local year, month and day components instead of relying on locale-specific output from `toLocaleDateString('en-CA')`. This avoids depending on the browser's locale formatting when comparing canonical ISO dates. Regression tests assert the explicit local-date construction.

### Japan 2026 baseline fixtures and visual-comparison harness — 2026-12-13

Reference provenance is now pinned in the repository:
- `engine/tests/reference/japan2026/itinerar.html` is the dashboard source from `tonderm-miharu/japan2026`, commit `3173b220e079ddd99bee845bb7ec4570c0f1fde8`, blob `4dc3211ab2a03691b71fa966e3a019b2fbc55f5a`.
- `engine/tests/reference/japan2026/japan-travel-guide.html` is the corresponding editorial guide snapshot. The exact source commit and provenance are recorded in the fixture README.
- The fixtures are comparison-only. They are not copied into generated trip output and are not runtime dependencies. They must not be edited to make candidate tests pass.

Browser CI has been extended to serve the pinned reference alongside the candidate and capture:
- Japan reference dashboard at desktop and mobile viewport sizes.
- Japan reference guide as an A4 PDF.
- Existing candidate dashboard desktop/mobile screenshots and candidate A4 PDF remain separate artifacts.

The new screenshot harness is intended for visual review and does not claim that candidate and reference are already equivalent. Its first run is pending at the time of this checkpoint.

Current parity gaps confirmed by source inspection:
- Dashboard: reference uses the sticky progress/header composition, compact category filters and action navigation, richer day header/date box, weather icon/temperature inline, weather detail, per-day tasks, news surface and responsive navigation. The current engine has a simpler header/quick-navigation composition, generic day cards and a separate weather panel; no news module or equivalent responsive navigation is implemented.
- Dashboard interaction: current engine has canonical-data search/tag filtering, phase navigation, calendar, overview, tasks, hotels, transport, contacts, links, map links, clocks, countdown, weather and reversible print expansion. The reference's exact task/news/map-provider and mobile navigation behaviors still need a line-by-line inventory and implementation decision.
- Guide: authored contents, features, rich blocks, regional chapters, hotel spotlights and reference sections are supported, but exact Japan typography, CJK font packaging, visual composition, page breaks and printed pagination remain unverified. Noto Serif JP is named as a preferred family but is not yet bundled locally; the guide currently falls back to system CJK serif fonts.
- Responsive parity: the candidate has not yet been compared against the reference at the original 400/500/600/700/900/901 px breakpoints.
- Offline/PWA: browser integration tests cover service-worker precache and offline reload in Chromium, but iOS Safari Add to Home Screen, update lifecycle, project cache isolation and offline font/image completeness are not yet release-approved.

Quality rule: a green unit/CI run proves only the checks actually executed. Japan dashboard parity, guide parity and offline release readiness remain open until the visual artifacts have been reviewed and the relevant browser checks have passed.


### Browser artifact review and responsive styling checkpoint — 2026-12-13

The first uploaded Chromium artifacts were downloaded and inspected as images/PDF pages, not merely checked for file existence.

Confirmed:
- The reference dashboard screenshots were captured at desktop (1365 px) and mobile (390 px).
- Candidate dashboard screenshots and candidate A4 PDF were generated by Chromium.
- The candidate A4 PDF is a valid four-page A4 document.
- The candidate desktop phase strip initially rendered with native white button styling because the generated `progress-phase` buttons did not have an engine-specific button reset.
- The candidate mobile header initially allowed the countdown to overflow the header row.
- The first visual review therefore did not pass the dashboard responsive/fidelity gate.
- The candidate guide's cover title wraps onto a second line at the sample content size; the TOC link uses the browser's default blue link color; the day chapter content is not yet compositionally comparable to the reference guide. Guide pagination and local Japanese font coverage remain open.

Changes made after the first artifact review:
- Added engine-specific styles after the pinned reference CSS to give phase buttons a dark card surface, accent top border and readable labels.
- Reworked the small-screen header into wrapping rows and constrained the countdown to prevent horizontal overflow.
- Scoped browser test selectors to the intended calendar/task dialogs after duplicate controls were found in both the sidebar and dialog surfaces.
- Made offline title comparison case-insensitive to respect the dashboard's uppercase heading style.

Current validation status at this checkpoint:
- Semantic tests: 12 passed.
- Renderer/model/build tests: 22 passed.
- Chromium integration suite: passed in CI run #128 (`49147261781`) after scoping duplicate calendar/task controls to their intended dialog surfaces. The workflow also completed the staging smoke test and schema JSON check.
- Screenshot review of the passing run confirms the phase strip now has a dark card surface and the mobile countdown wraps instead of overflowing. However, the candidate still has major visual/feature gaps against Japan 2026, including overall header composition, phase navigation density, calendar/sidebar treatment and richer day-card metadata. No visual parity claim is made.
- iOS Safari, all reference breakpoints, guide visual parity and release approval remain pending.


### Seoul legacy migration adapter and real-candidate browser checkpoint — 2026-12-13

Implemented:
- Added `tools/migrate_legacy_trip.py`, a read-only adapter from the existing legacy `trip.json` shape to Master Trip Schema 1.0.
- The adapter maps chapters to phases/guide regions; days, schedule entries, places, notes, tasks, stays, accommodations, contacts, transport segments, links and editorial features to canonical records.
- Original free-form schedule labels and transport date/time descriptions are preserved. No exact transport datetimes, operator details or booking confirmations are invented.
- Legacy day links remain actual link records related to their day rather than being flattened into plain notes.
- Legacy completed-task markers and string/object day-task forms are preserved as canonical status records.
- A migration report lists record counts, source checksum, warnings and unmapped top-level fields.
- The adapter writes only to an explicit output path and never modifies the legacy source.

Validation:
- CI run #138 (`49150998749`) passed the migration step, canonical schema/semantic validation and a complete staging build.
- The expanded Chromium suite built the actual nine-day Seoul candidate alongside the small canonical fixture. All six browser integration tests passed, including candidate day-card count, four phase labels, mobile layout at 390 px and A4 PDF generation.
- The candidate A4 PDF was verified as an 11-page A4 document.
- The mobile overflow test initially found the mobile search input extending to 464 px on a 390 px viewport. The diagnostic identified `#searchHeader.mobile-search`; the CSS now constrains its wrapper/input to the viewport. The 390 px regression test then passed.
- The desktop and mobile candidate screenshots and guide PDF were visually inspected. The migrated dashboard is usable as a candidate, but it is not visually equivalent to Japan 2026; several reference modules and detailed card treatments remain incomplete.
- The guide cover receives the Korean local title `서울` from the migration mapping; this is visible in the generated candidate PDF and included in the published CI artifacts.

Important migration caveats:
- The source file itself labels this content a sample itinerary.
- The accommodation is explicitly fictional in the source; canonical booking status remains unknown.
- The source transport entries contain descriptive text, not exact service times.
- Coordinates are carried over, not independently verified.
- The Seoul candidate remains in temporary CI staging. Existing published `docs/` outputs and legacy `trip.json` have not been replaced.

Release status: the migration adapter and candidate build are implemented; candidate review and release approval are not complete. Japan-reference dashboard parity, guide typography/pagination parity, full responsive breakpoint coverage, iOS Safari PWA validation and explicit approval to switch published outputs remain open.


### Responsive breakpoint regression checkpoint — 2026-12-13

- CI run #148 (`49152279404`) passed all responsive checks on the migrated nine-day Seoul candidate.
- Tested viewport widths: 390, 400, 500, 600, 700, 768, 900, 901 and 1365 px. No document-level horizontal overflow remained at these widths.
- Verified mobile menu open state, contact dialog launch, Escape close, and synchronization between the mobile and desktop search inputs.
- The 400 px issue was caused by the mobile search/header row flex sizing. The header now uses a constrained one-column mobile layout.
- The 901 px issue was caused by the desktop navigation and search field competing for width. The 901–1100 px header now wraps into compact rows; the desktop search field is explicitly constrained.
- Candidate screenshots at 390 px, 768 px, 901 px and desktop width were generated. Visual review shows the Seoul candidate cards remain readable at 390 px and the phase navigation remains scrollable.
- The mobile filter controls were found to contain empty-looking SVGs despite valid SVG paths. Explicit SVG stroke attributes and direct icon regression assertions were added and passed in CI #152; the subsequent 390 px artifact confirms the icons render.

Responsive browser tests are not a substitute for Safari/iOS testing. Installability, home-screen behavior, safe-area handling and offline launch on iOS remain unverified.


### Mobile filter visibility verification — 2026-12-13

- CI run #152 (`49152880302`) passed after explicitly showing all five tag-filter SVGs on compact layouts and verifying their SVG paths/strokes.
- The previous blank mobile pills were not missing data: legacy responsive CSS hid four filter buttons, while action buttons retained hidden text. The renderer now restores the actual tag filters on mobile and hides the text-only action pills, which remain available in the menu.
- The `All` filter retains its visible text label on compact screens. The dedicated assertion passed, and the 390 px artifact confirms the label is visible.


### Seoul legacy migration and responsive audit — 2026-12-13

Validated:
- The read-only `tools/migrate_legacy_trip.py` adapter successfully converted the legacy `trip.json` into Master Trip Schema 1.0.
- The migration candidate built successfully in CI run #159 (`49153497575`); the workflow also ran the migrated-candidate Chromium check, engine tests, and schema validation.
- Migration report: 9 days, 4 phases, 37 location entities, 10 tasks, 4 descriptive transport segments, and 1 accommodation. No top-level legacy fields were left unmapped.
- The migration report explicitly warns that the source itinerary is a sample, the hotel is fictional, transport time labels are not exact departure/arrival datetimes, and coordinates were not independently verified. Booking statuses remain unknown.
- The 390 px mobile screenshot has no horizontal overflow (document width 390 px, viewport 390 px).
- The generated candidate guide is a valid 11-page A4 PDF. Cover and overview render; the sample guide remains editorially sparse because the source sample only supplies limited content.

Responsive issue found and addressed after reviewing the run #159 screenshots:
- At 768 px, the header search field and countdown overlapped even though document-level horizontal overflow tests passed.
- Added a dedicated 601–900 px header grid and a browser assertion that logo, search and countdown bounding boxes do not overlap at 768 px.
- This fix is committed after run #159 and must pass the next CI run before it is considered verified.

Still open:
- Dashboard visual parity with the Japan 2026 reference: day-level navigation density, calendar/sidebar composition, richer cards and weather/news presentation.
- Verify all responsive widths after the tablet-header fix; no claim of tablet parity yet.
- Compare all guide pages, not only the cover and early pages; confirm chapter density, typography and pagination against the pinned reference.
- iOS Safari/PWA install and offline behavior remain unverified.
- The migrated `trip.json` is a sample itinerary, not an approved personal Seoul 2027 travel plan. Do not silently convert it into confirmed bookings or factual trip commitments.


### Optional RSS news module and reproducible CI checkpoint — 2026-12-13

Implemented:
- Added optional `news` configuration to Master Trip Schema 1.0: RSS feed URL, RSS2JSON provider endpoint, source URL, cache duration, maximum items and display title.
- Passed news configuration through the normalized model into the dashboard renderer.
- Added sidebar and dialog news lists. When enabled with a valid HTTPS provider endpoint and feed URL, the dashboard loads headlines, sanitizes titles/summaries, validates article links, displays publication metadata and caches results in trip-scoped browser storage.
- Fresh cached headlines are reused without a second provider request. Network/provider failures degrade to a clear unavailable message or previously cached headlines; they do not prevent dashboard or guide generation.
- News remains opt-in. Trips without a feed retain the existing explanatory empty state and make no provider request.
- Added renderer coverage and a Chromium test with a stubbed RSS2JSON response, verifying headline rendering, safe article links, modal content and cache reuse.
- Pinned the validation workflow to Ubuntu 24.04 after the floating `ubuntu-latest` image moved to Ubuntu 26.04 and the Microsoft apt repository returned HTTP 403 during Playwright dependency installation. This was an environment failure, not a code regression.

Validation:
- CI run #163 (`49153689580`) passed all semantic tests, canonical schema validation, Seoul migration/build, renderer tests, Chromium integration tests, artifact uploads and staging smoke test.
- The mobile candidate screenshot was reviewed after the final filter fix: the `All` label is visible, all five category icons render, and the menu button remains available.
- RSS browser test uses a deterministic stub; live third-party feed availability and provider rate limits have not been independently guaranteed.

Remaining parity/release work:
- Compare remaining dashboard modules and interaction details against the pinned Japan 2026 reference, including exact news/weather presentation, map-provider behavior, day-card metadata and keyboard/accessibility behavior.
- Verify local CJK font packaging and guide typography/page composition against the reference.
- Continue offline/PWA lifecycle checks, cache namespace isolation, and iOS Safari Add to Home Screen/offline testing.
- Do not replace the published `docs/` outputs or legacy `trip.json` until the migration candidate has been reviewed and release approval is explicit.


### News lifecycle and PWA cache-isolation coverage — 2026-12-13

- CI run #163 (`49153689580`) passed the optional RSS news implementation, including a deterministic Chromium integration test for loading headlines, safe article links, sidebar/dialog rendering and fresh-cache reuse.
- The news feed is optional and disabled by default; provider failures do not block build or offline rendering.
- Added a further browser regression for service-worker cache isolation across the root sample trip and the `/seoul/` candidate scope. It checks that activating the more-specific Seoul worker does not delete the root project's cache and that both dashboards can reload offline. This new regression is awaiting CI.


### PWA cache-scope isolation checkpoint — 2026-12-13

- CI run #166 (`49153943473`) passed the expanded service-worker integration test.
- Chromium registered and activated the root sample trip worker and the more-specific `/seoul/` candidate worker on the same origin.
- The test verified that activating the Seoul worker retained the root trip's cache, proving scope-specific cache cleanup does not delete the other project's cache.
- Both the root sample dashboard and Seoul candidate successfully reloaded while the browser context was offline. The root Inter font remained available from cache.
- This is Chromium evidence only. iOS Safari Add to Home Screen, standalone launch, safe-area layout, update prompting and offline font fallback still require device testing.


### Tablet header and PWA isolation verification — 2026-12-13

- CI run #165 (`49153841938`) passed after the 601–900 px header grid fix and the new 768 px bounding-box overlap assertion.
- The latest 768 px screenshot confirms that the logo/countdown occupy the first row, search occupies the second row, and navigation wraps below without overlap.
- CI run #166 (`49153943473`) passed the extended offline/PWA regression: the root sample trip remains cached after visiting the nested `/seoul/` app, the Seoul service worker gets a path-scoped cache, and the Seoul dashboard reloads while offline.
- The generated worker scopes cleanup to cache keys containing its own registration scope; unrelated trip caches are retained.
- These checks are Chromium automation only. iOS Safari installation/offline behavior is still an explicit release gate and has not been tested.


### Keyboard accessibility and CJK fallback checkpoint — 2026-12-13

- CI run #167 (`49154112237`) passed keyboard activation of day-card controls using both Space and Enter, plus dialog accessible-name assertions.
- The guide's preferred Japanese serif stack now includes Korean and CJK system fallback families (`Noto Serif KR`, `Noto Serif CJK JP`, `Noto Serif CJK KR`) before generic serif fallback. This improves fallback selection but does not replace the still-open task of bundling a licensed local CJK font.
- CI run #168 (`49154140652`) passed after the font-stack change.
- Keyboard and dialog smoke checks are incremental accessibility coverage, not a complete WCAG/axe audit or iOS VoiceOver assessment.


### Day-level progress navigation checkpoint — 2026-12-13

- Replaced the candidate's phase-only progress cards with the reference design's phase-grouped day blocks, generated from canonical phase/day membership.
- Each day block is a real button with an accessible label, date/title tooltip and a stable target to its day card. Activating it opens and scrolls to the corresponding card.
- Past dates receive the phase color and the current date receives the active accent marker; future dates remain neutral.
- CI run #178 (`49154809884`) passed renderer, browser and migration checks, including nine day blocks, phase grouping, accessible day labels, horizontal row layout and progress-button navigation.
- Visual artifact review confirms day blocks now render horizontally and phase labels remain visible on desktop and mobile.
- A follow-up test-only adjustment waits for the day-detail collapse transition to finish before capturing baseline screenshots; this prevents a mid-animation screenshot from being mistaken for the resting state. CI run #182 (`49155147366`) passed with the stabilized desktop/mobile screenshots and all seven Chromium integration tests.


### Visual artifact review — 2026-12-13

- Inspected the actual Chromium screenshots from CI run #180 (`49154979600`) at desktop and 768 px. The day-level phase navigation now renders horizontally with all 9 day controls, and the 768 px header remains non-overlapping. This is a verified structural improvement, not yet full visual parity with Japan 2026.
- The previous CI #172 screenshot exposed a nested `.progress-phases` wrapper that caused the day buttons to stack vertically. The wrapper was removed, and CI #180 passed the updated browser test asserting the flat structure and day navigation interaction.
- Inspected the generated A4 guide PDF (11 pages) against the 42-page Japan 2026 reference. The cover, contents, overview and day-card styles render; however, Seoul sample guide region headings were invisible because the reference CSS only defines colored header backgrounds for Japan-specific region classes. A fallback background based on each guide region's color (or slate fallback) has now been added, with a renderer test. CI #186 passed with this fix.
- The candidate PDF is an 11-page sample itinerary. Page count is not comparable to the 45-page Japan reference because the content volume differs significantly. A full editorial parity assessment remains open.


### Dashboard footer and non-Japan guide theme cleanup — 2026-12-13

- Removed a second legacy footer that duplicated the engine/version footer at the bottom of the dashboard.
- Added a renderer regression requiring exactly one footer element and the expected engine footer class.
- Added a neutral per-region background fallback in the A4 guide for phase IDs that do not match the Japan-specific theme palette; known Japan theme classes remain unchanged.
- CI run #183 (`49155345239`) passed the footer renderer change, CI run #184 (`49155358408`) passed the guide theme fallback, and CI run #185 (`49155365957`) passed the footer regression together with the complete migration/browser/build workflow.
- Reviewed the run #185 desktop screenshot: one footer remains and the day-level phase strip is horizontal. The sample data still does not represent a complete real Seoul trip.


### Post-fix PDF inspection — 2026-12-13

- Reopened the actual 11-page PDF from CI #186 after the theme fallback passed. The previously invisible regional heading is now clearly visible: page 6 shows GETTING THERE on a slate-blue header and page 7 shows OLD SEOUL; both include the correct date range, intro and day cards.
- This verifies the region-header fallback visually for the migrated sample, in addition to the passing renderer test.
- CI #185 also confirms the duplicate legacy footer was removed; the current dashboard should display a single engine footer.
- GitHub Pages deployment run #324 (`49155567411`) is currently building/deploying the latest main revision. Do not treat the public URL as updated until the deploy job reports success.


### Responsive and candidate PDF visual verification — 2026-12-13

- Re-inspected the CI #186 artifacts at 390 px and 901 px. The mobile layout shows the search field, countdown, five category controls with visible icons, the menu control and all nine day cards; the `All` label is visible.
- The 390 px overflow report is clean: `document_width = viewport_width = 390`, with no offending elements.
- The 901 px layout retains the sidebar/calendar and two-column itinerary without header overlap. The 768 px header non-overlap is separately covered by the browser assertion added for CI #165 and the screenshot from CI #180.
- The earlier breakpoint suite CI #148 exercised 390, 400, 500, 600, 700, 768, 900, 901 and 1365 px, including menu/dialog/search interactions. These are Chromium checks, not iOS Safari validation.


### Repository onboarding documentation — 2026-12-13

- Added a repository README describing the Master Trip Engine layout, development setup, schema validation, staging build, legacy Seoul migration preview, tests and release gates.
- Added a clear status notice at the top of JAK_ZACIT.md: it documents the retained legacy generator only; the README and implementation plan are the current Master Engine references.
- The notice explicitly prevents accidental replacement of the published legacy output or source data before the migrated candidate is reviewed and approved.


### Migration fidelity follow-up — 2026-12-13

- A deeper review of the generated canonical candidate found that hotel details were being overwritten when later days represented the same hotel as a plain string. This meant the first day's richer object (price, meal plan, payment note and booking caveat) was lost even though the migration schema validation passed.
- Updated the adapter to merge non-empty hotel details rather than replacing them with name-only records.
- Added dedicated migration regression tests for preserved KRW price, meal plan, fictional-hotel note, stay date range, unknown booking/payment status, source immutability and unmapped fields.
- Added the migration regression suite to the CI workflow and README developer test command.
- The dashboard now renders a stay's original display price and meal-plan text on its day card, and the browser candidate test asserts both values.
- CI run #188 (`49156149681`) passed all four new migration data-preservation tests and the full workflow. CI run #190 (`49156189669`) passed the full workflow including browser assertions for the original hotel price and breakfast display. The generated candidate JSON now retains 150,000 KRW/night, Breakfast, the fictional-source note and unknown booking/payment status; the run #190 screenshot visibly renders the price and meal metadata on the hotel cards.


### Hotel caveat visibility — 2026-12-13

- The migrated accommodation's source note is now shown inside the expanded accommodation detail section; notes containing a fictional-data warning use a warning color.
- Added a Chromium regression that opens the sample hotel day and verifies the exact source caveat is visible, then waits for the detail collapse before taking the baseline screenshot.
- CI run #192 (`49156413458`) passed the full schema, migration, renderer, browser, PWA and staging workflow after this change.


### Repeated accommodation / separate booking periods — 2026-12-13

- The migration adapter now groups stays by consecutive calendar dates rather than collapsing every occurrence of the same hotel name into one min/max date range.
- A repeat visit to the same accommodation after a gap becomes a separate stay record, while the accommodation entity remains shared.
- Added a synthetic regression that removes one hotel's day from the middle of the sample sequence and asserts two separate stay periods plus the unassigned gap day.
- The richer hotel metadata merge and price parser remain covered by the original four migration tests.
- CI run #195 (`49156817791`) passed the full workflow. All five migration tests pass, including the new synthetic non-contiguous-stay case; renderer, Chromium integration, migration candidate build and schema checks are green.


### Legacy task priority normalization — 2026-12-13

- The legacy setup guide documents the value `med` for medium-priority tasks, while the canonical schema uses `medium`.
- The migration adapter now normalizes this documented alias instead of silently dropping it.
- Added a dedicated migration test for the `med` → `medium` conversion. CI run #197 (`49156988974`) passed all six migration tests and the complete validation/build/Chromium workflow.


### Dashboard parity audit and sticky-shell correction — 2026-12-13

- Added `docs/DASHBOARD_PARITY_AUDIT.md`, an implementation-level inventory of the pinned Japan 2026 dashboard versus the canonical renderer. It separates functional coverage from visual parity and records reusable canonical equivalents without copying Japan-specific assumptions.
- The audit identified a high-visibility structural mismatch: the reference places the progress strip above the header inside one sticky shell; the candidate had placed the header first and the progress strip after it.
- Updated the candidate markup to use the reference order and shared sticky wrapper. Added a Chromium integration test asserting the shell, child order and computed sticky positioning.
- Dashboard renderer commit: `a1b2c4b2e284fdd8a434c2f9f18c45b931ee77af`.
- Browser regression commit: `6dbf2666ca0a061f766caab707277a42e2106ae9`.
- CI run #197 is the last fully verified baseline. The workflow triggered by the sticky-shell change is pending; do not mark the new correction as verified until that run passes and its screenshots are reviewed.
- Next: inspect the post-fix artifacts, then work through P0 dashboard parity items in the audit before moving to detailed day-card and secondary-surface refinements.


### Durable continuation checkpoint — 2026-12-13

- Added [`PROJECT_STATUS.md`](../PROJECT_STATUS.md) as the primary current-state and new-session handoff document. It records the verified implementation state, latest CI baseline, evidence boundaries, guardrails and ordered next actions.
- Added root `AGENTS.md` with instructions for coding agents to read and maintain the checkpoint.
- Updated `README.md` to direct new AI/chat sessions to `PROJECT_STATUS.md`.
- Latest application validation at the time of this checkpoint: CI run [#49157990828](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157990828), completed successfully on commit `9917d1774a3e8996d6e7638b9c39584487326a3e`. It includes the mobile timezone clock and desktop “All” filter regressions.
- The latest run's screenshots have not yet been visually inspected after those two UI fixes. The sticky-shell screenshot was separately visually inspected after CI #49157726403.
- From now on, update `PROJECT_STATUS.md` after every meaningful work/verification checkpoint and before ending a substantial session. Do not rely on conversation history as the only continuity record.


### Day-card metadata and synchronized calendar state — 2026-12-13

- Day-card header now uses a responsive four-column layout for date, day details, accommodation metadata and expand control on desktop/tablet, while retaining the compact flex layout and hiding accommodation metadata on mobile. Hotel names retain the full value in a title attribute when visually truncated.
- The first validation attempt exposed a brittle test assumption: arrival day 1 has no hotel. The test now checks the first actual hotel-bearing card. The corrected test passed CI [#49163905134](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49163905134). Screenshots from artifact `16695439326` were visually reviewed at desktop, tablet and mobile widths.
- Calendar day selection now synchronizes between sidebar and dialog, highlights the selected date, exposes `aria-current="location"`, and opens/scrolls to the corresponding day card. Corrected weekday selector mismatch. Chromium test asserts both calendar instances carry selected state.
- Calendar renderer commit `cc15eb6455e0b31dfd51d52030192582652afab4`; browser test commit `f27afd06f92bfb95ab2ac6a5e3be4737f2bbb190`. Full CI [#49164030890](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164030890) passed. Browser artifact `16697013119` was inspected at desktop, tablet and mobile widths.
- Pages deployment [#49164038764](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164038764) succeeded.
- Next: visual refinement of sidebar/calendar density and then P1 timeline, weather, POI/map, notes and task presentation.


### Calendar phase-color parity refinement — 2026-12-13
- Added canonical phase-color markers to sidebar and dialog calendar cells, using the same phase color as the associated day card. Added Chromium coverage for the data-token match and rendered marker.
- Renderer commit `4ac2304c9491b4bffde3d451cb056d9ee73b8797`; browser test commit `9b86d0686096ed962af67ea049a7277afbf5fa50`.
- Validation #49164323095 passed; browser artifact 16697381154 was visually reviewed at desktop, tablet and mobile sizes.


### Complete-month calendar refinement — 2026-12-13
- Candidate sidebar calendar previously reserved blank grid cells for dates outside the itinerary, leaving a large empty-looking region when the trip began late in a month. It now renders all month day numbers; non-trip dates are muted and non-interactive, while trip dates remain linked and phase-colored.
- Renderer commit `c673156fc169c28e16d5ae86d8161b5d379c9d69`; Chromium test commit `d154f13865951a899653bf2e81b0744ca4544a13`.
- Validation #49165057069 passed; artifact 16697488537 was visually reviewed at desktop, tablet and mobile sizes. Pages deployment #49165122218 also succeeded.


### Timeline selector cleanup and regression coverage — 2026-12-13
- Removed unused dashboard timeline CSS selectors whose names did not match the generated timeline markup. Retained the pinned Japan reference CSS classes and their category marker colors.
- Added Chromium coverage for the expanded timeline and a screenshot artifact of the expanded first day. Test covers time/text visibility and four distinct category colors.
- Renderer commit `747593f586074e758223e0fc1f62fc43b7937866`; browser test commit `90553c95d6d89c4a70266d1c44902aef3ca49acd`.
- Validation #49165374886 pending; visual inspection required before claiming parity.


### Timeline test fixture correction — 2026-12-13
- Corrected month-grid expectations for each test fixture: master example is May 2027 (31 days, 13 outside dates); Seoul pilot is June 2027 (30 days, 21 outside dates). The prior test failure was an incorrect fixture assumption, not a renderer issue.
- Browser test commit `9026863305d8345496f0beaa53e23fc7f4a9cf99`; CI #49165520159 pending.

- Follow-up correction: the master example has only two May itinerary dates (14–15), therefore 29 dates are outside the trip. The previous test expected 13 and failed; updated to 29. Seoul fixture still explicitly expects 30 total dates and 21 outside. Test commit `d3737dcefa72bd2f977a5f0d532dfa797b014392`; CI #49165645645 pending.


### Timeline screenshot synchronization — 2026-12-13
- CI #49165645645 passed, but visual inspection of artifact 16698101171 showed no visible expanded timeline in the captured screenshot. Strengthened the browser test to wait for the CSS expansion transition (day body > 40px, opacity 1) and assert the actual first event text before screenshot capture.
- Test commit `9a918f9da5b10518d6b5c71a424c8a775ef4d9cf`; CI #49166129009 pending. Visual parity remains unverified.


### Timeline regression assertion correction — 2026-12-13
- Chromium run #49166129009 failed on an incorrect hard-coded event title only. Canonical fixture title is `Arrive and check in`; browser test now expects that exact value. Corrected test commit `283f96e42016876591c485d613207ecd35bf7cd1`; rerun pending.


### Timeline screenshot clipping — 2026-12-13
- Successful CI #49166391072 was not sufficient for visual sign-off: artifact 16698250913 showed the expanded day card's inner content clipped. Test now waits for full inner-content fit before capture; commit ba6356ca4dde3b6aa15afc0a03ba920e4f951a37; CI #49166780319 pending.


### Timeline expansion — verified (2026-12-13)
- Test commit `ba6356ca4dde3b6aa15afc0a03ba920e4f951a37` passed CI #49166780319. Artifact 16698118312 was visually reviewed; expanded day content is fully visible without clipping. Mobile dashboard screenshot also inspected.
- Next: weather lifecycle and POI/map affordances, then notes and per-day task visual hierarchy. Keep optional weather off when no forecast/fallback data is configured.


### Weather fallback lifecycle regression — 2026-12-13
- Added a generated browser-only fixture with explicit weather configuration and seasonal fallback to exercise inline, expanded-detail and dialog synchronization. No canonical fixture/pilot data changed.
- Commit da98ed8f28159da370e6d07eba8e3496c06bcabd; CI #49167089090 pending.


### Weather and POI browser regressions — 2026-12-13
- Added browser test fixture for seasonal fallback weather; first attempt was correctly rejected by semantic validation because its region ID was not in guide.regions. Corrected to guide-arrival.
- Added POI map-link and day-note assertions against the migrated Seoul sample; no source trip data was changed.
- Test commit 319bf458937cfea3b77e45e82ad71a35b518de87; CI #49167259570 pending.


### Weather fallback and POI/map affordances — 2026-12-13
- CI #49167415722 passed seasonal fallback tests for inline, expanded and dialog views. Test fixture is isolated and does not change canonical trip or Seoul source data.
- POI map links prefer exact coordinates when no explicit map URL/query/address is supplied and expose an explicit aria-label. Browser assertions cover safe new-tab behavior and day notes.
- Added dedicated weather and expanded POI/notes screenshots in test commit a8e50f247522c9a0421b208d2333d2f11fad9d94; pending CI/visual review.


### Weather/POI screenshot review — 2026-12-13
- CI #49167552855 passed weather fallback and POI map assertions. Weather fallback screenshot reviewed successfully.
- POI/notes screenshot was collapsed despite DOM content assertions. Updated test to ensure day card is expanded and inner content fits before capture; commit 4ee33c099a5422e2aeaabf751d5547effe3784e9 pending CI and screenshot review.


### GitHub Actions notification burst — 2026-12-13
- Multiple failed email notifications came from genuine failed Chromium runs, each triggered by a separate rapid push to `engine/**`. The specific test failure was an ambiguous weather-dialog locator matching both desktop view and menu buttons; changed to `.view-btn[data-open-dialog="weather-dialog"]`.
- Validation #49167653485 passed all jobs on `ec8fa30ebd69e128950e687aed183c0aa4247f03`.
- Added `concurrency.group` scoped to `github.ref` and `cancel-in-progress: true` to the workflow in commit `57331e3df274e66001c6f093b515731744212007`; verify its workflow run.
- Going forward, batch implementation/test edits into one commit per coherent work unit to avoid triggering repeated CI runs. Do not turn off validation as a way to suppress mail.


### POI/weather verification and notes/tasks refinement — 2026-12-13
- CI #49167798046 passed. Artifact 16697979349 visually reviewed for expanded POI/notes and weather fallback. POI/map and seasonal fallback browser assertions passed.
- Renderer/test commit 85c997491b8f315802c4424f40a1c1b687a7bd82 adds note-kind icons and improves day-task checkbox accessibility and checked state. CI #49168046089 pending.


### Notes and per-day tasks — 2026-12-13
- Renderer/test change 85c997491b8f315802c4424f40a1c1b687a7bd82 adds semantic note markers and accessible task checkbox styling. Initial fixture was invalid because notes lacked required IDs; fixed in 99ce39f5e083ba5175b35b2ed3358c39fda132c1. CI #49168172295 pending.


### Notes/tasks and overview parity — 2026-12-13
- CI #49168760877 passed all jobs. Artifact 16699366419 inspected; note markers, checked task, seasonal weather detail and overview phase timeline are visible and unclipped.
- Overview renderer now summarizes each phase with reference-style color bar, dates, duration and unique places; browser test verifies the data and phase-color consistency.
- Next P2: dialogs/focus, news empty/error/cache, A4 print comparison; add mocked live weather response test separately.


### Dashboard parity checkpoint — 2026-12-13 (overview, notes/tasks)
- Overview phase timeline implemented with canonical phase colors, sorted phase date range, day count and deduplicated location list. Browser test checks the four Seoul pilot phases, compact date formatting and color-token parity with progress strip.
- Typed note markers and per-day task checkbox interaction/checked styling implemented. Test fixtures now preserve canonical sample tasks and provide schema-valid note IDs.
- Screenshot synchronization was tightened to wait for the full weather/notes/tasks panel expansion before capture.
- Current tree `791d5a36b0de3cce20013fa008ce9725a85aa605` passed CI #49168760877; Pages build/deployment #49168759280 succeeded. Artifact 16699366419 visually reviewed for overview and weather/notes/tasks at desktop. Do not infer cross-reload task persistence or Safari device compatibility.


### Live weather refresh — 2026-12-13
- Added a generated live-weather fixture with dynamically current dates and a mocked Open-Meteo daily response. Browser test verifies one request and consistent inline/detail/dialog updates. Test commit 2f6d234167265a10b50efc3e682c7ee936eeda5e; CI #49169077879 passed; artifact 16699770059 inspected.
- Remaining P2: dialog focus/backdrop/keyboard review, news empty/error/stale-cache states, and A4 print page-break comparison. Both seasonal fallback and mocked live weather response paths are verified.


### P2 dialogs/news/print — 2026-12-13
- News empty/error/cache behavior and dialog focus restoration are browser-tested; CI #49170376814 passed. Artifact 16699493247 reviewed.
- Guide overview phase dates compacted; A4 cover, contents and overview reviewed against Japan 2026 reference. PDF generation/page count remains tested. TOC page numbers remain intentionally blank unless explicitly provided; dynamic print pagination is an open design gap.
- Next: consolidated parity review across all dashboard/guide/PWA surfaces; no published Seoul change without approval.


### News stale-cache fallback — 2026-12-13
- Added test for stale cached headlines retained when RSS provider fails; direct init script now seeds localStorage before app code and test verifies cache presence. CI #49170843738 passed all jobs.


### A4 cover date and money formatting — 2026-12-13
- Added editorial cover date formatting for fallback ranges while respecting explicit cover date labels; browser tests cover same-month ranges in canonical sample and Seoul pilot. CI #49171464460 passed; artifact 16700416645 visually reviewed.
- Fixed guide accommodation price rendering: canonical money objects use `display_override` or amount + currency fallback instead of raw dictionary stringification. Browser test asserts the visible Seoul hotel price. Corrected a test-only strict locator assertion in 87c874b4ed70bc60b4d2f840eae7e7b8a195c415; CI #49171908329 passed. Artifact 16700132258 page 6 visually reviewed.
- Remaining print work: complete A4 page-break comparison, typography review and reliable TOC pagination; no page numbers should be invented.


### Latest continuation checkpoint — 2026-12-13
- Current main HEAD `f873788fa47da9cca9a4c5b148d48b3e7b130ab5`; CI #49172341656 passed all validation, migration, renderer, Chromium, PDF and staging smoke steps. Pages build/deployment #49172340057 succeeded.
- Commit f873788 adds browser coverage for rendered timeline category markers. Artifact 16700178718 was inspected at desktop/mobile screenshot level; real iOS Safari/device testing remains open.
- Resume from `PROJECT_STATUS.md` Next actions. Highest priority remains day-card metadata and remaining dashboard visual parity; keep all evidence levels distinct.


### Day-card header metadata refinement — 2026-12-14
- Renderer commit `db075e63b503c0c8a864433836d8eed1f947c475` refines the day header to match the pinned Japan reference's information hierarchy: location in the heading, title and optional subtitle on a single secondary line, and accommodation name with canonical price/tag icons in the right-hand metadata column.
- Expanded accommodation detail now displays canonical provider, booking status, payment status, meal plan, cancellation deadline/policy, room notes and price. Unknown booking/payment states are not rendered. Provider CSS classes are allow-listed and all dynamic values remain escaped.
- Regression test was expanded for title/subtitle and stay metadata. Initial CI #49257844549 failed because the test fixture did not associate its stay with a day; fixture correction commit `661af5c8e313b1c07f46f95ac9b1b7c4ca23dcc4` attaches `stay-01` to `day-01`.
- Full CI #49258139865 passed all jobs, including renderer and Chromium tests; Pages workflow #49258138092 succeeded. Artifact 16736661887 was inspected at desktop, 768 px tablet and mobile sizes. This is browser screenshot evidence only, not device verification.
- Next: consolidated visual parity audit across day cards and sidebar. Keep Japan reference fixtures immutable and Seoul publication unchanged without explicit approval.


### Expanded accommodation metadata visual verification — 2026-12-14
- Added a generated browser fixture with a day-linked stay and canonical provider, booking status, payment status, meal plan, cancellation deadline/policy and room notes. This fixture is isolated from the canonical master example and the Seoul pilot source.
- Browser test commit `b4fe852f51cb5745c9b4e99813deb1a1dfa5bdf0`; CI #49258787812 passed. Artifact 16735904376 was inspected and revealed the booking-status label lacked the pill styling used by other badges.
- Renderer commit `1b173bd7bc53e90b4be2fdc2e63bc4139ffddfad` adds a blue booking-status badge style; the browser test asserts its computed background color.
- CI #49259228741 passed all validation, renderer and Chromium checks; Pages workflow #49259226759 succeeded. Artifact 16737212284 was visually inspected: provider, confirmed, on-site, breakfast and cancellation badges are consistently styled, with price, room notes and cancellation policy visible.
- Remaining: compare expanded accommodation detail hierarchy with the reference at tablet/mobile sizes as part of the consolidated parity audit; do not infer missing canonical booking/payment states.


### Compact mobile header parity — 2026-12-14
- Reference comparison showed the previous mobile candidate used a separate countdown row and tag-filter strip while primary actions were hidden/wrapped.
- Renderer/browser commits `9b7c3d11bf177517ace9ab755bbbaad8ed7cdf11`, `5d337099e766d3e597be165d0bc60896fb8c003c` and `839691f34940a722f9121418f07a13909e696fed` implement the compact two-row shell: brand/search first, then the primary configured clock, icon-only Calendar/Tasks/Hotels/Links and menu. Countdown and secondary clock are hidden on narrow screens.
- Tag filters remain available via hamburger → Filters overlay; tests verify all tag controls render when opened, selection applies and the overlay closes.
- Commit `fe4e1eedebdb17c1b9d42152fe142358667332f6` captures the Seoul mobile screenshot from scroll position zero.
- CI #49262912432 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49262910684 succeeded. Artifact 16737864300 visually inspected at 390 px and compared to the Japan reference.
- Remaining: expanded accommodation detail comparison at tablet/mobile widths, full keyboard/focus accessibility review and real-device iOS Safari verification.


### Responsive expanded accommodation details — 2026-12-14
- Added a generated day-linked stay fixture and browser screenshots at desktop, 768 px tablet and 390 px mobile. All metadata badges, booking-status styling and cancellation policy are asserted at each width.
- Initial mobile screenshot showed the price wrapping over two lines. Renderer commit `5d24246b062a6f848f0fbea7a8b1a2577e7960bd` adds a no-wrap mobile price rule; test correction commit `df199669597e2320ba2a45fb3d749639e6d109c5` asserts computed `white-space` rather than the stretched grid cell height.
- CI #49264310013 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49264306864 succeeded. Artifact 16739094788 visually reviewed at desktop/tablet/mobile; mobile price now reads `65 EUR` on one line.
- Remaining: compare long policy/provider text edge cases and verify real-device Safari. Resume consolidated visual parity audit, then timeline markers and POI/map affordances.


### Day-card date marker and canonical tag colors — 2026-12-14
- Kept the pinned Japan CSS reference immutable. The engine-specific renderer override now uses the canonical phase color for weekday date markers, a muted phase blend for weekends and the canonical tag color for the tag frame and SVG icon. The Japan-specific fixed weekday green and HOME OFFICE marker logic were not copied into the generic engine.
- Renderer commit `4966bfe823741b05a078c3533515c0912de4a452`; generated browser fixture and responsive color assertions in `166626f207c44cd1160264d81acb096acceb9a8a`; screenshot wait refinement in `43c07081b1f0146a30880968477321e328ce2e4b`.
- CI #49267296173 passed after renderer implementation. Final CI #49267791255 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49267789120 succeeded.
- Artifact 16741202130 was visually inspected at 1365 px desktop, 768 px tablet and 390 px mobile. Phase/date and tag colors are correct, and the expanded schedule/places sections are fully captured. Reference CSS was restored byte-for-byte; no canonical trip data or Seoul source was changed.
- Next: finish title/location spacing and long-title edge cases, then timeline category density/markers and POI/map affordances. Device-level Safari verification remains open.


### Long day-card title/location wrapping — 2026-12-14
- Added a generated long-text fixture and responsive browser coverage at 1365, 768, 390 and 360 px. Tests assert no page horizontal overflow, no text overflow within the day-info column and no overlap with the date marker or expand control.
- CI #49268423513 passed; Pages #49268420999 succeeded. Artifact 16741720979 visually reviewed at all four widths; the long location/title/subtitle wrap cleanly without clipping. No renderer change required.
- Canonical example and Seoul source data remain unchanged.

### Timeline category marker geometry — 2026-12-14
- Added responsive assertions for the pinned reference's timeline rail width/offset, category-dot dimensions and offsets, category colors (transport/food/sight/work/default), and first/last item spacing at desktop, tablet and mobile.
- Test commit `1ebd3e74849431ed2eeb08c981b67a8a11045877`; CI #49268965523 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49268963520 succeeded.
- Artifact 16741242345 visually reviewed at 1365, 768 and 390 px; category markers and timeline spacing are consistent. Existing reference CSS already supplies the intended treatment, so no CSS change was needed.
- Next: POI/map affordances and missing-coordinate behavior, followed by notes/tasks hierarchy.


### POI map actions and responsive metadata — 2026-12-14
- Renderer commit `4364036971adfd0f4d0cd5f264d493c1a67038d3` groups each map action with its category/status metadata, notes and optional Details link; uses an SVG pin; and avoids empty map anchors. Safe map target order: explicit HTTP(S) map_url, map_query, address, numeric coordinates, location name.
- Unit tests cover explicit/query/address/coordinate/name fallbacks, empty targets and unsafe schemes. Browser tests verify responsive POI stacking and no page overflow at tablet/mobile widths. CI #49269832047 passed; artifact 16741633362 visually reviewed.
- Mobile Seoul screenshot exposed a long accommodation price overflow. Renderer commit `7a58adaaea769a0b0ddcdd1c885b1d9d5cb32a98` stacks the price below accommodation details and permits wrapping; short `65 EUR` stays compact. Browser test correction `8734d37f29059d8add04480b6326e74d24500f4b` measures actual text overflow rather than stretched grid height.
- Final CI #49270851639 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49270848470 succeeded. Artifact 16741633362 was inspected: POI layout and mobile long-price behavior are readable.
- Next: notes/tasks spacing and hierarchy, then sidebar/guide parity. Real-device Safari remains open.


### Notes/tasks reload persistence — 2026-12-14
- Confirmed the existing trip-scoped task persistence key `trip:{trip_id}:tasks` survives a full reload.
- Browser test commit `9e533533a7d910cb6a23b1a2498fc543c53cbeb3` completes a day task, reloads the page, re-expands the day and asserts checked state, strike-through and typed notes are restored.
- CI #49271657518 passed all validation, migration, renderer, Chromium, PDF and staging checks; Pages #49271654863 succeeded. Artifact 16743252092 visually reviewed after reload.
- No renderer or schema change was required. Cross-tab sync and real-device browser storage behavior remain unverified.
- Next: remaining sidebar and guide parity, then full accessibility/device gates.


### Dynamic A4 TOC page numbers — implemented and verified (2026-12-14)
- The guide HTML now emits a second internal anchor in each TOC page-number cell when the canonical page field is blank. The pinned Japan guide CSS is not modified; page-number anchor styling is layered by the reusable renderer.
- New `engine/pdf.py` postprocessor reads Chromium PDF link annotations and named destinations, maps each blank TOC cell to the actual one-based destination page, and overlays the number using the cell's annotation rectangle. It does not infer page numbers from screen/DOM height or guess from page-break rules.
- pypdf and reportlab are added to development requirements. The helper is available as `python -m engine.pdf input.pdf output.pdf` after a Chromium PDF has been generated.
- Renderer unit test uses multiple named/direct PDF destinations to guard per-entry mapping. Chromium integration tests verify the actual sample and Seoul PDF page numbers and absence of placeholder zeros.
- Full CI [#49278612410](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278612410) and Pages [#49278609671](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278609671) passed. Artifact `16747387267` was visually inspected.
- Next A4 task: test dense multi-region guides and compare page breaks, overflow and typography to the immutable Japan reference. Keep this PDF postprocessor as a staging/export capability; do not overwrite published files without owner approval.


### Seoul A4 multi-page review — 2026-12-14
- Reviewed the final 11-page PDF for the nine-day/four-region Seoul fixture in artifact `16747387267`. Text content is present on every page and text-block bounds remain inside page margins.
- Pages 9–11 were visually inspected; denser two-day schedule content is readable and the shorter day/flight pages preserve the intended one-day-per-page composition without clipping. No page-break change was justified by this fixture.
- Continue with longer/dense schedule fixtures and typography/page-density comparison against the full Japan 2026 guide.


### Dialog keyboard focus and dismissal — implemented and verified (2026-12-14)
- Native modal dialogs now explicitly contain Tab/Shift+Tab focus, including the single-focusable-control edge case. The visible invoker receives focus after close; when the dialog was opened from the mobile menu, focus returns to the hamburger button rather than the now-hidden menu item.
- Backdrop dismissal and Escape close remain supported. The close handler restores focus on the next animation frame after the dialog leaves the modal top layer.
- Browser tests cover eight desktop dialogs for focus containment, backdrop dismissal and trigger restoration, and the mobile News dialog for keyboard containment, Escape close and menu-button restoration.
- CI [#49281167084](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49281167084) and Pages [#49281165424](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49281165424) passed. This is dialog-specific interaction evidence, not complete WCAG/assistive-technology certification.
- Owner decision (2026-12-14): real screen-reader/VoiceOver testing is not a project requirement. Retain existing automated accessible-name, dialog-focus, reading-order and keyboard regression checks; do not block completion on assistive-technology testing.


### Accessibility progress — 2026-12-14

Implemented and verified:
- Weather forecast status now uses a polite live region (`role="status"`, `aria-live="polite"`, `aria-atomic="true"`) so asynchronous updates are exposed to assistive technology without stealing focus.
- Chromium integration coverage audits visible buttons, inputs, selects, textareas and custom `role=button` controls for non-empty accessible-name sources; checks native dialog `aria-labelledby` targets; and asserts the main, labelled navigation and itinerary landmarks.
- Dialog focus containment, Escape/backdrop dismissal and opener restoration remain covered by the preceding dialog accessibility work.
- Full CI [#49292830952](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49292830952) passed all jobs; Pages deployment [#49292829049](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49292829049) succeeded.

Remaining:
- Measure text/background contrast for the actual rendered states and responsive variants.
- Review heading hierarchy, landmark order and reading order, including hidden mobile filter/menu states.
- Test keyboard operation of all non-dialog interactions, including filters, search clear, calendar navigation and menu/filter overlays.
- Owner decision (2026-12-14): physical screen-reader/VoiceOver validation is out of scope and is not a release gate.
- Complete real iOS Safari PWA/offline checks separately; Chromium emulation is not a substitute for a physical iPhone.


## CJK typography and dense A4 verification — 2026-12-14

- Approved source: official Noto Serif CJK Version 2.003 TTC, pinned to upstream commit `9b0f1436e455d902de067a2501422e5dc71ad16b`; the CI workflow verifies SHA-256 `5d9c31a059600193c9d7968a998bde886ccdc77e934006ad243b41794c496a7d`. The matching SIL OFL 1.1 license is acquired from the same commit. The source font binary is not committed.
- Optional staging flags `--cjk-font-source` and `--cjk-font-license` generate guide-specific JP/KR WOFF2 subsets from final rendered guide text. Missing glyphs fail the build; the font and license are hashed, copied to output and service-worker precache.
- Engine-only CSS fallback stacks route Japanese/Korean glyphs through the generated Noto subset while Latin continues to use the pinned Inter, Playfair Display and JetBrains Mono assets. The immutable Japan reference CSS is not modified.
- CI [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) passed the eight-day/two-region Japanese stress fixture: 214 required CJK glyphs, 116,740-byte JP WOFF2, seven-page A4 PDF, no blank pages, no system CJK fallback font resources, extractable text and HTTP 200 offline service-worker fetch. Artifact `16767118596` was visually inspected.
- The stress fixture also exposed and fixed variable-length cover-highlight overflow through a renderer-injected responsive layout; the pinned CSS remains unchanged. Up to three highlights remain centered; larger sets use a bounded three-column grid.
- Remaining: physical iOS Safari/PWA/offline testing, live weather/news provider reliability, owner review of migrated Seoul content and explicit release approval. VoiceOver is out of scope.


## Trip overview and countdown refinement — 2026-12-14

- Trip overview includes canonical accommodation name, stay date range, distinct location label, booking status and price. Unknown booking state is labelled "Not recorded"; unknown payment state is omitted. Trip-level date range is formatted for readability.
- Countdown uses local calendar dates rather than UTC date parsing, correct singular/plural day wording, and an explicit trip-completed state after the end date. The trip end date is included in the client configuration.
- Browser regression cases freeze Asia/Tokyo time at the trip start date, one day before departure and after the trip end. Full validation [#49321998999](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321998999) passed.


## Task overview, mixed-script CJK and final A4 review — 2026-12-14

- Task overview now includes live counts for open, in-progress, done and cancelled items. Counts synchronize with trip-scoped browser-local completion state; cancelled tasks are read-only. Due-date and no-fixed-date groups remain, and the new summary is covered by desktop/mobile Chromium assertions and screenshots.
- The Seoul migration staging build now receives the pinned official Noto Serif CJK TTC and matching OFL license. Its generated JP subset is 6,332 bytes and KR subset 7,156 bytes; glyph coverage, browser loading, PDF embedding/extractability, absence of WenQuanYi fallback and offline service-worker retrieval are all tested. The source TTC is not committed.
- The eight-day/two-region Japanese stress guide remains green: 214 required glyphs, 116,740-byte JP subset, seven A4 pages and offline HTTP 200 retrieval.
- Long dual-timezone labels receive an engine-only 104px time column when the authored label exceeds 12 characters. The pinned Japan reference CSS is unchanged; the Seoul A4 page now avoids the previous narrow vertical wrapping.
- Verified A4 counts: pinned Japan reference 45 pages with intended web fonts loaded; Seoul migration pilot 11 pages; canonical two-day sample four pages. All 11 Seoul pages have been visually reviewed; the 42-page reference contact sheet and selected full-resolution pages have been checked.
- Full validation [#49328167800](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49328167800) passed: 29 engine/renderer tests, 28 Chromium integration tests and two real-source CJK browser/PDF/offline tests. Pages [#49328163669](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49328163669) succeeded.
- Remaining gates are physical iOS Safari/PWA/offline testing, real weather/news provider reliability, owner review of migrated Seoul content, and explicit release approval. VoiceOver is out of scope.


## Live timezone clock regression — 2026-12-14

- Added a deterministic Chromium regression for the Seoul pilot's configured `Asia/Seoul` and `Europe/Vienna` clocks. The test fixes UTC time at two instants, captures the 30-second `setInterval` refresh callback and verifies both displayed clock values change as expected.
- The full validation [#49330170429](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49330170429) passed with 29 Chromium integration tests, 29 engine/renderer tests and two real-source CJK browser/PDF/offline tests. Pages [#49330163758](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49330163758) succeeded.
- This closes the automated live-clock logic gap; physical iOS safe-area checks remain manual; VoiceOver is out of scope by owner decision.



## Owner-confirmed product north star — Japan 2026 gold standard

The product objective is a **reusable trip template/engine for future itineraries**, derived from the owner's Japan 2026 project:
- Live benchmark: https://tonderm-miharu.github.io/japan2026/itinerar.html
- Pinned source mirror: `engine/tests/reference/japan2026/itinerar.html` and `engine/assets/japan2026-dashboard.css`.
- Japan 2026 defines the quality bar for dashboard information architecture, visual hierarchy, interaction behavior, editorial A4 guide and practical offline/mobile experience.
- The reusable engine must preserve those qualities while moving trip-specific content/configuration into the canonical trip document. A new trip should be creatable by supplying data, not by editing renderer code or duplicating Japan-specific constants.
- Seoul 2027 is a non-Japan migration/pilot fixture only. It is useful to prove portability, but it is not the product's primary objective and its sample content is not approved for publication.
- Scope remains completion, not feature expansion. Prioritize parity, portability, deterministic builds, data integrity and release verification. Keep the pinned Japan reference HTML/CSS and production data immutable; make generic adaptations in engine-owned code.


### Reusable guide-region theme portability — 2026-12-14

- Removed the renderer's hard-coded list of Japan region names. The renderer now reads the immutable guide stylesheet, discovers its supported `.region-header.*` theme selectors and derives a matching class from the semantic region ID (including the existing `region-` prefix convention).
- Regions without a matching reference theme use the optional validated `guide.regions[].color` hex value, with a neutral fallback. Canonical data does not store CSS class names; the Japan reference CSS and production trip data remain unchanged.
- Regression tests cover Osaka/Kyoto reference theme retention, generic region IDs and custom color fallback. Full schema/engine/Chromium/CJK validation passed in run [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626).


### Deterministic font-loaded Japan A4 reference — 2026-12-14

- A fresh full validation artifact `16805200163` from run `49380233038` contains a 45-page A4 Japan reference PDF with Noto Serif JP, Inter and Playfair Display embedded. The prior 42-page artifact `16782446257` used fallback WenQuanYi Zen Hei and Liberation fonts, so it was not a valid typography/pagination baseline.
- The current font-loaded 45-page reference contact sheet and selected full-resolution pages were reviewed. The pinned source contains a few sparse continuation pages; they are part of the source output and were not altered.
- `engine/test_browser.py` now waits for network idle and `document.fonts.ready`, checks the four expected web font families, and asserts the 45-page reference result. Commit `9e9348e36764d4f39efefa9cf0bca0e7dba3ed69`; validation run `49381057879` passed.


### Generic region identity and weather forecast horizon — 2026-12-14

- Guide theme normalization strips `region-` only as an ID prefix; internal occurrences in generic IDs are preserved. Regression fixture `guide-region-coast` protects this behavior.
- Weather no-data cards now distinguish dates beyond the configured Open-Meteo forecast horizon from missing coordinates and from in-window provider failure without cached/seasonal data. The displayed horizon and API request both use the configured value, capped at 16 days.
- Browser coverage creates a future-dated fixture relative to the test date, sets a 10-day horizon, disables seasonal fallback and checks the explicit not-yet-forecastable message. Full validation run `49382210626` passed, including the new relative-date forecast-horizon browser regression.
