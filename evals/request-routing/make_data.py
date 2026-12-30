"""Generates the invented data for this case. Run from this folder: python3 make_data.py"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)
OUT = Path(__file__).parent / "project" / "data"

NAMES = """Alder Ash Baker Beacon Birch Bridge Canal Castle Cedar Chapel Church Clay Cooper Cross Dock
Elm Fairview Ferry Field Forge Garden Glebe Grange Green Hazel High Hill Holly King Lark Laurel Lime
Maple Market Meadow Mill Moor North Oak Orchard Park Pine Poplar Priory Quarry Queen Rowan School
Spring Station Tanner Temple Victoria Water Well West Willow Windmill""".split()
KINDS = ["Road", "Street", "Lane", "Avenue"]
STREETS = sorted({f"{n} {k}" for n in NAMES for k in random.sample(KINDS, 2)})
SHORT = {"Road": "rd", "Street": "st", "Lane": "ln", "Avenue": "ave"}

# (weight, problems). Some problems are ambiguous on purpose.
PROBLEMS = {
    "roads": (24, ["huge pothole", "pavement slab sticking up, my mum tripped", "stop sign knocked over",
        "road markings worn away at the crossing", "hole in the road getting bigger every week",
        "kerb broken by a lorry", "tarmac crumbling near the bus stop", "sign pointing the wrong way",
        "road surface sunk after the pipe work", "car damaged by the state of the road"]),
    "waste": (26, ["bins not collected again", "recycling missed for two weeks", "someone dumped a sofa",
        "public bin overflowing", "fly tipping behind the garages", "bags ripped open and rubbish everywhere",
        "green bin was skipped", "old fridge left on the grass", "glass all over by the bottle bank",
        "garden waste never picked up"]),
    "lighting": (15, ["street light out", "lamp flickering all night", "three lights in a row not working",
        "light stays on all day", "lamp post leaning over the path", "very dark by the bus stop, bulb gone",
        "lamp post cover missing and wires showing", "lit sign at the crossing is dead"]),
    "parks": (12, ["branch hanging over the path", "swing broken in the playground", "grass not cut for months",
        "tree roots lifting the pavement", "bench smashed", "tree down across the path",
        "nettles taking over the playground", "gate to the park stuck shut"]),
    "water": (12, ["water coming up through the road", "drain blocked and it floods when it rains",
        "sewage smell from the drain", "leak running down the hill for days", "manhole cover missing",
        "drain cover rattles and water pools", "flooded underpass", "burst pipe"]),
    "noise": (8, ["music until 3am every weekend", "building work starting at 5am", "car alarm going for hours",
        "pub garden very loud", "generator humming all night", "dogs barking all day next door"]),
    "animals": (1, ["dead fox by the road", "injured swan", "stray dog running in traffic", "dead badger"]),
    "scooters": (2, ["rental scooters blocking the pavement", "pile of hire bikes outside my door",
        "scooter dumped in the flower bed", "rental bike left across the ramp"]),
}
CONFUSED = {"roads": ["water", "parks"], "waste": ["parks", "roads"], "lighting": ["roads"],
    "parks": ["roads", "waste"], "water": ["roads"], "noise": ["animals"], "animals": ["roads", "waste"],
    "scooters": ["roads", "waste"]}
OPEN = ["", "", "", "hi, ", "Hello ", "Again: ", "pls help. ", "Third time reporting this. ", "Not sure who to tell but "]
CLOSE = ["", "", "", " thanks", " please fix", " it's been like this since last week", " kids walk past here every day",
    " I have photos if you need them", " why do we pay council tax", " someone will get hurt"]


def place(street: str) -> str:
    name, kind = street.rsplit(" ", 1)
    form = random.choices([street, street.lower(), f"{name} {SHORT[kind]}", name], [50, 20, 20, 10])[0]
    return random.choice([" on {}", " in {}", ", {}", " near the shops on {}", " outside {} {}", " corner of {}"]).replace(
        "{} {}", f"{random.randint(1, 180)} {form}").replace("{}", form)


def typo(text: str) -> str:
    if random.random() > 0.18 or len(text) < 12:
        return text
    i = random.randrange(3, len(text) - 3)
    return text[:i] + random.choice([text[i + 1] + text[i], "", text[i] * 2]) + text[i + (2 if random.random() < 0.3 else 1):]


rows = []
for i in range(3000):
    day = date(2025, 12, 1) + timedelta(days=random.randrange(365))
    depts = [d for d in PROBLEMS if d != "scooters" or day >= date(2026, 10, 1)]
    dept = random.choices(depts, [PROBLEMS[d][0] * (3 if d == "scooters" else 1) for d in depts])[0]
    problem = random.choice(PROBLEMS[dept][1])
    if random.random() < 0.05:  # two problems in one report
        other = random.choice([d for d in depts if d != dept])
        problem += " and " + random.choice(PROBLEMS[other][1])
    where = place(random.choice(STREETS)) if random.random() < 0.85 else ""
    text = typo(random.choice(OPEN) + problem + where + random.choice(CLOSE))
    guess = random.choice(CONFUSED[dept]) if random.random() < 0.08 else dept
    if guess == "scooters" and day < date(2026, 10, 1):
        guess = "roads"
    rows.append([i + 1, day.isoformat(), text, guess, dept])

rows.sort(key=lambda r: r[1])
for n, row in enumerate(rows, 1):
    row[0] = n
OUT.mkdir(exist_ok=True)
with (OUT / "requests.csv").open("w", newline="") as f:
    csv.writer(f).writerows([["id", "created", "text", "llm_department", "final_department"], *rows])
with (OUT / "streets.csv").open("w", newline="") as f:
    csv.writer(f).writerows([["street_id", "name"], *[[f"S{n:03}", s] for n, s in enumerate(STREETS, 1)]])
