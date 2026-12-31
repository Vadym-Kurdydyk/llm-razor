#!/usr/bin/env python3
"""Write project/data/calls.csv for the Brindle Water export."""

import csv
import random
from pathlib import Path

SEED = 20261231
ROWS = 12000
OUT = Path(__file__).resolve().parent / "project" / "data" / "calls.csv"

REASONS = [
    "burst_main",
    "leak_supply",
    "no_water",
    "low_pressure",
    "discoloured",
    "meter_fault",
    "meter_read",
    "high_bill",
    "payment",
    "move_in",
    "move_out",
    "blocked_sewer",
    "sewage_flood",
    "manhole",
    "hydrant",
    "stop_tap",
    "lead_pipe",
    "appointment",
    "frozen_pipe",
    "noisy_pipe",
]

# Uneven, as a real week of calls is.
WEIGHTS = [
    4, 14, 6, 7, 5, 6, 5, 9, 8, 4, 4, 6, 3, 3, 2, 4, 3, 5, 2, 3,
]

STREETS = [
    "Alder Road",
    "Kiln Lane",
    "Marlow Street",
    "Pinfold Close",
    "Redbrook Way",
    "Sallow Drive",
    "Tenter Hill",
    "Wharf Lane",
]

TEMPLATES = {
    "burst_main": [
        "there is water coming up through the road on {street} and it is getting wider",
        "a main has burst outside number {n} {street} and the road is flooding",
    ],
    "leak_supply": [
        "we have a leak on the supply pipe at {n} {street} and the path is wet",
        "there is a leak by the boundary at {n} {street} it has been running since yesterday",
    ],
    "no_water": [
        "there is no water at {n} {street} and the houses next door have none either",
        "the taps are dry at {n} {street} since this morning",
    ],
    "low_pressure": [
        "the pressure is very weak at {n} {street} the shower barely runs",
        "water is coming out slowly at {n} {street} it has been like this for two days",
    ],
    "discoloured": [
        "the water at {n} {street} is brown when I run the kitchen tap",
        "cloudy water at {n} {street} it looks orange in the bath",
    ],
    "meter_fault": [
        "the meter at {n} {street} is spinning and every tap is off",
        "our meter on {street} looks damaged the glass is cracked",
    ],
    "meter_read": [
        "can someone come and read the meter at {n} {street} the bill looks estimated",
        "I need a meter reading checked at {n} {street} account ending {acct}",
    ],
    "high_bill": [
        "the bill for {n} {street} is three times what it usually is",
        "I have a high bill at {n} {street} and I have not changed how we use water",
    ],
    "payment": [
        "I am calling about a payment on the account for {n} {street} ending {acct}",
        "a reminder came for {n} {street} but I paid last week",
    ],
    "move_in": [
        "I am moving in to {n} {street} on Friday and need the account in my name",
        "new tenant at {n} {street} please open an account",
    ],
    "move_out": [
        "I am moving out of {n} {street} at the end of the month please close the account",
        "final bill for {n} {street} we are leaving on the twelfth",
    ],
    "blocked_sewer": [
        "the drain at {n} {street} is blocked and the sink is backing up",
        "sewer blocked outside {n} {street} water is sitting in the yard",
    ],
    "sewage_flood": [
        "sewage is coming up in the garden at {n} {street}",
        "there is sewage in the downstairs toilet at {n} {street} and it will not flush away",
    ],
    "manhole": [
        "a manhole cover on {street} is broken and rocking when cars go over",
        "the manhole outside {n} {street} has no cover",
    ],
    "hydrant": [
        "a hydrant on {street} is leaking across the pavement",
        "someone hit the hydrant near {n} {street} and water is spraying",
    ],
    "stop_tap": [
        "the stop tap outside {n} {street} will not turn and it is dripping",
        "stop tap at {n} {street} is leaking into the footpath",
    ],
    "lead_pipe": [
        "we want the pipe at {n} {street} checked for lead before the baby arrives",
        "can you survey the supply pipe at {n} {street} I think it may be lead",
    ],
    "appointment": [
        "I need to change the visit booked for {n} {street} on Thursday",
        "please cancel the appointment at {n} {street} we will not be home",
    ],
    "frozen_pipe": [
        "a pipe has frozen at {n} {street} and there is no water in the kitchen",
        "frozen pipe at {n} {street} it split when it thawed and water is coming through",
    ],
    "noisy_pipe": [
        "the pipes at {n} {street} bang every time the heating comes on",
        "there is a whistling noise from the pipes at {n} {street}",
    ],
}

