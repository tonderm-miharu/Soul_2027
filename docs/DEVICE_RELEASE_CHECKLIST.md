# Manual device and release verification

**Status:** Pending owner/device verification. VoiceOver/screen-reader testing is explicitly out of scope by owner decision (2026-12-14). This checklist covers the remaining work that CI cannot certify.

**Build under test:** validated application/test commit `6f2a90157582b0b02c03ae4622c1dd2c9e416c9e`; latest Pages deployment [#49384248986](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49384248986)  
**Automated evidence:** full validation [#49382210626](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49382210626) succeeded; latest Pages deployment [#49384248986](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49384248986) succeeded.  
**A4 artifact review:** font-loaded Japan reference (45 pages), Seoul guide (11 pages), canonical sample (4 pages); A4 geometry and embedded JP/KR subsets inspected. See [PROJECT_STATUS.md](../PROJECT_STATUS.md).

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

## 4. Live providers and fallback behavior

- [ ] While online, open Weather and refresh; compare the forecast detail with the inline day-card value.
- [ ] Confirm a provider error or loss of connectivity leaves a clear fallback/stale state rather than a blank or misleading live value.
- [ ] Open News; check the configured feed, empty state and provider-error state.
- [ ] Reconnect and confirm cached news refreshes without duplicate or unsafe links.

**Pass criteria:** live values are labelled as live, fallback values are not misrepresented as live, and provider failures do not break dashboard navigation.

## 5. Sign-off

| Gate | Result | Evidence / notes |
|---|---|---|
| Home Screen install and launch | Pending | |
| Responsive layout and core interactions | Pending | |
| Offline launch and asset cache | Pending | |
| Task state persistence | Pending | |
| Live Weather and News | Pending | |
| Content owner review | Pending | |
| Release approval | Pending | |

**Release blockers:** missing CJK glyphs, broken offline launch, horizontal overflow, clipped or unreachable controls, lost task state, misleading provider status, or unapproved/incorrect trip content.

Passing this checklist is necessary evidence for release review, not automatic publication approval.


## Final owner run — shortest practical sequence

This is the only remaining hands-on verification. Use the deployed app on the iPhone in Safari:

1. Open the deployed site in Safari, add it to the Home Screen, launch the icon, rotate once and confirm the header/content are not clipped.
2. Open a day, Tasks and one secondary dialog; search and clear search; confirm the controls work and the task state persists after closing/reopening.
3. Load the guide while online, switch to Airplane Mode, close/reopen the Home Screen app and confirm the dashboard/guide still load. Reconnect and reopen once to exercise the update path.
4. Open Weather and News while online; confirm their live/empty/fallback states are understandable. Open the guide's print preview and confirm it is readable.
5. Record device model, iOS/Safari version, date and any failures in the sign-off table below. Do not include personal data or credentials.

If all checks pass, the implementation is ready for the owner's final content/release decision. This checklist does not authorize publication by itself.
