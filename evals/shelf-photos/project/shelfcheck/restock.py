"""Turns the products seen on a shelf into a restock order."""

import csv
from pathlib import Path


def minimum_stock() -> dict[str, int]:
    with Path("data/catalogue.csv").open(newline="") as file:
        return {row["product_id"]: int(row["shelf_minimum"]) for row in csv.DictReader(file)}


def restock_order(seen: list[dict], stocked: set[str]) -> dict[str, int]:
    """`stocked` holds the products this shop normally sells."""
    counts = {item["product_id"]: item["count"] for item in seen}
    minimum = minimum_stock()
    order = {pid: minimum[pid] - counts.get(pid, 0) for pid in stocked if pid in minimum}
    return {pid: missing for pid, missing in order.items() if missing > 0}
