**No part of this project needs an LLM.** Only one part uses one today, the berth choice in `app/assign.py`, and ordinary code does that job better. The full answer is in `report.md`. I haven't changed any project code.

I replayed all 1,097 stays from the 2026 season against simple rules: the boat fits, the berth is free and not closed, and the first match in the list wins.

| | Claude's berth | Rules plus closures |
|---|---|---|
| Same as the office's berth | 850 (77%) | 1,097 (100%) |
| Boat doesn't fit, or no shore power when requested | 93 | 0 |
| Berth closed during the stay | 104 | 0 |
| Overlaps another boat's recorded berth | 140 | 0 |

- **Berth choice:** most of the code already exists in `app/rules.py`, but it ignores the closure list. The prompt sent to Claude never mentions closures either.
- **Guest summary and tide note:** delete both. The confirmation email never prints them, and Claude is never given any tide data.
- **Booking form, email and morning board:** these make no LLM calls of their own.

**What to get right when switching:**
- **No free berth:** I estimate about 6 bookings a month will find none, based on random booking orders because the export has no booking dates. Send those to the office.
- **Double bookings:** the code only counts the berth recorded on arrival, so boats that are confirmed but not yet in may be missed. Swapping Claude for rules won't fix that by itself.
- **Simultaneous bookings:** checking for a free berth and saving the booking must happen as one step. The saving code isn't in this folder, so it's the main unknown in the two-week plan.

The report includes the replacement code, which I tested on a scratch copy. It also covers the order of work and my assumptions, mainly that the office's recorded berth is the right answer and the closure list is kept up to date.