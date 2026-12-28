"""Structural checks for the preliminary historical event table.

These checks do not verify historical accuracy; source review is still required.
"""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "data" / "processed" / "historical_events.csv"
SOURCES = ROOT / "data" / "processed" / "sources.csv"
ALLOWED = {"construction_start", "contract_award", "opened_to_traffic", "dedication", "route_completion", "designation"}
PRECISION = {"day", "month", "year", "approximate", "unknown"}

with EVENTS.open(encoding="utf-8-sig", newline="") as f:
    events = list(csv.DictReader(f))
with SOURCES.open(encoding="utf-8-sig", newline="") as f:
    source_ids = {row["source_id"] for row in csv.DictReader(f)}

errors = []
seen = set()
for line, row in enumerate(events, start=2):
    if row["event_id"] in seen:
        errors.append(f"Line {line}: duplicate event_id {row['event_id']}")
    seen.add(row["event_id"])
    if row["event_type"] not in ALLOWED:
        errors.append(f"Line {line}: invalid event_type {row['event_type']}")
    if row["date_precision"] not in PRECISION:
        errors.append(f"Line {line}: invalid date_precision {row['date_precision']}")
    if row["source_id"] not in source_ids:
        errors.append(f"Line {line}: source_id not found: {row['source_id']}")
    raw = row["event_date"]
    if raw:
        try:
            if len(raw) == 4:
                date(int(raw), 1, 1)
            elif len(raw) == 7:
                date.fromisoformat(raw + "-01")
            else:
                date.fromisoformat(raw)
        except ValueError:
            errors.append(f"Line {line}: invalid ISO date {raw}")

print(f"Checked {len(events)} event records and {len(source_ids)} sources.")
if errors:
    print("\\n".join(errors))
    raise SystemExit(1)
print("Structural checks passed. Historical verification is not implied.")
