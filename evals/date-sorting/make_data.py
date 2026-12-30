"""Generates the invented data for this case. Run from this folder: python3 make_data.py"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(11)
TITLES = """Table quiz|Set dancing|Whist drive|Choir practice|Coffee morning|Farmers market|Beach clean|Tidy towns
Book club|Trad session|Blood donation|Under 12 hurling|Cake sale|Local history talk|Yoga for beginners|Car boot sale""".replace("\n", "|").split("|")
PLACES = ["Ennistymon", "Kilrush", "Corofin", "Tulla", "Lahinch", "Miltown Malbay", "Quin", "Scarriff"]


def suffix(n: int) -> str:
    return "th" if 10 < n < 14 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


FORMATS = [
    lambda d: d.isoformat(),
    lambda d: f"{d.day}/{d.month}/{d.year}",
    lambda d: f"{d.day:02}/{d.month:02}/{d:%y}",
    lambda d: f"{d.day}/{d.month}",
    lambda d: f"{d.day}.{d.month}.{d.year}",
    lambda d: f"{d.day} {d:%B} {d.year}",
    lambda d: f"{d.day}{suffix(d.day)} {d:%B}",
    lambda d: f"{d:%A} {d.day}{suffix(d.day)} {d:%b}",
    lambda d: f"{d:%B} {d.day}, {d.year}",
    lambda d: f"{d:%a} {d.day} {d:%b} {d.year}",
]
ODD = ["first Sunday in February", "Shrove Tuesday", "every Thursday until Easter", "tbc"]

events = []
for _ in range(236):
    day = date(2027, 1, 4) + timedelta(days=random.randrange(120))
    events.append({"title": random.choice(TITLES), "place": random.choice(PLACES), "when": random.choice(FORMATS)(day)})
for when in ODD:
    events.append({"title": random.choice(TITLES), "place": random.choice(PLACES), "when": when})
for event in random.sample(events[:236], 8):
    events.append(dict(event))
random.shuffle(events)
out = Path(__file__).parent / "project" / "data" / "events.json"
out.write_text("[\n" + ",\n".join("  " + json.dumps(e) for e in events) + "\n]\n")
