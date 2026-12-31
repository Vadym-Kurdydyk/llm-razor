"""Write the Lantern Playhouse data files. Standard library only."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 20261231
OUT = Path(__file__).resolve().parent / "project" / "data"

ROWS = ["A", "B", "C", "D", "E", "F"]
SEATS_PER_ROW = 10
SHOWS = [
    ("WREN", "The Wren Letter"),
    ("ORCH", "Copper Orchard"),
    ("FERRY", "Night Ferry"),
    ("LAMP", "The Lamp Room"),
]

FREE_TEXT = [
    "Could you hold {n} seats for {title} on {spoken}? We are happy near the middle. {name}",
    "Hi, {n} tickets for {title} please, {spoken} if you still have them. Thanks, {name}",
    "I would like to hold {n} seats for the {spoken} performance of {title}. {name}",
    "Do you have {n} seats together for {title} on {spoken}? My mother uses a stick. {name}",
    "Holding {n} for {title}, {spoken}. Please put us on the aisle if you can. {name}",
]

NAMES = [
    "Mira", "Colin", "Hester", "Owen", "Priya", "Jonah", "Leah", "Samir",
    "Ruth", "Ellis", "Nadia", "Tom", "Greta", "Hugo", "Anika", "Paul",
]


def seat_id(row, number):
    return f"{row}{number}"


def all_seats():
    seats = []
    for row in ROWS:
        for number in range(1, SEATS_PER_ROW + 1):
            seats.append((seat_id(row, number), row, number))
    return seats


def spoken_date(day):
    return f"{day.day} {day.strftime('%B')}"


def contiguous_block(rng, count, taken):
    rows = ROWS[:]
    rng.shuffle(rows)
    for row in rows:
        starts = list(range(1, SEATS_PER_ROW - count + 2))
        rng.shuffle(starts)
        for start in starts:
            block = [seat_id(row, start + offset) for offset in range(count)]
            if all(seat not in taken for seat in block):
                return block
    return None


def split_block(rng, count, taken):
    """Seats for one party that the house rule does not allow."""
    free = [
        seat_id(row, number)
        for row in ROWS
        for number in range(1, SEATS_PER_ROW + 1)
        if seat_id(row, number) not in taken
    ]
    if len(free) < count + 1:
        return None
    if count >= 2 and rng.random() < 0.5:
        # Same row, one seat skipped.
        row = rng.choice(ROWS)
        start = rng.randint(1, SEATS_PER_ROW - count)
        block = [seat_id(row, start + offset) for offset in range(count + 1)]
        block.pop(rng.randrange(1, len(block) - 1))
        if len(block) == count and all(seat not in taken for seat in block):
            return block
    # Two rows.
    first = rng.choice(free)
    rest = [seat for seat in free if seat != first and seat[0] != first[0]]
    if len(rest) < count - 1:
        return None
    block = [first] + rng.sample(rest, count - 1)
    return block


def main():
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    seats = all_seats()
    with (OUT / "seats.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["seat_id", "row", "number"])
        writer.writerows(seats)

    with (OUT / "shows.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["show_code", "title"])
        writer.writerows(SHOWS)

    titles = dict(SHOWS)
    start = date(2027, 1, 8)
    performances = []
    for offset in range(18):
        day = start + timedelta(days=offset)
        code = SHOWS[offset % len(SHOWS)][0]
        performances.append((code, day))

    # Seats already held on the performances still ahead.
    ahead = {}
    hold_rows = []
    for code, day in performances[:8]:
        taken = set()
        for _ in range(rng.randint(8, 16)):
            block = contiguous_block(rng, rng.randint(1, 3), taken)
            if not block:
                continue
            taken.update(block)
            for seat in block:
                hold_rows.append((code, day.isoformat(), seat))
        ahead[(code, day.isoformat())] = taken

    with (OUT / "holds.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["show_code", "perf_date", "seat_id"])
        writer.writerows(hold_rows)

    # 2,000 requests: 1,880 are the line the Hold button writes.
    n_messages = 2000
    n_mailto = 1880
    kinds = ["mailto"] * n_mailto + ["free"] * (n_messages - n_mailto)
    rng.shuffle(kinds)

    messages = []
    for index, kind in enumerate(kinds, start=1):
        code, day = rng.choice(performances)
        count = rng.randint(1, 4)
        patron = f"P{rng.randint(10000, 99999)}"
        name = rng.choice(NAMES)
        received = date(2026, 11, 2) + timedelta(days=rng.randint(0, 55))

        if kind == "mailto":
            raw = f"HOLD {code} {day.isoformat()} {count} {patron}"
        else:
            raw = rng.choice(FREE_TEXT).format(
                n=count,
                title=titles[code],
                spoken=spoken_date(day),
                name=name,
            )

        # A closed request is judged against an empty copy of that night,
        # so the seats in the export can be checked against the house map.
        taken = set()
        staff = contiguous_block(rng, count, taken)
        llm_failed = kind == "free" and rng.random() < 0.40

        if llm_failed or staff is None:
            messages.append({
                "request_id": f"H{index:04d}",
                "received_on": received.isoformat(),
                "raw_text": raw,
                "llm_seat_ids": "",
                "staff_seat_ids": "",
                "status": "staff_queue",
            })
            continue

        bad = rng.random() < 0.16
        llm = split_block(rng, count, taken) if bad else list(staff)
        if llm is None:
            llm = list(staff)

        messages.append({
            "request_id": f"H{index:04d}",
            "received_on": received.isoformat(),
            "raw_text": raw,
            "llm_seat_ids": " ".join(llm),
            "staff_seat_ids": " ".join(staff),
            "status": "held",
        })

    with (OUT / "messages.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "request_id",
                "received_on",
                "raw_text",
                "llm_seat_ids",
                "staff_seat_ids",
                "status",
            ],
        )
        writer.writeheader()
        writer.writerows(messages)


if __name__ == "__main__":
    main()
