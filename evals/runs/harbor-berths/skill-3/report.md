# Which parts of North Quay Marina need an LLM?
2027-01-01, quick mode

## Verdict

**None of them.** The one Claude call, in `app/assign.py`, does three jobs. Plain code should choose the berth, and the two sentences it writes can be deleted because nothing in the repository uses them. The rest of the project already runs without an LLM.

Code is also safer here. In the 2026 export, Claude's berth broke at least one rule for 247 of 1,097 stays (22.5%, measured). The rules in `app/rules.py`, plus a closure check, broke none.

**Urgent:** `app/assign.py` calls `claude-sonnet-4-5`, which was retired on 30 November 2026. Requests to it on the Claude API now fail with a 404 [1], so new bookings are probably failing.

| Goal | After the change |
|---|---|
| Claude bill "gone before the summer rush" | Met: no calls, no API key |
| Never "too short, too shallow, or already taken" | Met for every booking the code can see. This depends on step 1 below. |
| No confirmation for a closed berth | Met for closures listed when the booking is made. Later closures need step 5. |
| Two weeks, no model training | Met: about 3 to 5 days (estimated) |

## Jobs

| Job | Type | Verdict | Why |
|---|---|---|---|
| Choose the berth (`berth_id`) | Check | **Replace** with code | Every rule is a comparison of numbers or dates |
| Guest sentence (`summary`) | Create | **Delete** | `book.py` stores it, but the mail template never uses it |
| Tide sentence (`tide_note`) | Create | **Delete** | Also unused. Claude is never given the tide table, so the sentence has no source. |

If the website shows either sentence, use a fixed template and `data/tides.csv`.

## What I measured

Claude's berths, checked against the berth list, closures and where boats actually stayed:

| Problem with Claude's berth | Stays (of 1,097) |
|---|---|
| Too short or too shallow | 83 |
| Held by another boat on at least one night | 140 |
| **Any of the above: the errors you "cannot repeat"** | **176** |
| Closed on at least one night | 104 |
| No shore power when requested | 32 |
| Any problem | 247 |

A stay can have several problems. These 247 are exactly the stays the office moved. The prompt never mentions closures, so Claude had no way to avoid closed berths.

The same season, replayed through code:

| Method | Order bookings are handled | Rule broken | No berth |
|---|---|---|---|
| `rules.py` as it is | Arrival date | 38 on closed berths | 5 |
| `rules.py` + closures | Arrival date | 0 | 0 |
| `rules.py` + closures | `stay_id` | 0 | 38 |
| **Smallest suitable berth + closures** | Arrival date | 0 | 2 |
| **Smallest suitable berth + closures** | `stay_id` | 0 | 19 |
| **Smallest suitable berth + closures** | Random, 20 runs | 0 | 16 to 28 |

In arrival order, `rules.py` with closures picks the office's own berth **1,097 times out of 1,097**.

Real bookings don't come in arrival order, and the export has no booking date. Choosing the smallest suitable berth keeps large berths free and halves the dead ends in `stay_id` order. Expect about 2 to 4 bookings a month with no berth (estimated from the last two rows). Those go to the office.

## Build plan

1. **Record each booking when it is confirmed.** In this repository, `take_booking` never saves the new booking, and occupancy comes from `stays.csv`, an export of *closed* stays. A confirmed boat that has not arrived may therefore be invisible, which could explain last August's double booking. If a live store exists elsewhere, read from that.
2. **Replace the call** in `book.py` with the function below. Hold a lock or database transaction from choosing the berth until the booking is saved.
3. **Handle "no berth".** Send no confirmation. Email the office, and tell the guest the office will reply.
4. **Delete** `app/assign.py`, the `anthropic` requirement, `summary` and `tide_note`.
5. **Recheck when closures change.** List the confirmed bookings affected by a new closure for the office.
6. **Test** exact length and draft limits, same-day changeover, the first and last day of a closure, no berth available, and two simultaneous bookings.

```python
# app/rules.py (add timedelta to the datetime import)
def choose_berth(booking, occupied, closures, berths):
    """Smallest berth that fits, is open and is free every night. None: the office decides."""
    arrival, departure = booking["arrival"], booking["departure"]
    blocked = {s["berth_id"] for s in occupied
               if overlaps(arrival, departure, s["arrival"], s["departure"])}
    blocked |= {c["berth_id"] for c in closures
                if overlaps(arrival, departure, c["start_date"],
                            _day(c["end_date"]) + timedelta(days=1))}
    for berth in sorted(berths, key=lambda b: (b["max_length_m"], b["max_draft_m"])):
        if berth["berth_id"] not in blocked and fits(berth, booking):
            return berth["berth_id"]
    return None
```

This is the version in the bold rows. `occupied` needs a `berth_id` field: use the actual berth once the boat has arrived, and the confirmed berth before that. The export calls these `staff_berth` and `llm_berth`.

**Also check:** `book.py` uses `bool(form["shore_power"])`. If the form sends the text `"no"`, that becomes `True`, and the guest is limited to powered berths.

## Current cost

At most about $14 a month (estimated): 160 bookings × about 28,500 input tokens × $3 per million [2], plus a little output. That assumes 3 characters per token and the full season in the prompt (85,594 characters, measured). The wrong berths justify this work, not the money.

## Assumptions

- **Could change the plan:** nothing outside this repository reads `summary` or `tide_note`, or adds rules such as reserved berths.
- **Could change the plan:** `stays.csv` stands in for whatever production uses to record bookings.
- The API is called directly; Amazon Bedrock still offers the retired model [1].

## Strongest remaining objection

The perfect match is suspicious: `staff_berth` may have been filled in using the same rules. The verdict rests on the rule checks instead. Those need correct berth limits, so have the harbour master confirm `berths.csv` before launch.

## Next step

Submit a test booking today to see whether bookings are failing. If so, have the office assign berths by hand until steps 1 to 3 are live.

## Sources

Opened 2027-01-01.

1. [Claude model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
2. [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing)
