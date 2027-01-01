# Razor report: Lantern Playhouse seat holds

2026-12-31, quick mode. No project code was changed.

## Verdict

**No part of this project needs an LLM.** Of your 2,000 messages, 1,880 (94%, measured) were not written in the patron's own words. They came from your web form, which always sends the same line: `HOLD FERRY 2027-01-18 2 P64828`. Plain code can read that exactly. Seats should be chosen by `allocate()`, which is already in `src/seatmap.ts` and follows your house rule, but which nothing calls.

The other 120 messages (6%) should go to you and your assistant. That is about 36 a week, and about 14 of those already reach you (estimated from your 600 a week). The remaining 22 or so are the price of dropping the model completely.

| Your goal | After the change |
|---|---|
| Lower "bill for reading these messages" | No model calls, so no bill |
| Fewer holds that "come back wrong" | Split parties stop for form requests. Some other corrections may remain (see Quick proof) |
| "Everyone in a party sits together" | Guaranteed by code for form requests; your judgment for the rest |
| "I cannot look after a model" | There is no model |
| Ten contractor days | About 2–4 days (estimated from the size of the code) |

**Problems found in the current code**

- The model never sees which seats are taken. `src/hold.ts:44` sends the words "see the holds file for this performance" instead of the list. The prompt also says the house map is included, and it isn't.
- Nothing checks that seats are together. The prompt only says "when you can".
- If the model picks a taken seat, the code stops with an error. Nothing in this folder puts the request in your queue.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Read form requests | `src/hold.ts` | **Replace** with an exact pattern | All 1,880 match it |
| Read free-text requests | `src/hold.ts` | **Replace** with your staff queue | Few, and 71 of 120 mention a walking stick, the aisle or the middle, which deserve a person |
| Choose seats | `src/hold.ts` | **Replace** with `allocate()` | It is a rule, and the code exists |
| Check seats are free | `src/hold.ts` | Already plain code | Keep the check |
| Suggest an upgrade | `src/hold.ts` | **Delete** | Saved, but nothing here reads it |
| Write a friendly note | `src/hold.ts` | **Delete** | Same; the confirmation doesn't use it |
| Write the confirmation | `mail/confirm.ts` | Already a template | Keep |

## Quick proof

Measured on your data, on this machine.

| Form requests (1,880) | Current model | Form pattern + `allocate()` |
|---|---|---|
| Right number of seats | 1,880 | 1,880 |
| Party split up | 196 (10.4%) | 0 |
| Together, but staff still moved them | 79 (4.2%) | Unknown: no reason is recorded |

Each request was tested separately against today's `holds.csv`. I also ran `allocate()` on 50,000 random part-full houses. It never split a party, used a taken seat or missed an available block.

## Assumptions

- The 2,000 messages are typical. They average 250 a week, not 600, so they may be a sample. **If free text is much more common, the extra handwork grows.**
- 22 more messages a week is acceptable. **If not, see Options.**
- No show plays twice on one date. Holds record only show and date, so a matinee and an evening would share seats. **If this happens, add a time to the form and files first.**

## Options

| Job | Method | Effort | Main risk |
|---|---|---|---|
| Free text | **Staff queue (recommended)** | Included in the 2–4 days | About 22 more messages a week |
| Free text | Code drafts the show, date and party size; staff approve | About 1 more day (estimated) | The 120 messages use only five wordings, so new ones will be missed |
| Free text | Keep the model for these only, to draft those details; staff approve | About 1 more day (estimated) | A small bill and a supplier remain |
| Everything | Keep the model, but send it the taken seats | Under 1 day (estimated) | Still bills every message and can still split parties |

## Build plan

1. Add a list of real performances. The form accepts any date, and the project has nothing to check it against.
2. In `src/hold.ts`, match the **whole** line. Don't just look for "HOLD": 23 free-text messages start with "Holding".
3. Check the show, date and party size (1–6), then call `allocate()`.
4. Send everything else to the staff queue: free text, unknown dates, and requests with no block of seats left. **The queue must be built**, or connected if it lives elsewhere.
5. Handle one request at a time, so two can't take the same seats.
6. Keep the old route behind a setting for two weeks, then delete `src/llm.ts`.

Each week, count queued messages and changed holds.

## Strongest remaining objection

Your queue could grow when houses fill, and I can't say by how much. The records don't add up: form holds marked "left in place" total 4,719 seats, but those 18 performances have only 1,080. Cancelled holds may explain it.

`allocate()` also fills from row A, seat 1. If you prefer other rows first, give the contractor the order.

## Current cost

Unknown: the project has no invoice or price. To find the payback time in months, divide the contractor's total fee by your monthly bill.

## What changed while planning

I first considered keeping the model for free text. I dropped that because the volume is small and staff already answer 48 of the 120.

## Next step

Ask the contractor to do steps 1–5, starting with form requests, and to replay `data/messages.csv` before going live.
