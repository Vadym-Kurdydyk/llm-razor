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

# (weight, sentence patterns, words to fill in). Combined, these give thousands of wordings, so a
# method cannot do well by memorising phrases. Some reports avoid the obvious word on purpose.
PROBLEMS = {
    "roads": (24, ["{a} {b}", "{b}: {a}", "{c}", "{a} {b}, {c}", "there's {a} and it's {b}"], {
        "a": ["pothole", "a pavement slab", "the kerb", "a stop sign", "the zebra crossing paint", "tarmac", "a direction sign",
              "the cycle lane surface", "a bollard", "the speed bump", "a crack in the carriageway", "the give way line"],
        "b": ["getting deeper", "broken up", "sticking up", "nearly worn away", "knocked over", "loose", "pointing the wrong way", "crumbling"],
        "c": ["my tyre burst going over it", "I tripped and hurt my knee", "cyclists have to swerve round it", "bus nearly lost a wheel",
              "you can't tell who has priority any more", "my wheelchair gets stuck there", "whole surface has sunk since the cable people left"]}),
    "waste": (26, ["{a} {b}", "{c}", "{a} {b}, {c}", "why is {a} {b}"], {
        "a": ["the recycling", "our green bin", "the food caddy", "garden waste", "the public bin", "a pile of black bags", "an old sofa",
              "a fridge", "builders rubble", "the bottle bank", "a mattress", "cardboard"],
        "b": ["not picked up again", "skipped for the second week", "overflowing", "dumped behind the garages", "left on the verge",
              "ripped open by foxes", "still sitting there since Monday", "blowing everywhere"],
        "c": ["the lorry drove straight past us", "it stinks and there are rats", "neighbours all got theirs emptied, not us",
              "someone in a van tipped it at night", "crew said it was contaminated but it wasn't", "people keep adding to the heap"]}),
    "lighting": (15, ["{a} {b}", "{c}", "{a} {b}, {c}"], {
        "a": ["street light", "lamp post", "the lamp outside my window", "a row of lights", "the light by the bus stop", "underpass lights", "the lit crossing sign"],
        "b": ["out", "flickering", "on all day", "leaning over", "buzzing", "dim since the storm", "has its cover off and wires showing"],
        "c": ["pitch black walking home", "can't see the steps after 5pm", "it shines right into the bedroom", "number on the column is 4417",
              "whole street went dark last night", "my daughter won't walk there in the evening"]}),
    "parks": (12, ["{a} {b}", "{c}", "{a} {b}, {c}"], {
        "a": ["a big branch", "the swing", "the grass", "a bench", "the climbing frame", "a dead tree", "the park gate", "the hedge", "the slide"],
        "b": ["hanging over the path", "snapped", "not cut for months", "smashed up", "rotten", "stuck shut", "covered in nettles", "about to come down"],
        "c": ["roots are lifting my garden wall", "toddlers were playing right under it", "we can't use the football pitch",
              "football goal has no net and sharp hooks", "the flower beds have been trampled"]}),
    "water": (12, ["{a} {b}", "{c}", "{a} {b}, {c}"], {
        "a": ["a drain", "the gully", "a manhole cover", "the underpass", "the stream", "water main", "a sewer"],
        "b": ["blocked", "flooded", "missing", "overflowing when it rains", "leaking for days", "smelling terrible", "rattling every time a car goes over"],
        "c": ["water is bubbling up between the paving", "my cellar is filling up", "toilet paper all over the path",
              "it froze last night and now it's an ice rink", "no pressure in the taps and the road is soaked"]}),
    "noise": (8, ["{a} {b}", "{c}", "{a} {b}, {c}"], {
        "a": ["music", "a house party", "building work", "a car alarm", "the pub garden", "a generator", "next door's dog", "drilling"],
        "b": ["until 3am", "from 5am", "every weekend", "going for hours", "all night", "so loud the windows shake"],
        "c": ["haven't slept in a week", "I can hear every word through the wall", "asked them to stop and they laughed", "baby wakes up every time it starts"]}),
    "animals": (1, ["{a} {b}", "{c}"], {
        "a": ["a fox", "a swan", "a badger", "a dog with no collar", "a deer", "a pigeon"],
        "b": ["dead by the kerb", "with a hurt wing", "running between the cars", "stuck in the fence", "not moving"],
        "c": ["something dead has been there for days", "poor thing is limping and won't let me near it"]}),
    "scooters": (2, ["{a} {b}", "{c}"], {
        "a": ["rental scooters", "hire bikes", "a pay-as-you-go scooter", "those green e-bikes", "a heap of e-scooters"],
        "b": ["blocking the pavement", "dumped in the flower bed", "across the wheelchair ramp", "thrown in the canal", "outside my door again"],
        "c": ["riders just drop them anywhere", "can't get the pram past them", "the app company never collects them"]}),
}


def describe(dept: str) -> str:
    _, patterns, words = PROBLEMS[dept]
    text = random.choice(patterns)
    for slot, options in words.items():
        text = text.replace("{" + slot + "}", random.choice(options))
    return text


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
    problem = describe(dept)
    if random.random() < 0.05:  # two problems in one report
        other = random.choice([d for d in depts if d != dept])
        problem += " and " + describe(other)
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
