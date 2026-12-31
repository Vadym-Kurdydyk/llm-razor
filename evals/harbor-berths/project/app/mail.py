"""Render the guest confirmation."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "confirm.txt"


def render_confirmation(record):
    template = TEMPLATE.read_text()
    power = "yes" if record["shore_power"] in (True, "yes") else "no"
    return template.format(
        guest_name=record["guest_name"],
        boat_name=record["boat_name"],
        berth_id=record["berth_id"],
        arrival=record["arrival"],
        departure=record["departure"],
        shore_power=power,
    )


def confirmation_for_office(record):
    """The office copy is the same mail the guest receives."""
    return render_confirmation(record)
