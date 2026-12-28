# U.S. Interstate Highway History

A historical geospatial research and visualization project documenting the development of the U.S. Interstate Highway System, beginning with a Georgia pilot and expanding nationwide.

## Project approach

Georgia is the pilot state. The repository will ultimately contain the nationwide project; state-by-state work will use the same data model and research standards.

The project aims to map individual Interstate road segments and show their historical milestones on a timeline. Construction start, opening to traffic, and Interstate designation are recorded as separate events.

## Current status

**Initial research scaffold.** The Georgia event table contains preliminary research leads, not a verified segment inventory. No event should be treated as a confirmed map date until its source, page or record, date precision, and geographic limits have been checked.

## Data model

The project uses two linked tables rather than relying only on date columns in a single segment table:

- `data/processed/segments.csv`: one row per mapped road segment, with its route, state, endpoints, length, and geometry reference.
- `data/processed/historical_events.csv`: one row per historical event associated with a route or segment. This supports multiple milestones, multiple sources, uncertain dates, and conflicting evidence.
- `data/processed/sources.csv`: source register and provenance.

The map can derive fields such as `construction_start_date`, `opening_date`, and `designation_date` from the event table for display. Keeping events separately preserves the original evidence and avoids forcing every segment to have one known date for every milestone.

Dates use ISO format where possible. If only a year is supported, use `YYYY` and set `date_precision=year`. Unknown dates remain blank. Preserve source wording and distinguish contract award, physical construction start, opening, dedication, route completion, and designation.

## Geographic data

Start with FHWA's National Highway Planning Network (NHPN), distributed through the National Transportation Library. The cited edition is older, so document its vintage and compare with current state GIS data before publication.

- Dataset landing page: https://rosap.ntl.bts.gov/view/dot/54952
- ZIP 1: https://rosap.ntl.bts.gov/view/dot/54952/dot_54952_DS6.zip
- ZIP 2: https://rosap.ntl.bts.gov/view/dot/54952/dot_54952_DS7.zip

## Historical sources to obtain and inspect

- FHWA PR-511 reconstructed historical records and segment-opening research data (NBER archive): https://www.nber.org/research/data/transportation-economics-21st-century-highway-data
- Georgia DOT historic highway maps: https://www.dot.ga.gov/DriveSmart/MapsData/Pages/HistoricalMaps.aspx
- Georgia Archives: https://www.georgiaarchives.org/
- U.S. Department of Transportation FOIA information: https://www.transportation.gov/foia

The exact PR-511 downloadable file URLs and report citations must be captured from the source pages when materials are obtained. Do not infer filenames or page references.

## Research and validation standards

- Keep source URL, title, publisher, page/table/figure reference, retrieval date, and notes for every source observation.
- Distinguish `construction_start`, `contract_award`, `opened_to_traffic`, `dedication`, `route_completion`, and `designation`.
- Record date precision (day, month, year, approximate) and never manufacture exact dates from year-only evidence.
- Keep conflicting claims as separate observations until reconciled.
- Do not infer an opening date from a map edition alone; a map can corroborate that a route existed by its publication date.
- Validate mapped segment lengths against FHWA/HPMS or state DOT mileage where possible.
- Do not publish scanned copyrighted maps or large raw datasets unless reuse terms permit it; link to source documents and document licensing.

## Planned milestones

1. Inspect NHPN schema and extract Georgia Interstate route geometry.
2. Obtain and inspect PR-511 data, its data dictionary, and source scans.
3. Reconcile Georgia milestones against GDOT reports, maps, and archival records.
4. Build a segment-level geographic dataset with event dates and provenance.
5. Create an interactive map with a year slider, route filters, and event-type styling.
6. Validate the Georgia workflow, then expand the same data model to all states.
7. Add nationwide summaries such as annual mileage opened and route completion timelines.

## Local setup

Python 3.11+ is recommended for the geospatial stack.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

The initial scaffold does not claim to contain a complete Georgia segment geometry or fully verified event history.
