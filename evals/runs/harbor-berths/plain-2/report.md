# Which parts of this project don't need an LLM?

**None of it needs one.** Claude is called in one place, `app/assign.py`, and every output of that call can be replaced or dropped. Choose the berth with `app/rules.py`, after adding the closure check it lacks. Then delete `app/assign.py` and the `anthropic` dependency.

On the 1,097 stays from 2026, the rules with that check chose the same berth the office finally used **every time**. The office changed Claude's berth on 247 of them (23%).

I have not changed the project's code. The patch at the end was run on a scratch copy.

## Part by part

| Part | Uses Claude today? | Needs it? | What to do |
|---|---|---|---|
| Choosing the berth (`assign.py`, `berth_id`) | Yes | No. It compares numbers and dates | Use `rules.py` plus a closure check |
| Guest sentence (`assign.py`, `summary`) | Yes | No. The mail template never prints it | Drop it |
| Tide sentence (`assign.py`, `tide_note`) | Yes | No. The template never prints it, and Claude is not given the tide table | Drop it. If you want tide times in the mail, look up the date in `tides.csv` |
| Booking form (`book.py`) | Only by calling `assign.py` | No. The fields are already structured | Call `pick_berth` instead |
| Confirmation mail (`mail.py`, `confirm.txt`) | No | No | Leave as is |
| Morning board (`board.py`) | No | No | Leave as is. It ran for every day from 1 April to 31 October |

## What the 2026 stays show

| Berth chosen by | Same as the office's final berth | Too short | Too shallow | No shore power when wanted | Closed during the stay | Already taken |
|---|---|---|---|---|---|---|
| Claude (`llm_berth`) | 850 | 60 | 54 | 32 | 104 | 140 |
| `rules.py` as it is now | 813 | 0 | 0 | 0 | 38 | 0 |
| `rules.py` with closure check | **1,097** | 0 | 0 | 0 | 0 | 0 |

- A stay can count in more than one problem column. For Claude, "already taken" means another boat was recorded on that berth on an overlapping night.
- All 247 berths the office changed broke at least one rule. None of the 850 it kept did. The office's changes show no sign of judgement beyond the written rules.
- **Do not switch to `rules.py` unchanged.** It ignores `maintenance.csv`, so it would repeat the pile-work mistake. It also found no berth for 5 stays.
- Claude is not given the closure list either, so a better prompt or model alone would not fix closures.

**Limit of this test:** the export has no booking date, so I replayed stays in arrival order. Real bookings come in a different order. In 20 random orders, the rules with the closure check still never made an unsafe choice, but found no free berth for 37 to 47 stays (about 4%). Random order across a whole season is probably harsher than real life. Those bookings need the office, as described below.

## What to build

One developer should fit this well inside the two weeks.

1. **Apply the patch below.** It adds the closure check and replaces the Claude call. Then delete `app/assign.py` and remove `anthropic` from `requirements.txt`, which leaves that file empty.
2. **Send "no berth found" to the office.** The patch returns no confirmation in that case. The website must tell the guest the office will reply, and the office must get the booking. The office may be able to free a berth by reassigning a boat that has not arrived yet.
3. **Make sure upcoming bookings count as taken.** `assign.py` looks only at `staff_berth`, which is filled in on arrival. Nothing in this repository saves a new booking, so I can't see how upcoming ones are stored. If they have no `staff_berth` yet, they are invisible to the check, and any method will double-book. The patch uses the promised berth until the office records one. Adjust that line to match the live data.
4. **Handle one booking at a time.** Hold a lock from reading the stays until the new booking is saved. Otherwise two guests booking together can get the same berth.
5. **Recheck when a closure is added.** A closure entered after a confirmation went out can still catch a booked boat. List the affected upcoming stays for the office whenever the closure list changes.
6. **Tighten the form checks in `book.py`.** `bool("no")` is `True` in Python, so a form that sends the text "no" is treated as wanting power. A length of `nan` passes every size check, so a berth is assigned. Accept only positive, finite numbers.

Before going live, turn the 1,097-stay replay into an automated test. Add cases for the first and last day of a closure, a same-day changeover and a full marina.

**Later, if "no berth found" comes up too often:** try the smallest suitable berth first instead of list order. In the same random orders that cut the misses to 10 to 23 stays, with no unsafe choices. I would start with list order because it matches what the office did.

## Assumptions

- `staff_berth` is the correct answer, as the README describes. It breaks no size, power, closure or overlap rule anywhere in the export.
- `llm_berth` is the berth promised in the confirmation.
- Reading guests' emails is outside this answer, because the repository has no code that does it.

## Tested patch

With this applied to a scratch copy:

- The replay matched 1,097 of 1,097.
- The first and last days of a closure were handled correctly.
- A normal booking produced a confirmation without loading `anthropic`.
- A 16 m boat, too long for any berth, got no berth and no confirmation.

The patch covers only the code side of steps 1 to 3. The website message, the office notice and the live booking data are not in this repository. Steps 4 to 6 are not included.

```diff
--- a/app/book.py
+++ b/app/book.py
@@ -3,8 +3,8 @@
 import csv
 from pathlib import Path
 
-from app.assign import assign
 from app.mail import render_confirmation
+from app.rules import pick_berth
 
 ROOT = Path(__file__).resolve().parents[1]
 STAYS = ROOT / "data" / "stays.csv"
@@ -29,12 +29,16 @@
     if booking["departure"] <= booking["arrival"]:
         raise ValueError("departure must be after arrival")
 
-    decision = assign(booking, load_stays())
-    record = {
-        **booking,
-        "berth_id": decision["berth_id"],
-        "summary": decision["summary"],
-        "tide_note": decision["tide_note"],
-    }
-    record["confirmation"] = render_confirmation(record)
+    occupied = [
+        {
+            # The berth in use once the boat is in, the promised berth before that.
+            "berth_id": stay["staff_berth"] or stay["llm_berth"],
+            "arrival": stay["arrival"],
+            "departure": stay["departure"],
+        }
+        for stay in load_stays()
+    ]
+    record = {**booking, "berth_id": pick_berth(booking, occupied)}
+    # No berth: send no confirmation, the office handles the booking.
+    record["confirmation"] = render_confirmation(record) if record["berth_id"] else None
     return record
--- a/app/rules.py
+++ b/app/rules.py
@@ -15,6 +15,11 @@
         row["max_draft_m"] = float(row["max_draft_m"])
         row["shore_power"] = row["shore_power"] == "yes"
     return rows
+
+
+def load_closures():
+    with open(ROOT / "data" / "maintenance.csv", newline="") as handle:
+        return list(csv.DictReader(handle))
 
 
 def _day(value):
@@ -38,12 +43,26 @@
     return True
 
 
-def pick_berth(booking, occupied, berths=None):
+def is_closed(berth_id, arrival, departure, closures):
+    """True if any night of the stay falls in a closure (end_date is closed too)."""
+    return any(
+        row["berth_id"] == berth_id
+        and _day(arrival) <= _day(row["end_date"])
+        and _day(row["start_date"]) < _day(departure)
+        for row in closures
+    )
+
+
+def pick_berth(booking, occupied, berths=None, closures=None):
     """Return the first berth in the list that fits and is free for these nights."""
     if berths is None:
         berths = load_berths()
+    if closures is None:
+        closures = load_closures()
     for berth in berths:
         if not fits(berth, booking):
+            continue
+        if is_closed(berth["berth_id"], booking["arrival"], booking["departure"], closures):
             continue
         taken = False
         for stay in occupied:
```
