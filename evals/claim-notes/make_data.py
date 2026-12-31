#!/usr/bin/env python3
"""Write project/data/claims.csv for the Pebble & Co. Home export."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261231
N_CLAIMS = 5000
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "project" / "data" / "claims.csv"

ORDER = [
    "fire",
    "theft",
    "storm",
    "freeze",
    "escape_of_water",
    "impact",
    "glass",
    "accidental_damage",
]

PHRASES = {
    "fire": ["caught fire", "smoke damage", "flames"],
    "theft": ["stolen", "broke in", "burglary"],
    "storm": ["storm", "gale", "lightning"],
    "freeze": ["froze", "frozen"],
    "escape_of_water": ["burst pipe", "leak", "leaking"],
    "impact": ["crashed into", "vehicle hit", "fell onto"],
    "glass": ["smashed glass", "cracked pane"],
    "accidental_damage": ["knocked over", "dropped the", "spilled"],
}

RESERVES = {
    "fire": 16500,
    "theft": 2400,
    "storm": 5100,
    "freeze": 4600,
    "escape_of_water": 3800,
    "impact": 2900,
    "glass": 900,
    "accidental_damage": 1500,
}

ROOMS = [
    "kitchen",
    "loft",
    "back bedroom",
    "hall",
    "garage",
    "utility room",
    "front room",
    "landing",
]

# Texts that contain a phrase for this peril and no phrase for another peril.
MATCHED = {
    "fire": [
        "the toaster caught fire in the {room} and the wall is black",
        "smoke damage through the {room} after the oven was left on",
        "flames from the hob scorched the units in the {room}",
    ],
    "theft": [
        "a laptop was stolen from the {room} while we were out",
        "someone broke in and took tools from the {room}",
        "burglary overnight, the {room} door was forced",
    ],
    "storm": [
        "the storm lifted tiles and rain came into the {room}",
        "a gale pulled the fence down beside the {room}",
        "lightning struck the aerial and the {room} sockets are dead",
    ],
    "freeze": [
        "the pipes froze in the {room} and the floor is wet",
        "frozen pipes in the {room} split when the heating came back",
        "the outside tap froze and water is standing in the {room}",
    ],
    "escape_of_water": [
        "a burst pipe in the {room} has soaked the boards",
        "there is a leak under the sink in the {room}",
        "the radiator is leaking onto the carpet in the {room}",
    ],
    "impact": [
        "a car crashed into the wall by the {room}",
        "a vehicle hit the gate and the post landed by the {room}",
        "a branch fell onto the roof above the {room}",
    ],
    "glass": [
        "smashed glass in the {room} door, pieces on the floor",
        "a cracked pane in the {room}, the frame is still in place",
        "smashed glass in the {room} after a stone was thrown",
    ],
    "accidental_damage": [
        "I knocked over a shelf in the {room} and the plaster is dented",
        "I dropped the television in the {room} and the screen is ruined",
        "I spilled paint across the floor of the {room}",
    ],
}

# Same peril, none of the phrases in rules.json.
PLAIN = {
    "fire": [
        "the hob was left on and the units in the {room} are scorched black",
        "soot is over the ceiling of the {room} and the smell will not clear",
        "the tumble dryer in the {room} overheated and the cupboard is charred",
    ],
    "theft": [
        "we came home and the bikes were gone from the {room}",
        "the back door was open and the jewellery box in the {room} is empty",
        "tools and a mower were taken from the {room} during the day",
    ],
    "storm": [
        "tiles came off in the night and rain is through the {room} ceiling",
        "the fence panels are flat across the garden after the high wind",
        "rain was driven under the {room} door and the boards have lifted",
    ],
    "freeze": [
        "the supply pipe in the {room} split when the cold snap ended",
        "ice in the loft tank gave way and water is coming through the {room}",
        "the boiler feed went solid overnight and then let go above the {room}",
    ],
    "escape_of_water": [
        "water through the ceiling after the thaw, the {room} carpet is soaked",
        "a pipe joint in the {room} gave way overnight and the boards are wet",
        "the washing machine hose came off and the {room} floor is under water",
        "damp is spreading under the {room} floor from the pipe below",
    ],
    "impact": [
        "a delivery van reversed into the corner of the {room}",
        "a tree came down on the roof above the {room} in the night",
        "the garden wall was struck by a trailer and blocks are in the {room}",
    ],
    "glass": [
        "the pane in the {room} has a long crack and cold air is coming in",
        "the patio door pane in the {room} is in pieces on the step",
        "a football put a hole through the {room} pane",
    ],
    "accidental_damage": [
        "a ladder went through the ceiling of the {room} while we were decorating",
        "the iron was left face down on the {room} carpet and the pile is melted",
        "a tin of paint went over in the {room} and the boards are stained",
    ],
}

# Phrase from a peril that rules.json checks earlier, and none of this peril's phrases.
# fire is first in the order, so it has no earlier peril to collide with.
COLLISION = {
    "theft": [
        "the smoke damage alarm was sounding and when we got in the {room} had been cleared",
        "flames were reported next door and our {room} was emptied while we were outside",
    ],
    "storm": [
        "someone broke in during the night and the {room} pane is out, rain has come in",
        "after the burglary the {room} was left open and the carpet is soaked",
    ],
    "freeze": [
        "the gale tore the cover off the {room} tank and the pipe then split in the cold",
        "lightning took the heating out and by morning the {room} pipe had split",
    ],
    "escape_of_water": [
        "water through the ceiling after the thaw in the {room}, the pipes had frozen first",
        "the {room} is soaked because the pipe froze and then gave way",
    ],
    "impact": [
        "a car came through the fence in the storm and the {room} wall is stove in",
        "during the gale a trailer rolled and the {room} corner is stove in",
    ],
    "glass": [
        "the storm took the {room} pane out and the frame is empty",
        "in the gale a tile came off and the {room} pane is in pieces",
    ],
    "accidental_damage": [
        "I was clearing up after the leak and knocked the {room} shelf through the plaster",
        "while mopping a leak I dropped a toolbox on the {room} floor and the boards are split",
    ],
}


def keyword_code(text):
    lowered = text.lower()
    for code in ORDER:
        for phrase in PHRASES[code]:
            if phrase in lowered:
                return code
    return ""


def pick_text(rng, code):
    room = rng.choice(ROOMS)
    roll = rng.random()
    if code == "fire":
        bucket = MATCHED[code] if roll < 0.50 else PLAIN[code]
    elif roll < 0.30:
        bucket = MATCHED[code]
    elif roll < 0.70:
        bucket = PLAIN[code]
    else:
        bucket = COLLISION[code]
    return rng.choice(bucket).format(room=room)


def first_pass(rng, adjuster_code):
    if rng.random() < 0.88:
        return adjuster_code
    others = [code for code in ORDER if code != adjuster_code]
    return rng.choice(others)


def main():
    rng = random.Random(SEED)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    start = date(2026, 1, 1)
    span = (date(2026, 12, 30) - start).days

    rows = []
    for i in range(N_CLAIMS):
        adjuster = ORDER[i % len(ORDER)]
        text = pick_text(rng, adjuster)
        assigned = first_pass(rng, adjuster)
        received = start + timedelta(days=rng.randint(0, span))
        rows.append(
            {
                "claim_id": "PC-" + str(100000 + i),
                "received_on": received.isoformat(),
                "portal_text": text,
                "first_pass_code": assigned,
                "keyword_code": keyword_code(text),
                "adjuster_code": adjuster,
                "opening_reserve": RESERVES[assigned],
                "corrected_reserve": RESERVES[adjuster],
            }
        )

    rng.shuffle(rows)
    fieldnames = [
        "claim_id",
        "received_on",
        "portal_text",
        "first_pass_code",
        "keyword_code",
        "adjuster_code",
        "opening_reserve",
        "corrected_reserve",
    ]
    with OUT.open("w", newline="", encoding="utf8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
