"""Berth rules written for the booking form."""

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_berths():
    with open(ROOT / "data" / "berths.csv", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["max_length_m"] = float(row["max_length_m"])
        row["max_draft_m"] = float(row["max_draft_m"])
        row["shore_power"] = row["shore_power"] == "yes"
    return rows


def _day(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def overlaps(arrival, departure, other_arrival, other_departure):
    return _day(arrival) < _day(other_departure) and _day(other_arrival) < _day(departure)


def fits(berth, booking):
    if float(booking["length_m"]) > berth["max_length_m"]:
        return False
    if float(booking["draft_m"]) > berth["max_draft_m"]:
        return False
    wants_power = booking["shore_power"] in (True, "yes", "true", "True")
    if wants_power and not berth["shore_power"]:
        return False
    return True


def pick_berth(booking, occupied, berths=None):
    """Return the first berth in the list that fits and is free for these nights."""
    if berths is None:
        berths = load_berths()
    for berth in berths:
        if not fits(berth, booking):
            continue
        taken = False
        for stay in occupied:
            if stay["berth_id"] != berth["berth_id"]:
                continue
            if overlaps(
                booking["arrival"],
                booking["departure"],
                stay["arrival"],
                stay["departure"],
            ):
                taken = True
                break
        if not taken:
            return berth["berth_id"]
    return None
