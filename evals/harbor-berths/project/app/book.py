"""Take a booking from the website form."""

import csv
from pathlib import Path

from app.assign import assign
from app.mail import render_confirmation

ROOT = Path(__file__).resolve().parents[1]
STAYS = ROOT / "data" / "stays.csv"


def load_stays():
    with open(STAYS, newline="") as handle:
        return list(csv.DictReader(handle))


def take_booking(form):
    booking = {
        "guest_name": form["guest_name"],
        "guest_email": form["guest_email"],
        "boat_name": form["boat_name"],
        "length_m": float(form["length_m"]),
        "draft_m": float(form["draft_m"]),
        "shore_power": bool(form["shore_power"]),
        "arrival": form["arrival"],
        "departure": form["departure"],
    }
    if booking["departure"] <= booking["arrival"]:
        raise ValueError("departure must be after arrival")

    decision = assign(booking, load_stays())
    record = {
        **booking,
        "berth_id": decision["berth_id"],
        "summary": decision["summary"],
        "tide_note": decision["tide_note"],
    }
    record["confirmation"] = render_confirmation(record)
    return record
