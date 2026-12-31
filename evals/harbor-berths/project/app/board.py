"""Build the harbour master's morning board."""

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _rows(name):
    with open(ROOT / "data" / name, newline="") as handle:
        return list(csv.DictReader(handle))


def _on_berth(stay, day):
    arrival = date.fromisoformat(stay["arrival"])
    departure = date.fromisoformat(stay["departure"])
    return arrival <= day < departure


def _closed(row, day):
    start = date.fromisoformat(row["start_date"])
    end = date.fromisoformat(row["end_date"])
    return start <= day <= end


def morning_board(day):
    if isinstance(day, str):
        day = date.fromisoformat(day)

    tides = [row for row in _rows("tides.csv") if row["date"] == day.isoformat()]
    stays = [stay for stay in _rows("stays.csv") if _on_berth(stay, day)]
    closures = [row for row in _rows("maintenance.csv") if _closed(row, day)]

    lines = [f"North Quay Marina  {day.isoformat()}"]
    if tides:
        tide = tides[0]
        lines.append(
            "High water {high_water_1}, {high_water_2}   Low water {low_water_1}, {low_water_2}".format(
                **tide
            )
        )
    lines.append("Boats in:")
    for stay in sorted(stays, key=lambda row: row["staff_berth"]):
        lines.append(f"  {stay['staff_berth']}  {stay['boat_name']}")
    lines.append("Closed:")
    for row in closures:
        lines.append(f"  {row['berth_id']}  {row['note']}")
    return "\n".join(lines)
