# Manual device and release verification

**Status:** Pending owner/device verification. This checklist covers work that CI cannot certify.

**Build under test:** latest verified application/UI commit `632855963ef492dfd3d81847af86fc647e00abb8`  
**Automated evidence:** full validation [#49334751728](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334751728), Pages build/deployment [#49334750254](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49334750254).  
**A4 artifact review:** combined 11-page Seoul PDF includes dynamic TOC page numbers and embedded Noto Serif JP/KR; independent artifact review is recorded in [PROJECT_STATUS.md](../PROJECT_STATUS.md).

Record the device, OS/Safari version, date, and result. Do not include account credentials or personal trip details in evidence.

## 1. Install and launch as a web app

- [ ] Open the current Pages site directly in Safari (not an in-app browser).
- [ ] Use Share → Add to Home Screen.
- [ ] Launch from the new Home Screen icon.
- [ ] Confirm the app opens in its intended standalone presentation and the header is not obscured by the status bar or safe areas.
- [ ] Rotate portrait ↔ landscape and return to portrait; confirm the layout remains usable.
- [ ] Close and relaunch the Home Screen app once.

**Pass criteria:** launch succeeds, no clipped header/navigation, no unexpected horizontal scrolling, and the app remains usable after relaunch.

## 2. Core interactions and responsive layout

- [ ] Search for a day title, clear the search, and confirm the mobile clear control appears only when appropriate.
- [ ] Open and close the filter/menu overlay; verify the filter state and menu state remain coherent.
- [ ] Expand and collapse day cards, including one with long notes, accommodation metadata and multiple POIs.
- [ ] Navigate through the calendar and progress strip.
- [ ] Open Tasks; toggle an open task and confirm the Open/Done counts update. Confirm cancelled tasks are not editable.
- [ ] Open Trip overview, Weather, News, Contacts, Transport and Links dialogs; close each using its close control and the platform back/escape gesture where available.
- [ ] Follow one map link and one external reference link; return to the app.

**Pass criteria:** every visible control is reachable and responds once; no content is clipped or overlapped at the tested orientation/size.

## 3. Offline and service-worker behavior

- [ ] While online, load the dashboard and printable guide fully; wait for the page to settle before going offline.
- [ ] Confirm the Noto Serif JP/KR fonts have loaded in the Seoul guide.
- [ ] Enable Airplane Mode, close the Home Screen app, and relaunch it.
- [ ] Confirm the dashboard and previously loaded guide still open; verify Japanese and Korean text is rendered rather than missing-glyph boxes.
- [ ] Toggle a task offline, close/reopen the app, and confirm its browser-local completion state persists.
- [ ] Reconnect to the network, reload once, close/reopen, and confirm the app updates without a mixed/stale asset set.

**Pass criteria:** previously precached HTML, CSS, JS and both CJK subsets remain available offline; local task state survives; a later online launch can receive the current build.

## 4. VoiceOver / screen-reader pass

- [ ] Enable VoiceOver and navigate the page by headings and controls.
- [ ] Confirm the trip title, countdown, clocks, day buttons and calendar dates have meaningful names.
- [ ] Open a dialog; confirm its title is announced and focus enters the dialog.
- [ ] Close the dialog; confirm focus returns to the opener.
- [ ] Toggle a task; confirm its checked state and the updated status counts are announced intelligibly.
- [ ] Trigger Weather refresh; confirm the polite status update is announced without stealing focus.
- [ ] Confirm icon-only mobile navigation controls have distinct accessible names.

**Pass criteria:** no critical control is unnamed or unreachable; dialog focus is understandable; state changes are announced without unexpected focus movement.

## 5. Live providers and fallback behavior

- [ ] While online, open Weather and refresh; compare the forecast detail with the inline day-card value.
- [ ] Confirm a provider error or loss of connectivity leaves a clear fallback/stale state rather than a blank or misleading live value.
- [ ] Open News; check the configured feed, empty state and provider-error state.
- [ ] Reconnect and confirm cached news refreshes without duplicate or unsafe links.

**Pass criteria:** live values are labelled as live, fallback values are not misrepresented as live, and provider failures do not break dashboard navigation.

## 6. Sign-off

| Gate | Result | Evidence / notes |
|---|---|---|
| Home Screen install and launch | Pending | |
| Responsive layout and core interactions | Pending | |
| Offline launch and asset cache | Pending | |
| Task state persistence | Pending | |
| VoiceOver | Pending | |
| Live Weather and News | Pending | |
| Content owner review | Pending | |
| Release approval | Pending | |

**Release blockers:** missing CJK glyphs, broken offline launch, horizontal overflow, clipped or unreachable controls, lost task state, misleading provider status, or unapproved/incorrect trip content.

Passing this checklist is necessary evidence for release review, not automatic publication approval.
