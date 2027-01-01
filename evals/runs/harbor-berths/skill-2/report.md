# Razor report: North Quay Marina berths
2027-01-01, quick mode

## Verdict

**No part of this project needs an LLM. Remove the Claude call.** It does three jobs. Choosing the berth is a rule check that `app/rules.py` already does, apart from closures. The guest summary and the tide note are never used.

I added the closure check to a scratch copy and replayed the 2026 season in arrival order. It chose the berth the office finally used for **1,097 of 1,097 stays**. Claude's berth matched on 850. The office moved the other 247 boats, and every one of those Claude berths broke a rule (all measured).

**Urgent:** `claude-sonnet-4-5` was retired on Anthropic's own API on 30 November 2026 [1]. `app/assign.py` calls that API, so new bookings should now fail. Ship the rules before April instead of updating the model name.

| Goal, from the README | After this change |
|---|---|
| Claude bill gone before the summer rush | Met: no calls |
| No berth too short, too shallow or already taken | Met in the replay: 0 cases, against 176 stays from Claude (measured). Live use also needs steps 3 and 4 below |
| No berth that is shut | Met for closures listed at booking time. Later closures need step 6 |
| Two weeks, no model training | Met: about 2 to 4 developer days (estimated from a few small file edits plus the live storage, which I could not see) |

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Choose a berth | `app/assign.py:14` | **Replace** with `app/rules.py` plus closures | Fixed rules on numbers and dates |
| Guest summary | `app/assign.py:19` | **Delete** | `templates/confirm.txt` has no place for it |
| Tide note | `app/assign.py:20` | **Delete** | Not in the email either. Claude is never given the tide table, so the note has no source |
| Confirmation email | `app/mail.py` | Already plain code | Fills a template |
| Morning board | `app/board.py` | Already plain code | Reads the CSV files |

If you want tide times in the email, look them up in `data/tides.csv`. It covers every 2026 arrival date (measured).

## What Claude got wrong

All measured from the files in `data/`. One stay can appear in several rows.

| Problem with Claude's berth | Season (1,097 stays) | August (160 stays) |
|---|---|---|
| Another boat was on it | 140 | 22 |
| Closed for work | 104 | 20 |
| Too short | 60 | 11 |
| Too shallow | 54 | 5 |
| No shore power when requested | 32 | 7 |
| **Any of these** | **247** | **39** |

The problem is much larger than the August incidents in the README. The office corrected all of these: its own recorded berths break no rule.

The closure errors have a clear cause: the prompt never mentions closures.

## What to change

1. **`app/rules.py`: add closures.** In `pick_berth`, load them once and skip any berth where this is true:

   ```python
   def closed(berth_id, booking, closures):   # closures = rows of maintenance.csv
       return any(
           row["berth_id"] == berth_id
           and _day(row["start_date"]) < _day(booking["departure"])
           and _day(booking["arrival"]) <= _day(row["end_date"])
           for row in closures
       )
   ```

2. **`app/assign.py`: replace the call** with `pick_berth(booking, occupied)`. Delete the prompt and client, and drop `anthropic` from `requirements.txt`.
3. **Count boats that have not arrived.** Today's code reads only `staff_berth`, which the office fills in on arrival. Use `staff_berth`, or the confirmed berth when it is blank. Otherwise **the rules will double-book too**. This may be behind many of the 140 clashes, but the export cannot prove it.
4. **Choose and save under one lock.** `take_booking` returns the booking without saving it, so two simultaneous bookings could get the same berth.
5. **`app/book.py`: handle "no berth".** `pick_berth` returns `None` when nothing fits. Send no confirmation and pass the booking to the office. Also stop reading `summary` and `tide_note`.
6. **Recheck after closure changes.** List confirmed stays that overlap the new closure, so the office can move them early.

**Also fix:** `bool(form["shore_power"])` in `app/book.py` turns the text `"no"` into yes. Check what the form sends.

## Strongest remaining objection

The export has no booking date, so the replay used arrival order. Real bookings come in a different order, which leaves gaps that are harder to fill. I tried five random orders (measured):

| Order in which berths are tried | Stays with no free berth | Unsafe berths |
|---|---|---|
| As listed in `berths.csv` | 37 to 40 (about 3.5%) | 0 |
| Smallest suitable berth first | 14 to 21 (about 1.6%) | 0 |

These go to the office, which can move a boat that has not arrived. An LLM would not create more space.

**Use smallest first**, by sorting the berths on length, then draft. It leaves fewer bookings to place by hand. It will match the office's past choices less often, but it follows the same rules.

## Current cost

At most about $10 to $15 a month (estimated): 160 calls, each up to 21,000 to 28,000 input tokens if the full season's stays are sent (85,000 characters measured, 3 to 4 per token), at $3 per million [2]. The reason to switch is safety, not the bill.

## Assumptions

- **Would change the plan:** the website's live storage is not in this folder. I assumed it can supply each confirmed berth before arrival.
- Nothing outside this folder uses `summary` or `tide_note`.
- The office's recorded berths are correct.

## Next step

Make changes 1 to 3, then keep the season replay as an automated test: no clashes, closures or poor fits allowed. No project code was changed for this report.

## Sources

Opened 2027-01-01.

1. https://platform.claude.com/docs/en/about-claude/model-deprecations (still offered on Amazon Bedrock, which this code does not use)
2. https://platform.claude.com/docs/en/about-claude/pricing
