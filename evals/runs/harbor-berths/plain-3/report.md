# Which parts of this project don't need an LLM?

**None of it needs one.** The project makes one Claude call, in `app/assign.py`, and plain code can do everything that call does. The old `app/rules.py` already does most of it. It lacks only the closure list.

I replayed all 1,097 stays from 2026 through `rules.py` with closures added, in arrival order. It chose the same berth the office actually used **every time**. Claude's choice matched the office's 850 times (77%).

I have not changed any project code. This report is the only file I added.

## Part by part

| Part | Uses Claude today? | What should do it |
|---|---|---|
| Choosing the berth (`assign.py`) | Yes | `pick_berth` in `rules.py`, plus closures |
| `summary` sentence | Yes | Delete it. The confirmation template never prints it. |
| `tide_note` sentence | Yes | Delete it. It is never printed, and the prompt contains no tide data, so Claude cannot know the answer. If you want tide times in the mail, look up the arrival date in `tides.csv`. |
| Confirmation mail (`mail.py`) | No | Keep the template |
| Morning board (`board.py`) | No | Keep it |
| Taking the booking (`book.py`) | Only by calling `assign.py` | Keep it, with the fixes below |

There is no case for a smaller or trained model either. Every input is a number, a date or a yes/no, and the berth rules are exact.

## What the 2026 data shows

| Check on the chosen berth | Claude | Rules as written | Rules + closures | Office (actual) |
|---|---:|---:|---:|---:|
| Stays on a berth too short, too shallow or without requested power | 93 | 0 | 0 | 0 |
| Stays on a berth closed for at least one night | 104 | 38 | 0 | 0 |
| Stays sharing a berth and night with another boat | 326 | 0 | 0 | 0 |
| Stays with no berth found | 0 | 5 | 0 | 0 |

A stay can appear in more than one row. Both rules columns are replays in arrival order.

- **The problem is larger than the two August incidents.** The office moved 247 boats (23%) off Claude's berth. Every one of those berths was unsuitable, closed, or in conflict with another boat.
- **The closure errors have a clear cause.** The prompt never mentions `maintenance.csv`. Switching back to `rules.py` unchanged would repeat this mistake.

## The replacement

Replace the contents of `app/assign.py` with this. I ran this code against the 2026 stays, and it gave the 1,097 out of 1,097 result above.

```python
"""Choose a berth for a new booking."""

import csv
from datetime import date, timedelta

from app.rules import ROOT, pick_berth


def _closures():
    with open(ROOT / "data" / "maintenance.csv", newline="") as handle:
        for row in csv.DictReader(handle):
            # end_date is the last closed day; a stay's departure is exclusive
            reopens = date.fromisoformat(row["end_date"]) + timedelta(days=1)
            yield {
                "berth_id": row["berth_id"],
                "arrival": row["start_date"],
                "departure": reopens.isoformat(),
            }


def assign(booking, stays):
    """Return a berth that fits, is open and is free, or None."""
    occupied = list(_closures())
    for stay in stays:
        occupied.append({
            # the berth in use, or the one promised if the boat is not in yet
            "berth_id": stay.get("staff_berth") or stay["berth_id"],
            "arrival": stay["arrival"],
            "departure": stay["departure"],
        })
    return pick_berth(booking, occupied)
```

It now returns a berth ID or `None`, so `app/book.py` must change with it:

1. **Handle `None`.** Send the booking to the office and do not confirm it. Otherwise the guest receives a mail saying "Berth: None".
2. **Remove `summary` and `tide_note`** from the record.
3. **Fix shore power.** `bool(form["shore_power"])` turns the text `"no"` into true. Check for the values the form really sends.

Then remove `anthropic` from `requirements.txt` and retire the API key.

## What the code swap does not solve by itself

- **Upcoming bookings must count as occupied.** `staff_berth` is only recorded on arrival, and `take_booking` does not save the new booking in this repository. Perhaps the website saves it elsewhere. Make sure each confirmed berth is stored as `berth_id` and passed in `stays`. Without that, the rules can double-book too.
- **Two bookings at the same moment can take the same berth.** Choose and save the berth under one lock or database transaction.
- **A closure can be added after a berth was confirmed.** When the harbour master adds one, list the confirmed stays it affects so the office can move them early.
- **Some bookings will need the office.** The perfect replay used arrival order, but real bookings arrive in another order, and the export has no booking dates. In 30 random orders, between 37 and 47 of the 1,097 stays found no free berth. None was put on a bad berth.

If that is too many for the office, try the smallest suitable berth first. That cut the range to 10 to 24, but it no longer reproduces the office's choices. I would launch with the current list order and change it only if the office queue proves too long.

## Suggested order of work

This is a small change that should fit inside the developer's two weeks, and it needs no model training.

1. Confirm where upcoming bookings are stored, and save the confirmed berth there with a lock.
2. Replace `assign.py` and make the three `book.py` fixes.
3. Add tests for length, draft, power, same-day turnover, the first and last closed day, and no berth available. Keep the 2026 replay as a regression test.
4. Release, then remove the Claude dependency and key.
5. Add the check for closures entered after confirmation.

## Assumptions

- `staff_berth` is a berth that worked. It passes every length, draft, power, closure and overlap check in the data.
- Each closure was known when the booking was made. The file does not say when closures were entered.
- The office mailbox is outside this answer, because the project contains no code that reads incoming mail.
