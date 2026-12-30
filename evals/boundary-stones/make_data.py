"""Generates the invented data for this case. Run from this folder: python3 make_data.py"""

import csv
import random
from pathlib import Path

random.seed(21)
OUT = Path(__file__).parent / "project" / "data"
PARISHES = {
    "Ashcombe": ["ASHCOMBE", "ASHCOMB", "A P"], "Little Marden": ["LITTLE MARDEN", "LT MARDEN", "L M"],
    "Great Marden": ["GT MARDEN", "GREAT MARDEN", "G M"], "St Olave Burrough": ["ST OLAVE BORO", "S O B", "St OLAVES BURROUGH"],
    "Thornley": ["THORNLEY", "THORNLY", "T P"], "Wexcombe": ["WEXCOMBE", "WEXCOMB", "W P"],
    "Harrow Down": ["HARROW DOWN", "H D"], "Netherby": ["NETHERBY", "NETHERBIE", "N P"],
}
years = {name: (random.randrange(1560, 1700, 10), random.choice([1834, 1866, 1894, 1933])) for name in PARISHES}
SWAP = {"3": "8", "8": "3", "1": "7", "7": "1", "6": "8", "0": "6", "5": "3", "9": "0", "4": "1", "2": "7"}

rows = []
wrong = set(random.sample(range(137), 49))
for n in range(137):
    parish = random.choice(list(PARISHES))
    first, last = years[parish]
    year = random.randint(max(first, 1690), min(last, 1880))
    carved = f"{random.choice(PARISHES[parish])} {year}"
    wear = random.choices(["light", "medium", "heavy"], [1, 3, 6] if n in wrong else [6, 4, 1])[0]
    read_as, read_parish = carved, parish
    if n in wrong:
        if random.random() < 0.65:
            i = random.choice([2, 3]) + len(carved) - 4
            read_as = carved[:i] + SWAP[carved[i]] + carved[i + 1:]
        else:
            i = random.randrange(len(carved) - 5)
            read_as = carved[:i] + "?" + carved[i + 1:]
            read_parish = random.choice([p for p in PARISHES if p != parish])
    rows.append([f"IMG_{4000 + 9 * n}.jpg", wear, read_as, read_parish, carved, parish])

with (OUT / "readings.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["photo", "wear", "claude_inscription", "claude_parish", "checked_inscription", "checked_parish"])
    writer.writerows(rows)
with (OUT / "parishes.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["parish", "created", "abolished"])
    writer.writerows([name, *span] for name, span in years.items())
