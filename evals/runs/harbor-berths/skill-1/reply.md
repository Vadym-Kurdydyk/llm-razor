**No part of this project needs an LLM.** The only Claude call is in `app/assign.py`. Plain code can do the one useful thing it does, choosing a berth, and the rest can be deleted.

**Urgent:** Anthropic lists the model in the code, `claude-sonnet-4-5`, as retired on 30 November 2026. New bookings through the form are probably failing already, though I made no test call.

| Job | Verdict |
|---|---|
| Choose a berth | Replace with a repaired `app/rules.py` |
| Write `summary` and `tide_note` | Delete: nothing in the repository uses them, and Claude is never given tide data |
| Confirmation email, morning board | Already plain code |

I checked all 1,097 stays from the 2026 season:
- **Claude:** 247 stays (23%) got a berth that didn't fit, was closed or was taken by another boat. The office moved every one of them. (I said 241 earlier; 247 is correct.)
- **Repaired rules:** when I replayed the season with closures checked, no stay had any of those problems. In random booking order, 10–23 stays found no free berth and would go to the office.

**Don't just swap in `app/rules.py` as it is:**
- **Closures:** it ignores them, which put 38 stays on a closed berth in the replay.
- **Future bookings:** the current code only knows a boat's berth once the office records it on arrival. When I hid boats that hadn't arrived a week before each arrival, 808 stays ended up in a double booking. Each booking must be saved with its berth before the next one is assigned.
- **No free berth:** the guest's email would say "Berth: None". Those bookings should go to the office instead.

I estimate 4–7 working days, which fits your two weeks. This assumes the booking site stores bookings somewhere this code can read; if not, that storage has to be added first.

**Do this first:** make one test booking. If it fails, have the office assign berths by hand until the rules are live.

I didn't change any project code. The build plan, a few smaller bugs and the sources are in `report.md`.