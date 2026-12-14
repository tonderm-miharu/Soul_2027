# Master Trip Engine 1.0

**Release date:** 2026-12-14  
**Release status:** Owner-approved release candidate, published on GitHub Pages  
**Source repository:** https://github.com/tonderm-miharu/Soul_2027  
**Live application:** https://tonderm-miharu.github.io/Soul_2027/

## Release summary

Master Trip Engine 1.0 establishes the reusable, data-driven trip dashboard and A4 guide workflow, using the Japan 2026 itinerary as the validated UX and editorial gold standard.

The Seoul 2027 itinerary remains a portability/sample fixture. It is not represented as an owner-approved real-world trip publication.

## Included

- Canonical trip-data schema and semantic validation.
- Migration/portability path for new itineraries.
- Responsive dashboard with day navigation, tasks, accommodation, timeline, notes, map links, weather and optional news configuration.
- Offline-capable mobile/PWA behavior and task-state persistence.
- A4 guide/PDF output with CJK font loading and pagination checks.
- Generic region theming and provider-neutral weather behavior.
- Mobile navigation parity correction: category filters are hidden on mobile while desktop filters remain; News is available from the mobile menu and presents an explicit unconfigured state when no feed is supplied.

## Validation and owner acceptance

- Full automated validation: [GitHub Actions #49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) — passed.
- Published Pages deployment with the mobile navigation correction: [#49390995133](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390995133) — passed.
- Final project documentation deployment: [#49391719496](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49391719496) — passed.
- Owner completed the physical iPhone checklist, rechecked the News menu/dialog after deployment, and explicitly approved the project content on 2026-12-14.

## Scope and known boundaries

- Japan 2026 reference HTML/CSS and production trip data remain immutable.
- VoiceOver testing is out of scope by explicit owner decision.
- News is an optional integration. No feed is configured for the Seoul sample, so the UI explains the empty state rather than fabricating headlines.
- Provider-neutral map links and optional news configuration are intentional generic-engine behavior, not claims of pixel-identical Japan-specific implementation.

## Handoff

The project is released as **Master Trip Engine 1.0**. Future work should begin from the canonical schema and migration workflow, not by editing the pinned Japan reference. Treat feature additions as a new version scope; address only verified defects against this release.
