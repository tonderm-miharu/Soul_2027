# Project status and continuation checkpoint

**Last updated:** 2026-12-14 (UTC)  
**Repository:** [tonderm-miharu/Soul_2027](https://github.com/tonderm-miharu/Soul_2027)  
**Branch:** `main`  
**Latest main commit:** `ce29d35a3a79590e891375c063d314274d0b1de2` — final project checkpoint update. The overnight-city implementation is in preceding commit `66386d76294dd97494812bb687c8de00906fd8c2`. GitHub Pages deployment [#49395780304](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49395780304) completed successfully on implementation commit `66386d76294dd97494812bb687c8de00906fd8c2`. The latest full validation remains [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) on the preceding code baseline; a separate full validation run was not triggered for the latest changes.

**Phase:** **Released — Master Trip Engine 1.0 (2026-12-14).** Owner completed the final iPhone News recheck and explicitly approved the project content. Full CI and Pages deployments passed. Seoul 2027 remains a portability/sample fixture, not an approved real-world itinerary publication.

> This is the primary handoff document for a new ChatGPT/AI coding session. Read it first. It records the verified project state, guardrails and exact next actions so work can continue if a conversation ends or is interrupted.

## Resume procedure

1. Read this entire file.
2. Read [`docs/ENGINE_IMPLEMENTATION_PLAN.md`](docs/ENGINE_IMPLEMENTATION_PLAN.md) for approved architecture, decisions and detailed history.
3. Read [`docs/DASHBOARD_PARITY_AUDIT.md`](docs/DASHBOARD_PARITY_AUDIT.md) for the Japan-reference dashboard parity inventory.
4. Verify the current `main` HEAD and latest GitHub Actions before relying on this checkpoint; newer work may have occurred.
5. Continue from **Next actions**. Do not ask the owner to repeat decisions already recorded. Proceed autonomously on clear implementation and verification tasks; ask only for genuine product/design decisions or explicit release approval.
6. After each meaningful work unit, update this file with the exact changes, commit SHA, CI run/result, visual/device evidence level, remaining issues and next action. Update the implementation plan/audit when their details change.

Suggested prompt for a new conversation:

> Continue the Soul_2027 Master Trip Engine project. First read and verify the current state in [PROJECT_STATUS.md](https://github.com/tonderm-miharu/Soul_2027/blob/main/PROJECT_STATUS.md), then inspect the latest GitHub commits and Actions. Continue from its Next actions without reopening approved architecture decisions. Keep the checkpoint current as you work.

### Overnight-city day-card heading rule — 2026-12-14

- The pinned Japan reference labels its day-number-to-location mapping “where to sleep”; the city heading is the overnight city and the day title/subtitle remains the secondary line.
- Engine model resolves overnight_location from the linked stay → accommodation → accommodation location_id, falling back to the day's location_id.
- Dashboard uses that resolved overnight city for the card heading, includes it in search terms, and styles the heading uppercase. Schema descriptions clarify the meaning and priority of both location references.
- Japan reference HTML/CSS and Japan production data remain unchanged.
- Implementation is committed in `engine/model.py`, `engine/renderers/dashboard.py`, `schema/master-trip.schema.json`, and this audit/checkpoint documentation. GitHub Pages deployment on final commit `66386d76294dd97494812bb687c8de00906fd8c2` completed successfully. The full test/validation workflow was not triggered for this commit; the latest full validation remains run [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) on the preceding code baseline.

## Authoritative current checkpoint — 2026-12-14

### Verified repository and CI

- **Live repository checkpoint:** latest main commit `66386d76294dd97494812bb687c8de00906fd8c2` applies the overnight-city card heading rule. The latest full validation [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) succeeded on the preceding code baseline; the final commit has a successful Pages deployment, but no separate full validation run.
- **Latest completed full validation:** [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) — success, all jobs passed, including 31 Chromium browser tests, the published-legacy News/mobile-filter regression, CJK PDF/offline E2E and staging smoke test.
- **Latest Pages build/deployment:** [#49395780304](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49395780304) succeeded on `66386d76294dd97494812bb687c8de00906fd8c2`; it includes the overnight-city card heading update.
- **Latest validation artifacts:** browser/A4 artifacts from run #49390997652 include responsive dashboard screenshots and A4 PDFs; the font-loaded Japan reference remains 45 pages, Seoul candidate 11 pages and canonical sample 4 pages.
- **Owner device result:** on 2026-12-14 the owner reported all physical iPhone checklist tests passed except News, because the published menu action was absent. The News action/dialog is now deployed; only that action needs a focused recheck after the installed PWA updates. Device model/iOS version were not supplied.
- **Dashboard parity audit:** latest update `22309d8eed506d4b0924917c4217bf0dbbbf043f`; it records mobile filter removal and News restoration alongside the 45-page A4 reference and VoiceOver exclusion.
- **Owner-confirmed product north star:** Japan 2026 is the gold-standard itinerary and the primary goal is a reusable data-driven template for future trips. Clarification recorded in this file and `docs/ENGINE_IMPLEMENTATION_PLAN.md` (commit `be632a62f76580db69d9635207aa2a6a7f75eeb4`) and `docs/DASHBOARD_PARITY_AUDIT.md` (commit `5187e77095b0b5ddf7b73070c3b757e1d771137e`). Seoul remains a portability pilot only.

### Font-loaded Japan reference and deterministic A4 gate — 2026-12-14

- Latest successful full validation [#49380233038](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49380233038) produced browser/A4 artifact `16805200163`. Independent inspection with pdfinfo, pdffonts, pdftotext and raster contact sheets confirms: Japan reference 45 pages; canonical example 4 pages; Japanese stress fixture 7 pages; Seoul candidate 11 pages. All PDFs are A4 and all pages contain text.
- The 45-page Japan reference PDF embeds the intended Noto Serif JP, Inter and Playfair Display web fonts. The earlier artifact `16782446257` reported 42 pages but its PDF used fallback WenQuanYi Zen Hei and Liberation fonts; its page count and pagination are not a valid gold-standard typography baseline. The discrepancy is font loading, not a trip-content change.
- The current 45-page reference contact sheet and selected full-resolution pages were visually reviewed. The source itself has several sparse continuation pages (for example, short feature/callout rows flowing to the next page); these are part of the pinned reference output, not defects introduced by the reusable engine. The pinned Japan HTML/CSS and production data were not changed.
- The Japanese stress fixture is seven A4 pages with Noto Serif JP loaded; the Seoul guide is 11 A4 pages with Noto Serif JP/KR subsets embedded. Both have extractable text and no blank pages. The canonical four-page sample guide is not a CJK font E2E artifact and may use environment fallback fonts; it is not used as the CJK font acceptance result.
- To prevent the same discrepancy recurring, `engine/test_browser.py` waits for network idle and `document.fonts.ready`, asserts Inter, Playfair Display, Noto Serif JP and JetBrains Mono are loaded, and asserts the reference PDF is 45 pages. Code/test commit `9e9348e36764d4f39efefa9cf0bca0e7dba3ed69`; full validation [#49381057879](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49381057879) passed.
- Evidence level: independent PDF structural inspection + complete reference contact sheet review + selected full-resolution inspection. Physical iOS Safari print behavior remains unverified.

### Latest implementation — reusable guide-region themes and weather availability (verified)

- Removed the hard-coded seven-name Japan region allowlist from the A4 guide renderer. It now discovers supported region-header theme selectors from the immutable pinned guide stylesheet and derives the class from the semantic region ID; unknown region IDs use the optional validated six-digit hex color fallback.
- Added the optional `guide.regions[].color` property to Master Trip Schema 1.0. Canonical trip data does not store CSS class names. Japan's pinned guide CSS and production data remain unchanged.
- Added renderer regression coverage for Osaka/Kyoto reference themes, generic region IDs and custom color fallback. A follow-up strips the `region-` prefix only at the beginning of an ID, preserving IDs such as `guide-region-coast`.
- Code/schema commit: `6c353ae94eceb719dbe9bc6c2f75bd041f2725b6`. Build manifest and its regression test were updated in `86196c102ea5451f2cc784aef4c5cfc19b879c68` and `8cd16a47f7e6957f26f35efcdfc9514762c0b14`: the output distinguishes completed A4 guide review from in-progress dashboard parity. Full validation [#49380233038](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49380233038) passed.
- Related docs updates: README `30fb221b99943c2b031e9b81cc4bda49a692f347`, parity audit `911477f48dceda0e63470b0b890b5c57f359e8f5`, implementation plan `60e820b5aede72ff09dd2c6600501e681a15fa1b`, and status checkpoint `d840ce21a1e04fbd7b0b209d69adc62d289510c3`.
- Evidence status: full validation #49380233038 and font-loaded reference validation #49381057879 passed. Region ID prefix normalization is in renderer `5409824cc713ba0e7ba5ba2c98958e2c539e16e2` and test `b66d7e37954cb43f101262f97c52d154a17bc7d9`. Weather now distinguishes dates beyond the configured forecast window from missing configuration; request parameters and status text use the same configured horizon, capped at 16 days. Renderer/test commits: `be4c965209a1c594d017ad6ccabe0b28caebd0e0`, `a6b39dac43f7857837f8b88f1b5757da27fe82ca`, `e3fde55e8ca7447a543fd19d042575f52697d313`, `6f2a90157582b0b02c03ae4622c1dd2c9e416c9e`. Full validation #49382210626 succeeded after the stale run was cancelled. Japan reference CSS and production data remain unchanged.

### Completed in this work unit

- **Task overview:** the dialog now displays live Open / In progress / Done / Cancelled counts. Completion toggles update the counts using trip-scoped browser-local state; cancelled tasks are read-only. Due-date and no-fixed-date groups remain. Dedicated Chromium coverage and desktop/mobile screenshot review passed.
- **Long timezone labels in A4:** time labels longer than 12 characters use an engine-only wider time column. The Seoul home-office label now wraps into a few readable lines rather than a narrow vertical stack. The pinned Japan reference CSS remains unchanged.
- **Live timezone clocks:** a fixed-time Chromium regression verifies both configured IANA zones (Asia/Seoul and Europe/Vienna) update correctly when the 30-second refresh callback runs; the desktop/tablet/mobile layout remains screenshot-reviewed. Real-device safe-area behavior is still a manual gate.
- **Real Japanese/Korean CJK pipeline:** the official Noto Serif CJK Version 2.003 TTC remains pinned to upstream commit `9b0f1436e455d902de067a2501422e5dc71ad16b` and SHA-256 `5d9c31a059600193c9d7968a998bde886ccdc77e934006ad243b41794c496a7d`. The migrated Seoul staging candidate now builds with both local JP and KR subsets; the source TTC is not committed.
  - Japanese stress fixture: 214 required glyphs, 116,740-byte JP subset, seven-page A4 PDF, embedded glyph outlines, no system CJK fallback and offline service-worker fetch HTTP 200.
  - Seoul candidate: JP subset 6,332 bytes and KR subset 7,156 bytes; 7 JP-range, 9 KR-range and 2 Hangul code points covered. The 11-page PDF embeds Noto Serif JP/KR, has extractable Japanese/Korean text, no WenQuanYi fallback and both subsets are available offline (HTTP 200).
- **A4 page count correction:** the pinned Japan reference PDF is **45 pages with its intended web fonts loaded**. The previously reported 42-page PDF was generated with fallback fonts and is not a valid typography baseline. The two-day sample is four pages, Japanese stress fixture seven pages and Seoul pilot 11 pages.

### Visual parity and evidence boundaries

- The latest artifact `16804171571` was downloaded and independently inspected. The pinned Japan reference is 45 pages with intended web fonts loaded; the combined Seoul candidate is 11 A4 pages; the dense Japanese stress fixture is seven A4 pages. All use the same A4 media box (595.92 × 842.88 pt), all pages contain extractable text, and no text block crosses the inspected page bounds.
- **Combined PDF integration is verified:** `seoul-guide-a4.pdf` contains the resolved TOC page numbers (Getting around 4, Eating out 5, Getting there 6, Old Seoul 7, Beyond the centre 9, Back home 11) and embeds both Noto Serif JP and KR subsets. Japanese and Hangul text are extractable; `pdffonts` shows no WenQuanYi fallback. This is the postprocessed Chromium A4 output. The separate `seoul-guide-jp-kr-fonts.pdf` is a raw CJK E2E capture before TOC postprocessing and should not be mistaken for the final combined PDF.
- Full reference contact sheet and selected full-resolution pages were reviewed against the Japanese stress PDF's cover, TOC, region dividers and dense day-card pages. Japanese titles wrap cleanly; Schedule/Notes columns remain readable; two-day page compositions retain complete cards without clipping. The reference contains some denser two/three-card pages; the stress fixture is intentionally smaller and is not a claim of identical content density or pixel parity. No renderer or pinned reference CSS change was justified.
- Core day-card hierarchy, responsive accommodation details, timeline markers, POI/map actions, trip overview, task overview, dialog focus mechanics, live IANA timezone refresh, reading order, contrast token checks and focus indicators have representative automated/browser evidence.
- Chromium print-to-PDF and artifact visual review are complete for this checkpoint. Physical iOS Safari print behavior remains part of the real-device gate. Chromium coverage is not full WCAG conformance or a substitute for physical-device testing. Live weather/news provider reliability and iOS Safari/PWA lifecycle behavior remain unverified. VoiceOver/screen-reader testing is out of scope by owner decision.

### Next actions — finalization only

1. **Physical iPhone pass (owner action):** follow the short checklist in [docs/DEVICE_RELEASE_CHECKLIST.md](docs/DEVICE_RELEASE_CHECKLIST.md). CI cannot prove Safari standalone launch, safe areas, offline relaunch, service-worker update or iOS print preview.
2. **Live provider spot-check (owner action):** while online, open Weather and News. Confirm live/fallback labels and that provider failure does not break navigation. The Seoul sample's dates are outside Open-Meteo's forecast horizon, so an unavailable future forecast is expected; do not treat that as an outage.
3. **Owner review and release decision:** approve the intended real trip data and explicitly authorize publication. Seoul's present data remains a sample and must not be published as a real itinerary.
4. After those checks, record the results here and make the release decision. No further feature work is planned unless a concrete blocker is found.

> Automated engine/schema/Chromium/CJK/A4/offline validation and Pages deployment are green. The remaining items are deliberately limited to evidence that requires a physical iPhone, a live provider session or the owner's explicit approval. VoiceOver is out of scope.

### Resume update — mobile search and keyboard path

- Re-verified `main` at `48f1a66cf9237ad8ef0a3d881d3cf2d53b8848d3`, newer than the previous checkpoint. The latest full validation on that commit, [#49293655070](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49293655070), failed only in the newly added mobile menu/filter keyboard-path browser test; all schema, migration, renderer and earlier browser checks passed. Pages deployment [#49293653108](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49293653108) succeeded.
- Mobile search correction verification: full validation [#49298121386](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49298121386) passed all jobs, including the complete Chromium integration suite; Pages [#49298168742](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49298168742) succeeded. Browser artifact `16757161050` was downloaded and desktop (1365 px) and mobile (390 px) dashboard screenshots were visually inspected. The compact mobile header and card layout remain coherent; the populated search-clear interaction is verified by the browser test rather than by the default empty-search screenshot.
- Failure diagnosis: after the mobile search input was populated, its adjacent clear button remained hidden. The Japan reference stylesheet expects the `visible` class on `.mobile-search-wrapper .search-clear`; the shared search handler only toggled `has-value`, which is sufficient for desktop but not for the mobile-specific control.
- Fix committed as `2abd644711b85ba5eb0e12dc29f847c18b233b8a` (`Show the mobile search clear control when populated`). The shared search handler now synchronizes both search inputs, `has-value` and the reference-required `visible` class; clearing either field removes both states.
- New validation [#49298121386](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49298121386) and Pages [#49298117985](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49298117985) were queued at checkpoint update time. Do not mark the fix verified until the full workflow completes successfully and its browser artifact is inspected.
- Next: confirm both workflows, inspect any failed step/logs if necessary, then continue accessibility review with measured contrast, reading order and keyboard paths outside dialogs. Real screen-reader and iOS Safari/PWA/offline checks remain device gates.
- Follow-up: `docs/DASHBOARD_PARITY_AUDIT.md` now records measured core-token contrast (all selected foreground/background pairs ≥ 5.04:1). Browser test commit `9454147` adds a regression asserting the five core text tokens against the three base surfaces; CI is pending. This test is intentionally scoped to token pairs, not all rendered component states.


- **Latest verified application/test commit:** `bd0e101b97f5db635abca48c7662f05aa38b30c4` — `Use text content in accessible-name regression audit`. The preceding implementation commit `a6126b9` adds a polite live status announcement to weather refresh and an automated audit of visible interactive control names, dialog title references and key page landmarks. Full validation [CI #49292830952](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49292830952) passed, including all 20 Chromium integration tests, renderer/model tests, schema/migration validation and staging smoke test. Pages deployment [#49292829049](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49292829049) succeeded.
- **Accessibility evidence boundary:** this checkpoint verifies accessible-name presence using a DOM-level regression audit, dialog title references, key landmarks and a live weather status region. It is not a full accessible-name computation engine, WCAG conformance audit, screen-reader test, contrast audit or real-device assistive-technology test. The first audit run [#49292470635](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49292470635) failed because the test used `innerText` for clipped-but-accessible text; switching the test helper to `textContent` corrected the false positive, and the next full run passed.

> This section is authoritative and supersedes older pending/next/latest statements in the historical notes below. Repository and Actions were re-verified on 2026-12-14.

- **Latest verified application/test commit:** `b684a8f8ecc20478a052d564eec6537258bd27ff` — `Fix whitespace matcher in guide PDF test`; the implementation is in `9134632`, `b25388d` and `96be992`.
- **Latest full validation:** [CI #49278612410](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278612410), completed successfully. Schema/semantic validation, legacy migration preservation, canonical and Seoul candidate validation, Python compile, renderer tests, Chromium integration, generated A4 PDF checks and staging smoke test all passed.
- **Latest Pages build/deployment:** [#49278609671](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278609671), success. This remains a deployment/build result only; it is not approval to replace/publish the Seoul candidate as the live product. This remains a deployment/build result only; it is not approval to replace/publish the Seoul candidate as the live product.
- **Day-card metadata implementation:** renderer commit `db075e63b503c0c8a864433836d8eed1f947c475` combines the day title and optional subtitle on one reference-style line; aligns canonical accommodation name, price and tag icons in the desktop/tablet header; and renders canonical provider, known booking/payment status, meal plan, cancellation deadline/policy, room notes and price in expanded accommodation details. Unknown booking/payment values are omitted; provider CSS classes are allow-listed and dynamic text is escaped.
- **Expanded accommodation visual coverage:** fixture commit `b4fe852f51cb5745c9b4e99813deb1a1dfa5bdf0` adds a generated day-linked stay with provider, booking, payment, meal, cancellation and room-note fields. Commit `1b173bd7bc53c0c8a864433836d8eed1f947c475` styles the booking-status pill. Commit `d0fa2d366b3ffcca414b844761e4f192a4f7a724` adds expanded-state screenshots/assertions at desktop, 768 px tablet and 390 px mobile; `5d24246b062a6f848f0fbea7a8b1a2577e7960bd` keeps the mobile price on one line; `df199669597e2320ba2a45fb3d749639e6d109c5` asserts the mobile no-wrap rule. CI #49264310013 passed.
- **Responsive accommodation artifact:** [16739094788](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49264310013) was inspected. Expanded accommodation details are readable at desktop, tablet and mobile widths; badges wrap cleanly; room notes and cancellation policy remain visible.
- **Day-card date/tag visual refinement:** renderer commit `4966bfe823741b05a078c3533515c0912de4a452` adds a phase-colored gradient date marker, a quieter weekend treatment blended with the canonical phase color, and canonical tag-color application to the tag frame/icon. Missing tag colors retain the neutral fallback. Japan-specific home-office overlays are not copied into the reusable engine.
- **Responsive day-card regression coverage:** browser fixture/test commit `166626f207c44cd1160264d81acb096acceb9a8a` verifies phase color, weekend differentiation and tag icon color at 1365 px desktop, 768 px tablet and 390 px mobile. CI #49267296173 passed. Screenshot timing refinement `43c07081b1f0146a30880968477321e328ce2e4b` waits for the complete expanded detail panel; CI #49267791255 passed.
- **Long-title/location edge coverage:** test fixture commit `f27370161cc3a4a5473a491d47149a1f2c20d098` exercises a long location name, title and subtitle at 1365 px, 768 px, 390 px and 360 px. Assertions verify no text overlap or page-level horizontal overflow. CI #49268423513 passed; artifact 16741720979 was inspected at all four widths. No renderer change was needed.
- **Timeline marker parity:** browser test commit `1ebd3e74849431ed2eeb08c981b67a8a11045877` verifies the reference vertical rail, dot size/offset, five canonical category colors and first/last item spacing at desktop, tablet and mobile. CI #49268965523 passed; artifact 16741242345 was inspected at all three widths. No CSS change was needed.
- **POI/map presentation and safe fallbacks:** renderer commit `4364036971adfd0f4d0cd5f264d493c1a67038d3` groups each POI map action with its category/status metadata, notes and optional Details link; uses an SVG map-pin icon; and avoids rendering an empty map anchor when no usable target exists. Map targets accept safe explicit HTTP(S) URLs or build a Google Maps query from map_query, address, coordinates, then location name. Unit tests cover each fallback and unsafe URL rejection; browser tests verify the responsive POI stack at tablet/mobile and no horizontal overflow. CI #49269832047 passed.
- **Mobile accommodation price overflow fix:** Seoul's long canonical price label (`approx. 150 000 KRW / night`) exposed an overflow in the expanded mobile accommodation block. Renderer commit `7a58adaaea769a0b0ddcdd1c885b1d9d5cb32a98` stacks the price below the stay metadata and allows long labels to wrap on narrow screens; short prices such as `65 EUR` remain one line. Test correction `8734d37f29059d8add04480b6326e74d24500f4b` measures text fit rather than the grid item's stretched bounding-box height. CI #49270851639 passed; artifact 16741633362 was inspected.
- **News dialog source-link styling:** visual review of the empty/error/stale-cache dialogs found that the source link was inheriting the browser's default blue underline. Renderer commit `3a6291d2d2b802b920f8cc7d739b2b44af0a0922` applies the dashboard accent color and removes the underline until hover/focus; the Chromium regression asserts computed link color and decoration. CI #49275732932 passed; artifact 16744937849 was inspected and the link now matches the dialog palette.
- **Sidebar and news visual review:** artifact 16743252092 was compared with the pinned Japan desktop/mobile reference. The candidate's clock, calendar and news sections are structurally present; its two-day sample naturally shows one calendar month versus the 53-day Japan reference's three visible months, so month count/density is not a valid parity comparison. Mobile intentionally replaces the full sidebar with the compact primary-clock/action row. News empty, provider-error and stale-cache states were visually reviewed; the source-link style correction is verified in artifact 16744937849. Real-device Safari and live provider reliability remain open.
- **A4 guide pagination and dynamic TOC:** renderer commit `91346326c5c9420f809bde2666f3b82e8efec06b` adds a PDF postprocessor in `engine/pdf.py`. Blank TOC page cells carry a second internal link; the postprocessor reads the actual PDF destination page and overlays the one-based page number into that cell. This uses the final Chromium PDF destinations, not estimated HTML heights or manually maintained page numbers. `requirements-dev.txt` now includes pypdf and reportlab. The Japan pinned CSS remains unchanged; the renderer layers the page-number anchor styling separately.
- **A4 TOC verification:** browser tests validate the four-page sample guide and the 11-page Seoul pilot. In the final PDF artifact [16747387267](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49278612410), the sample TOC resolves `The valley → 4`; Seoul resolves `Getting around → 4`, `Eating out → 5`, `Getting there → 6`, `Old Seoul → 7`, `Beyond the centre → 9`, and `Back home → 11`. The page-2 screenshot was visually inspected: page numbers align in the right-hand column and match the red accent. CI #49278612410 and Pages #49278609671 passed.
- **Dialog keyboard accessibility:** renderer commit `24f4f8e2bf06e389d5d2074c67f582be08b8ab21` adds explicit Tab/Shift+Tab focus containment for native dialogs, including single-control dialogs; the opener restore logic sends menu-origin dialogs back to the visible hamburger button after the modal closes. Browser test commit `28d7aeabecb0cb085e5e655635d01bc63167b084` tests eight desktop dialogs for Tab/Shift+Tab containment, backdrop dismissal and focus restoration, plus the mobile News dialog's Escape close and focus return. The close handler waits until the modal has left the top layer before restoring focus. CI #49281167084 passed; Pages #49281165424 succeeded. This verifies dialog focus mechanics, not full WCAG or screen-reader conformance.
- **Multi-page A4 print review:** the Seoul pilot PDF in artifact 16747387267 contains 11 A4 pages for its nine-day, four-region fixture. All pages contain expected guide content; text-block bounds stay inside the page margins. Pages 9–11 were visually inspected: dense two-day content remains readable, and the shorter final day/flight pages retain intentional whitespace without clipping or splitting a day card. No page-break change was required for this fixture.
- **Notes/tasks persistence verification:** browser test commit `9e533533a7d910cb6a23b1a2498fc543c53cbeb3` checks that a day-task checkbox remains checked after a full page reload, its strike-through state is restored, and the two typed notes remain visible. Existing trip-scoped `localStorage` behavior required no implementation change. CI #49271657518 passed; artifact 16743252092 was inspected after reload.
- **Reference immutability:** `engine/assets/japan2026-dashboard.css` remains byte-for-byte unchanged from its pre-audit version; new reusable styling is layered in engine-specific renderer overrides. Pinned Japan reference HTML/CSS, canonical example trip and Seoul source data were not changed.
- **Mobile header parity:** the mobile shell follows the reference's two-row composition: brand/search on row one; the primary configured clock, icon-only Calendar/Tasks/Hotels/Links actions and hamburger on row two. Countdown and secondary clock are hidden on narrow screens. Tag filters remain functional and available from hamburger → Filters overlay.
- **Next parity focus:** day-card header, timeline marker, POI/map, responsive accommodation and notes/tasks persistence are browser-tested and visually reviewed. Continue with remaining sidebar and guide parity. Real-device Safari and live provider reliability remain unverified.
- **Release guardrails remain unchanged:** Master Schema 1.0 approved; Japan 2026 reference fixtures immutable; Seoul 2027 remains a staging pilot/sample, not approved for publication. Never overwrite published `docs/` or legacy `trip.json` without explicit owner approval.

## Next actions — continue in this order

### P0 — remaining high-visibility parity
1. Continue the consolidated visual parity audit across day cards and sidebar, distinguishing structural, automated, visual and device evidence. Date/tag treatment, long-title wrapping, expanded accommodation, POI/map presentation, Trip overview stay details and notes/tasks reload behavior are now tested.
2. Reopen title/location hierarchy only if the consolidated review identifies a specific regression; long location/title/subtitle content wraps without overlap or horizontal overflow at desktop, tablet, 390 px and 360 px.
3. Reopen header/sidebar/calendar work only if the consolidated review identifies a specific visual regression; current desktop/tablet/mobile shell and sidebar artifacts have been reviewed.

### P1 — remaining parity
4. Review remaining sidebar details and weather/news states. Seasonal fallback and mocked live-response integration are tested; real provider uptime, actual network reliability and stale/error-cache behavior remain unverified.
5. Compare notes/tasks spacing and hierarchy to the reference if a new screenshot review identifies a regression; note icons, task checked appearance and cross-reload task persistence are verified.
6. Revisit POI/map and timeline only if a consolidated screenshot review identifies a regression; responsive POI actions/metadata and timeline category marker geometry are tested and visually reviewed.

### P2 — secondary surfaces and guide
7. Dialog backdrop dismissal, Escape close, Tab/Shift+Tab containment and focus restoration are tested across the desktop dialog set and mobile News dialog. Component text contrast, DOM reading order, progress-strip/calendar keyboard activation and 2px/3:1 focus indicators for progress buttons, day toggles, task checkboxes and calendar links now have Chromium regression coverage. Broader screen-reader/device testing remains open.
8. A4 sample, Seoul 11-page pilot and eight-day/two-region Japanese stress guide are visually reviewed. The official Noto source/toolchain is pinned; the stress fixture covers 214 glyphs, a 116,740-byte JP subset, seven pages, PDF embedding, no system CJK fallback and offline service-worker retrieval. Cover highlights wrap without clipping. Superseded by the later font-loaded 45-page reference comparison and artifact review (2026-12-14).
9. Complete broader accessibility review and verify the news/weather live integrations under actual device/network conditions.

### Release/device gates
10. Verify iOS Safari Add to Home Screen, standalone launch, safe areas, update lifecycle and offline launch on a real device.
11. Review Seoul migration report and confirm whether source data is approved real content or remains sample data.
12. Obtain explicit owner approval before changing published `docs/`, replacing legacy `trip.json` or switching the live site.

## Objective and approved architecture

- Reusable, data-driven Travel Itinerary Engine; Japan 2026 is the pinned design/behavior reference, Seoul 2027 is the pilot.
- One normalized canonical trip document drives two independent outputs: interactive dashboard and editorial A4 guide.
- Keep trip data, renderer/design, editorial content and browser-local user state separate.
- Each project carries a pinned local engine/assets; no runtime CDN or central engine dependency.
- Keep existing published Seoul output and legacy `trip.json` unchanged until release gates pass and the owner explicitly approves publication.
- Japan 2026 reference fixtures are immutable.
- Never infer bookings, payments, provider states, prices, weather or transport details absent from canonical data.
- Seoul source content is sample content, including a fictional sample hotel; it is not the owner's confirmed trip.

**Approved contract:** Master Trip Schema 1.0, approved 2026-12-11. Do not reopen approved architecture without a concrete defect or new requirement.

## Current verified state

### Latest dashboard parity checkpoint — 2026-12-13

- **Day-card metadata grid:** verified. Renderer commit `fbb8444fa2195c4ea2b2c0835e80575d4a2b57a6`; mobile safeguard commit `ca06ae13f259f0b0d71872866785e68ddde921eb`; browser test correction `f1b5ec3f3ea063ee8feaef45ab69a635e87cc58d`. CI [#49163905134](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49163905134) passed, including Chromium and staging smoke test. Inspected artifact `16695439326`: desktop and tablet use the metadata grid; mobile retains compact flex cards and no visible accommodation column. The test originally failed because the first arrival day legitimately has no hotel; the assertion now targets the first hotel-bearing card.
- **Calendar selected state:** verified. Renderer commit `cc15eb6455e0b31dfd51d52030192582652afab4`; browser test commit `f27afd06f92bfb95ab2ac6a5e3be4737f2bbb190`. CI [#49164030890](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164030890) passed all semantic, migration, renderer, Chromium, PDF and staging checks. Calendar selections now synchronize between sidebar and dialog, visibly mark the selected day, set `aria-current="location"`, and reveal/expand the corresponding day card. Also corrected the weekday CSS selector to match generated `.calendar-header` markup. Inspected artifact `16697013119`: desktop shows selected date styling, tablet header remains aligned, and mobile retains compact cards.
- **Pages deployment:** [#49164038764](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164038764) succeeded. This is separate from application validation.
- **Current validation status:** latest application/test commit `87c874b4ed70bc60b4d2f840eae7e7b8a195c415` passed full CI #49171908329; documentation checkpoint updated afterward. Verify current HEAD and latest Actions before further changes.


### Foundation and data pipeline
- Master Schema 1.0 JSON Schema and canonical example implemented.
- Structural and semantic validation implemented and covered by tests.
- Version-pinned local engine 1.0.0, normalized read-only model and deterministic staging build implemented.
- Dashboard and A4 guide renderers are separate outputs from the shared model.
- Legacy Seoul migration adapter is read-only and preserves provenance/unknown fields. Migration regressions cover hotel metadata, sample-data caveats, separate non-contiguous stays and priority alias normalization.
- Candidate outputs are staged; published `docs/` and legacy `trip.json` must remain untouched until release approval.

### Dashboard
- Data-driven dashboard includes day cards, search/filters, phase/day navigation, calendar/sidebar, timezone clocks, dialogs, task state, weather/news enhancements, print behavior and responsive layouts.
- Sticky header shell: progress strip precedes header inside one sticky wrapper. Chromium test passed in [CI #49157726403](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157726403).
- Mobile timezone clocks: implementation and Chromium test passed in [CI #49157950301](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157950301).
- Desktop universal “All” filter label: implementation and Chromium test passed in [CI #49157990828](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157990828).
- Latest validation run #49157990828 completed successfully, including semantic tests, migration preservation tests, canonical validation, candidate migration/build, engine/renderer tests, Chromium integration tests, screenshot/PDF artifact upload and staging smoke test.
- **Verification boundary:** latest CI is green, but the latest screenshot artifact from run #49157990828 has not yet been visually inspected after the mobile-clock and desktop-filter-label changes. Do not claim those exact screenshots were reviewed.
- Full visual parity with Japan 2026 has not been achieved or claimed; several high-visibility areas remain simpler.

### Guide, PWA and accessibility
- A4 guide renderer includes cover, contents, overview, regional chapters, feature/content blocks, hotel spotlights and reference sections.
- Seoul sample guide PDF is 11 pages; not directly comparable to the 45-page Japan reference because content volume differs.
- Region heading fallback and sample guide rendering visually inspected. Licensed local CJK font packaging and full typography/page composition parity remain open.
- Chromium tests cover responsive breakpoints, keyboard activation, dialogs, offline reload and service-worker cache isolation between root and nested Seoul scopes.
- These are Chromium results only. Real iOS Safari Add to Home Screen, standalone launch, safe-area layout, update lifecycle, VoiceOver and offline launch have not been device-verified.

## Latest repository / CI checkpoint

- Latest known application commit: `9917d1774a3e8996d6e7638b9c39584487326a3e`.
- Latest master validation: [#49157990828](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157990828) — completed / success.
- Mobile-clock validation: [#49157950301](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157950301) — completed / success.
- Sticky-shell validation: [#49157726403](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157726403) — completed / success.
- Latest validation artifacts: browser/PDF artifact ID `16695055249`; Seoul migration candidate artifact ID `16694955489`; both from run #49157990828.
- Actions: https://github.com/tonderm-miharu/Soul_2027/actions

Re-check live GitHub status before relying on these as latest.

## Next actions — continue in this order

### P0 — high-visibility dashboard parity
1. Inspect latest browser-validation screenshots from run #49157990828 (desktop, tablet and mobile where present). Visually confirm mobile timezone clocks and desktop “All” label; record viewport/artifact evidence.
2. Continue desktop/tablet/mobile header comparison against Japan reference, preserving sticky shell and phase/day navigation.
3. Refine day-card header hierarchy and metadata: date/location/title/subtitle, accommodation details and tag presentation. Use only canonical fields; do not invent Japan-specific booking badges/provider states.
4. Refine sidebar/calendar composition and responsive visibility; verify selected/today states and mobile menu behavior.
5. Update parity audit with verified implementation/test/visual-review state; add focused regression tests for meaningful changes.

### P1 — day-card information hierarchy
6. Improve timeline visual treatment and category markers.
7. Review weather inline/detail lifecycle, POI/map affordances and missing-coordinate behavior.
8. Improve notes and per-day task visual hierarchy without changing browser-local state/canonical-data separation.

### P2 — secondary surfaces and guide
9. Review overview, dialogs, news loading/empty/error/cache states and keyboard/focus behavior.
10. Complete A4 guide comparison: licensed local CJK fonts, typography, page composition, TOC references, page breaks and print preview.
11. Complete a broader accessibility audit.

### Release/device gates
12. Verify iOS Safari Add to Home Screen, standalone launch, safe areas, update lifecycle and offline launch on a real device.
13. Review Seoul migration report and confirm whether source data is approved real content or remains sample data.
14. Obtain explicit owner approval before changing published `docs/`, replacing legacy `trip.json` or switching the live site.

## Evidence vocabulary

- **Implemented:** code exists; no test claim implied.
- **Automated-tested:** named automated test/CI run passed.
- **Visually-reviewed:** actual screenshot/PDF opened and inspected; state viewport/page/artifact.
- **Device-verified:** tested on named real device/browser.
- **Pending / not verified:** work/evidence outstanding.

Green CI does not prove pixel parity, accessibility completeness, live provider reliability or iOS compatibility. Screenshot capture is not visual review until inspected.

## Guardrails / owner decisions

- Do not modify pinned Japan 2026 reference fixtures.
- Do not publish/overwrite legacy Seoul outputs without explicit approval.
- Do not treat sample Seoul itinerary/hotel as real confirmed bookings.
- Preserve provenance and unknown source data; report unmapped fields.
- Keep builds staged and failure-safe.
- Keep canonical data separate from browser-local task completion/UI preferences.
- Avoid Japan-only constants in reusable engine; use canonical data/configuration.
- Use this file for concise current state and next actions; keep implementation plan chronological.

## Key files

| File | Role |
|---|---|
| [README.md](README.md) | Repository entry point/setup |
| [docs/ENGINE_IMPLEMENTATION_PLAN.md](docs/ENGINE_IMPLEMENTATION_PLAN.md) | Approved architecture, decisions, release gates, detailed history |
| [docs/DASHBOARD_PARITY_AUDIT.md](docs/DASHBOARD_PARITY_AUDIT.md) | Dashboard parity inventory and priorities |
| [schema/master-trip.schema.json](schema/master-trip.schema.json) | Canonical data contract |
| [schema/master-trip.example.json](schema/master-trip.example.json) | Canonical test fixture |
| [engine/renderers/dashboard.py](engine/renderers/dashboard.py) | Dashboard renderer |
| [engine/renderers/guide.py](engine/renderers/guide.py) | A4 guide renderer |
| [engine/test_browser.py](engine/test_browser.py) | Chromium integration/responsive tests |
| [tools/migrate_legacy_trip.py](tools/migrate_legacy_trip.py) | Read-only migration adapter |
| [.github/workflows/master-schema-validation.yml](.github/workflows/master-schema-validation.yml) | Main validation/build/browser CI |

---

**Maintenance rule:** Update this file before ending a substantial work session, after significant implementation/verification milestones and whenever next actions change. If interrupted mid-task, record the exact in-progress state and unverified assumptions rather than implying completion.


## Continuity system installation — 2026-12-13

The handoff system is now present in the repository:
- `PROJECT_STATUS.md` — primary cross-session checkpoint.
- `AGENTS.md` — agent instructions to read and maintain the checkpoint.
- `README.md` — directs new sessions to the checkpoint.
- `docs/ENGINE_IMPLEMENTATION_PLAN.md` — records why the checkpoint exists and the verified baseline.
- `docs/DASHBOARD_PARITY_AUDIT.md` — corrected sticky-shell verification status and records the newer mobile-clock / All-filter automated checks.

Documentation commits:
- Status checkpoint: `b4fe7dc5a77fa2a48a25338ce022f8dbe23dd01c`
- Agent instructions: `38ca0e08a4fd2ee1f99037894ec0a1cd5390fa57`
- README entry point: `40c37dc4d212009b026e9680a9c96c2c69ccf96f`
- Parity audit evidence update: `475de6ebaf154e22045cc77fc7d50df2081e91a9`
- Implementation-plan handoff entry: `ff0e519aaffaa1d8b6936c5f951f8f509140081e`

These were documentation-only commits. The last application/renderer validation baseline remains CI #49157990828 on application commit `9917d1774a3e8996d6e7638b9c39584487326a3e`. Documentation commits triggered GitHub Pages deployment runs; the latest deployment run was still pending at the time this note was written. No application behavior or published legacy output was intentionally changed by the handoff documentation.


## CI notification investigation — 2026-12-13

The owner reported a burst of GitHub email notifications titled `Run failed`. The screenshots show the `Master Schema 1.0 validation` workflow and a failed `validate-schema` job. The GitHub Actions history was inspected.

Findings:
- The most recent failed Master Schema validation found in the repository history at investigation time was run [#49156773869](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49156773869), commit `a4fd23db36bf445fee59f65335f160613db11498`. It failed in `Test legacy migration data preservation`: `test_rich_hotel_details_survive_later_name_only_days` raised `KeyError: 'price'`.
- Another earlier failure, run [#49155023742](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49155023742), failed in Chromium integration: Playwright `Page.wait_for_function()` was called with an unsupported positional argument (`TypeError: ... takes 2 positional arguments but 3 were given`).
- Later pushes corrected these regressions. Subsequent Master Schema validation runs [#49156800644](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49156800644), [#49157950301](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157950301) and latest application validation [#49157990828](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157990828) completed successfully.
- Run #49157990828 passed the complete validation pipeline, including migration preservation, engine/renderer and Chromium integration tests.
- Several `pages build and deployment` runs in the rapid commit sequence were `cancelled` when newer deployments superseded them. These are not the same as failed Master Schema validation runs.
- The latest documentation-only commits after application validation did not modify application code or schema. They triggered Pages deployment workflows, not a new Master Schema validation run.

Conclusion at this checkpoint: the reported notifications correspond to genuine failed historical CI attempts during active development, but the latest application validation baseline is green. No evidence from these inspected runs indicates that the current application HEAD has a still-failing test. Continue to monitor the next application CI run after code changes; do not dismiss future failures without inspecting the failing step and log.


## Dashboard parity checkpoint — 2026-12-13 (after visual review)

### Completed and verified in this work unit
- Downloaded and opened browser-validation artifact `16695055249` from CI run [#49157990828](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49157990828).
- Visually inspected the Seoul dashboard desktop and mobile screenshots against the pinned Japan 2026 desktop/mobile reference screenshots.
- Confirmed the mobile header visibly contains both configured clocks (Seoul and Vienna in the sample); confirmed desktop universal `All` filter label is visible. This upgrades these two items from automated-tested to visually-reviewed for the exact run/artifact above.
- Identified a remaining high-visibility gap: day date markers in the reference are phase-colored, while the candidate markers were a uniform accent/neutral treatment.
- Implemented phase-colored date markers in `engine/renderers/dashboard.py`, deriving each marker color from its canonical phase configuration (fallback to configured accent if phase color is absent). No Japan-specific color constants were introduced.
- Added a Chromium regression assertion in `engine/test_browser.py` checking the date marker uses the canonical phase color.
- Renderer commit: `bfb0e0b1395af0a670b2eab3f2d16573e2102c4f`.
- Test commit / current application HEAD: `d9ff8c3abcddbf14954402b70326f7e75f32d1e4`.
- CI run [#49159367303](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159367303) completed successfully on the current HEAD. Chromium integration tests, including the new phase-color assertion, passed; staging smoke test passed.
- Downloaded and visually inspected browser artifact `16695093368` from run #49159367303. The phase-colored date markers render correctly on both desktop and mobile and follow the four canonical Seoul phase colors. This is visual review of those viewports, not full pixel parity.

### Pages deployment issue — keep separate from app validation
- Pages deployment run [#49159007244](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159007244) failed in the `deploy` job. Its log shows artifact upload/build succeeded and a Pages deployment was created, but status remained `deployment_queued` for roughly 2.5 minutes before the action returned `Deployment failed, try again later.`
- Pages deployment run [#49159366169](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159366169) also failed in `deploy`; the action created a deployment and the first status poll immediately returned `Deployment failed, try again later.`
- These are GitHub Pages deployment-service failures, not Master Schema validation failures. The Master Schema validation run #49159367303 on the same HEAD passed.
- Earlier Pages runs in the rapid commit sequence were cancelled as newer deployments superseded them. Do not describe those as app test failures.
- Do not repeatedly rerun Pages deployment while making rapid commits. After dashboard work stabilizes, inspect the Pages environment/deployment state and attempt one controlled redeploy if needed. Do not change published content or assume the live site has updated.

### Next concrete actions
1. Continue P0: compare/refine header composition and day-card metadata at desktop, 768/901 px tablet and 390 px mobile.
2. Review sidebar/calendar selected/today states and mobile behavior.
3. Update the parity audit with this evidence, then continue P1 timeline/weather/POI/task visual treatment.
4. Keep Pages deployment health separate from the green app validation pipeline; investigate after a stable batch of changes.


## Mobile header refinement — in progress (2026-12-13)

- Continued P0 header parity work after inspecting the original Japan reference CSS and candidate header markup.
- Changed the compact-screen header layout (max-width 600 px) from a tall vertical stack to a two-row grid: brand + search in row one; configured timezone clocks + countdown in row two; filter/action navigation remains below.
- Added Chromium geometry assertions requiring brand/search to align on the first row and timezone clocks/countdown to align on the second row.
- Renderer commit: `49b770334acedfff48ae4e336c5b57bd03ebdc30`.
- Test commit / current main HEAD at checkpoint: `3f87128fd21661b241d775e5b3d4e3bc18485228`.
- Validation workflow [#49159578727](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159578727) was still in progress at the time of this checkpoint, currently on `Install Chromium for browser integration tests`. The new layout has **not** yet been CI-verified or visually inspected. Do not mark it complete until both checks are done.
- Next: wait for #49159578727; if green, download and inspect `seoul-dashboard-mobile.png` and desktop/tablet artifacts. If the alignment assertion fails, inspect actual bounding boxes and adjust the grid rather than weakening the test.


## Responsive header follow-up — 2026-12-13

### Compact mobile header: verified
- On 390 px mobile, the header now uses two aligned rows: brand + search, then clocks + countdown; filter/action navigation follows.
- Chromium geometry assertions for those alignments passed in CI [#49159583355](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159583355), completed successfully on commit `3f87128fd21661b241d775e5b3d4e3bc18485228`.
- Downloaded and visually inspected artifact `16695425860`, including `seoul-dashboard-mobile.png`. The two-row layout is visually confirmed at 390 px. Tablet screenshot from this artifact showed a separate issue: at 768 px the sidebar is hidden and the timezone clocks were also hidden.

### Tablet clocks: implementation pending verification
- Added a 601–900 px tablet-specific header grid: brand + countdown in row one, timezone clocks + search in row two. Added a 768 px Chromium assertion that clocks are visible and align with search.
- Renderer commit: `dfc3e2850c32f8456a99a039e18c938728731f62`.
- Test commit / current main HEAD at this checkpoint: `6c57d1f10312a24cb033173a209eb0cde46f3c9d`.
- Validation runs [#49159820876](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159820876) and [#49159825572](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159825572) were still in progress at checkpoint time. The tablet change is not yet marked automated-tested or visually-reviewed.
- Next: verify the latest run(s); if successful, inspect the new 768 px screenshot and check no horizontal overflow. If it fails, adjust tablet CSS based on actual rendered bounds.

### Validation baseline
- Last fully successful validation before the tablet change: [#49159583355](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159583355), commit `3f87128fd21661b241d775e5b3d4e3bc18485228`.
- The current HEAD is newer than that green baseline; do not describe the current HEAD as fully green until #49159825572 (or a newer run on the current HEAD) completes successfully.


## Tablet header regression diagnosis and correction — 2026-12-13

- Validation [#49159825572](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49159825572) failed only in Chromium test `test_mobile_layout_and_a4_guide_pdf`; all semantic, migration, renderer, and other browser checks passed.
- Exact assertion: tablet timezone clock top coordinate differed from mobile-search top coordinate by 55 px (expected <12 px).
- Downloaded and inspected failure artifact `16695551279`, especially `seoul-dashboard-768.png`. The screenshot showed search occupying its own row and clocks below it.
- Root cause found in CSS cascade: an older, later-declared `@media (min-width: 601px) and (max-width: 900px)` block overrode the new tablet grid, explicitly setting `.tz-mobile { display:none }` and `.header-top` areas to put search on a full-width row. The first new tablet block therefore did not control the final layout.
- Corrected the later/overriding tablet block to use the intended grid areas `"brand countdown" "clocks search"`, explicitly display clocks, and align search with clocks. The regression test remains unchanged; no assertion was weakened or removed.
- Fix commit: `7ef397de70cc4fbada220514fa459215ac381f58`.
- New validation for this fix is expected from the commit trigger and must be checked before claiming the tablet fix passes. Inspect the new 768 px screenshot and ensure there is no horizontal overflow.


## Tablet header verified; day-card metadata refinement started — 2026-12-13

### Tablet header: verified
- Corrective renderer commit `7ef397de70cc4fbada220514fa459215ac381f58` passed the full Master Schema validation workflow [#49160319975](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49160319975), including Chromium integration and staging smoke test.
- Downloaded browser artifact `16695771764` and inspected `seoul-dashboard-768.png`, `seoul-dashboard-901.png`, and the desktop screenshot.
- At 768 px, timezone clocks and search are on the same row; header elements do not overlap. At 901 px, desktop/sidebar composition is active.
- Mobile overflow report in the same artifact: document width 390 px, viewport 390 px, offenders empty.
- Pages build/deploy run [#49160333442](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49160333442) succeeded for the checkpoint documentation commit. This is separate from application validation.

### Day-card metadata refinement: implementation submitted, CI pending
- Visual comparison with the Japan 2026 reference showed the candidate hotel metadata area was narrower than the reference pattern and its icon row was not explicitly right-aligned.
- Updated the candidate day-card header to a four-column grid (date, flexible day information, hotel metadata, expand control), widened the metadata column to 170 px, and aligned the tag/icon row to the right.
- Added a title attribute to the hotel name so truncated text remains inspectable on hover/accessibility tooling; no booking/provider/payment values were invented.
- Added Chromium assertions for grid layout, metadata width, and full hotel-name title at 768 px and 901 px.
- Renderer commit: `fbb8444fa2195c4ea2b2c0835e80575d4a2b57a6`.
- Test commit / current application HEAD: `1f57c9d1c71ce4eb60641e2e8446813d1d5c4366`.
- CI must pass and the new desktop/tablet/mobile screenshots must be visually inspected before this refinement is marked verified.


### Day-card mobile safeguard — pending CI
- The desktop/tablet four-column day-card grid is explicitly reverted to the reference's compact flex treatment at widths up to 600 px; the hotel metadata column remains hidden on mobile as intended.
- Added a Chromium assertion at 390 px for flex layout and hidden hotel metadata.
- Renderer commit: `ca06ae13f259f0b0d71872866785e68ddde921eb`.
- Test commit / current application HEAD: `be2ecc64985cb1de71e3a9d2fbf811ac2fe4cec1`.
- This supersedes the earlier pending day-card validation commit; verify the newest workflow before visual approval.


## Day-card regression test correction — 2026-12-13

- Validation [#49162220945](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49162220945) failed in Chromium only because the new test assumed the first itinerary card always had accommodation markup.
- The Seoul pilot's first day is an arrival/flight day and legitimately has no hotel. The renderer correctly omits `.hotel-name` for that day; this is not a product defect.
- Inspected failed-run screenshots: desktop day cards show the intended date / day-information / hotel-metadata / action hierarchy; mobile remains compact, with accommodation metadata hidden and no apparent overflow.
- Corrected the test to select the first card that actually contains a hotel name, while retaining the grid and width assertions against the first card. The test verifies that at least one hotel-bearing card exists before checking its title attribute.
- Test correction commit: `f1b5ec3f3ea063ee8feaef45ab69a635e87cc58d`.
- New validation must pass before the day-card refinement is marked verified. No production behavior was changed by this correction.


## Calendar selection state — implementation submitted, verification pending (2026-12-13)

- Added synchronized selected-day styling for the sidebar mini-calendar and full calendar dialog. Selecting a calendar day (or another day target) now marks all corresponding cells selected and sets `aria-current="location"`; the matching itinerary card is revealed, scrolled into view and expanded.
- Fixed a selector mismatch: generated weekday headers use `.calendar-header`, while the stylesheet previously styled the unused `.calendar-weekday`.
- Added Chromium regression assertions for selected state in both calendar instances and the accessible current-location marker.
- Browser test commit: `f27afd06f92bfb95ab2ac6a5e3be4737f2bbb190`.
- The day-card title test correction is in commit `f1b5ec3f3ea063ee8feaef45ab69a635e87cc58d`; validation [#49163905134](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49163905134) was in progress at the time of this update. The newer calendar commits will trigger another validation run.
- Calendar change is not yet CI-verified or visually-reviewed. Next: verify current workflow, inspect desktop/mobile calendar states, then continue with P1 day-card details.


## Historical next actions (superseded by Authoritative current checkpoint)

1. Continue P0 parity review of sidebar/calendar composition: compare month grouping, selected/today styling, sidebar density and responsive behavior against Japan 2026. Calendar selection now works; this item is visual refinement, not missing navigation.
2. Refine day-card metadata and timeline presentation only where the canonical schema contains equivalent fields. Keep Japan-specific hotel/provider/payment/weather assumptions out.
3. Review timeline, weather, POI/map affordances, notes and per-day tasks (P1) with browser tests and screenshots.
4. Review dialog styling/keyboard/focus, overview and optional news states (P2).
5. Review A4 guide typography, page breaks and print preview against reference. Chromium PDF generation passes, but full editorial/typographic parity is not established.
6. Keep published Seoul output and legacy `trip.json` unchanged pending explicit release approval.


## Calendar phase-color refinement — verified (2026-12-13)

- Added canonical phase-color markers to calendar cells in both the sidebar and dialog. Each date cell receives the same `--day-phase-color` as its corresponding day card and renders a small color bar; no Japan-specific or manually inferred color is introduced.
- Added a Chromium assertion that the calendar cell's phase token matches the corresponding canonical day-card token and that the marker is rendered.
- Renderer commit: `4ac2304c9491b4bffde3d451cb056d9ee73b8797`.
- Browser test commit / current application HEAD: `9b86d0686096ed962af67ea049a7277afbf5fa50`.
- Validation [#49164323095](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164323095) passed all semantic, migration, renderer, Chromium, PDF and staging checks. Downloaded and visually inspected artifact `16697381154`; desktop calendar phase markers and selected-day outline are visible, and mobile overflow report confirms document width 390 px with no offenders.
- Latest fully verified application commit is `9b86d0686096ed962af67ea049a7277afbf5fa50` (CI #49164323095).


### Deployment note — 2026-12-13
- The application validation workflow [#49164323095](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164323095) passed on application commit `4ac2304c9491b4bffde3d451cb056d9ee73b8797`, with browser regression commit `9b86d0686096ed962af67ea049a7277afbf5fa50`.
- A subsequent GitHub Pages workflow [#49164406812](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49164406812) was cancelled as newer documentation commits superseded it. This is a Pages deployment run, not the application validation workflow. The app code's full validation remains green; confirm a fresh Pages run if/when publication is required.


## Handoff maintenance rules
- Keep the "Authoritative current checkpoint" section near the top and update it after each meaningful work unit.
- Put only current truth in that section: exact HEAD, last green application commit, pending run IDs, screenshot artifact IDs and one immediate next action.
- Older dated entries are an audit trail, not current status. Never interpret an old "pending" statement as active without checking the authoritative checkpoint and GitHub Actions.
- Do not let documentation-only commits be described as application validation commits.
- A green CI run does not mean visual review is complete. Record each separately.


### Complete-month calendar — verified (2026-12-13)
- CI #49165057069 passed. Artifact `16697488537` visually inspected: complete month grid now fills the calendar, non-trip dates are muted and non-interactive, itinerary dates retain phase markers and selected outline. Desktop/tablet/mobile screenshots reviewed; mobile overflow test passes.
- Pages deployment #49165122218 passed on repository HEAD `48c0b9c657ea6aff49837560899252f23bfff6a6`.


### Timeline CSS cleanup and regression coverage — pending CI (2026-12-13)
- Removed unused candidate selectors `.timeline-item`, `.timeline-time`, `.timeline-content` and `.timeline-status`, which did not match the actual renderer markup. The renderer uses the pinned reference's `.tl-item`, `.tl-dot`, `.tl-time`, `.tl-text` and `.tl-note` classes; the shared reference CSS owns their visual treatment.
- Added Chromium assertions for expanded timeline visibility, event/time/text structure, default marker and distinct transport/food/sight/work marker colors. Added screenshot `seoul-expanded-timeline.png` to the browser artifact.
- Renderer cleanup commit `747593f586074e758223e0fc1f62fc43b7937866`; latest browser test commit `90553c95d6d89c4a70266d1c44902aef3ca49acd`.
- Validation #49165374886 is in progress. Latest green application validation remains #49165057069 on complete-month calendar commit `d154f13865951a899653bf2e81b0744ca4544a13`.


### Timeline regression test fixture correction — 2026-12-13
- CI #49165374886 failed in Chromium because the month-grid assertion was applied to the master example fixture (May 2027, 31 days, 13 days before the itinerary), but expected the Seoul pilot fixture (June 2027, 30 days, 21 days before the itinerary). This was a test-fixture mismatch, not a renderer defect.
- Corrected the master example assertions to 31 / 13 and added explicit Seoul candidate assertions for 30 / 21.
- Latest test commit `9026863305d8345496f0beaa53e23fc7f4a9cf99`; corrected validation #49165520159 pending.

- Follow-up fixture count correction: master example includes only May 14–15, so May has 29 non-itinerary dates. The previous correction still incorrectly assumed 13; CI #49165520159 exposed that. Latest test commit `d3737dcefa72bd2f977a5f0d532dfa797b014392`; CI #49165645645 pending.


### Timeline screenshot synchronization — pending CI (2026-12-13)
- The prior CI #49165645645 passed, but visual inspection of artifact `16698101171` showed the screenshot did not visibly include the expanded timeline content. The test only asserted the timeline child locators and had not explicitly waited for the CSS grid-row expansion to finish.
- Tightened Chromium test: assert the card has `.expanded`, wait until `.day-body` height exceeds 40px and opacity reaches 1, assert the body is visible and verify the actual timeline text is `Arrive in the valley`. Screenshot is captured only after those checks.
- Test commit `9a918f9da5b10518d6b5c71a424c8a775ef4d9cf`; CI #49166129009 pending. Do not mark visual timeline parity verified until the new artifact is inspected.


### Timeline regression assertion correction — 2026-12-13
- CI #49166129009 failed only on a hard-coded expected event title: the test expected `Arrive in the valley`, but the canonical master fixture's first event is `Arrive and check in`. The expanded-panel geometry wait and other Chromium assertions passed up to this mismatch. No application code defect was reported.
- Corrected the expected text to the canonical fixture value. Test commit `283f96e42016876591c485d613207ecd35bf7cd1`. Verify its new CI run and inspect the new expanded-timeline screenshot before marking the timeline done.

- Current rerun status at checkpoint refresh: CI #49166391072 is running Chromium integration tests after the canonical timeline text correction. Earlier steps in the job completed successfully; no final result yet.


### Timeline screenshot clipping — 2026-12-13
- Full CI #49166391072 passed for commit 283f96e42016876591c485d613207ecd35bf7cd1. Inspected artifact 16698250913: the expanded day panel was only partly open when screenshot capture occurred; the schedule and places columns were clipped. Thus the basic transition wait was insufficient and timeline visual parity remains unverified.
- Strengthened browser wait in commit ba6356ca4dde3b6aa15afc0a03ba920e4f951a37: wait for day body >120px, inner body >80px, inner scrollHeight <= clientHeight +1, and opacity 1; assert no remaining vertical clipping before screenshot.
- CI #49166780319 is running. Inspect its new expanded timeline screenshot; do not call this visually complete until content is fully visible.


### Timeline expansion — verified (2026-12-13)
- Full validation #49166780319 passed for test commit `ba6356ca4dde3b6aa15afc0a03ba920e4f951a37`, including Chromium, PDF and staging smoke tests.
- Browser artifact `16698118312` was visually inspected. Expanded first-day card shows full Schedule and Places sections; no clipping remains. Mobile dashboard screenshot also inspected. The expansion interaction and screenshot synchronization are verified. The fine-grained visual parity of multiple timeline event categories remains a P1 refinement, not a blocker for the next workstream.
- Next P1: weather lifecycle/inline-detail consistency, then POI/map affordances, notes and per-day task visual hierarchy. Keep weather disabled unless the trip explicitly configures it; do not fabricate forecasts.


### Weather fallback lifecycle regression — pending CI (2026-12-13)
- Added a dedicated generated browser fixture (separate from the immutable canonical master example) with weather explicitly enabled, coordinates, and a seasonal-region/month fallback. This does not modify the source trip fixture or Seoul pilot.
- New Chromium test checks that the fallback high temperature appears inline, expanded day detail shows the range and seasonal badge, and the weather dialog shows date/location, temperature range, description and Seasonal reference label.
- Test commit `da98ed8f28159da370e6d07eba8e3496c06bcabd`; CI #49167089090 in progress. Do not mark weather verified until it passes and the artifact is inspected.
- Weather remains disabled in the canonical master example by default; no live weather or fallback values are invented for the pilot.


### Weather and POI browser coverage — pending CI (2026-12-13)
- First weather fixture attempt failed before tests because the test used a non-existent `guide.regions[].id` value (`central-europe`). Semantic validation correctly rejected the fixture; no product defect. Updated the test fixture to use the canonical guide region ID `guide-arrival` and kept location coordinates explicit.
- Added migrated Seoul POI assertions: three stops on the arrival day, first map link uses Google Maps search, opens a new tab with `noopener`, and the day note is present. No source trip data changed.
- Latest test commit `319bf458937cfea3b77e45e82ad71a35b518de87`; CI #49167259570 in progress. Inspect failures before treating weather/POI as verified.


### Weather fallback and POI/map behavior — automated-tested (2026-12-13)
- CI #49167415722 passed. Browser test exercised a generated fixture with explicit seasonal fallback: inline high temperature, expanded day weather range/badge, and weather dialog card values/label all passed. The first run failed only because a test locator matched both desktop and mobile Weather buttons; changed it to the desktop `.view-btn` selector.
- Migrated Seoul POI test passed: three places are present; the first link opens Google Maps in a new tab with `noopener`; note text is visible.
- POI renderer improvement: when no explicit map URL, map query or address is configured, coordinates are preferred over ambiguous place names. POI link now has an explicit accessible `aria-label`. Renderer commit `9997e0ffa0761e70c70a10b820fc46d5cd53a451`; browser assertion commit `c7e3f1b708823f72511fcc5c16a8d41fc491bc48`; CI #49167415722 passed after test locator correction.
- Latest screenshot capture commit `a8e50f247522c9a0421b208d2333d2f11fad9d94` adds `weather-seasonal-fallback.png` and `seoul-expanded-poi-notes.png`; pending CI and visual review.


### Weather/POI visual artifact review — 2026-12-13
- CI #49167552855 passed all jobs, including the seasonal weather fallback and POI/map-link assertions. Artifact 16697704338 was downloaded and reviewed.
- `weather-seasonal-fallback.png` visually confirms the two seasonal fallback cards, temperature range, descriptions and attribution. Status text accurately says no days fall within the live 16-day forecast window; seasonal values remain visible.
- `seoul-expanded-poi-notes.png` was unexpectedly captured with the day card collapsed (the test had checked text in DOM but did not ensure expanded visual state). Corrected the test to expand if needed, wait for body height and inner content fit, then capture. Latest test commit `4ee33c099a5422e2aeaabf751d5547effe3784e9`; CI and visual re-review pending.


## GitHub Actions email notification incident — 2026-12-13

- The user continued receiving multiple failed-workflow emails. These were real GitHub Actions failure notifications, not a notification-system malfunction.
- Root cause of the burst: each separate commit touching `engine/**` triggered the `Master Schema 1.0 validation` workflow. Several rapid sequential commits caused several runs in a short period. Some earlier runs were cancelled/replaced; cancellation is expected when superseded work is pushed, but failed runs generated email notifications.
- Root cause of the repeated failed validation runs #49167222000, #49167259570, #49167352251 and #49167364843: Chromium test `test_seasonal_weather_fallback_updates_inline_and_dialog` used an unscoped selector matching two buttons (the desktop Weather view button and the menu Weather button). Playwright strict mode rejected the ambiguous click. The test was corrected to `.view-btn[data-open-dialog="weather-dialog"]`.
- Full validation [#49167653485](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49167653485) on commit `ec8fa30ebd69e128950e687aed183c0aa4247f03` passed, including Chromium and staging smoke test. Thus the corrected test suite is green.
- Added workflow concurrency control in commit `57331e3df274e66001c6f093b515731744212007`: group `master-schema-validation-${{ github.ref }}`, `cancel-in-progress: true`. New pushes to main now supersede an in-progress validation run rather than allowing a queue of overlapping runs. Verify this workflow-change commit's run.
- Process improvement: do not create one GitHub commit per file during a logical work unit. Batch source/test/doc changes into as few commits as practical; docs-only checkpoints do not match the validation workflow path filters. Keep one final validation run per coherent implementation batch.
- User email preferences are separate from repository CI health. If they want to stop these emails immediately, GitHub Settings → Notifications → Actions can disable Actions email notifications or change them to web-only; do not disable workflow tests themselves.


### POI/notes visual verification and notes/tasks refinement — 2026-12-13
- CI #49167798046 passed all jobs for commit 4ee33c099a5422e2aeaabf751d5547effe3784e9. Artifact 16697979349 was inspected: the POI list, map links, note section and accommodation content are fully visible in the expanded day card. The screenshot includes sticky-header/page-scroll composition, but the day content itself is not clipped.
- Weather fallback dialog screenshot 16697979349 was also inspected; seasonal fallback cards show the configured temperature range, description and attribution. Live forecast refresh remains unverified because the master test dates are outside the 16-day horizon.
- New renderer commit 85c997491b8f315802c4424f40a1c1b687a7bd82 adds reference-style SVG markers for info/tip/warning/highlight/reminder notes and preserves semantic kind classes. Day-task checkboxes now have visible green accent, keyboard focus outline and checked-text treatment. Generated weather fixture includes test-only notes and a task to exercise these elements.
- CI #49168046089 pending; verify note icons, task interaction and persistence/checked appearance before marking complete.


### Notes and per-day task presentation — pending CI (2026-12-13)
- Renderer change 85c997491b8f315802c4424f40a1c1b687a7bd82 adds reference-style SVG markers for note kinds and improves native day-task checkbox color, keyboard focus and checked-text treatment.
- First CI #49168046089 failed during fixture setup because note objects lacked schema-required stable IDs; no browser test executed and no renderer defect was identified. Added IDs to the test-only note fixture in commit 99ce39f5e083ba5175b35b2ed3358c39fda132c1.
- CI #49168172295 is running. It should verify warning/tip icons, checkbox interaction and checked text style. Do not mark the changes complete until CI and screenshot review pass.


### Notes/tasks and trip overview — verified (2026-12-13)
- Notes/task renderer change 85c997491b8f315802c4424f40a1c1b687a7bd82 adds SVG markers by note kind and accessible native checkbox styling, focus outline and checked text treatment. Test-only note objects were corrected to include schema-required IDs; the fixture now preserves existing canonical tasks and appends the test task instead of replacing them.
- Browser CI #49168311162 passed after fixture corrections. Artifact 16699366419 from full run #49168760877 visually confirms weather detail, red warning icon, green tip text, checked task state and fully expanded content.
- Trip overview parity: renderer now displays each phase with phase color bar, date range, day count and unique location list, reusing reference overview-phase styles. Browser test verifies phase count, name, dates, places and color-token match. Screenshot seoul-trip-overview.png in artifact 16699366419 was visually inspected; overview now follows the Japan reference's phase timeline hierarchy while remaining data-driven.
- Full CI #49168760877 passed, including semantic, migration, renderer, Chromium, PDF and staging checks.
- Next P2: inspect and refine secondary dialog surfaces/focus behavior, news empty/error/cache states, and A4 print page breaks against the Japan reference. Live Open-Meteo forecast refresh still needs a mocked live-response test; seasonal fallback is verified.


### Live weather refresh — verified (2026-12-13)
- Added a second isolated weather fixture with trip dates set dynamically to the test date and following day, plus a mocked Open-Meteo response. No network dependency or live forecast data is used in CI.
- Browser test verifies one provider request, inline high temperature, expanded day detail range/live badge, and weather dialog range/live label. Test also captures weather-live-forecast.png.
- Test commit 2f6d234167265a10b50efc3e682c7ee936eeda5e; CI #49169077879 passed all jobs. Artifact 16699770059 was inspected: live data appears consistently in the dialog and inline/expanded detail; source attribution remains visible.
- Weather lifecycle now has automated coverage for both seasonal fallback and live provider response. Actual user-network/provider availability and device-level behavior remain unverified.

### Remaining P2 work
- Secondary dialog visual/focus review (focus restoration, backdrop dismissal and keyboard traversal).
- News empty/error/cache states and source-link treatment.
- A4 guide print-preview/page-break comparison against the immutable Japan reference.
- Final accessibility and device review; no release/publish approval yet.


### P2 dialogs, news and print review — verified (2026-12-13)
- News tests now cover successful feed/cache behavior, empty feed state and provider error state. Empty/error states are shown in both sidebar and dialog; screenshots news-empty-state.png and news-error-state.png from artifact 16699493247 were visually reviewed.
- Dialog keyboard handling: Contacts dialog can be closed with Escape and focus returns to its invoking desktop button; automated Chromium test passed. Mobile menu opens News dialog for empty/error tests.
- Print guide: overview phase dates now use compact month/day labels (e.g. Jun 22–23) rather than long ISO strings. Browser test asserts the compact label and rejects the long ISO range in overview. PDF still produces A4 output with page-count assertion. Cover, contents and overview pages were rendered and compared against immutable Japan 2026 reference; cover and overall editorial treatment align, phase overview dates are now legible.
- TOC page numbers remain blank when not explicitly supplied in canonical toc.sections. Do not invent them: reliable dynamic page numbering in Chromium print needs a separate design. This is a known parity gap, not a test failure.
- CI #49170376814 passed all jobs (semantic, migration, renderer, Chromium, PDF and staging). Artifact 16699493247 inspected. Published Seoul remains unchanged.

### Next checkpoint
- Run a final consolidated parity review against Japan 2026 for desktop/tablet/mobile, dialogs, news, weather, timeline, POI, tasks, A4 guide and offline/PWA behavior.
- Inspect any remaining P0/P1 gaps and confirm all source/test changes are represented in this file. Keep the distinction between automated, screenshot-reviewed and physical-device verified.
- No production/published Seoul replacement until a complete candidate passes and user explicitly approves.


### Stale news cache fallback — verified (2026-12-13)
- Added a browser test that seeds a stale cached news response, forces the RSS provider to return HTTP 503, and verifies the cached headline is retained in both sidebar and dialog instead of replacing useful cached content with the temporary-unavailable message.
- The first attempt failed because the test's initialization script did not seed localStorage in the browser page. The fixture was simplified to direct executable JavaScript and explicitly verifies the cache key exists after navigation.
- Test commit e8118a153c1de8fa05b56eedc498dd782a9d1d30; CI #49170843738 passed all jobs. News behavior now has coverage for success/cache, empty feed, provider error without cache, and stale cache fallback.


### Optional guide-specific CJK font pipeline — implemented and verified (2026-12-14)

- Added `engine/cjk_fonts.py`: extracts visible text from the final rendered guide, excludes script/style text, includes the Japanese labels emitted by CSS pseudo-elements, detects Japanese/Korean Unicode ranges, verifies that every requested glyph exists in the source font, and creates WOFF2 subsets with fixed OpenType timestamps.
- The staging builder accepts explicit `--cjk-font-source` and `--cjk-font-license` inputs. It supports a single Noto Serif JP TTF or an official JP/KR TTC identified by internal family names. Generated font files and the OFL notice are copied into `assets/fonts`, hashed in the build manifest, and included in service-worker precache. No source font or CDN dependency is added to the repository.
- Pinned `fonttools==4.63.0` and `brotli==1.2.0`; added deterministic subset, missing-glyph and staging integration tests. CI outcome pending.
- The source font is an explicit build input, not automatically downloaded. A reproducible CI source-font acquisition/cache and a standalone Korean TTF input remain future improvements.
- fontTools documents WOFF2 output through `--flavor=woff2` and requires Brotli support; this implementation uses its Python subset API and pins both dependencies. See [fontTools subset documentation](https://fonttools.readthedocs.io/en/stable/subset/).


- Follow-up hardening: corrected the injected font-face CSS separator to use actual newlines and expanded the synthetic font test to cover every supported Japanese/CJK Unicode range, including supplementary-plane code points. Pinned upstream Noto Serif CJK 2.003 source TTC and matching OFL license paths to commit `9b0f1436e455d902de067a2501422e5dc71ad16b`; the font itself remains an explicit local/CI input, not a committed binary.


### CJK font subset pipeline — real-source end-to-end verified (2026-12-14)

- Added `engine/cjk_fonts.py` and optional staging-builder flags `--cjk-font-source` / `--cjk-font-license`. The builder extracts visible guide text, includes CSS-generated Japanese labels, subsets the required CJK Unicode ranges, fails on missing glyphs, generates WOFF2, copies the OFL notice, injects local font-face rules, and includes the fonts in build hashes and service-worker precache.
- Supported source inputs: a single Noto Serif JP TTF/OTF, or the official JP/KR Noto Serif CJK TTC. The TTC is pinned in `engine/assets/fonts/README.md` to upstream Noto CJK release commit `9b0f1436e455d902de067a2501422e5dc71ad16b` (Version 2.003). Source files remain outside the repository and must be provided explicitly to the builder.
- Added four tests: HTML text extraction, deterministic WOFF2 output/license retention, fail-fast missing glyph detection, and staging/manifest/service-worker integration. These passed in validation [#49309554306](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49309554306), along with 26 Chromium tests and the staging smoke test.
- Follow-up commit `d0a8f9d` uses a fixed OpenType-epoch timestamp (2020-01-01) for deterministic font metadata; validation [#49310154468](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49310154468) completed successfully.
- The previous run [#49309483642](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49309483642) was cancelled because a later commit corrected the generated CSS newline separators; it was superseded, not a test failure.
- **Real-source E2E verified:** CI [#49315665868](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868) downloaded the exact pinned 26,411,360-byte Noto Serif CJK Version 2.003 TTC, checked SHA-256 `5d9c31a059600193c9d7968a998bde886ccdc77e934006ad243b41794c496a7d`, and built the canonical sample. Browser evidence: `document.fonts` reports Noto Serif JP loaded and the WOFF2 request returns HTTP 200. PDF evidence: 4-page A4 PDF contains extractable Japanese text and embedded Type 3 glyph outlines (`/CharProcs`). Offline evidence: service-worker cache contains the 7,948-byte JP WOFF2 and fetch returns HTTP 200 with the browser offline. Artifact `16768970506` and report `cjk-font-e2e-report.json` were inspected. No KR subset is emitted for the Japanese-only fixture. The source font binary is not committed and no production/published trip has been changed.


### Real upstream CJK font end-to-end gate — verified (2026-12-14)

- Confirmed the available Noto Serif CJK TTC is byte-for-byte the official upstream Version 2.003 file pinned to commit `9b0f1436e455d902de067a2501422e5dc71ad16b`: file size 26,411,360 bytes and Git blob SHA-1 `e72653a3a41fc9a8930e0cb40af310c4472a753b`. Internal faces report JP, KR, SC, TC and HK Version 2.003. The corresponding source SHA-256 is `5d9c31a059600193c9d7968a998bde886ccdc77e934006ad243b41794c496a7d`.
- CI now downloads that exact pinned TTC and matching OFL license, verifies the TTC SHA-256, builds the canonical sample using the real source, and runs a dedicated Chromium/PDF/service-worker end-to-end test. It checks actual `document.fonts` load state and successful WOFF2 response, confirms the Japanese subset is embedded in the generated A4 PDF, and tests the font response through the service worker with the browser offline.
- The CJK builder now avoids generating a redundant Korean subset when the guide contains only shared Han/Kana characters and no Hangul.
- The gate passed in [#49315665868](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868), and the later dense-guide run [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) confirms the full 214-glyph, seven-page, two-region case. The source font binary remains outside Git; no published trip data was changed.


### Real Noto CJK source and dense-guide integration — verified (2026-12-14)

- CI downloads the exact pinned official Noto Serif CJK Version 2.003 TTC from upstream commit `9b0f1436e455d902de067a2501422e5dc71ad16b` and verifies SHA-256 before building. The corresponding Git blob is `e72653a3a41fc9a8930e0cb40af310c4472a753b`; matching OFL 1.1 license is downloaded from the same commit.
- Full validation [#49315665868](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868) passed all semantic, migration, engine/renderer, Chromium and staging checks. Pages [#49315662714](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315662714) succeeded.
- Inspected artifact [16768970506](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49315665868): Noto Serif JP loads in Chromium, font response is HTTP 200, the A4 PDF is four pages and retains extractable Japanese text, and the JP subset is embedded as Type 3 glyph outlines. The generated JP WOFF2 is 7,948 bytes for the two-day canonical sample.
- Service-worker cache contains the exact font URL; an offline fetch returns HTTP 200 and 7,948 bytes. The Japanese-only guide does not emit a redundant KR subset. The full source font remains outside Git; generated WOFF2 and OFL license are copied into each staging build.
- Dense Japanese A4 stress test passed in [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831): eight days, two regions, four schedule entries per day, 214 CJK glyphs, seven PDF pages, 116,740-byte JP subset, zero WenQuanYi/system CJK fallback resources, and HTTP 200 offline service-worker fetch. Artifact `16767118596` was inspected on cover and schedule pages. A4 cover highlights now use a bounded grid for four or more items and a centered compact row for up to three; the pinned reference CSS remains unchanged.


### A4 Japanese stress fixture and full local CJK typography — verified (2026-12-14)

- Full validation [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) and Pages [#49318362320](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318362320) succeeded on `b62732fd8cc9eab3a2d508c0161c4ab427a93573`.
- The real-source fixture contains eight days, two regions, four schedule events per day and 214 distinct required Japanese/CJK glyphs. The generated JP WOFF2 is 116,740 bytes; the resulting A4 PDF is seven pages, all nonblank, with extractable Japanese text.
- The PDF embeds the generated Noto Serif JP glyphs and contains no WenQuanYi/system CJK fallback font resources. The service-worker cache contains the font, and a browser fetch with networking disabled returns HTTP 200 and all 116,740 bytes.
- Visual artifact [16767118596](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) was inspected: cover title, multi-line Japanese subtitle, six cover highlights, TOC, overview and regional schedule pages render without clipping. Cover features use a centered compact row for up to three items and a three-column grid for larger sets. The immutable Japan reference CSS was not modified; engine-only overrides are injected in the generated guide.
- Superseded by the font-loaded 45-page reference audit below; physical-device iOS Safari/PWA/offline remains open. VoiceOver is out of scope. No release approval is implied.


### Trip overview and countdown refinements — verified (2026-12-14)

- Trip overview now includes canonical accommodation details: name, check-in/check-out range, location when distinct from the property name, booking status and price. Unknown booking status is displayed as "Not recorded"; missing payment state is not invented. Trip dates use a compact readable range.
- Browser artifact [16772205851](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49320844480) was visually reviewed; the overview shows trip statistics, task status, journey phases and the stay card without clipping.
- Countdown now uses local calendar-day boundaries, correct singular wording ("1 day to go"), "Starts today", "Trip in progress" and "Trip completed" after the end date. The end date is passed explicitly in the client config.
- Browser test cases freeze Asia/Tokyo local time at the start day, one day before departure and after the trip end. Full validation [#49321998999](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321998999) and Pages [#49321994665](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321994665) passed.


---

## Session handoff checkpoint — 2026-12-14 (new-window continuation)

This section is the latest session-transfer checkpoint and supersedes older repository/CI snapshots above wherever they differ. Historical implementation notes remain useful context, but always re-verify the live repository before acting.

### Live GitHub state verified at handoff

- Repository: `tonderm-miharu/Soul_2027`
- Branch: `main`
- Exact HEAD: `632855963ef492dfd3d81847af86fc647e00abb8`
- HEAD commit: `Polish transport and external-link dialog affordances` (2026-12-14 16:26:24 UTC).
- Latest Master Schema validation: [run #49334751728](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334751728) — completed, **success**.
- Latest GitHub Pages build/deployment: [run #49334750254](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334750254) — completed, **success**.
- Both latest runs target the exact HEAD above. The Pages result is a successful build/deployment workflow; it is not owner approval to publish a new Seoul itinerary or replace existing production/reference data.

### Project position

The Master Trip Engine 1.0 implementation is in a strong, CI-green state. The immediate goal is **completion and release-readiness verification, not feature expansion**.

Verified implementation/evidence includes:
- Schema/semantic validation, legacy migration preservation, canonical and Seoul candidate validation, engine/renderer tests, Chromium integration, staging smoke test and PDF checks in the recent full validation history.
- Trip overview accommodation details and local-calendar countdown behavior; full validation [#49321998999](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321998999) and Pages [#49321994665](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49321994665) passed.
- Official Noto Serif CJK source pinned by upstream commit and SHA-256; real-source JP/KR generation, PDF embedding, text extraction and offline service-worker delivery verified. Dense Japanese fixture: 8 days, 2 regions, 214 CJK glyphs, 7 A4 pages; validation [#49318365831](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49318365831) passed.
- The pinned Japan reference PDF is 45 pages when its intended web fonts are loaded. The complete reference contact sheet and key pages have already been visually reviewed; generated sample/Seoul PDFs have been inspected for page bounds and composition. Do not repeat this as an unstarted task. The font-loaded Chromium print comparison is complete; physical iOS Safari print preview remains a device check.
- Dashboard parity, representative keyboard/focus behavior, reading order and contrast checks have automated Chromium evidence. These are not a full WCAG conformance claim and do not substitute for assistive-technology testing.

### Remaining completion gates — work in this order

1. **Finish validation of the reusable guide-region theme correction.** Check [workflow #49379216250](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49379216250), inspect all jobs and generated artifacts, and mark the code commit verified only after full success.
2. **Physical iOS Safari/PWA:** follow [docs/DEVICE_RELEASE_CHECKLIST.md](docs/DEVICE_RELEASE_CHECKLIST.md) on a real iPhone: Add to Home Screen, standalone launch, safe areas, navigation, update lifecycle, offline launch and recovery. Automated Chromium/WebKit checks are not physical iOS Safari verification.
3. **Live providers:** recheck weather/news on a real network, including empty/error/stale-cache recovery. CI uses controlled responses; provider uptime is not certified.
4. **Seoul candidate/release decision:** review the migration report and establish whether the Seoul content remains sample data or is owner-approved real itinerary data. It remains a staging pilot/sample until explicitly approved.
5. **Final audit:** reconcile code, tests, generated artifacts, docs and workflow results; update this checkpoint with exact commit/run IDs and evidence level. No production data replacement, legacy `trip.json` replacement, publication switch or release declaration without explicit owner approval.

**Explicitly out of scope by owner decision (2026-12-14):** real VoiceOver/screen-reader testing. Existing automated accessible-name, dialog-focus and keyboard checks remain useful regression coverage but are not an additional release gate.

### Guardrails for the next session

- First verify the live `main` HEAD, recent commits, latest Actions runs and working tree/repository state. The SHA and run IDs above are a handoff snapshot, not a substitute for live verification.
- Read this file, then `docs/ENGINE_IMPLEMENTATION_PLAN.md`, `docs/DASHBOARD_PARITY_AUDIT.md` and `docs/DEVICE_RELEASE_CHECKLIST.md`.
- Continue autonomously on clear engineering, test, documentation and verification tasks. Ask only for a genuine product/design choice, missing real-device evidence that requires the owner, or explicit release approval.
- Do not add speculative features or reopen approved architecture decisions. Batch related changes into coherent commits to avoid noisy CI/email bursts.
- Keep the pinned Japan reference CSS/data immutable unless an explicitly approved change says otherwise.
- In every checkpoint, distinguish: automated test evidence, generated-artifact inspection, manual visual review, physical-device/assistive-technology verification, and owner approval.
- Update this file after each meaningful work unit. Never claim iOS physical-device verification, full WCAG or release readiness without the corresponding evidence. VoiceOver is out of scope.

### Prompt for opening the next ChatGPT session

Copy the prompt below into a new chat:

> Continue the **Soul_2027 Master Trip Engine 1.0** project in GitHub repository `tonderm-miharu/Soul_2027`. The primary handoff is [PROJECT_STATUS.md](https://github.com/tonderm-miharu/Soul_2027/blob/main/PROJECT_STATUS.md). First read the entire file and the linked implementation plan, dashboard parity audit and device release checklist. Then verify the live `main` HEAD, recent commits and latest GitHub Actions; do not assume the handoff SHA or workflow status is still current. Continue autonomously from the latest **Remaining completion gates**, prioritizing completion/release-readiness over new features. The Chromium A4 comparison against the font-loaded 45-page Japan reference is complete. Continue with validation/artifact review, then address physical iOS Safari/PWA and live-provider gates as far as the available tools allow. VoiceOver/screen-reader testing is explicitly out of scope by owner decision. Clearly separate automated evidence from manual visual review and physical-device verification. Do not treat VoiceOver as a release gate. Preserve the immutable Japan reference CSS/data and do not publish or replace production/legacy trip data without my explicit approval. Batch related work into coherent commits, run the relevant validation, and update `PROJECT_STATUS.md` with exact commits, Actions run IDs, evidence and next actions after each meaningful work unit. Do not ask me to repeat decisions already documented; ask only when a genuine owner decision or physical-device action is required.



### Independent A4 artifact audit — 2026-12-14

- Downloaded the latest CI browser artifact `16782446257` from validation run `49334751728` and inspected the PDFs directly with `pdfinfo`, `pdffonts`, `pdftotext` and page raster/contact sheets.
- Confirmed Japan reference: 45 pages with intended fonts loaded; canonical sample: 4 pages; Japanese stress fixture: 7 pages; Seoul pilot: 11 pages. All PDF media boxes are A4. No blank pages or extracted text outside the page bounds were found in the combined Seoul output.
- Confirmed the **combined** Seoul A4 output includes both JP/KR Noto subsets and the dynamic TOC numbers. Extracted text contains Japanese and Hangul; embedded font resources contain no WenQuanYi fallback. All six TOC destinations match their actual pages.
- Compared reference page composition (including dense day-card pages) with the Japanese stress fixture. Header/date/title hierarchy, region separators, schedule/notes columns, line wrapping and page margins are coherent. The fixture is smaller and has different content volume, so page count and exact content density are not parity criteria. No CSS or renderer modification was warranted; the pinned Japan CSS remains unchanged.
- Evidence level: automated Chromium print-to-PDF + independent PDF structural inspection + manual visual inspection of contact sheets and selected full-resolution pages. This does not verify iOS Safari print behavior or physical-device layout.
- Latest application CI `49334751728` and Pages `49334750254` both succeeded. The current checkpoint documentation update does not change application code or production data.


## Owner clarification — product north star and primary objective

**The primary deliverable is a reusable itinerary template/engine for future trips, based on the owner's Japan 2026 itinerary as the gold standard:**
- Live gold-standard reference: https://tonderm-miharu.github.io/japan2026/itinerar.html
- Repository's pinned implementation reference: `engine/tests/reference/japan2026/itinerar.html` plus `engine/assets/japan2026-dashboard.css` at the recorded pinned source commit.
- Japan 2026 is the benchmark for the quality, information architecture, visual language, interaction model and editorial/A4 output. It is not merely a sample dataset and Seoul 2027 is not the product goal; Seoul is only a migration/pilot fixture used to prove that the reusable engine can serve a different trip.
- The engine must preserve the strengths of Japan 2026 while removing trip-specific hard-coding: future itineraries should be produced primarily by supplying a validated trip data document, without rebuilding UI or copying Japan-specific assumptions.
- Completion priority is therefore **template fidelity + portability + reliable repeatable data-only trip creation**, not adding features. Resolve remaining parity gaps only where needed to reproduce the gold-standard experience in a trip-independent way. Do not weaken Japan 2026 behavior merely to simplify the generic renderer.
- A4 output is part of the gold standard, alongside the interactive dashboard and offline/mobile use. Keep the Japan reference source/CSS and its production data immutable; implement reusable adaptations in engine-owned renderers/styles.
- Release readiness means the reusable template has evidence that it can reproduce the relevant Japan-standard experience and also render a distinct non-Japan fixture without hard-coded Japan content. It does not mean the Seoul sample has owner approval for publication.

This clarification supersedes any interpretation that the immediate objective is to polish the Seoul pilot as a standalone product. Continue the existing completion gates, interpreting every parity decision against the live Japan 2026 gold standard.


### Validation recovery and latest artifact review — 2026-12-14

- The previously stuck Actions run `49381643549` is now `cancelled`; full validation [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626) completed successfully on code/test commit `6f2a90157582b0b02c03ae4622c1dd2c9e416c9e`. All 37 job steps completed successfully, including schema/semantic checks, migration preservation, renderer tests, Chromium integration, CJK font/PDF/offline E2E and staging smoke test. The new region-ID and 10-day weather-horizon browser regressions are therefore verified.
- Downloaded and inspected browser artifact `16803119796` and Seoul migration artifact `16805501562`. The Japan reference PDF is 45 A4 pages, Seoul guide 11 A4 pages and canonical sample guide 4 A4 pages; all report the expected A4 media box (595.92 × 842.88 pt). Sampled the current mobile dashboard and live-weather dialog screenshots. This is CI artifact/browser evidence, not physical iOS verification or a complete visual sign-off.
- Latest Pages build/deployment [#49382513609](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382513609) succeeded on documentation commit `0be88a8101534c5cb7f44a94dcaa7e32db63c697`, which includes the validated application code commit in its ancestry. This supersedes the earlier cancelled Pages run for `6f2a901`.
- No change was made to pinned Japan reference HTML/CSS or production trip data. Seoul remains a sample/staging portability fixture, not approved publication content.
- Remaining gates: physical iOS Safari/PWA/offline/update/print checks; live provider behavior on a real network; final Japan-standard dashboard parity review; owner content/release approval. VoiceOver remains out of scope by owner decision.


## Finalization checkpoint — 2026-12-14 (latest)

- Current code/test commit: `6f2a90157582b0b02c03ae4622c1dd2c9e416c9e`. Full validation [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626) succeeded; all 37 job steps passed. Region-ID portability and configured weather-horizon regressions are included.
- Latest Pages deployment [#49384248986](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49384248986) succeeded. It is the latest deployment build; no Seoul content or legacy production data was promoted.
- Latest browser artifact `16803119796` and migration artifact `16805501562` reviewed. Font-loaded Japan reference: 45 A4 pages; Seoul candidate: 11 A4 pages; canonical sample: 4 A4 pages. Current mobile dashboard and weather-dialog screenshots sampled. Evidence is automated Chromium plus artifact inspection, not physical iOS.
- Final parity disposition: core responsive dashboard behavior, calendar/progress, day cards, tasks/overview, clocks/countdown, POI links, news/weather states and A4/CJK pipeline have automated evidence; relevant screenshots have been reviewed at desktop/tablet/mobile across the audit. Known intentional generic differences remain: native dialogs are not pixel-identical to bespoke Japan overlays; maps are safe external links rather than a Japan/provider-specific embedded map; Japan-only news/provider and hotel/payment semantics are not hard-coded. Do not add bespoke behavior without equivalent canonical data and an explicit parity need.
- Remaining release gates only: physical iPhone Safari/PWA/offline/update/print check; live Weather/News spot-check; owner approval of actual content and publication. VoiceOver excluded. Pinned Japan reference HTML/CSS and production trip data unchanged.


### Latest finalization docs deployment — 2026-12-14

- Finalization documentation commits: status `84dc8eaffaedc66c7d496fda3f3fca55035f23b8`, device checklist `d8627858dc32d4c8517e184c0f727a0eb078fa8f`, parity audit `e8cc1046cf08f367c04bf5bb4b68198889f43e75`, README `9493a60ee7022b8efe750fcb5996203ae42a2f6a`.
- Latest Pages build/deployment [#49385201175](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49385201175) succeeded on the finalization docs HEAD. No app code, Japan reference CSS or production data was changed in this documentation pass.
- Final handoff is now reduced to physical iPhone verification, live provider spot-check and explicit owner release/content approval.



### Owner device feedback and mobile navigation correction — 2026-12-14

- Owner completed the physical iPhone checklist and reported every check passing except News: the published app had no News menu action. The owner also requested that Work, Car, Bike, Wellness and Meetup category filters not appear in the mobile navigation; desktop filters should remain.
- Investigation found the GitHub Pages landing page redirects to the legacy generated `docs/itinerar.html`, while previous automated News tests exercised the new engine staging output. The legacy published UI had no News action; this explains why CI passed while the owner could not find it on the deployed site.
- Restored a News item in the legacy mobile hamburger menu and an explanatory dialog. The current legacy Seoul trip has no News feed configured, so the dialog says News is optional and not configured. No feed/provider has been invented.
- Removed mobile filter cloning from the legacy source template/script and published HTML. Desktop tag filters remain. The generic engine renderer now follows the same rule and no longer exposes a mobile Filters toggle; its News action remains available.
- Updated the legacy service-worker cache key from `seoul-2027-weather-climate-v5` to `v6` so installed Home Screen apps can receive the updated navigation.
- Source/published UI commits: template `4a8052e52e83a9b28311866cc9038904f3c82120`, legacy JS `2f12adc6e9d5fcd827e87339c6b22269971f42b6`, legacy CSS `a375cf01b6cf320efed8244b47a92e517585e859`, published HTML `d2d00572a9d82b5ee27cd54ade254e8b4bf72c31`, service worker `6deeb3687777c471a2301a4bd5635733cd1c5f65`. Generic renderer and regression updates: `e4aa8333223bd9680c37bc58a4a71e5d1fd8f46f`, `cb9dc50a4a20fc16ec42e4086888d69abcbce17d`, `22a25b3c71797bce1f8e45a644d49d26b1b97d92`, test commit `81d4de1287ce0a3c7d65ba44cbf26bd8e3dcad70`.
- Full validation [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) passed all jobs. It includes browser tests against both the published legacy HTML and the generic engine output: News opens, mobile category filters are absent, and desktop filters remain visible. Pages [#49390995133](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390995133) succeeded.
- Documentation updates: README `a189e5b546db582026de087cffcb7c64b61cb584`, device checklist `b4c0caeda9410b6c48193b6cd2f07b81451d861f`, parity audit `22309d8eed506d4b0924917c4217bf0dbbbf043f`. The status file itself is updated in the current commit.
- **Next actions:** owner should reopen the installed PWA after its service-worker update and verify News opens the explanatory empty state. Then only content owner review and explicit release approval remain. No pinned Japan reference HTML/CSS or production trip data was changed.


### Master Trip Engine 1.0 release — 2026-12-14

- **Owner decision:** final iPhone News menu/dialog recheck passed; owner explicitly approved project content and requested release.
- **Release:** Master Trip Engine 1.0 is released and published on [GitHub Pages](https://tonderm-miharu.github.io/Soul_2027/).
- **Release notes:** [RELEASE_NOTES.md](RELEASE_NOTES.md).
- **Release commit:** `82eff9782d57ec78588b83adbe5d31c27e20f08e` adds the release notes; this status update records the release decision.
- **Validation:** full automated validation [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) passed; published application deployment [#49390995133](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390995133) passed; final documentation deployment [#49391719496](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49391719496) passed.
- **Scope boundary:** no further feature expansion is included in 1.0. Japan 2026 reference files/data remain immutable. Seoul remains a portability fixture and is not approved for real-world publication. VoiceOver remains out of scope by owner decision.
