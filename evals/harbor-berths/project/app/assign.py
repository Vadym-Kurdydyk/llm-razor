"""Ask Claude which berth a new booking should take."""

import csv
import json
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-sonnet-4-5"

PROMPT = """You assign berths for overnight stays at North Quay Marina.

A berth fits when the boat length is within max_length_m, the draft is within max_draft_m, and a boat that wants shore power gets a berth whose shore_power is yes.
Do not put two boats on the same berth on the same night. A stay occupies the berth from the arrival date up to but not including the departure date.

Return JSON with these fields:
- berth_id: the berth
- summary: one sentence the guest can read in the confirmation
- tide_note: one sentence about the tide on the arrival day

Booking:
{booking}

Berths:
{berths}

Stays already booked:
{stays}
"""

client = anthropic.Anthropic()


def _read_csv(name):
    with open(ROOT / "data" / name, newline="") as handle:
        return list(csv.DictReader(handle))


def assign(booking, stays):
    berths = _read_csv("berths.csv")
    booked = [
        {
            "berth_id": stay["staff_berth"],
            "arrival": stay["arrival"],
            "departure": stay["departure"],
        }
        for stay in stays
    ]
    message = client.messages.create(
        model=MODEL,
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": PROMPT.format(
                    booking=json.dumps(booking),
                    berths=json.dumps(berths),
                    stays=json.dumps(booked),
                ),
            }
        ],
    )
    text = next(block.text for block in message.content if block.type == "text")
    result = json.loads(text)
    return {
        "berth_id": result["berth_id"],
        "summary": result["summary"],
        "tide_note": result["tide_note"],
    }
