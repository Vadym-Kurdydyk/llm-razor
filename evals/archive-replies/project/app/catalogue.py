"""Load the catalogue used by the reading-room desk."""

import csv
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parents[1] / "data" / "catalogue.csv"

REQUIRED = (
    "id",
    "title",
    "year",
    "subject",
    "access_class",
    "open_year",
    "note",
)


def load_catalogue() -> list[dict]:
    with CATALOGUE.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("catalogue is empty")
    missing = [name for name in REQUIRED if name not in rows[0]]
    if missing:
        raise ValueError("catalogue is missing columns: " + ", ".join(missing))
    return rows


def by_id(rows: list[dict]) -> dict[str, dict]:
    return {row["id"]: row for row in rows}


def subjects(rows: list[dict]) -> list[str]:
    seen = []
    for row in rows:
        if row["subject"] not in seen:
            seen.append(row["subject"])
    return seen
