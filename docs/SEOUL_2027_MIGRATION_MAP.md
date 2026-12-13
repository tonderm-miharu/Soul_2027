# Seoul 2027 → Master Trip Schema 1.0 migration map

**Status:** Read-only migration design; no changes to \`trip.json\`.  
**Pilot fixture:** current \`trip.json\` on \`main\` at the time of this audit.  
**Observed size:** 4 chapters, 9 day records, 8 global tasks, 3 transport records, 2 contacts.  
**Purpose:** identify how the current Seoul-specific nested schema would map to the proposed normalized model. This is not an approved migration and does not change published output.

## 1. Current source shape

Top-level keys:
- \`title\`, \`short_name\`, \`subtitle\`, \`accent\`, \`id\`
- \`weather\`, \`clocks\`, \`highlights\`
- \`tasks\`, \`transport\`, \`contacts\`
- \`chapters\` (4)
- \`features\`, \`links\`

Day keys observed across the 9 records:
\`date\`, \`title\`, \`location\`, \`subtitle\`, \`tags\`, \`coords\`, \`schedule\`, \`tasks\`, \`notes\`, \`hotel\`, \`places\`, \`links\`.

Chapter keys: \`title\`, \`label\`, \`intro\`, \`days\`.

## 2. Proposed mapping

| Seoul current field | Master model destination | Migration treatment |
|---|---|---|
| \`id\`, \`title\`, \`short_name\`, \`subtitle\` | \`trip.id/title/short_title/subtitle\` | Direct mapping; retain current display copy. |
| \`accent\` | \`presentation.theme.accent\` | Theme token, not trip fact. |
| \`weather\` | \`weather.enabled\` | Boolean feature switch; do not confuse with weather observations/defaults. |
| \`clocks[]\` | \`presentation.clocks[]\` or \`trip.clocks[]\` | Retain labels and IANA zones; decide ownership in final schema. |
| \`highlights[]\` | \`guide.overview.highlights[]\` | Authored editorial list, not generated from day data. |
| \`chapters[]\` | \`phases[]\` plus \`guide.regions[]\` | Split itinerary grouping (phase) from authored chapter title/intro. |
| \`chapters[].days[]\` | top-level \`days[]\` | Flatten; assign stable IDs and phase/region references. Preserve original chapter/day order in provenance. |
| \`day.date\` | \`days[].date\` | ISO date; validate unique trip-day dates. |
| \`day.location\` | \`days[].location_id\` | Resolve to a stable location record; preserve display string as fallback. |
| \`day.coords\` | \`locations[].coordinates\` or explicit \`days[].weather_location_id\` | Do not assume day POI and weather coordinates are identical. |
| \`day.schedule[]\` | \`days[].timeline[]\` | Assign stable timeline IDs; preserve optional/missing \`type\`. |
| \`day.places[]\` | \`days[].stops[]\` referencing \`locations[]\` | Normalize name/URL/coordinates into location entities. |
| \`day.hotel\` string or object | \`accommodations[]\` + \`stays[]\` | Import adapter must accept both existing shapes. Never make an airport/flight label into a stay. |
| \`day.notes[]\` | \`days[].notes[]\` | Convert plain strings to typed note records; preserve exact text and provenance. |
| \`day.tags[]\` | extensible tag registry + \`days[].tag_ids[]\` | Preserve unknown tags; current validator registry is narrower than Japan's. |
| \`tasks[]\` global | \`tasks[]\` | Stable IDs already exist; normalize status/priority separately. |
| \`day.tasks[]\` | \`tasks[]\` plus day references, or day-local task records | Resolve ID collisions and decide whether nested tasks are canonical global tasks. |
| \`transport[]\` | \`transport_segments[]\` | Convert generic route/time/type/url to mode-specific transport record; preserve source text when details are incomplete. |
| \`contacts[]\` | \`contacts[]\` | Assign stable IDs; keep \`detail\` as note until structured fields are known. |
| \`features[]\` | \`guide.features[]\` | Authored editorial blocks; retain order and prose. |
| \`links[]\`, \`day.links[]\` | \`links[]\` with related entity references | Deduplicate by stable ID/URL only after checking intended grouping and labels. |

## 3. Important compatibility gaps

1. **Nested vs normalized days:** current build and validator consume nested chapters. Master model should flatten days but the migration adapter must preserve chapter order and region membership.
2. **Mixed hotel representation:** the example fixture uses both a hotel object and a hotel string. Normalize through one adapter and preserve all fields; do not require a one-off manual edit.
3. **Global and day-local tasks:** the fixture contains both. IDs must be globally unique and references must be explicit; do not silently duplicate a day task into the global task list.
4. **Tag vocabulary:** Seoul validator currently has a fixed tag tuple and does not accept all Japan tags (notably \`fest\`). Replace with an extensible registry with warning behavior for unknown tags.
5. **Transport sparsity:** current records are generic and may lack operator, booking state, local time zone and endpoint IDs. Keep unknown values unknown; do not infer them from route prose.
6. **Contact sparsity:** a contact's \`detail\` string is not equivalent to name/organization/role/phone/email. Preserve it as authored detail until reviewed.
7. **Editorial separation:** chapter intros, features and highlights belong to the guide model; they should not be synthesized from the daily itinerary.
8. **Theme vs trip facts:** accent color and clocks are presentation/configuration choices, not day content.

## 4. Migration validation plan

- Compare pre-migration and post-migration day counts, date order, chapter membership, timeline row counts, notes, tags, places, hotel display and all links.
- Compare both generated HTML outputs against the current Seoul published dashboard and guide at recorded viewports and A4 print settings.
- Verify every current task appears exactly once with the same ID, date, text and priority/status interpretation.
- Verify all three transport records and both contacts survive without invented fields.
- Verify mixed hotel string/object forms are both represented correctly.
- Verify current offline behavior and project-local engine pin remain intact.
- Produce a machine-readable before/after diff and human review checklist; do not accept count-only equality.

## 5. Explicit non-actions

- No changes to \`trip.json\`, templates, CSS, JavaScript, published HTML, service worker or GitHub Pages output were made by this mapping.
- No Master Engine implementation or data migration is authorized by this document.
