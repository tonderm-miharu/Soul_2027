# Soul 2027 — Master Trip Engine

Reusable trip-dashboard and A4-guide engine derived from the owner's Japan 2026 itinerary. Japan 2026 is the gold-standard product reference; Seoul 2027 is a non-Japan portability pilot, not the product's primary objective.

> **Current state:** the Master Trip Engine 1.0, canonical schema, migration adapter and staging renderers are implemented and covered by CI. The migrated Seoul candidate is **not yet approved for publication**. The existing docs output and legacy trip.json remain untouched by the new engine.

## Project continuation / current status

**For a new AI/chat session, start with [PROJECT_STATUS.md](PROJECT_STATUS.md).** It is the primary handoff checkpoint: verified state, latest CI baseline, guardrails and next concrete actions. Then read the implementation plan and dashboard parity audit linked there.

## Product objective

The primary deliverable is a reusable itinerary template. The Japan 2026 dashboard and 45-page editorial guide define the quality bar for information architecture, interactions, visual language, A4 output and offline/mobile behavior. Future trips should be created by supplying validated canonical trip data, not by editing renderer code or copying Japan-specific constants. Keep the pinned Japan reference and production data immutable.

## What is in this repository

| Path | Purpose |
|---|---|
| schema/master-trip.schema.json | Canonical Master Trip Schema 1.0 (JSON Schema Draft 2020-12). |
| schema/master-trip.example.json | Small, validated canonical example for tests and engine smoke builds. |
| engine/ | Version-pinned local engine: validator, normalized model, dashboard renderer, A4 guide renderer, local assets and browser tests. |
| tools/validate_master_trip.py | Structural and semantic validation of canonical trip data. |
| tools/migrate_legacy_trip.py | Read-only adapter from the legacy trip format to Master Schema 1.0. |
| tools/test_validate_master_trip.py | Semantic validator regression tests. |
| engine/tests/reference/japan2026/ | Immutable, pinned Japan 2026 HTML references used for comparison. |
| PROJECT_STATUS.md | Primary continuation checkpoint for new conversations/agents. |
| AGENTS.md | Instructions for coding agents to read and maintain the checkpoint. |
| docs/ENGINE_IMPLEMENTATION_PLAN.md | Approved architecture, release gates, decisions and detailed implementation history. |
| trip.json, build.py, JAK_ZACIT.md | Existing legacy workflow. Kept in place while the new engine is being validated. |

## Development setup

Requirements: Python 3.12 for the CI-equivalent workflow. Install the development dependencies:

~~~bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
~~~

Validate the canonical example:

~~~bash
python tools/validate_master_trip.py schema/master-trip.example.json
~~~

Build the canonical example into a local staging directory:

~~~bash
python -m engine.build --trip schema/master-trip.example.json --output .build/example
~~~

The staging output contains:
- itinerary.html — interactive dashboard,
- guide.html — editorial A4 guide,
- trip.canonical.json and build-model.json,
- manifest.webmanifest, service-worker.js and copied local assets,
- build-manifest.json with hashes and engine/schema versions.

The build does not publish to docs/. A failed build leaves the previous staging output in place.

## Preview the legacy Seoul data as a canonical candidate

The current root trip.json is a legacy-format sample itinerary. The source itself marks it as sample content and its sample hotel as fictional. Do not treat it as a confirmed personal itinerary or booking list.

Run the read-only migration and build:

~~~bash
python tools/migrate_legacy_trip.py trip.json \
  --output .build/seoul-2027.canonical.json \
  --report .build/seoul-2027-migration-report.json

python -m engine.build \
  --trip .build/seoul-2027.canonical.json \
  --output .build/seoul-2027-candidate
~~~

The adapter:
- does not modify trip.json,
- preserves source wording and provenance,
- does not infer confirmed bookings or exact transport departure/arrival times,
- reports unmapped top-level fields and migration caveats.

Review the migration report and generated dashboard/guide before considering any data migration final.

## Tests

Run the non-browser tests:

~~~bash
python -m unittest tools.test_validate_master_trip tools.test_migrate_legacy_trip engine.test_build engine.test_model engine.test_renderers -v
~~~

Run the Chromium integration suite:

~~~bash
BROWSER_ARTIFACT_DIR=.build/browser-artifacts python -m unittest engine.test_browser -v
~~~

The CI workflow .github/workflows/master-schema-validation.yml runs schema and semantic validation, the legacy migration candidate build, engine/renderer tests, Chromium interaction/responsive/print tests, and a real Noto Serif CJK source-font end-to-end test covering browser loading, PDF glyph embedding and offline service-worker retrieval. The workflow downloads the upstream TTC at a pinned commit and verifies its SHA-256; the source binary is not committed.

## Reference and release policy

- Japan 2026 HTML files under engine/tests/reference/japan2026/ are pinned comparison fixtures. Do not edit them to make a test pass.
- The canonical trip document is the single source for dashboard and guide rendering.
- Browser-local task completion and UI preferences must not mutate canonical trip data.
- The engine and its assets must remain local; no CDN dependency is allowed at runtime.
- Keep generated candidate outputs in staging until all release gates pass.
- Do not replace docs/, overwrite the legacy trip.json, or switch the published site without explicit review and approval.

## Final release gates

The reusable engine, canonical schema, migration adapter, responsive dashboard and A4 guide are implemented. Full validation [#49390997652](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390997652) and Pages deployment [#49390995133](https://github.com/tonderm-miharu/Soul_2027/actions/runs/49390995133) succeeded. The font-loaded Japan reference (45 A4 pages) and Seoul portability candidate (11 A4 pages) have been inspected.

The owner completed the physical iPhone checklist on 2026-12-14 and reported all checks passed except News, whose menu action was missing. The News entry and an explicit unconfigured-state dialog are now deployed; the installed PWA needs one owner recheck after receiving the updated service worker. Weather, offline launch, task persistence, responsive layout and print preview were owner-reported as passing. The published legacy Seoul trip has no News feed configured, so this UI fix does not claim live News headlines/provider verification.

Remaining gates:
1. Owner recheck of the News menu action/dialog in the updated iPhone PWA — [manual checklist](docs/DEVICE_RELEASE_CHECKLIST.md).
2. Owner approval of the actual trip content and explicit publication decision. Seoul remains sample data and is not approved for publication.

VoiceOver/screen-reader testing is out of scope by owner decision. Do not replace published `docs/` or overwrite legacy `trip.json` without explicit approval.

The live implementation status and decision history are maintained in docs/ENGINE_IMPLEMENTATION_PLAN.md.


## Release

Master Trip Engine 1.0 was approved by the owner and released on 2026-12-14. See [release notes](RELEASE_NOTES.md) and the [project status](PROJECT_STATUS.md).
