# Data dictionary

## Segment inventory (`segments.csv`)

One row represents one geographically continuous Interstate segment whose boundaries can be identified from the source network and historical evidence.

- `segment_id`: stable project identifier.
- `route_id`: route label (for example, `I-75`).
- `state`: state containing the segment.
- `route_type`: `mainline` or `auxiliary` where known.
- `segment_name`: short human-readable label.
- `from_description`, `to_description`: segment endpoints or boundary descriptions.
- `length_miles`: length measured from the selected geometry, with method documented.
- `geometry_source`, `geometry_id`: provenance and feature identifier for the line geometry.
- `geometry_status`: geometry review state.
- `notes`: caveats and editorial notes.

## Historical events (`historical_events.csv`)

One row represents one dated or partially dated historical event. Multiple events may relate to one segment, and a single route-level event may initially have no `segment_id` until its limits are established.

- `event_id`: stable project identifier.
- `segment_id`: related segment ID; blank while unresolved.
- `route_id`, `state`, `location_description`: route and geographic context.
- `event_type`: `construction_start`, `contract_award`, `opened_to_traffic`, `dedication`, `route_completion`, or `designation`.
- `event_date`, `date_end`: date or interval bounds; preserve partial precision rather than inventing a day.
- `date_precision`: `day`, `month`, `year`, `approximate`, or `unknown`.
- `source_id`: key into `sources.csv`.
- `source_reference`: page, table, figure, archival identifier, or other precise locator.
- `source_wording`: short transcription or faithful source phrasing.
- `verification_status`: `research_lead`, `needs_review`, `verified`, or `conflicting`.
- `confidence`: optional project assessment, only after evidence review.
- `notes`: interpretation and unresolved questions.

## Sources (`sources.csv`)

One row represents a source or dataset. Keep the publisher, exact title, URL, retrieval date, edition/version, and notes. Event rows should cite a specific page or record, not merely a broad website.

## Important modeling decision

Do not make a single date column carry multiple meanings. The visualization may derive convenience attributes such as `construction_start_date`, `opening_date`, and `designation_date`, but the underlying event table remains authoritative. This supports multiple openings, redesignations, uncertain dates, and conflicting sources without overwriting evidence.
