# Which parts of Lantern Playhouse holds don't need an LLM?

2027-01-01, quick mode. No project code was changed. Counts are measured unless marked estimated.

## Verdict

**None of it needs an LLM.** Your README says patrons write in their own words, but 1,880 of the 2,000 logged requests (94%) are one fixed line written by your own web form, such as `HOLD FERRY 2027-01-18 2 P64828`. Plain code can read that exactly.

Plain code should also choose the seats. `src/seatmap.ts` already has a function that finds free seats side by side in one row, but nothing calls it. The other 6% should go to your morning queue, where 48 of those 120 already ended up.

**First,** check `holds.csv`, which looks incomplete (see Blocker).

| Your goal | With this plan |
|---|---|
| Lower bill | No calls, so no bill |
| Fewer wrong holds | No split parties among automatic holds, if `holds.csv` is right |
| No model to look after | Met |

## What goes wrong today

- **The LLM is never shown the seats.** The prompt mentions the house map and the taken seats, but neither is sent (`src/hold.ts:11-12`, `:44`). It is guessing.
- **Nothing checks that a party sits together.** The code only rejects seats already in `holds.csv` (`src/hold.ts:49-54`).
- **You changed 282 of 1,952 booked holds** (14%). In 202, the party was split. The other 80 were single seats, moved for reasons the log doesn't give.

That is about 85 corrections a week (estimated).

## Jobs

| Job | Share | Verdict | Use instead |
|---|---|---|---|
| Read form requests | 94% | Replace | Exact match on the `HOLD` line |
| Choose the seats | All | Replace | `allocate()` in `src/seatmap.ts` |
| Read free-written requests | 6% | Replace | Your queue |
| Suggest an upgrade, write a friendly note | All | Delete | Nothing: saved, but not used in `mail/confirm.ts` |
| Write the confirmation | All | Already code | `mail/confirm.ts` |

**Why a person for the 6%?** In 71 of the 120, the patron mentions the aisle, the middle, or a mother who uses a stick. The seat map records none of these. This adds about 22 emails a week to the 14 you already answer (estimated).

**If that is too many,** let the LLM read the show, date and party size in these messages only, and let code choose the seats. You would keep a small bill.

## Quick proof

I ran `allocate()` on all 1,880 form requests, each separately against the current `holds.csv`.

| Check | Current LLM | Plain code |
|---|---|---|
| Party size matches your final hold | 1,880 | 1,880 |
| Party split | 196 | 0 |

This doesn't show that you would like every seat: the code fills from row A, lowest number first.

## Blocker: is `holds.csv` complete?

- The form requests cover 18 performances. **Ten have no rows in `holds.csv`**, including *The Wren Letter* on 16 January, although you left holds in place for all of them.
- The log shows 223 to 324 seats held per performance, in a 60-seat house.

Cancelled holds or a partial export might explain this. If not, you may already have double bookings, and the new code would add more.

## Build plan for the contractor

About 3 to 5 of your ten days, including testing (estimated).

1. **Reconcile `holds.csv`** with what is really held and sold, including releases.
2. **Add `data/performances.csv`,** listing every show and date. Without it, the code books seats for a date with no show (tested). If a show can play twice in a day, record the time everywhere too.
3. **Read the form line strictly.** Anything that doesn't match exactly goes to your queue.
4. **Choose seats with `allocate()`,** in a row order you agree. If no run of seats is free, send the request to your queue. Handle one request at a time.
5. **Keep an off switch** that sends everything to your queue. Check holds each morning, and delete the LLM code after two clean weeks.

**Upkeep:** update the form and both show lists when shows change.

## Assumptions

- The log is typical. More free-written mail **could change the verdict on the 6%**.
- No aisle falls between neighbouring seat numbers. **If one does, fix the seat map first.**

## Strongest objection

The 120 free-written messages use only six wordings, so code could read them too. But a misread date could go unnoticed until the door.

## Next step

For *The Wren Letter* on 16 January, compare `holds.csv` with your real list of held and sold seats.
