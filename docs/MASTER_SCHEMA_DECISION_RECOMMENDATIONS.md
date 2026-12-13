# Master Schema 1.0 — decision recommendations for review

**Status:** Consolidated decision record; defaults are incorporated into `docs/MASTER_SCHEMA_PROPOSAL.md` as the Master Schema 1.0 design candidate.  
**Basis:** Japan 2026 source audit and Seoul 2027 pilot migration map.

| Open decision | Recommended default | Why this best fits both references |
|---|---|---|
| Geographic entity model | One shared \`locations[]\` collection referenced by POIs, day locations, accommodation addresses, transport endpoints and weather locations; entities retain typed relationships. | Avoids duplicate coordinates/names for the same place while keeping accommodation and transport as separate domain entities. |
| Global vs day-local tasks | One canonical \`tasks[]\` collection. Every task has a stable ID and optional day/phase references; days reference task IDs. Import nested day tasks as tasks with a day reference. | Japan already has global tasks and day-keyed task blocks; Seoul has both global and nested tasks. A single identity prevents duplicate task state. |
| Editorial modules | All editorial modules optional; a minimal guide can render without feature articles, hotel spotlights or culture boxes. Cover, day chapters and practical references can be configured as required per project. | Japan has four feature articles and six spotlights; future trips may not. Avoid imposing Japan-specific content modules. |
| TOC page numbers | Keep manually reviewed page references in v1.0; do not auto-calculate until a deterministic PDF pagination pipeline exists. | The current guide has static page references and no observed pagination extraction. Incorrect auto-generated page numbers are worse than an explicit review step. |
| Task completion persistence | Keep user progress in a separate browser-local state store keyed by trip ID + task ID; never write completion state back into canonical \`trip.json\`. | Preserves source data, avoids accidental commits and keeps offline completion possible. Provide explicit export/import only if cross-device sync is later required. |
| Transport date/time | Store each departure/arrival as local date-time plus IANA timezone. Preserve original display text and offset when known. Overnight and cross-zone legs have distinct departure and arrival dates/timezones. | Japan flight table crosses dates and timezones; a single \`date\` + free-text \`time\` is insufficient. |
| Accommodation model | Separate \`accommodations[]\` (property), \`stays[]\` (booking/date range), and day-level display label. Allow transit labels without a stay. | Japan's airport/flight days have hotel display text but no booking metadata; Seoul uses both hotel strings and objects. |
| Monetary values | Canonical numeric amount + ISO currency + explicit basis (per night/total/person/unknown), plus optional display override and legacy text during migration. | Prevents parsing ambiguous display strings and double-counting stay totals. |
| Tag registry | Project-defined extensible tag registry. Unknown tags warn and remain in data; renderer can display generic fallback. | Japan includes \`fest\`; Seoul's current fixed validator omits it. |
| Unknown legacy fields | Preserve in a namespaced \`provenance.legacy_fields\` migration payload until reviewed; do not expose to renderers by default. | Prevents silent data loss without allowing arbitrary source data to alter design. |
| Region vs editorial chapter | Keep \`phases[]\` for operational day grouping and \`guide.regions[]\` for chapter title/intro/order/callouts. They may reference each other but are not the same object. | Japan's dashboard phases and guide regional chapters serve different purposes; Seoul's chapter currently combines both. |
| Weather location | Explicit \`weather_location_id\` per day or phase, with seasonal defaults and optional live provider. Never infer it from the first POI. | Japan currently derives coordinates from first POI; this is fragile when POI order changes or no POI exists. |

## Suggested v1.0 contract boundaries

- **Canonical facts:** trip dates, phases, days, timeline, stops, stays, tasks, contacts, transport, links, weather configuration.
- **Presentation configuration:** theme tokens, fonts/assets, clocks, visible filters, icon/tag registry.
- **Editorial content:** cover copy, highlights, feature articles, region intros, quotes, hotel spotlights, practical advice, reference prose.
- **Local user state:** task completion, collapsed cards, filters and last-selected view; not part of the trip source.
- **Migration provenance:** source commit/hash, source file, constant/section, locator, original field values, warnings and approved transformations.

## Approval gate

The user should review these defaults together with \`MASTER_SCHEMA_PROPOSAL.md\` and \`SEOUL_2027_MIGRATION_MAP.md\`. Any changes should be recorded as explicit decisions. Only after approval should the schema be frozen and the engine/migration implementation begin.


## Consolidated disposition

The table above records the rationale behind the defaults. The normative decisions are now consolidated in `docs/MASTER_SCHEMA_PROPOSAL.md`, section 13, which supersedes the earlier wording that described each item as still open.

The remaining gate is a single explicit approval of that consolidated Master Schema 1.0 design candidate. The detailed Japan content-difference and unused-map-link investigations, and the `ROZVRH.xlsx` workbook, are outside this design approval scope as recorded in section 44 of `ENGINE_AUDIT_JAPAN_2026.md`.
