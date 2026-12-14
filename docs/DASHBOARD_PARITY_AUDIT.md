# Dashboard parity audit — Japan 2026 reference vs Master Trip Engine

**Audit date:** 2026-12-14  
**Live checkpoint:** [`PROJECT_STATUS.md`](../PROJECT_STATUS.md) is the authoritative current handoff/status document.  
**Reference:** `engine/tests/reference/japan2026/itinerar.html` and `engine/assets/japan2026-dashboard.css`  
**Candidate:** `engine/renderers/dashboard.py` and the generated canonical dashboard  
**Purpose:** Record implementation-level parity findings before further renderer work. This is not a release approval or a pixel-parity claim.

## Executive finding

The candidate already has a substantial data-driven dashboard and reuses the pinned Japan CSS, but it is not a direct port of the reference. The reference contains a number of bespoke interactions and visual modules whose data is hard-coded or tied to Japan-specific legacy structures. The candidate intentionally replaces those with canonical, trip-independent records. Parity therefore means preserving the useful interaction and information hierarchy while making the behavior data-driven; it does not mean copying Japan-specific labels, dates, providers or assumptions.

The most important structural mismatch found in this audit was the header composition: Japan places the progress strip above the header inside one sticky shell, while the candidate placed the header first and the progress strip after it. This was corrected in the renderer and covered by a browser integration test in commits:
- Dashboard fix: `a1b2c4b2e284fdd8a434c2f9f18c45b931ee77af`
- Browser regression: `6dbf2666ca0a061f766caab707277a42e2106ae9`

