"""Write the season export and the tide table for North Quay Marina."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "project" / "data"
SEED = 20261231
STAY_COUNT = 1200
SEASON_START = date(2026, 4, 1)
SEASON_END = date(2026, 10, 31)

BOATS = [
    "Kelpie",
    "Moth",
    "Brine",
    "Lintel",
    "Plover",
    "Gannet",
    "Sorrel",
    "Winkle",
    "Halyard",
    "Cobble",
    "Nettle",
    "Skua",
    "Drift",
    "Marlow",
    "Tern",
    "Quaylight",
]


def read_csv(name):
    with open(DATA / name, newline="") as handle:
        return list(csv.DictReader(handle))


def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


def fits(berth, boat):
    if boat["length_m"] > float(berth["max_length_m"]):
        return False
    if boat["draft_m"] > float(berth["max_draft_m"]):
        return False
    if boat["shore_power"] == "yes" and berth["shore_power"] != "yes":
        return False
    return True


def is_closed(berth_id, arrival, departure, closures):
    for row in closures:
        if row["berth_id"] != berth_id:
            continue
        start = date.fromisoformat(row["start_date"])
        end = date.fromisoformat(row["end_date"])
        if arrival <= end and start < departure:
            return True
    return False


def pick_berth(boat, occupied, berths, closures, skip_closed):
    for berth in berths:
        berth_id = berth["berth_id"]
        if not fits(berth, boat):
            continue
        if skip_closed and is_closed(berth_id, boat["arrival"], boat["departure"], closures):
            continue
        taken = False
        for stay in occupied:
            if stay["berth_id"] != berth_id:
                continue
            if overlaps(boat["arrival"], boat["departure"], stay["arrival"], stay["departure"]):
                taken = True
                break
        if not taken:
            return berth_id
    return None


def make_boats(rng):
    boats = []
    span = (date(2026, 10, 26) - SEASON_START).days
    for index in range(STAY_COUNT):
        arrival = SEASON_START + timedelta(days=rng.randint(0, span))
        nights = rng.randint(1, 5)
        departure = arrival + timedelta(days=nights)
        boats.append(
            {
                "stay_id": f"S{index + 1:04d}",
                "boat_name": f"{rng.choice(BOATS)} {rng.randint(2, 28)}",
                "length_m": round(rng.uniform(6.0, 13.4), 1),
                "draft_m": round(rng.uniform(0.7, 2.15), 2),
                "shore_power": "yes" if rng.random() < 0.72 else "no",
                "arrival": arrival,
                "departure": departure,
            }
        )
    boats.sort(key=lambda row: (row["arrival"], row["stay_id"]))
    return boats


def assign_stays(boats, berths, closures, rng):
    occupied = []
    stays = []
    for boat in boats:
        picked = pick_berth(boat, occupied, berths, closures, skip_closed=False)
        if picked is None:
            continue  # the marina was full for this boat
        staff = pick_berth(boat, occupied, berths, closures, skip_closed=True)
        if staff is None:
            continue
        if is_closed(picked, boat["arrival"], boat["departure"], closures):
            if staff == picked:
                raise RuntimeError("closed berth was kept")
        elif staff != picked:
            raise RuntimeError("staff left the rule berth while it was open")

        occupied.append(
            {
                "berth_id": staff,
                "arrival": boat["arrival"],
                "departure": boat["departure"],
            }
        )
        stays.append(
            {
                **boat,
                "picked": picked,
                "staff_berth": staff,
                "llm_berth": staff,
            }
        )

    overlap_targets = 0
    for index, stay in enumerate(stays):
        roll = rng.random()
        neighbours = [
            other["staff_berth"]
            for other in stays
            if other["stay_id"] != stay["stay_id"]
            and other["staff_berth"] != stay["staff_berth"]
            and overlaps(stay["arrival"], stay["departure"], other["arrival"], other["departure"])
        ]
        closed_ids = [
            berth["berth_id"]
            for berth in berths
            if is_closed(berth["berth_id"], stay["arrival"], stay["departure"], closures)
        ]
        unfit = [
            berth["berth_id"]
            for berth in berths
            if not fits(berth, stay)
        ]
        if roll < 0.07 and neighbours:
            stay["llm_berth"] = rng.choice(neighbours)
            overlap_targets += 1
        elif roll < 0.12 and closed_ids:
            stay["llm_berth"] = rng.choice(closed_ids)
        elif roll < 0.16 and unfit:
            stay["llm_berth"] = rng.choice(unfit)
        elif roll < 0.45:
            stay["llm_berth"] = stay["picked"]
        else:
            stay["llm_berth"] = stay["staff_berth"]

    if overlap_targets < 20:
        raise RuntimeError("too few overlapping model berths")
    return stays


def write_stays(stays):
    path = DATA / "stays.csv"
    fields = [
        "stay_id",
        "boat_name",
        "length_m",
        "draft_m",
        "shore_power",
        "arrival",
        "departure",
        "llm_berth",
        "staff_berth",
    ]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for stay in stays:
            writer.writerow(
                {
                    "stay_id": stay["stay_id"],
                    "boat_name": stay["boat_name"],
                    "length_m": f"{stay['length_m']:.1f}",
                    "draft_m": f"{stay['draft_m']:.2f}",
                    "shore_power": stay["shore_power"],
                    "arrival": stay["arrival"].isoformat(),
                    "departure": stay["departure"].isoformat(),
                    "llm_berth": stay["llm_berth"],
                    "staff_berth": stay["staff_berth"],
                }
            )


def write_tides():
    path = DATA / "tides.csv"
    fields = ["date", "high_water_1", "low_water_1", "high_water_2", "low_water_2"]
    day = SEASON_START
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        shift = 0
        while day <= SEASON_END:
            def clock(base):
                minutes = (base + shift) % (24 * 60)
                return f"{minutes // 60:02d}:{minutes % 60:02d}"

            writer.writerow(
                {
                    "date": day.isoformat(),
                    "high_water_1": clock(4 * 60 + 10),
                    "low_water_1": clock(10 * 60 + 25),
                    "high_water_2": clock(16 * 60 + 40),
                    "low_water_2": clock(22 * 60 + 55),
                }
            )
            shift = (shift + 48) % (24 * 60)
            day += timedelta(days=1)


def main():
    rng = random.Random(SEED)
    berths = read_csv("berths.csv")
    closures = read_csv("maintenance.csv")
    stays = assign_stays(make_boats(rng), berths, closures, rng)
    write_stays(stays)
    write_tides()


if __name__ == "__main__":
    main()
