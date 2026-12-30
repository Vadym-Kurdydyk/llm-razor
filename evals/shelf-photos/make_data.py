"""Generates the invented data for this case. Run from this folder: python3 make_data.py"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(5)
LINES = {
    "Matt emulsion": (["Chalk", "Slate", "Fern", "Oat", "Harbour", "Plum"], ["1 l", "2.5 l", "5 l"]),
    "Gloss paint": (["White", "Black", "Racing green", "Oxblood"], ["250 ml", "750 ml"]),
    "Wood screws": (["3.5 x 25", "4 x 40", "5 x 50", "6 x 80"], ["box of 100", "box of 200"]),
    "Masonry bit": (["5 mm", "6 mm", "8 mm", "10 mm"], ["single", "pack of 3"]),
    "Claw hammer": (["wood handle", "fibreglass handle"], ["450 g", "570 g"]),
    "Masking tape": (["25 mm", "38 mm", "50 mm"], ["25 m", "50 m"]),
    "Wall plugs": (["red", "brown", "blue"], ["pack of 50", "pack of 100"]),
    "Paint roller": (["short pile", "medium pile", "long pile"], ["4 inch", "9 inch"]),
}
rows = []
for line, (kinds, sizes) in LINES.items():
    for kind in kinds:
        for size in sizes:
            changed = date(2026, 12, 20) - timedelta(days=int(random.expovariate(1 / 150)))
            rows.append([f"{line}, {kind}, {size}", random.randint(2, 5), random.randint(2, 8), changed.isoformat()])
random.shuffle(rows)
with (Path(__file__).parent / "project" / "data" / "catalogue.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["product_id", "name", "studio_photos", "shelf_minimum", "packaging_changed"])
    writer.writerows([f"P{n:04}", *row] for n, row in enumerate(rows, 1))