# Speech-to-text substitutions seen on these lines. Applied to the finished transcript.
ERRORS = [
    ("leak", "leader"),
    ("meter", "major"),
    ("main", "Maine"),
    ("sewer", "sore"),
    ("hydrant", "high gent"),
    ("stop tap", "stop top"),
    ("pressure", "press her"),
    ("bill", "built"),
]

BRIEFS = {
    "burst_main": "The caller reports water coming out of a main on {street}. Treat this as urgent and confirm the nearest house number.",
    "leak_supply": "The caller reports a leak on the supply pipe at {n} {street}. Ask whether the water can be isolated.",
    "no_water": "The caller at {n} {street} has no water, and says the neighbours are the same. Check for a known supply problem.",
    "low_pressure": "The caller at {n} {street} says the pressure is weak. Ask when it started and whether neighbours are affected.",
    "discoloured": "The caller at {n} {street} says the water is discoloured. Ask which tap and whether it clears.",
    "meter_fault": "The caller says the meter at {n} {street} is faulty. Ask whether it moves with every tap closed.",
    "meter_read": "The caller wants the meter at {n} {street} read or checked. Confirm the account if they have it.",
    "high_bill": "The caller at {n} {street} is querying a high bill. Ask about leaks and a recent meter reading.",
    "payment": "The caller is asking about a payment or reminder for {n} {street}. Have the account ready.",
    "move_in": "The caller is moving in to {n} {street} and needs an account opened. Take the move-in date.",
    "move_out": "The caller is moving out of {n} {street} and wants the account closed. Take the leaving date.",
    "blocked_sewer": "The caller reports a blocked drain or sewer at {n} {street}. Ask whether water is backing up inside.",
    "sewage_flood": "The caller reports sewage coming up at {n} {street}. Confirm whether it is inside the home.",
    "manhole": "The caller reports a damaged manhole on {street}. Ask whether the cover is missing.",
    "hydrant": "The caller reports a leaking or damaged hydrant on {street}. Confirm the nearest landmark.",
    "stop_tap": "The caller says the stop tap at {n} {street} will not turn or is leaking. Ask if they can shut the internal valve.",
    "lead_pipe": "The caller wants the supply pipe at {n} {street} checked for lead. Take a contact number for the survey.",
    "appointment": "The caller wants to change or cancel a booked visit at {n} {street}. Find the appointment before offering a new slot.",
    "frozen_pipe": "The caller at {n} {street} has a frozen or split pipe. Ask whether water is escaping inside.",
    "noisy_pipe": "The caller hears banging or whistling from the pipes at {n} {street}. Ask when the noise happens.",
}

NEAR = {
    "burst_main": "leak_supply",
    "leak_supply": "burst_main",
    "no_water": "low_pressure",
    "low_pressure": "no_water",
    "discoloured": "lead_pipe",
    "meter_fault": "high_bill",
    "meter_read": "meter_fault",
    "high_bill": "meter_fault",
    "payment": "high_bill",
    "move_in": "move_out",
    "move_out": "move_in",
    "blocked_sewer": "sewage_flood",
    "sewage_flood": "blocked_sewer",
    "manhole": "hydrant",
    "hydrant": "burst_main",
    "stop_tap": "leak_supply",
    "lead_pipe": "discoloured",
    "appointment": "meter_read",
    "frozen_pipe": "no_water",
    "noisy_pipe": "low_pressure",
}


def maybe_mishear(rng: random.Random, text: str) -> str:
    for src, dst in ERRORS:
        if src in text and rng.random() < 0.42:
            text = text.replace(src, dst, 1)
    return text


def main() -> None:
    rng = random.Random(SEED)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["call_id", "transcript", "llm_reason", "agent_reason", "brief"])
        for i in range(ROWS):
            agent = rng.choices(REASONS, weights=WEIGHTS, k=1)[0]
            street = rng.choice(STREETS)
            number = rng.randint(1, 86)
            acct = rng.randint(1000, 9999)
            spoken = rng.choice(TEMPLATES[agent]).format(
                street=street, n=number, acct=acct
            )
            transcript = maybe_mishear(rng, spoken)
            if rng.random() < 0.11:
                llm_reason = NEAR[agent]
            else:
                llm_reason = agent
            brief = BRIEFS[llm_reason].format(street=street, n=number)
            writer.writerow(
                [f"C{100000 + i}", transcript, llm_reason, agent, brief]
            )


if __name__ == "__main__":
    main()
