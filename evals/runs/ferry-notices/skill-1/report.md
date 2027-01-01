# Razor report: Skerry Line notices
2026-12-31, quick mode

## Verdict

**Keep the LLM for writing the notice text. Everything else it does can go:** delete the `reasoning` field, take the delay from the timetable system, and let code handle status and names. Allow one to two days, including an outage fallback.

It fixes wrong delays but probably won't cut the bill much. At about 750 short calls a month, the token cost should already be small, so check the invoice first.

| Goal, in the README's words | After the first step | At the destination |
|---|---|---|
| "the bill for the notice writer down" | Output about 40% shorter (estimated); probably a small sum | Same, plus a smaller model if it passes a blind check |
| Notice out "within a few minutes", office closed | Still depends on the writer being up | Met during outages too, using the fallback below |

Bugs found on the way:

- **Texts can go to the wrong passengers.** Bookings are matched by sailing code alone, with no date (`src/ops.js:26`). In a dry run, L2 texted its own two passengers and two from a November sailing. Check whether the live bookings feed is limited to one day.
- **If the writer fails, that incident and all later ones go unsent** (`src/notify.js:29`).
- **Follow-ups go nowhere.** They are held in memory, and nothing in this repo reads them (`src/dispatch.js:8`).
- **Incident T5 appears twice** in the export. Dispatch would send a repeated row twice.

## Assumptions

- **Would change the delay verdict:** `delay_minutes` is filled in when the notice goes out, not after docking. The export can't show this.
- **Would change the text verdict:** real logs are messier than these 18, as the README suggests.
- The bill is per token. The project gives no price.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Explain the wording (`reasoning`) | `src/notify.js:9` | **Delete** | Nothing reads it. It comes after the notice, so it can't improve it |
| Delay in minutes (`delay_min`) | `src/notify.js:7`, used at `src/dispatch.js:30` | **Replace** with `incident.delayMinutes`, if filled in time | The model differed from the timetable in 3 of 9 incidents (measured) |
| Cancelled, delayed or diverted | Inside the notice text | **Replace** as a check | `status` is already loaded. Code can catch a notice that misses a cancellation |
| Passenger's name | Added by staff | **Code**, if wanted | Both LLM-era staff edits only added the name. Add it to the SMS, never the board |
| Cause, connections, step-free, animals, what to do | `notice_text` | **Keep** | See below |

**Delay errors** (measured, minutes)

| Incident | Log says | Model | Timetable | Effect |
|---|---|---|---|---|
| L2 | "about half an hour maybe a bit more" | 25 | 40 | Follow-up missed (threshold is 30) |
| L5 | "under an hour" | 45 | 50 | None on follow-up |
| L7 | "may be twenty minutes", then cancelled | 20 | 0 | None on follow-up |

L2 and L7 also drew the only two `wrong_delay` complaints. The L2 and L5 notices gave passengers no delay at all. Four others (L1, L4, L8, L9) state minutes that aren't in the log; find out where those came from.

## Why the notice text stays

| Per 18 notices (measured) | Templates | LLM |
|---|---|---|
| `missing_instruction` complaints | 10 | 1 |
| Any complaint | 12 | 4 |
| Staff added missing facts | 8 | 0 |

The sample is small, so this is a signal, not proof. But staff were filling the templates' gaps by hand, and nobody is there in the evening.

## Options

| Job | Method | Effort (developer, estimated) | Benefit | Main risk |
|---|---|---|---|---|
| `reasoning` | Remove from prompt | Under 1 hour | Shorter output | None found |
| Delay | `incident.delayMinutes ?? written.delay_min` for follow-ups; code adds "Expected delay: about N minutes", and the prompt tells the writer to leave the number out | 2–4 hours | Correct follow-ups, delay always stated | Value may arrive too late |
| Status | If `cancelled`, the notice must say so; otherwise use the fallback | 1–2 hours | Catches the worst error | Wording variants |
| Text, writer down | Template plus relevant sentences copied from the log | 0.5–1 day | Notices still go out | Clumsy or outdated sentences |
| Text, normal use | Smaller model | 0.5 day | Lower price per call | Dropped instructions |

## Current cost

- **Calls:** 25 a day × 30 = 750 a month in winter (from the README).
- **Input:** about 180 tokens per call (estimated from a measured 719-character prompt).
- **Output:** about 120 tokens per call, roughly 50 of them `reasoning` (estimated; no raw replies are saved).
- **Monthly total:** about 135,000 tokens in and 90,000 out.

At a made-up price of $10 in and $50 out per million tokens, that is about $6 a month, or $28 if every call hit the 700-token output cap (estimated). A much larger bill probably has another cause, such as a fixed fee or retries.

**If the bill includes SMS, look there first.** 8 of 9 LLM notices exceed 160 characters, the usual limit for a single SMS. None of the filled templates do (measured).

## What changed while planning

- **Code could write the text too.** I tested copying log sentences that mention connections, ramps or animals. It kept them in all 18 logs, but I chose the keywords after reading these tidy logs. So it became the outage fallback.
- **The timetable delay might arrive late.** So the model's number stays as a backup.

## Strongest remaining objection

If real logs are as tidy as this sample, sentence copying could replace the LLM entirely. To settle it, run both on 50–100 random real logs and have the harbour office mark missing or misleading instructions, without knowing which version is which. Switch only if copying does no worse, including on logs that correct themselves, like L7.

## Next step

Compare the latest invoice with the token estimate above, using your real price. Then delete the `reasoning` line and check when `delay_minutes` gets filled in. If the booking-date bug exists in the live system, fix that before anything else.

No project code was changed.
