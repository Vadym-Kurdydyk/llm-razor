# Razor report: North Quay Marina
2026-12-31, quick mode

## Verdict

**No part of this project needs an LLM.** The only Claude call is in `app/assign.py`. It returns three things: a berth, which plain code can choose, and two sentences that nothing in this repository uses. Remove the call.

`app/rules.py` already does most of the work, but **don't just swap it in**. It ignores closures, and it needs to see future bookings, which may not be recorded where the code looks. Fixing this should fit in the two weeks.

**Urgent:** Anthropic lists `claude-sonnet-4-5`, the model in the code, as retired on 30 November 2026 [1]. Unless you reach it another way, new bookings are probably failing already. I made no test call.

| Goal, in your words | With the rules |
|---|---|
| Claude bill "gone before the summer rush" | Met: no calls |
| No berth "too short, too shallow" | Met: checked on every booking |
| No berth "already taken" | Met only if every booking is saved before the next is assigned |
| No berth shut for work | Met for closures already listed; later ones need step 6 |

## What the 2026 season shows

I checked all 1,097 stays in `data/stays.csv` (measured).

| Problem with the assigned berth | Claude | Office's final berth |
|---|---|---|
| Too short, too shallow, or no shore power when requested | 93 | 0 |
| Closed during the stay | 104 | 0 |
| Overlaps the berth another boat actually used | 140 | 0 |
| **Stays with at least one problem** | **247 (23%)** | **0** |

The office moved exactly those 247 boats, 39 of them in August. Claude was never shown the closure list, but it was given the size, draft and power limits.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Choose a berth | `app/assign.py` | **Replace** with code | Fixed limits and date overlaps |
| Write `summary` | `app/assign.py` | **Delete** | The email template doesn't use it |
| Write `tide_note` | `app/assign.py` | **Delete** | Not used either, and Claude is given no tide data, so it can only guess |
| Confirmation email | `app/mail.py` | Already plain code | Fills in a template |
| Morning board | `app/board.py` | Already plain code | Reads tides, stays and closures from files |

## Quick proof

I replayed the season through `pick_berth`, adapting the rows in a script outside the project. Nobody was double-booked or given a berth that didn't fit in any of these runs.

| Bookings processed in | Berth order | Closures checked | Given a closed berth | No berth found |
|---|---|---|---|---|
| Arrival order | As listed | No (today's code) | 38 | 5 |
| Arrival order | As listed | Yes | 0 | 0 |
| Arrival order | Smallest first | Yes | 0 | 0 |
| Random order, 20 runs | As listed | Yes | 0 | 37–47 |
| Random order, 20 runs | Smallest first | Yes | 0 | 10–23 |

- The second row matches the office's berth in all 1,097 stays.
- The export has no booking date, so the random runs stand in for real booking order. Expect roughly 1–2% of bookings to need the office (estimated).
- **Future bookings matter most.** When I hid boats that hadn't arrived a week before each arrival, the same rules left 808 stays in a double booking.

## Build plan

About 4–7 working days, including tests (estimated). No training or new data.

1. **Find where new bookings are saved.** `take_booking` saves nothing, and `assign` reads `staff_berth`, which is only filled in on arrival. Save each booking with its assigned berth, and use `staff_berth` once it exists.
2. **Assign and save as one locked step**, so two simultaneous bookings can't get the same berth.
3. **Fix `pick_berth`:** skip berths closed on any night of the stay, and try the smallest suitable berth first. Pass it `berth_id`; the export's rows currently raise a `KeyError`.
4. **Handle "no berth".** Today the email would say "Berth: None". Send the booking to the office and tell the guest confirmation will follow. This is a change: those few guests won't get a berth immediately.
5. **Remove** the Claude call, both unused fields and the `anthropic` requirement.
6. **When a closure is added,** list the bookings it affects for the office.
7. **Test** the limits, same-day turnover, first and last closure days, simultaneous bookings and a full marina. Then replay the season.

If the rules misbehave, fall back to the office assigning by hand, not to Claude.

## Other bugs

- `bool(form["shore_power"])` turns the text `"no"` into yes.
- A length or draft of `nan` passes every fit check. Reject anything that isn't a positive number.
- The guest's name and email are sent to Claude but aren't needed to choose a berth.

## Current cost

About $10–14 a month (estimated): 160 bookings × 21,000–28,000 input tokens × $3 per million [2], plus a little output. Tokens are estimated from the 85,429-character prompt (measured) that the full export produces.

## Assumptions

- **Could change the plan:** the booking site stores bookings somewhere this code can read. If not, add storage first.
- Nothing outside this repository uses `summary` or `tide_note`. If the website shows them, use a fixed sentence and the tide table.

## Strongest remaining objection

The replay knew every closure in advance. In practice, some will be announced after a berth is confirmed, and no assignment method prevents that. Step 6 catches them, but someone must still move the boat.

## Next step

Make one test booking to see whether the form still works. If it doesn't, have the office assign berths by hand until the rules are live.

## Sources

Opened 2026-12-31:

1. https://platform.claude.com/docs/en/about-claude/model-deprecations: `claude-sonnet-4-5` retired on Anthropic-operated platforms; still offered on Amazon Bedrock.
2. https://platform.claude.com/docs/en/about-claude/pricing: Sonnet 4.5 at $3 input and $15 output per million tokens.
