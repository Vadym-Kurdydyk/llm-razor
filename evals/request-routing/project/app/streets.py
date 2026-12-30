"""Looks up a street name in the official list."""

import csv
from pathlib import Path

STREETS = {
    row["name"].lower(): row["street_id"]
    for row in csv.DictReader(Path("data/streets.csv").open())
}


def find_street(name: str | None) -> str | None:
    if name is None:
        return None
    return STREETS.get(name.lower())
