"""Generates the invented data for this case. Run from this folder: python3 make_data.py"""

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(3)
SHOPS = {"Mill Lane": 1.0, "Station": 1.35, "Harbour": 0.8}
PRODUCTS = {"sourdough": 60, "white loaf": 85, "rye": 22, "baguette": 70, "croissant": 95, "cinnamon bun": 40,
            "seeded roll": 55, "focaccia": 18}
WEEKDAY = {"Mill Lane": [0.8, 0.85, 0.9, 0.95, 1.15, 1.5, 1.05], "Station": [1.2, 1.15, 1.15, 1.15, 1.2, 0.6, 0.4],
           "Harbour": [0.7, 0.7, 0.75, 0.85, 1.1, 1.7, 1.6]}

rows = []
day = date(2025, 1, 2)
while day <= date(2026, 12, 29):
    season = 2 * math.pi * (day.timetuple().tm_yday - 200) / 365
    weather = random.gauss(1, 0.07)
    for shop, size in SHOPS.items():
        summer = 1 + (0.25 if shop == "Harbour" else 0.05) * math.cos(season)
        if (day.month, day.day) in ((12, 25), (12, 26), (1, 1)):
            continue
        for product, base in PRODUCTS.items():
            usual = base * size * WEEKDAY[shop][day.weekday()] * summer
            demand = max(0, round(random.gauss(usual * weather, 0.6 * math.sqrt(usual) + 0.04 * usual)))
            guess = max(1, round(usual * random.gauss(0.99, 0.17)))
            baked = round(1.1 * guess) if abs(guess / usual - 1) < 0.15 else round(usual * random.gauss(1.12, 0.05))
            sold = min(demand, baked)
            rows.append([day.isoformat(), shop, product, guess, baked, sold, "yes" if demand >= baked else "no"])
    day += timedelta(days=1)
with (Path(__file__).parent / "project" / "data" / "sales.csv").open("w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["date", "shop", "product", "forecast", "baked", "sold", "sold_out"])
    writer.writerows(rows)
