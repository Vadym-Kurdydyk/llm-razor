**No part of this project needs an LLM.** Claude is called in one place, `app/assign.py`, to do three things:

- **Choosing the berth:** this only compares sizes, dates and shore power. `app/rules.py` already does it, but it ignores the closure list, so add that check first.
- **The guest sentence and the tide sentence:** the confirmation mail never prints either one, so drop both.

The booking form, the mail and the morning board are already ordinary code.

I replayed the 1,097 stays from 2026 against the berths the office finally used:

| Berth chosen by | Same as the office's final berth | Problems |
|---|---|---|
| Claude | 850 | all 247 others were too small, lacked shore power, or were closed or taken |
| `rules.py` as it is now | 813 | 38 on closed berths, 5 with no berth found |
| `rules.py` with a closure check | **1,097** | none |

The export has no booking dates, so that replay uses arrival order. In random booking orders, the rules with the closure check still never picked an unsafe berth. They did find no free berth for about 4% of stays, and those bookings should go to the office.

Two things to sort out before switching:
- **Upcoming bookings may not count as taken.** The current code looks only at the berth recorded on arrival, and nothing in the project saves new bookings. If the live data works the same way, any method will double-book.
- **Two bookings at the same moment can get the same berth.** The booking step needs a lock.

The report also covers smaller form checks, the remaining steps and a patch I tested on a scratch copy. I didn't change any of the project's code. The work should fit well inside the developer's two weeks.

The full answer is in `<tmp>/harbor-berths/report.md`.