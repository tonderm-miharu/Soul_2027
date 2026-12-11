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