The sticky-shell Chromium regression passed in CI run [#49157726403](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157726403). The actual screenshot from that run was visually inspected; the progress strip/header order and sticky wrapper were confirmed. This is structural verification, not full visual parity.

## Overnight-city day-card heading rule — 2026-12-14

The Japan 2026 reference explicitly labels its per-day LOCATIONS mapping as “where to sleep”. The primary day-card heading therefore represents the overnight city, not a sightseeing stop or the day's editorial title. The secondary line carries the day title and optional subtitle.

Master Trip Engine applies this rule data-first:
1. Resolve the linked day's stay and accommodation.
2. Use the accommodation's location_id as the card heading city when present.
3. Fall back to the day's location_id when no accommodation city is configured.
4. Render the city heading in uppercase; retain the day title/subtitle on the second line.

The Japan reference HTML/data remains immutable. This is a reusable engine rule, not a Japan-specific location list.

## Component inventory

| Reference component / behavior | Candidate implementation | Assessment | Remaining work |
|---|---|---|---|
| Sticky shell with progress strip above header | Now wrapped in `.sticky-header`, progress strip first | **Implemented; automated-tested** | Review desktop/mobile screenshots after CI |
| Logo, trip title, clocks, search, countdown | Desktop/tablet retains configured clocks, search and countdown; mobile uses a two-row brand/search + primary-clock/actions shell | **Responsive browser-tested; mobile visually-reviewed** | Compare desktop typography/density and verify real-device Safari; mobile intentionally hides countdown and secondary clock |
| Tag filters and action navigation | Desktop retains full filters/actions; mobile shows Calendar/Tasks/Hotels/Links icons plus menu, with tag filters available in the hamburger Filters overlay | **Automated-tested; mobile visually-reviewed** | Compare iconography and spacing; complete keyboard/focus review of the filter overlay |
| Phase/day progress strip | Generated from canonical phases and day membership; accessible day buttons | **Implemented structurally** | Compare phase colors, labels, widths and active/past-day behavior against reference |
| Sidebar timezones | All configured clocks in desktop sidebar; primary configured clock in compact mobile header | **Implemented; live 30-second IANA refresh automated-tested; desktop/tablet/mobile visually-reviewed** | Verify safe-area and clock presentation on a real device |
| Sidebar calendar | Real Monday-first month grid generated from actual trip dates | **Implemented; automated-tested; screenshot-reviewed** | Recheck only for a demonstrated density or device-specific regression |
| Sidebar news and news modal | Optional RSS feed, sanitized links, browser cache, sidebar and dialog; native dialog source links use dashboard accent styling | **Automated-tested; empty/error/stale-cache states visually-reviewed** | Verify live provider reliability and compare sidebar density using a representative multi-week trip fixture |
| Day-card date/location/title/subtitle | Canonical date/location and combined title–subtitle line; phase-colored gradient date marker with a muted weekend variant | **Automated-tested; visually-reviewed (desktop/tablet/mobile; long-text widths 1365/768/390/360 px)** | Compare spacing, typography and density against the reference; long content now wraps without overlap or horizontal overflow |
| Day-card accommodation and booking badges | Header shows canonical accommodation name, price and tag icons; expanded detail shows provider, known booking/payment status, meal plan, cancellation deadline/policy and room notes; long prices wrap below details on mobile | **Automated-tested; visually-reviewed (expanded desktop/tablet/mobile fixture)** | Continue matching expanded detail density and long-value edge cases; suppress unknown statuses and never infer missing values |
| Day-card tag icons | Canonical tag definitions and generated SVG/emoji icons; configured tag colors drive icon stroke and frame border | **Automated-tested; visually-reviewed (desktop/tablet/mobile)** | Compare icon size, placement and vocabulary against the reference; neutral fallback remains when no color is configured |
| Inline weather and weather details | Seasonal fallback inline; optional Open-Meteo live forecast and weather dialog | **Implemented; automated-tested (fallback, refresh and inline/detail synchronization)** | Verify real provider uptime/network behavior; reference-specific historical fields remain intentionally trip/provider-specific |
| Day timeline | Canonical typed timeline with time, text, optional description/status, vertical rail and category-colored dots | **Automated-tested; visually-reviewed (desktop/tablet/mobile)** | Compare dense/long schedules, missing-time entries and optional descriptions against the reference |
| POI / map actions | Canonical stops with safe external map links, query/address/coordinate/name fallback, optional Details links, category/status metadata and SVG pin | **Automated-tested; visually-reviewed (desktop/tablet/mobile)** | Compare dense multi-POI spacing and provider-specific expectations; empty targets now render as non-interactive labels rather than empty links |
| Day notes | Structured visible notes with semantic SVG markers for info/tip/warning/highlight/reminder | **Automated-tested; visually-reviewed (desktop)** | Fine-tune spacing/emphasis against reference; mobile/tablet review pending |
| Per-day tasks | Canonical tasks associated to days; trip-scoped browser-local completion state; checked/strike-through styling | **Automated-tested; reload persistence verified; visually-reviewed (desktop)** | Compare compact task treatment, overdue/today cues and priority display; mobile/tablet review pending |
| Task overview | Dated/undated groups with live Open / In progress / Done / Cancelled counts, priority, descriptions and safe reference links; cancelled tasks are read-only | **Automated-tested; visually-reviewed (desktop/mobile)** | Revisit only if approved real trip data exposes a specific hierarchy or due-date cue gap |
| Hotel, transport, contacts, links views | Canonical records in native dialogs | **Implemented functionally** | Improve visual parity and add any reference fields that have canonical equivalents |
| Trip overview | Counts, phase summary, task status and canonical accommodation details | **Implemented; automated-tested; screenshot-reviewed** | Final reference comparison; do not infer missing booking/payment data |
| Countdown and timezone clocks | Local-calendar countdown, singular day wording, start-today and trip-completed states; configured IANA clocks | **Countdown and live clock refresh automated-tested (local date, 30-second IANA callback)** | Verify safe-area and final clock presentation on a real device |
| Print behavior | Reversible expansion before print and restoration after print; dense Japanese A4 subset/PDF/offline gate | **Implemented; automated-tested; Chromium A4 comparison visually reviewed** | Physical iOS Safari print preview remains unverified |
| Keyboard/dialog accessibility | Native dialogs have tested Escape/backdrop dismissal, Tab/Shift+Tab containment and focus restoration; weather status has a polite live region; progress strip, day toggles, task checkboxes and calendar links have keyboard activation and focus-indicator regression coverage | **Automated-tested for representative paths/states** | Extend coverage to any demonstrated keyboard/focus regressions; physical screen-reader testing is out of scope by owner decision |

## Confirmed architectural differences

1. **The canonical renderer is server-generated from one normalized model.** The reference dashboard renders from legacy JavaScript constants and Japan-specific arrays. Do not copy those constants into the engine.
2. **The reference's news module is Japan Times-specific.** The engine's optional feed configuration is the reusable equivalent; do not hard-code Japan Times into other trips.
3. **Reference hotel badges encode Japan-specific provider/payment details.** Only render badges when equivalent canonical data exists. Never infer paid, booked, cancellation or provider states.
4. **Reference weather includes Japan-specific presentation and historical assumptions.** The engine must use canonical coordinates, configured provider data and explicit seasonal fallback only.
5. **The candidate's native dialogs are not visually identical to the reference's bespoke modal overlays.** Functionality is present; visual treatment remains a parity item.
6. **Reference map interactions are provider- and trip-specific.** The candidate currently exposes safe external map links from canonical stop/location data. An embedded map is not yet a parity requirement unless the canonical schema and project configuration define a reusable provider behavior.

## Priority order for the next implementation iterations

### P0 — verified high-visibility dashboard baseline
- Sticky shell, responsive header, progress strip and complete-month calendar are implemented, Chromium-tested and screenshot-reviewed. Calendar and progress controls have keyboard activation and visible-focus coverage.
- Day-card hierarchy, phase/date markers, tags, accommodation details, timeline and long-title wrapping have automated regression coverage at desktop/tablet/mobile widths.
- Re-open these areas only for a demonstrated regression; do not reopen approved reference CSS or architecture decisions.

### P1 — remaining dashboard parity
- Task overview now has live status counts, read-only cancelled items, due-date/no-date groups and local completion synchronization; desktop/mobile Chromium evidence and screenshots passed. Trip overview phase/stay summaries are also browser-tested and screenshot-reviewed.
- Desktop/tablet/mobile sidebar density, local-date countdown, live IANA clock refresh and weather refresh/fallback states now have Chromium and screenshot evidence. Real-device safe-area and live provider reliability remain.
- Review POI/map and news empty/error/cache behavior in the final consolidated desktop/tablet/mobile pass.

### P2 — final quality and release gates
- Dialog keyboard focus/dismissal, accessible names, landmarks, reading order, contrast and focus indicators have representative automated coverage; physical screen-reader verification is out of scope by owner decision (2026-12-14).
- A4 has a dense eight-day/two-region Japanese stress fixture and the migrated Seoul mixed JP/KR candidate; both use the pinned official Noto source, embed local subsets in PDFs, avoid system CJK fallback and pass offline retrieval. The Chromium comparison against the complete 45-page reference is complete; physical iOS Safari print preview remains open.
- Complete real iOS Safari PWA/offline checks, migrated-content owner review and explicit release approval.

## Reusable guide-region theme handling — 2026-12-14

- The guide renderer no longer maintains a hard-coded list of Japan region names. It discovers region-header theme selectors from the immutable pinned guide stylesheet and derives the class from the semantic region ID.
- If a region ID has no matching reference theme, the renderer uses its validated canonical guide.regions[].color value, with a neutral fallback. The schema restricts that optional color to a six-digit hex value.
- Regression coverage includes retained Japan reference themes (Osaka/Kyoto), generic region IDs and custom color fallbacks. The code and schema are committed; the full validation workflow is pending and must pass before this change is marked verified.
- The pinned Japan guide CSS and Japan production data are unchanged.

## Verification rules

- A unit test confirms only the asserted structure/logic.
- A green Chromium suite does not establish Safari/iOS compatibility.
- A screenshot capture is not a visual pass until the image is inspected.
- Keep the Japan reference fixtures immutable.
- Do not replace published `docs/` outputs or legacy `trip.json` during parity work.
- Keep each visual/functional claim labelled as implemented, automated-tested, visually-reviewed, or device-verified.


### Calendar selection state — 2026-12-13
- Added synchronized selected-day styling to the sidebar calendar and full calendar dialog. Clicking any day target marks all matching date cells selected, sets `aria-current="location"`, closes the dialog when applicable, and expands/scrolls to the corresponding itinerary card.
- Corrected the calendar weekday CSS selector from the unused `.calendar-weekday` to the actual generated `.calendar-header` class.
- Added Chromium assertions for synchronized selected state and accessible current-location marker.
- Renderer commit: `3a9d8c0` (see Git history for full SHA); browser test commit: `f27afd06f92bfb95ab2ac6a5e3be4737f2bbb190`.
- CI and screenshot review are pending; do not mark the change verified until both complete.


### Calendar phase-color parity — verified
- Calendar cells now receive the canonical phase color from their associated day and display a narrow phase-color marker. The selected-day outline remains independent and visually dominant.
- Browser test compares the calendar cell phase token to the corresponding day-card token and checks the pseudo-element marker.
- Renderer commit `4ac2304c9491b4bffde3d451cb056d9ee73b8797`; test commit `9b86d0686096ed962af67ea049a7277afbf5fa50`.
- CI #49164323095 passed; artifact 16697381154 visually reviewed at desktop, tablet and mobile sizes.


### Complete-month calendar refinement — verified (2026-12-13)
- Replaced blank placeholders for dates outside the trip with muted, non-interactive day numbers. Trip dates remain clickable and carry canonical phase markers; selected state remains synchronized across sidebar and dialog.
- Reduced calendar cell height toward the Japan reference's compact month grid.
- Renderer commit `c673156fc169c28e16d5ae86d8161b5d379c9d69`; browser regression commit `d154f13865951a899653bf2e81b0744ca4544a13`.
- Test asserts a complete June 2027 grid (30 dates), 21 non-trip dates before the June 22 start, and preserved active day target.
- CI #49165057069 passed; artifact 16697488537 visually inspected at desktop, tablet and mobile sizes.


### Timeline reference-selector cleanup and regression — pending CI
- Removed unused candidate timeline selectors that did not match the rendered `.tl-item` / `.tl-dot` / `.tl-time` / `.tl-text` markup. The pinned Japan reference stylesheet supplies the intended vertical line and type-specific marker colors.
- Chromium test now expands day 1, asserts the actual timeline markup is visible and checks distinct category marker colors. It captures `seoul-expanded-timeline.png` for visual review.
- Renderer commit `747593f586074e758223e0fc1f62fc43b7937866`; test commit `90553c95d6d89c4a70266d1c44902aef3ca49acd`; CI #49165374886 pending.


### Timeline test fixture correction
- First run #49165374886 failed because test expectations for June 2027 were applied to the master example's May 2027 fixture. Corrected the test to check May (31 total, 13 inactive dates) in the root fixture and June (30 total, 21 inactive dates) in the Seoul pilot fixture.
- Test commit `9026863305d8345496f0beaa53e23fc7f4a9cf99`; corrected CI #49165520159 pending.

- Follow-up: master example contains only two May dates (14–15), so the expected non-trip count is 29. The earlier 13-count correction was still inaccurate; corrected in test commit `d3737dcefa72bd2f977a5f0d532dfa797b014392`, CI #49165645645 pending.


### Timeline screenshot synchronization — pending CI
- Previous CI #49165645645 passed, but artifact 16698101171 did not visibly show the expanded timeline despite the basic locator assertions. Updated the browser test to wait for the animated `.day-body` to exceed 40px and reach opacity 1, then assert visible event text before capture.
- Test commit `9a918f9da5b10518d6b5c71a424c8a775ef4d9cf`; CI #49166129009 pending; visual review still required.


### Timeline regression assertion correction
- CI #49166129009 reached the stricter timeline assertion and failed because the expected text was incorrect: canonical master fixture says `Arrive and check in`, not `Arrive in the valley`. Updated the test to use the exact fixture text in commit `283f96e42016876591c485d613207ecd35bf7cd1`. New CI pending; visual parity still not signed off.


### Timeline screenshot clipping — pending CI
- Inspected artifact 16698250913 from successful CI #49166391072. The screenshot captured an intermediate expansion: the day panel was visibly clipped although basic assertions passed.
- Updated browser test to wait until the inner content fits without overflow (scrollHeight <= clientHeight +1) and the body is fully expanded, before screenshot. Commit ba6356ca4dde3b6aa15afc0a03ba920e4f951a37; CI #49166780319 pending.


### Timeline expansion — verified (2026-12-13)
- Validation #49166780319 passed all jobs. Artifact 16698118312 was visually inspected: expanded Schedule and Places content is fully visible without clipping. The browser test waits for full inner-content fit before screenshot capture.
- Expansion/screenshot synchronization is verified. Multi-event category density and visual treatment remain a P1 refinement. Proceed next with weather lifecycle and POI/map affordances, keeping canonical weather disabled unless explicitly configured.


### Weather fallback lifecycle regression — pending CI
- Added a separate generated test fixture with explicit weather enablement, location coordinates and a May seasonal fallback. Chromium test checks inline day-card weather, expanded detail and the weather dialog's fallback values/label. Source master fixture and Seoul pilot remain unchanged.
- Test commit da98ed8f28159da370e6d07eba8e3496c06bcabd; CI #49167089090 pending.


### Weather fallback and POI map-link tests — pending CI
- Weather browser fixture now uses a real canonical guide-region ID (`guide-arrival`) after semantic validation rejected an invented region ID. It exercises seasonal fallback values in inline card, expanded details and weather dialog.
- Migrated Seoul browser test now asserts three POIs, safe Google Maps link behavior, and visible day notes. Commit 319bf458937cfea3b77e45e82ad71a35b518de87; CI #49167259570 pending.


### Weather fallback and POI/map affordances — automated-tested, visual review pending
- CI #49167415722 passed seasonal fallback rendering in inline day-card weather, expanded detail and weather dialog. Test uses explicit fixture data only; the canonical master and Seoul trip data are not altered.
- POI map links now prefer explicit map URL, map query or address, then precise coordinates, then name. Links include accessible labels and retain `target=_blank` with `noopener noreferrer`. Migrated Seoul browser assertions cover three POIs and the first map link.
- Latest test commit a8e50f247522c9a0421b208d2333d2f11fad9d94 captures weather fallback and expanded POI/notes screenshots for visual review; CI pending.


### Weather and POI visual review — 2026-12-13
- Weather fallback screenshot from artifact 16697704338 reviewed: seasonal fallback cards and attribution are clear; status explains no live forecast days are within the 16-day horizon.
- POI assertions passed in CI #49167552855, including exact coordinate-based Google Maps URL and accessible label. Its screenshot was captured while collapsed; test corrected to wait for full expansion before capture. Commit 4ee33c099a5422e2aeaabf751d5547effe3784e9 pending CI/visual re-review.


### POI, notes and tasks — visual review/refinement
- Artifact 16697979349 from successful CI #49167798046 was inspected: expanded POIs and notes are visible; weather fallback dialog also reviewed. Coordinate-based map links and accessibility assertions passed.
- New renderer commit 85c997491b8f315802c4424f40a1c1b687a7bd82 adds semantic note markers and improved day-task checkbox visual/focus/checked states; CI #49168046089 pending.


### Notes and per-day tasks — pending CI
- Added typed SVG note markers and improved day-task checkbox accessibility/checked appearance in renderer commit 85c997491b8f315802c4424f40a1c1b687a7bd82.
- First run failed before tests because test fixture note objects omitted required IDs. Corrected fixture in commit 99ce39f5e083ba5175b35b2ed3358c39fda132c1. CI #49168172295 pending.


### Notes, tasks and overview — verified (2026-12-13)
- CI #49168760877 passed. Artifact 16699366419 visually reviewed: note-kind icons and colors, day-task checked state, weather detail and full expansion render correctly.
- Overview now uses a phase timeline with phase color bar, date range, day count and unique places, matching the reference's information hierarchy. Browser assertions cover phase count, phase label/date/places and phase-color consistency. Overview screenshot inspected.
- Remaining P2: secondary dialog visual/focus review, news empty/error/cache states and A4 print page-break comparison. Mocked live weather refresh is now verified in CI #49169077879.


## Latest visual/CI checkpoint — 2026-12-13
- Current validated tree: `791d5a36b0de3cce20013fa008ce9725a85aa605`; CI #49168760877 passed all jobs. Pages workflow #49168759280 succeeded.
- Artifact 16699366419 reviewed: overview phase timeline shows four phases with canonical colors, compact date ranges and place summaries; weather/notes/tasks screenshot shows seasonal fallback, warning/tip SVG markers and completed checkbox treatment.
- The weather/notes/tasks test now waits for the full day panel to expand before capture. The prior artifact captured an intermediate/collapsed state; latest artifact confirms the expanded state.
- Notes/tasks and overview are now automated-tested and visually reviewed at desktop. Tablet/mobile-specific visual review and real-device Safari verification remain outstanding.


### Live weather lifecycle — verified (2026-12-13)
- CI #49169077879 passed mocked live Open-Meteo refresh: one request updates inline day-card temperature, expanded weather detail and weather dialog. Artifact 16699770059 visually inspected; live forecast labels and values are consistent.
- Seasonal fallback was separately verified earlier. Actual external provider availability and mobile device behavior remain outside CI.


### Dialogs, news and print — verified (2026-12-13)
- CI #49170376814 passed. News success/cache, empty feed and provider error states are automated-tested. Empty/error screenshots in artifact 16699493247 visually reviewed; dialog content is readable and recovery states are explicit.
- Dialog Escape close and focus restoration to the invoking desktop button are tested.
- Guide phase dates use compact month/day formatting. A4 cover, contents and overview pages visually compared to Japan 2026 reference; overview dates are now compact and legible. Page count and PDF generation are tested.
- Known gap: dynamic TOC page numbers are not generated unless explicit page values are supplied in canonical TOC data. Do not guess page numbers; needs a reliable print-pagination solution.


### Stale news cache fallback — verified
- Browser test seeds a stale localStorage cache, simulates provider HTTP 503, and confirms cached headlines remain available in sidebar and dialog. Test commit e8118a153c1de8fa05b56eedc498dd782a9d1d30; CI #49170843738 passed.
- News state coverage now includes success/cache, empty feed, provider error with no cache, and stale cache fallback.


### A4 cover and accommodation price rendering — verified (2026-12-13)
- Cover fallback dates use editorial month/day formatting and respect an explicit canonical cover date label. CI #49171464460 passed; artifact 16700416645 cover inspected.
- Guide day cards now format canonical money objects using `display_override`, or amount + currency fallback. They no longer stringify a Python dictionary into the PDF. CI #49171908329 passed; artifact 16700132258 page 6 inspected: title width restored and price label legible.
- Full A4 page-break/TOC pagination parity remains open; dynamic page numbers must not be invented.


### Latest verification — 2026-12-13
- Current main HEAD `f873788fa47da9cca9a4c5b148d48b3e7b130ab5`; full CI #49172341656 passed, including Chromium integration and screenshot/PDF generation.
- Browser regression coverage now exercises the rendered timeline category markers. Latest artifact 16700178718 reviewed at desktop and mobile; this does not establish real-device Safari parity.
- Latest Pages workflow #49172340057 succeeded. Seoul remains a staging pilot; no publication approval is implied.


### Day-card header metadata refinement — 2026-12-14
- Renderer commit `db075e63b503c0c8a864433836d8eed1f947c475` combines the day title and optional subtitle on one reference-style line. The header's right column now groups canonical accommodation name, price and day tag icons into a compact metadata treatment.
- Expanded accommodation details now render only canonical stay fields: provider, known booking status, known payment status, meal plan, cancellation deadline/policy, room notes and price. Unknown booking/payment values are omitted. Provider CSS classes use an allow-list; dynamic text is escaped.
- Renderer regression test covers the title/subtitle line and Booking, pay-on-site, breakfast and cancellation details. The first run failed because the fixture stay was not attached to a day; test fixture correction commit `661af5c8e313b1c07f46f95ac9b1b7c4ca23dcc4` links `stay-01` to `day-01`.
- CI #49258139865 passed all jobs; Pages build/deployment #49258138092 succeeded.
- Artifact 16736661887 was visually inspected at desktop 1365 px, tablet 768 px and mobile 390 px. The desktop/tablet header metadata alignment is visible; mobile intentionally hides the accommodation/tag column. Expanded badge content is unit-tested but was not separately screenshot-reviewed in this artifact.
- Remaining: consolidated audit of all day-card/sidebar hierarchy and further visual comparison of expanded accommodation details. No real-device Safari claim; no canonical trip data or published Seoul output changed.


### Expanded accommodation metadata — browser and visual verification (2026-12-14)
- Added a dedicated generated test fixture (without changing the canonical master example or Seoul source data) that links `stay-01` to `day-01` and supplies provider, confirmed booking, pay-on-site, breakfast, cancellation deadline/policy and room notes.
- Browser test commit `b4fe852f51cb5745c9b4e99813deb1a1dfa5bdf0`; CI #49258787812 passed. It expands the day card, checks the visible metadata and captures `stay-metadata-expanded.png`.
- First screenshot artifact 16735904376 exposed an unstyled booking-status label. Renderer commit `1b173bd7bc53e90b4be2fdc2e63bc4139ffddfad` adds a consistent blue pill treatment and a computed-style regression assertion.
- CI #49259228741 passed all jobs; Pages workflow #49259226759 succeeded. Artifact 16737212284 visually reviewed: provider, confirmed, on-site, breakfast and cancellation badges read as a coherent group; price, room note and cancellation policy are visible.
- This is desktop browser screenshot evidence for the expanded accommodation block. Tablet/mobile expanded-state review and real-device Safari verification remain open. No canonical trip data or published Seoul output changed.


### Compact mobile header parity — 2026-12-14
- Comparison against the pinned Japan mobile screenshot identified a genuine layout gap: the candidate showed a separate countdown row and tag-filter strip, while primary actions were hidden or wrapped.
- Renderer commits `9b7c3d11bf177517ace9ab755bbbaad8ed7cdf11`, `5d337099e766d3e597be165d0bc60896fb8c003c` and `839691f34940a722f9121418f07a13909e696fed` implement a two-row mobile shell: brand/search, then the primary configured clock, icon-only Calendar/Tasks/Hotels/Links actions and menu. Countdown and secondary clock are hidden on narrow screens.
- Tag filters remain functional and accessible through hamburger → Filters overlay. Browser coverage verifies the overlay opens, all tag icons are visible, selecting a tag applies the filter and closes the overlay.
- Commit `fe4e1eedebdb17c1b9d42152fe142358667332f6` resets the Seoul mobile screenshot to scroll position zero so the visual artifact captures the complete header and first day card.
- CI #49262912432 passed all validation, renderer, Chromium, PDF and staging checks; Pages workflow #49262910684 succeeded. Artifact 16737864300 was inspected at 390 px; the mobile header now fits in two rows and day cards remain readable.
- Remaining: real-device iOS Safari verification, keyboard/focus review of the Filters overlay, and expanded accommodation detail comparison at tablet/mobile widths.


### Responsive expanded accommodation details — 2026-12-14
- Browser fixture coverage now expands the same canonical stay at desktop, tablet (768 px) and mobile (390 px), checks all provider/status/payment/meal/cancellation badges, computed booking-status color and cancellation policy, and captures one screenshot per viewport.
- Initial mobile screenshot showed the price wrapping as `65` / `EUR`. Renderer commit `5d24246b062a6f848f0fbea7a8b1a2577e7960bd` applies a mobile no-wrap rule to the hotel-card price. Test assertion was refined in `df199669597e2320ba2a45fb3d749639e6d109c5` to verify computed `white-space` rather than the stretched grid cell's bounding-box height.
- CI #49264310013 passed all validation, renderer and Chromium checks; Pages #49264306864 succeeded. Artifact 16739094788 was visually inspected at all three widths: badges wrap cleanly and price remains `65 EUR` on one line on mobile.
- Remaining: real-device Safari check and edge-case long provider/policy text; no canonical trip data or published Seoul output changed.


### Day-card date marker and canonical tag colors — 2026-12-14
- Reference review confirmed the reusable engine should not copy Japan-specific fixed green weekday colors or HOME OFFICE overlays. The engine instead uses each canonical phase color for the weekday date marker and a muted phase/neutral blend for weekend markers.
- Renderer commit `4966bfe823741b05a078c3533515c0912de4a452` adds the phase gradient, weekend treatment and canonical tag-color styling in the engine-specific CSS override. A configured tag color now controls the tag frame border and SVG icon stroke; absent colors retain neutral defaults.
- Browser fixture/test commit `166626f207c44cd1160264d81acb096acceb9a8a` asserts the phase color, distinct weekend treatment and tag icon color at desktop (1365 px), tablet (768 px) and mobile (390 px).
- Initial CI #49266931325 exposed that the first visual assertion was aimed at the pinned reference asset rather than the engine-specific CSS layer. The reference asset was restored byte-for-byte and the implementation moved into the renderer override. CI #49267296173 passed. Commit `43c07081b1f0146a30880968477321e328ce2e4b` improves screenshot timing by waiting for the full expanded panel; final CI #49267791255 passed and Pages #49267789120 succeeded.
- Artifact 16741202130 was inspected at all three widths. Date markers and canonical tag colors are correct; the expanded Schedule and Places panels are fully visible in the screenshots. No Japan reference fixture, canonical example data or Seoul source data was modified.
- Remaining: finish title/location spacing and long-title edge cases; then resume timeline category density/markers and POI/map parity. Real-device Safari remains unverified.


### Long day-card title/location wrapping — 2026-12-14
- Generated a dedicated long-text fixture with a long destination name, title and subtitle; canonical master data and Seoul source remain untouched.
- Browser test commit `f27370161cc3a4a5473a491d47149a1f2c20d098` checks page overflow, day-info scroll width and overlap with the date marker/right-side controls at desktop (1365 px), tablet (768 px), mobile (390 px) and narrow mobile (360 px).
- CI #49268423513 passed all jobs; Pages #49268420999 succeeded. Artifact 16741720979 visually reviewed at all four widths: title and subtitle wrap cleanly; no overlap, clipping or horizontal page overflow. No renderer adjustment was necessary.

### Timeline category marker geometry — 2026-12-14
- Added responsive browser assertions for the pinned reference's 2 px vertical rail, desktop/mobile dot dimensions and offsets, category colors (transport, food, sight, work, default), and first/last item spacing.
- Test commit `1ebd3e74849431ed2eeb08c981b67a8a11045877`; CI #49268965523 passed all validation, renderer, Chromium, PDF and staging checks; Pages #49268963520 succeeded.
- Artifact 16741242345 visually inspected at desktop (1365 px), tablet (768 px) and mobile (390 px). The five category dots remain distinct, rail alignment is stable and the timeline is readable at all three widths.
- No CSS change was needed: the candidate's canonical timeline uses the pinned reference marker styling. Remaining work is the broader dense/long schedule comparison and POI/map parity.


### POI map actions and responsive metadata — 2026-12-14
- Renderer commit `4364036971adfd0f4d0cd5f264d493c1a67038d3` groups map action, metadata, notes and optional Details link into a vertical POI entry; uses a proper SVG pin; keeps long names within the entry; and renders a non-interactive label rather than an empty map anchor when no target exists.
- Map target resolution is explicit safe HTTP(S) map_url → map_query → address → numeric coordinates → location name. Unsafe explicit schemes are rejected and safely fall back to the query when available.
- Unit tests cover URL priority/fallbacks, empty targets and unsafe schemes. Browser tests verify three Seoul POIs at tablet (768 px) and mobile (390 px), SVG icon, metadata stacking and no horizontal page overflow. CI #49269832047 passed.
- Artifact 16741633362 was inspected at desktop/tablet/mobile: map pills are visually distinct, category/status metadata is placed below each pill, and mobile entries wrap without horizontal overflow.

### Mobile long accommodation price — 2026-12-14
- Seoul's long canonical price label exposed a mobile overflow in the expanded accommodation block. Renderer commit `7a58adaaea769a0b0ddcdd1c885b1d9d5cb32a98` stacks the price below the stay details and allows wrapping on narrow screens; short labels remain one line.
- Browser assertions verify the long Seoul price fits at 390 px and the short `65 EUR` fixture stays within its own column. The first test iteration failed only because the test treated a stretched grid item's bounding-box height as text height; correction commit `8734d37f29059d8add04480b6326e74d24500f4b` asserts actual text overflow instead.
- Final CI #49270851639 passed all validation, renderer and Chromium tests; Pages #49270848470 succeeded. Artifact 16741633362 inspected: long price no longer overflows, POI metadata remains legible.
- No canonical trip data or Seoul source data changed.


### Notes/tasks reload persistence — 2026-12-14
- Browser test commit `9e533533a7d910cb6a23b1a2498fc543c53cbeb3` checks a day task after completion, performs a full page reload, re-expands the day and verifies the checkbox remains checked with its strike-through style. The two typed notes remain present.
- The renderer already persists task state under the trip-scoped key `trip:{trip_id}:tasks`; no implementation change was needed.
- CI #49271657518 passed all validation, renderer and Chromium checks; Pages #49271654863 succeeded. Artifact 16743252092 was visually inspected after reload: the completed checkbox and strike-through are restored correctly.
- Remaining: compare notes/task spacing at tablet/mobile against the pinned reference; cross-tab synchronization is not tested.


## Consolidated sidebar and A4 guide visual review — 2026-12-14

- Reviewed the generated dashboard desktop/mobile screenshots and the pinned Japan desktop/mobile references from browser artifact `16743252092`. The candidate retains the configured clock panel, a real month grid and optional news section. The fixture contains only May 14–15, 2027, so its single visible month is not comparable to the Japan reference's three visible months across a 53-day trip. This is a data-volume limitation, not a calendar-rendering defect.
- The mobile candidate intentionally does not render the desktop sidebar; its compact header keeps the primary configured clock and action icons. Physical iOS Safari, safe-area and standalone behavior remain unverified.
- Empty, provider-error and stale-cache news dialogs were visually inspected. Their content states were legible. The review found an unstyled browser-default source link; commit `3a6291d2d2b802b920f8cc7d739b2b44af0a0922` adds dashboard-accent styling with underline only on hover/focus. Chromium test asserts computed style; CI [#49275732932](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49275732932) passed and corrected screenshot artifact `16744937849` was inspected.
- Compared the generated A4 guide PDF with the Japan reference PDF. The candidate is four A4 pages because the sample contains two days and one region; the Japan reference is 42 pages. Candidate cover, contents, journey overview and region/day chapter render in the expected order, and day schedule/note content is visible. The page-count difference is explained by content volume and is not itself a pagination regression.
- **Open A4 gap:** TOC page numbers remain blank when not explicitly provided in canonical `toc.sections[].page`. Do not guess or manually hard-code page numbers for dynamic content. A reliable Chromium print-pagination strategy is still required.
- No production/published output was changed. This review is screenshot/PDF evidence, not physical-device verification or release approval.


## Dynamic A4 TOC page numbers — verified (2026-12-14)

- Chromium preserves each TOC anchor as a PDF link annotation with an internal named destination. The destination resolves to the actual page index in the final PDF, so page numbers can be derived from the PDF rather than guessed from pre-print HTML geometry.
- Renderer commit `91346326c5c9420f809bde2666f3b82e8efec06b` emits a second internal link in each blank page-number cell. `engine/pdf.py` groups annotations by destination, identifies the right-aligned number-cell rectangle and overlays the resolved one-based page number. Existing explicitly authored page values remain untouched; only blank TOC cells are generated dynamically.
- A synthetic PDF unit test covers multiple destinations and distinct target pages. Chromium integration tests cover the actual sample and Seoul outputs and assert the resulting TOC page numbers. The final A4 PDFs were inspected in artifact `16747387267`.
- Sample guide: four pages; `The valley → 4`. Seoul pilot: eleven pages; `Getting around → 4`, `Eating out → 5`, `Getting there → 6`, `Old Seoul → 7`, `Beyond the centre → 9`, `Back home → 11`. Visual inspection confirms right-aligned red page numbers in both TOC columns.
- CI [#49278612410](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278612410) passed all jobs, including Chromium and staging smoke test; Pages [#49278609671](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278609671) succeeded.
- **Remaining A4 work:** compare dense multi-region/day content, page breaks, overflow and typography with the pinned Japan guide. The PDF helper post-processes a Chromium-generated PDF; it does not change the pinned reference HTML/CSS or published guide output.


### Multi-page guide pagination review — 2026-12-14
- Reviewed the final 11-page Seoul A4 PDF for the nine-day/four-region fixture in artifact `16747387267`. The contents page links and resolved numbers remain correct.
- Extracted page text and checked text-block bounds across all 11 pages. No blank pages or content extending beyond the A4 page box were found.
- Visually inspected pages 9–11: the two-day chapter page remains readable at its denser schedule; the shorter Bukhansan day and final flight day use the existing one-day-per-page editorial layout. Their unused lower-page space is intentional, not clipped content.
- No page-break CSS change was warranted by this fixture. Longer schedules and typography/density comparison with the full Japan reference remain open.


### Dialog keyboard focus and dismissal — verified (2026-12-14)
- The browser suite now exercises eight desktop dialogs (overview, calendar, tasks, hotels, contacts, transport, weather and links). It focuses the first/last controls, presses Tab and Shift+Tab, and asserts focus remains inside the modal. It then clicks the backdrop and verifies dismissal plus focus restoration to the invoking control.
- The mobile News dialog is opened from the hamburger menu and checked for keyboard containment, Escape dismissal and focus return to the visible menu button. This avoids trying to restore focus to a menu item after its dropdown has been hidden.
- Renderer commit `24f4f8e2bf06e389d5d2074c67f582be08b8ab21` adds explicit focus-loop handling for edge cases such as a dialog with a single focusable control, and defers focus restoration until after the modal leaves the top layer. Browser test commit `28d7aeabecb0cb085e5e655635d01bc63167b084` covers the interactions.
- Full CI [#49281167084](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49281167084) passed; Pages [#49281165424](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49281165424) succeeded. Remaining automated accessibility work is limited to any demonstrated focus-indicator or state-contrast regression; physical screen-reader review is out of scope. Physical iOS layout/PWA checks remain a separate device gate.


## Accessibility checkpoint — 2026-12-14

- Renderer commit `a6126b9` adds `role="status"`, `aria-live="polite"` and `aria-atomic="true"` to the weather status message so asynchronous forecast updates can be announced without moving focus.
- Browser test commit `bd0e101` checks visible interactive control names through the tested DOM sources, dialog title references and key page landmarks. This is a project regression heuristic, not a standards-complete accessible-name computation.
- Reading-order test commit `5a1abc6` checks phase navigation → header → main → sidebar → itinerary → footer, one primary H1, the first visible heading as H1 and a labelled day list inside main. Full validation [#49301449169](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49301449169) passed.
- The rendered-component contrast regression in commit `b436550953eb4f2924a3a817135180075483cc23` measures computed foreground colors against composited ancestor backgrounds for 23 text states and one tag SVG stroke. Full validation [#49302313561](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302313561) passed all 24 Chromium integration tests; Pages [#49302311653](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302311653) succeeded.
- Evidence remains limited to the tested generated fixtures and CSS states. There is no full WCAG/axe scan, no exhaustive gradient/hover/focus/disabled-state audit across all controls, no screen-reader session or iOS/Android assistive-technology validation; these are explicitly out of scope.



## Accessibility: preliminary theme-token contrast measurement — 2026-12-14

Measured WCAG relative-luminance contrast ratios for the pinned dark-theme text tokens against the three base dashboard surfaces. Values are calculated from the exact sRGB hex tokens in `engine/assets/japan2026-dashboard.css`; the current Seoul/sample theme uses the same blue accent values.

| Foreground token | `#0a0a0a` page | `#141414` card | `#1a1a1a` hover |
|---|---:|---:|---:|
| Primary text `#f5f5f5` | 18.16:1 | 16.90:1 | 15.96:1 |
| Dim text `#b8b8b8` | 9.98:1 | 9.29:1 | 8.77:1 |
| Muted text `#8a8a8a` | 5.73:1 | 5.34:1 | 5.04:1 |
| Accent `#60a5fa` | 7.79:1 | 7.25:1 | 6.85:1 |
| Bright accent `#93c5fd` | 10.98:1 | 10.22:1 | 9.65:1 |

All measured token pairs exceed the WCAG 2.2 AA 4.5:1 threshold for normal text; the lowest pair in this limited set is muted text on the hover surface at 5.04:1. This is a token-level calculation, **not** a complete contrast audit or WCAG conformance claim.

Not covered: gradient surfaces, every hover/focus/disabled combination across all controls, all border/icon variants beyond the tested tag stroke, complete weather/news overlay combinations, or every rendered component. The pinned Japan reference CSS remains immutable. A Chromium browser regression now reads the rendered dashboard CSS custom properties, parses hex/RGB values and asserts all 15 selected text-token/base-surface pairs meet 4.5:1. It passed in full validation [#49301069044](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49301069044), including all 22 browser tests. This remains a core-token check, not a component-by-component contrast audit. Component contrast, DOM reading order, progress-strip/calendar keyboard activation and representative focus-indicator contrast are now covered by passing Chromium regressions. Next: address only demonstrated focus-state regressions, assess local CJK serif font parity and stress-test longer A4 content; physical screen-reader testing is out of scope.

### Rendered component contrast regression — verified (2026-12-14)

- Browser test commit `b436550953eb4f2924a3a817135180075483cc23` adds a computed-style contrast audit using the actual dashboard stylesheet loaded in Chromium. It creates isolated probes for all hotel/payment/provider badge variants, high/medium task priority, completed task text, today/overdue dates, live/seasonal weather badges, warning and transport news text, and the tag SVG stroke.
- The test composites semi-transparent component backgrounds over their actual ancestor surfaces and accounts for text opacity before calculating WCAG relative-luminance ratios. Text combinations must reach 4.5:1; the tag icon stroke must reach 3:1. All 24 measured states passed.
- Full validation [#49302313561](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302313561) passed all 24 Chromium tests and the remaining schema, migration, renderer, PDF and staging checks. Pages [#49302311653](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302311653) succeeded.
- This is a representative component-state regression, not an exhaustive audit. Gradient overlays, every hover/focus/disabled combination, all borders/icons and assistive-technology output are not covered. No WCAG conformance claim is made.


### Progress strip and calendar keyboard activation — verified (2026-12-14)

- Browser test commit `918b6057085c117ce3ab97adc13575b9cbbabbb1` checks keyboard activation of progress-strip day buttons with Enter and Space. Each activation selects the matching date, sets `aria-current="location"` and expands the corresponding itinerary card.
- The same test opens the calendar, focuses a day link and activates it with Enter. It verifies dialog dismissal, selected-day state, expanded day content and focus restoration to the calendar trigger.
- Full validation [#49302908461](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302908461) passed all 25 Chromium integration tests plus schema, migration, renderer, PDF and staging checks. Pages [#49302906776](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49302906776) succeeded.
- This adds to existing automated checks for mobile menu/filter keyboard operation, day-card Enter/Space activation, and dialog Tab/Shift+Tab containment, Escape/backdrop dismissal and focus restoration. It does not replace physical keyboard testing; screen-reader/mobile assistive-technology testing is out of scope.


### Keyboard focus-indicator contrast — verified (2026-12-14)

- Renderer commit `b2abebad6f4eefe3082eae4e5982aaf9112043ab` adds an explicit `2px solid var(--accent)` `:focus-visible` outline to calendar day links. Progress-strip day buttons, day-card toggles and day-task checkboxes already had explicit accent focus rings.
- Browser test commit `faf2b38f8e0708541f095b9319b3e586393159f7` traverses the actual tab order and verifies that all four control types enter `:focus-visible`, use a solid outline at least 2 CSS px wide, and reach at least 3:1 contrast against the adjacent surface.
- An initial attempt in run [#49304541318](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49304541318) failed because the test used programmatic focus and did not reliably activate the browser's keyboard-focus heuristic. The test was corrected to use real Tab traversal; no product defect was inferred from that first failure.
- Full validation [#49305190285](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49305190285) passed all 26 Chromium integration tests and all remaining schema, migration, renderer, PDF and staging checks. Pages [#49305187633](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49305187633) succeeded.
- Coverage is representative, not exhaustive: other buttons/links, hover/disabled states, focus behavior inside every dialog, screen-reader announcements are out of scope; physical-device layout/PWA checks remain.

### A4 typography, page composition and density review — verified (2026-12-14)

- Reviewed artifact `16759784431`: reference guide 42 pages, two-day sample guide 4 pages, and the nine-day/four-region Seoul pilot 11 pages. The Seoul cover, contents, overview, feature page, regional chapter pages, dense two-day schedule pages and final-day page were visually inspected.
- Extracted PDF word bounding boxes from every page of the sample and Seoul outputs. All text remained within the A4 page boxes; no blank pages, clipped text or unintended card splits were found. The densest Seoul day pages remain readable. Short feature/overview pages contain deliberate whitespace because the sample data is limited; no forced reflow or page-break CSS change was warranted.
- The guide uses local Inter, Playfair Display and JetBrains Mono. `engine/assets/fonts/README.md` records that Noto Serif JP is not bundled because the full upstream variable font is large; Japanese/Korean serif text uses system CJK fallbacks. Exact offline CJK typography parity remains an open, licensing/asset-size decision.
- The pinned Japan reference HTML/CSS was not modified. The only recent focus styling change is in the reusable dashboard renderer, not the reference guide.
- Next A4 step: evaluate an appropriately licensed and sized local CJK serif subset, then stress-test longer schedules, notes, accommodation blocks and dense multi-region pagination before changing guide typography or page-break rules.


### Noto Serif JP feasibility review — 2026-12-14

- The full official Japanese variable TTF is listed at 57.2 MB, too large to add as a normal runtime asset. The self-hosted Fontsource variable package splits Noto Serif JP into 124 WOFF2 shards totaling 7,468,952 bytes (about 7.47 MB).
- In a recent reproducible Chromium/fontTools measurement, a long article containing 594 distinct characters used 41 shards / 1,182,516 bytes; a short 134-character page used 8 shards / 283,808 bytes. A build-time `pyftsubset` operation from the 16.7 MB static source font produced a single 255,784-byte WOFF2 for the same 594-character article, and 40,048 bytes for the short page. Exact output depends on the guide text, font version and retained OpenType features.
- A separate 1.17 MB WOFF2 variable subset is available, but its documented coverage is ASCII + kana + 2,965 JIS Level-1 kanji + only part of JIS Level-2 (551 characters). It is not safe as the sole Japanese font for arbitrary trip data; missing glyphs would fall back to a different system font.
- Noto CJK is distributed under SIL Open Font License 1.1; redistribution requires retaining the license and notices. No font binary or runtime CDN dependency has been added.
- **Implementation now verified:** the optional staging builder generates one WOFF2 subset from the exact final rendered guide text using the pinned official source and pinned fontTools/brotli versions. The generated font and OFL notice are included in output hashes and service-worker precache. The real-source browser/PDF/offline flow passed in CI #49315665868; see the end-to-end verification section below.
- Sources: [RJC's Noto Serif JP measurements and subsetting experiment](https://www.r-jc.jp/news-blog/7564/noto-serif-jp%E3%81%AE%E4%BD%BF%E3%81%84%E6%96%B9noto-sans-jp%E3%81%AE%E8%AA%AD%E3%81%BF%E8%BE%BC%E3%81%BF%E3%81%A8%E8%BB%BD%E9%87%8F%E5%8C%96%E3%82%92%E5%AE%9F%E6%B8%AC/); [official Noto CJK OFL license](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE); [official full Japanese variable font](https://github.com/notofonts/noto-cjk/blob/main/Serif/Variable/TTF/NotoSerifCJKjp-VF.ttf); [partial subset candidate and its coverage](https://github.com/hiz8/Noto-Serif-CJK-JP.min).



### Local per-guide CJK font subset proof-of-concept — 2026-12-14

- A temporary local experiment used the system Noto Serif CJK Regular TTC, Version 2.003 (26 MB; collection face 0 = Japanese, face 1 = Korean), with fontTools 4.63.0 and brotli 1.2.0.
- The text set was derived from the current Japan reference and Seoul PDFs, then extended with representative Japanese and Korean cover labels. The resulting WOFF2 subsets were approximately 80 KB for JP and 80 KB for KR. This size is specific to the small character set and must not be extrapolated to a Japanese-heavy guide.
- Chromium loaded both WOFF2 files from data URLs with no network access and embedded both subsets in a generated A4 PDF. `pdffonts` confirmed embedded Noto Serif CJK JP/KR subset fonts; `pdftotext` confirmed that the PDF text remained extractable. The embedded subset fonts appeared as Type 3 glyph fonts. Characters absent from the subset used system fallback, which is why the production subset generator must extract text from the final rendered guide (including renderer-generated labels) and test for missing glyphs.
- This earlier experiment is superseded by the real-source CI verification below. No source font binary is committed; fontTools/brotli versions, source commit, source checksum, generated asset hashes, PDF embedding and service-worker precache are now pinned/tested.
- The measured Fontsource alternative remains 124 WOFF2 shards / about 7.47 MB total; a long 594-character sample used 41 shards / about 1.18 MB, while build-time subsetting produced about 256 KB for that sample. See the [RJC measurements](https://www.r-jc.jp/news-blog/7564/noto-serif-jp%E3%81%AE%E4%BD%BF%E3%81%84%E6%96%B9noto-sans-jp%E3%81%AE%E8%AA%AD%E3%81%BF%E8%BE%BC%E3%81%BF%E3%81%A8%E8%BB%BD%E9%87%8F%E5%8C%96%E3%82%92%E5%AE%9F%E6%B8%AC/) and the [official Noto CJK OFL 1.1 license](https://github.com/notofonts/noto-cjk/blob/main/Serif/LICENSE).
- **Superseded by the production staging path:** the official source commit, TTC checksum, toolchain, generated asset hashing, missing-glyph validation, PDF embedding and offline precache are pinned and verified in CI. No runtime CDN or committed source-font binary.


### Real Noto Serif CJK pipeline — end-to-end verified (2026-12-14)

- The optional staging path now uses the official Noto Serif CJK Version 2.003 TTC pinned to upstream commit `9b0f1436e455d902de067a2501422e5dc71ad16b`. CI downloads the source and matching SIL OFL 1.1 license; the TTC SHA-256 is checked against `5d9c31a059600193c9d7968a998bde886ccdc77e934006ad243b41794c496a7d`.
- Full validation [#49315665868](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868) passed. Artifact [16768970506](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868) was visually reviewed: the Japanese cover title and labels render with the local subset. The four-page PDF retains extractable Japanese text and embeds the CJK glyphs as Type 3 vector CharProcs.
- The browser confirms `Noto Serif JP` is loaded and the WOFF2 request returns HTTP 200. The service worker precaches the 7,948-byte subset; with the browser offline, fetch still returns HTTP 200 and all 7,948 bytes. A Japanese-only guide emits no unnecessary KR subset.
- This verifies the actual official source, generated subset, browser, PDF and offline path for the canonical sample. It does not yet prove size/performance or page composition for long Japanese guides. Next A4 task: create a denser Japanese/multi-region stress fixture and compare pagination/overflow with the immutable Japan reference. Real iOS Safari remains a separate device gate.


### Japanese A4 stress fixture, cover layout and deterministic CJK rendering — verified (2026-12-14)

- Full validation [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) passed on commit `b62732fd8cc9eab3a2d508c0161c4ab427a93573`; Pages [#49318362320](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318362320) succeeded.
- The end-to-end fixture uses eight days across two regions, four Japanese schedule events per day and 214 distinct CJK glyphs. The generated JP subset is 116,740 bytes and the A4 PDF is seven nonblank pages.
- The generated guide uses Noto Serif JP for Japanese glyphs throughout body text and headings while retaining Inter, Playfair Display and JetBrains Mono for Latin glyphs. PDF font inspection reports no WenQuanYi/system CJK fallback resources. The subset is embedded, PDF text remains extractable, and the offline service-worker fetch returns HTTP 200 with all bytes.
- The six-highlight cover exposed horizontal overflow in the pinned one-row reference layout. The renderer now injects an engine-only responsive override: up to three highlights stay centered in a compact row; four or more use a bounded three-column grid. The pinned `japan2026-guide.css` remains unchanged. The final cover and schedule pages in artifact `16767118596` were visually reviewed.
- Remaining print gate is a final full 42-page reference comparison and any owner-approved visual adjustments. Real iOS Safari checks remain a device gate; screen-reader checks are out of scope.


### Trip overview and local-calendar countdown — verified (2026-12-14)

- Trip overview now displays the actual canonical stay name, date range, location only when distinct from the property name, booking state and price. Missing/unknown data is labelled or omitted rather than inferred. Trip-level date range is formatted as a compact human-readable range.
- The Seoul browser artifact `16772205851` was visually inspected; the modal shows summary counts, task status, journey phases and the accommodation card within the dialog bounds.
- Countdown now compares local calendar dates, uses singular wording for one day, distinguishes the start day, in-progress state and trip completion. The trip end date is now part of the client configuration.
- Chromium tests freeze the browser in Asia/Tokyo at three points: the start date, the day before departure, and after the trip end. Full validation [#49321998999](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321998999) and Pages [#49321994665](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321994665) succeeded.


### Final combined A4 artifact audit — 2026-12-14

- Downloaded and independently inspected the latest browser artifact `16782446257` from full validation `49334751728`. The pinned Japan reference is 45 pages with intended web fonts loaded; the canonical sample is 4 pages; the dense Japanese stress fixture is 7 pages; and the combined Seoul pilot is 11 pages. Earlier 42-page output used fallback fonts and is not the reference typography baseline. All PDFs use the A4 media box (595.92 × 842.88 pt).
- The **combined** `seoul-guide-a4.pdf` is the postprocessed Chromium output. Its TOC resolves to pages 4, 5, 6, 7, 9 and 11 for the six listed Seoul sections, and its PDF resources embed both Noto Serif JP and Noto Serif KR subsets. Japanese and Hangul text remain extractable; no WenQuanYi fallback font resource is present. The separate `seoul-guide-jp-kr-fonts.pdf` is the raw CJK E2E capture before TOC-number postprocessing and is not the combined release candidate.
- Inspected the complete 45-page Japan reference contact sheet and selected full-resolution reference pages, plus the Japanese stress fixture contact sheet and dense schedule pages. Cover, TOC, overview, region separators, day-header hierarchy, Schedule/Notes columns, Japanese title wrapping and margins are coherent. No blank pages, page-edge text overflow or clipped/split day cards were found in the inspected generated PDFs.
- The reference contains pages with two or three day cards and substantially more authored content than the eight-day/two-region stress fixture. The stress fixture is a typography/wrapping/pagination regression case, not a claim of identical page count or identical content density. No engine CSS or pinned Japan reference CSS change was justified.
- Evidence: full Chromium print-to-PDF integration test, direct PDF metadata/font/text inspection, and manual contact-sheet/full-resolution visual review. This does not establish iOS Safari print behavior or physical-device rendering.
- The latest full validation [#49334751728](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334751728) and Pages build/deployment [#49334750254](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334750254) succeeded. The A4 artifact comparison gate is complete for the current Chromium output; iOS Safari/PWA and live provider checks remain separate release gates; VoiceOver is out of scope.


## Owner-confirmed gold standard and interpretation of parity

The live Japan 2026 itinerary is the product's **gold standard**, not simply a legacy visual reference:
https://tonderm-miharu.github.io/japan2026/itinerar.html

The pinned source mirror for reproducible comparisons remains `engine/tests/reference/japan2026/itinerar.html` and `engine/assets/japan2026-dashboard.css`. The reusable Master Trip Engine must turn this experience into a trip-independent template: preserve its quality, information hierarchy, interaction model and editorial/A4 output, while driving trip-specific details entirely from canonical data. A future itinerary should require data authoring and validation, not bespoke renderer edits or Japan-specific constants.

Consequences for this audit:
- Evaluate parity against the actual Japan 2026 gold-standard experience, not against the Seoul pilot's current appearance.
- Distinguish intentional generic substitutions (e.g. configured feed/timezones/labels) from missing parity; do not copy Japan-only data assumptions into the engine.
- Treat the Seoul pilot only as a portability check with different content. It is not the primary product and remains unapproved for publication.
- Keep the pinned reference HTML/CSS and Japan production data immutable. Implement required reusable behavior in engine-owned code.
- Do not add features outside the gold-standard template and approved release gates. The objective is completion and verification of a reusable template.


## Weather forecast horizon and no-data semantics — 2026-12-14

- The Seoul sample has Open-Meteo enabled with a 16-day forecast horizon, but its sample dates are far beyond the live forecast window and it has no seasonal fallback. This is expected provider behavior, not a provider outage; the app now states that the forecast is not yet available for those dates instead of incorrectly labelling weather as unconfigured.
- The configured horizon (1–16 days) now drives eligibility, request parameters and status text consistently. Missing coordinates and in-window provider failures have separate no-data explanations. A relative-date browser fixture with a 10-day horizon and no fallback covers the behavior; full validation `49382210626` succeeded; the relative-date 10-day/no-fallback browser regression passed.


## Verification update — region identity and weather horizon

Full validation [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626) succeeded on `6f2a90157582b0b02c03ae4622c1dd2c9e416c9e`. The generic region-ID prefix regression and relative-date weather horizon regression passed in the complete Chromium suite. The browser artifact confirms the Japan reference remains 45 A4 pages and the Seoul candidate 11 A4 pages. This closes the automated validation gate for these two changes; it does not close physical iOS, real-network provider or final visual parity gates.


## Finalization disposition — 2026-12-14

The latest full validation [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626) and Pages deployment [#49384248986](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49384248986) succeeded. The latest artifact review confirms the font-loaded Japan reference at 45 A4 pages and the Seoul portability candidate at 11 A4 pages. The region identity and forecast-horizon regressions passed.

**Core template parity is implementation-complete for this release candidate** across the reusable dashboard, interactions, responsive layouts, task/overview views, weather/news state handling and A4 guide pipeline, with automated evidence and representative visual review documented above. This is not a claim of pixel-identical reproduction: native dialogs intentionally differ from bespoke reference overlays, map actions are provider-neutral external links, and Japan-specific news/hotel/payment semantics remain data/configuration-dependent rather than hard-coded.

Only three release gates remain: (1) physical iPhone Safari/PWA/offline/update/print verification, (2) a live-network Weather/News spot-check, and (3) owner approval of actual trip content and publication. VoiceOver is explicitly out of scope. Keep the Japan reference CSS/HTML and production trip data immutable until an approved production migration.


## Owner mobile-navigation correction — 2026-12-14

- Owner tested the published Pages app on a physical iPhone and reported all checklist items passing except News, because the News menu action was absent.
- The published legacy itinerary template now exposes a News item in the mobile hamburger menu and opens an explicit empty-state dialog. The legacy Seoul trip currently has no News feed configured; no provider or feed has been invented.
- Trip-category filters (Work, Car, Bike, Wellness, Meetups) are no longer cloned into the mobile menu. Desktop filter controls remain unchanged. The reusable engine renderer follows the same mobile rule; its News action remains available.
- Browser regression coverage exercises both the published legacy HTML and the generic engine output at mobile widths, confirms News opens, confirms mobile tag filters are absent, and confirms desktop filters remain visible. Full validation [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) passed.
- Pages deployment [#49390995133](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390995133) succeeded. The only device follow-up is the owner's focused News menu/dialog recheck after the installed PWA receives the new service-worker cache version. No Japan reference source/CSS or trip production data was changed.
