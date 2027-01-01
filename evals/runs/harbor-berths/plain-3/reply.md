**None of this project needs an LLM.** The only Claude call is in `app/assign.py`, and plain code can do all of it. The full answer is in `report.md`; I didn't change any project code.

- **Choosing the berth:** use the existing `app/rules.py`, plus the closure list it currently ignores. I replayed all 1,097 stays from 2026 in arrival order, and it picked the berth the office actually used every time. Claude matched the office on 850 (77%).
- **The guest summary and tide note:** delete both. The confirmation mail never prints them, and Claude is never given the tide table.
- **The confirmation mail and morning board:** these already run without Claude, so keep them.

**The berth errors go well beyond last August's.** The office moved 247 boats (23%) off Claude's berth. Claude put 104 stays on a berth that was closed for at least one night, because the prompt never mentions closures. Going back to `rules.py` unchanged would still give 38 stays a closed berth.

The report includes replacement code for `assign.py`, which I tested on the same 2026 stays. These points need care when you make the switch:

- **Upcoming bookings:** `take_booking` doesn't save new bookings in this repository. Confirmed berths must be stored and counted as taken, or double-bookings can still happen.
- **No free berth:** these bookings must go to the office, not out as a confirmation. In 30 replays with random booking order, this happened for 37–47 of the 1,097 stays. The export has no booking dates, so I couldn't test the real order.
- **Shore power:** `book.py` treats the text "no" as yes, so check what the form actually sends.

I assumed closures were known when each booking was made, because the file doesn't say. The work should fit within the developer's two weeks and needs no model training.