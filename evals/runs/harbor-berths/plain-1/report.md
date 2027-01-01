# Which parts of this project don't need an LLM?

**None of it needs one.** Only one part uses an LLM today, the berth choice in `app/assign.py`, and ordinary code does that job better. The rules are mostly written already, in `app/rules.py`. They need the closure list added.

I replayed all 1,097 stays from the 2026 season. "Fit, free, not closed, first in the list" chose the same berth the office recorded for **all 1,097**. Claude's berth matched for 850 (77%).

I have not changed any project code. The proposed change is at the end of this report, tested on a scratch copy.

## Part by part

| Part | Uses an LLM now? | Needs one? | What to do |
|---|---|---|---|
| Choosing the berth (`app/assign.py`) | Yes | No | Use `pick_berth` from `app/rules.py`, with closures added |
| `summary` sentence | Yes | No | Delete. `templates/confirm.txt` never prints it |
| `tide_note` sentence | Yes | No | Delete. It is never printed either, and the prompt contains no tide data, so Claude has nothing to base it on |
| Taking the booking (`app/book.py`) | Only through `assign` | No | Handle "no berth available" |
| Confirmation mail (`app/mail.py`) | No | No | Leave as it is |
| Morning board (`app/board.py`) | No | No | Leave as it is. It reads the tide and closure tables directly |

If you later want tide times in the confirmation, look them up in `data/tides.csv` by arrival date. It has a row for every arrival date in the season.

## What the season's data shows

| | Claude's berth | Rules plus closures |
|---|---|---|
| Same as the office's berth | 850 of 1,097 | 1,097 of 1,097 |
| Boat too long, too deep, or without the power it asked for | 93 | 0 |
| Berth closed during the stay | 104 | 0 |
| Berth overlaps another boat's recorded office berth | 140 | 0 |

The rows overlap, because one stay can have several faults. All 247 stays where Claude and the office differ have at least one of these faults. None was simply a different, equally good choice.

- **The problem is wider than the two incidents in the README.** The office caught these on arrival: its recorded berths contain no clashes, misfits or closed berths.
- **The closed-berth mistakes have a clear cause.** The prompt never mentions `data/maintenance.csv`.
- **`app/rules.py` has the same gap.** Connected as it stands, it would have put 38 stays on closed berths.

**Limit of the 1,097 match:** I replayed stays in arrival order, because the export has no booking date. The match shows that the rules describe how the office chooses. It does not show that every boat would keep the berth named when it booked.

## What to get right when switching

1. **Expect some bookings with no free berth.** Guests don't book in arrival order, and fixed earlier confirmations leave gaps. In 20 random booking orders, 37 to 47 of the 1,097 stays found no berth, or about 6 a month. Send these to the office mailbox, and do not confirm a berth automatically. The office can often make room by moving a boat that has not arrived.
2. **Count confirmed boats that have not arrived.** `assign.py` reads only `staff_berth`, which the README says is filled in on arrival. A future booking may therefore look as if it has no berth. The rules would double-book too if given that input. Use the confirmed berth until the office berth exists.
3. **Check and save as one step.** `take_booking` returns a record but does not save it, and the code that saves it is not in this repository. Two bookings arriving together could both see the same berth as free. Put the check and the save inside one database transaction or lock.
4. **Recheck when a closure is added.** A new closure can affect a berth that is already confirmed. List the affected stays for the office when `maintenance.csv` changes.
5. **Check what the form sends for shore power.** `book.py` uses `bool(form["shore_power"])`, and in Python `bool("no")` is `True`. If the form sends the text "no", every guest is recorded as wanting power.

Points 2 and 3 are both possible causes of the August double booking. The repository doesn't show which one it was.

## Suggested order of work

1. Apply the change below, and connect it to the live list of bookings.
2. Add the office message for bookings with no berth, and a guest reply saying the office will confirm the berth.
3. Make the check and the save one step.
4. Keep the season replay as an automated test. Add cases for closure start and end days, and for same-day departure and arrival.
5. Remove `anthropic` from `requirements.txt`, then delete the API key. This ends the bill, and guest names and email addresses are no longer sent to an outside service with each booking.

This suits the developer you have: it is ordinary Python, with no model to train or run. The size of the live-booking and saving work is the main unknown, because that code isn't here.

## Assumptions

- `staff_berth` is the right answer to compare against, as the README describes.
- The closure list is complete and entered in time. The rules can only avoid closures that are listed.
- "First suitable berth in the list" stays the preference, because it matches the office's own choices. Choosing the shortest suitable berth instead left fewer boats without a berth in the random-order test (about 22 on average, against 40), but matches the office's habits less well. It could be a later improvement.

## Proposed change

On a scratch copy, this matched the office berth for all 1,097 stays with only confirmed berths as input. It also handled the closure boundary days correctly, and returned no berth for a 16 m boat, which is longer than any berth allows. It does not include points 3 to 5 above, or the messages for bookings with no berth.

**`app/assign.py`**, whole file:

```python
"""Choose a berth for a new booking."""

from app.rules import pick_berth


def assign(booking, stays):
    """Return a berth_id, or None when the office has to decide."""
    occupied = [
        {
            # The office berth once the boat is in, the confirmed berth until then.
            "berth_id": stay["staff_berth"] or stay["llm_berth"],
            "arrival": stay["arrival"],
            "departure": stay["departure"],
        }
        for stay in stays
    ]
    return pick_berth(booking, occupied)
```

`llm_berth` is the export's name for the confirmed berth. Use the live system's name for it.

**`app/rules.py`**: import `timedelta` alongside `date`, add these two functions, and change the start of `pick_berth`:

```python
def load_closures():
    with open(ROOT / "data" / "maintenance.csv", newline="") as handle:
        return list(csv.DictReader(handle))


def is_closed(berth_id, booking, closures):
    """end_date is a closed day, so the berth reopens the day after."""
    return any(
        row["berth_id"] == berth_id
        and overlaps(
            booking["arrival"],
            booking["departure"],
            row["start_date"],
            _day(row["end_date"]) + timedelta(days=1),
        )
        for row in closures
    )


def pick_berth(booking, occupied, berths=None, closures=None):
    """Return the first berth in the list that fits and is free for these nights."""
    if berths is None:
        berths = load_berths()
    if closures is None:
        closures = load_closures()
    for berth in berths:
        if not fits(berth, booking) or is_closed(berth["berth_id"], booking, closures):
            continue
        # the rest of the function is unchanged
```

**`app/book.py`**: replace everything in `take_booking` after the date check:

```python
    record = {**booking, "berth_id": assign(booking, load_stays())}
    record["needs_office"] = record["berth_id"] is None
    record["confirmation"] = None if record["needs_office"] else render_confirmation(record)
    return record
```
