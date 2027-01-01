# Razor report: Skerry Line notices
2027-01-01, quick mode

## Verdict

**Keep the LLM for writing the notice. The other two things you ask it for, the delay in minutes and the reasoning, don't need it.** Nothing reads the reasoning, and the timetable system already records the delay. Don't go back to the templates: in your sample they drew three times as many complaints.

Removing both might cut the cost per call by about 40% (estimated). However, at public list prices the whole bill should be only a few dollars a month. **Check the invoice before spending days on this.** If it is much higher, the cause is not in this code.

| Goal | After the first step | At the destination |
|---|---|---|
| "the bill for the notice writer down" | About a third less per call (estimated) | About 40% less (estimated). Going to zero means giving up the written notice |
| "within a few minutes of the radio log, including when the office is closed" | Slightly shorter wait, not measured | Met even if the LLM service fails, once a fallback exists |

**Problems found on the way**

- **Wrong recipients:** bookings are matched by sailing code with no date (`src/ops.js:26`). In a local run, the January SK-1405 notice also went to two passengers from November. Check whether the live lookup has the same gap.
- **No notice on failure:** if the LLM call fails, `src/notify.js:29` throws and nothing catches it. That sailing gets no text and the run stops.
- **Duplicate row:** T5 appears twice, once with the impossible date `2026-01-00`. The dispatcher would text everyone twice for a repeated row.

## Assumptions

- The goal is cost. Volume is 25 incidents a day, about 760 a month (estimated from the README).
- The model behind `NOTICE_WRITER_URL` and its price are unknown. **A much higher price would change the cost advice.**
- `delay_minutes` is available soon after the incident. **If it is filled in only after arrival, step 2 below changes.**
- Missing connection or step-free instructions are costly.

## Jobs

There is one AI call, `src/notify.js:18`, made once per incident.

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Explain the wording (`reasoning`) | `notify.js:9` | Create | **Delete** | No code reads it |
| Delay in minutes (`delay_min`) | `notify.js:7`, used at `dispatch.js:30` | Parse | **Replace**, after one check | The timetable system records it. The LLM differed on 3 of 9 incidents |
| Write the notice (`notice_text`) | `notify.js:8` | Create | **Keep** | Free-text input, read by passengers, and every sampled log held details the templates drop |

## What the sample shows

All measured, on 9 incidents and 18 notices per period. Treat it as a signal.

| | Templates | LLM |
|---|---|---|
| Notices with a complaint | 12 of 18 | 4 of 18 |
| Complaints about a missing instruction | 10 | 1 |
| Notices staff rewrote | 8, all adding missing facts | 2, both only adding the passenger's name |

| Incident | LLM delay | Recorded | Effect |
|---|---|---|---|
| L2 | 25 | 40 | Under the 30-minute limit, so no follow-up was scheduled |
| L5 | 45 | 50 | Follow-up set 5 minutes early |
| L7 | 20 | 0, cancelled | None this time. A figure of 30 or more would have scheduled a follow-up for a cancelled sailing |

Both `wrong_delay` complaints are on L2 and L7. Neither notice states a number of minutes, so correcting the field alone may not stop those complaints. L5's notice gave no length either.

## Options

| Job | Method | Data | Effort (estimated) | Benefit | Main risk |
|---|---|---|---|---|---|
| Reasoning | Delete it from the prompt | None | Under 1 hour | Most of the 40% | Wording could shift, so compare a few notices |
| Delay | Use `incident.delayMinutes` and `incident.status` | Already loaded | 1 to 3 hours | Correct follow-ups | The value may arrive late |
| Notice | Keep the LLM, and give it the recorded delay when known | Already loaded | 1 to 2 hours | Notices that state the delay | The value may be out of date |
| Notice | Smaller model | 50 to 100 past logs, checked by a person | About 1 day | Cents to a few dollars a month | Dropped instructions |
| Notice | Template plus log sentences picked by keyword | More real logs | 1 to 2 days | Removes the call | Silently drops anything phrased in a new way |
| Notice | Old templates alone | None | None | Removes the call | The complaints above return |

Keyword picking looked good here, but I chose the keywords after reading these logs. "Coach" or "wheelchair" would be dropped without warning. It does suit the fallback for failed calls.

## Current cost

Per call: about 210 tokens in and 145 out. This is estimated from a measured average prompt of 634 characters and notice of 194, plus two assumed sentences of reasoning.

| Price used (sourced, input / output per million tokens) | Now, per month (estimated) | After both removals (estimated) |
|---|---|---|
| Claude Haiku 5.5, $0.10 / $0.50 | $0.07 | $0.04 |
| Claude Opus 5.6, $4 / $20 | $2.84 | $1.66 |
| Claude Fable 5.1, $10 / $50 | $7.11 | $4.14 |

These only show scale, because your provider is unknown. Even if every call used its full 700-token output limit, the dearest row would be about $28 a month.

If the invoice is far higher, look for a fixed fee, other users of the same key, or text-message charges. LLM notices average 194 characters and the templates never exceed 160, a common limit for a single text.

## What changed while planning

- **Delay:** my draft replaced it outright. The L2 log says "about half an hour maybe a bit more" and the recorded value is 40, which may have been known only later. I added the check in step 2.
- **Notice:** I dropped the idea of sending simple logs to a template, because none of the 18 was simple enough.

## Strongest remaining objection

The saving may be too small to matter. Correct follow-ups and a working fallback are better reasons to do this.

## Next step

1. **Today:** read the invoice, and delete the `reasoning` line from the prompt.
2. **Check when `delay_minutes` is filled in.**
   - *Within minutes:* use it at `dispatch.js:30`, skip follow-ups for cancelled sailings, then remove `delay_min` from the prompt.
   - *Later:* schedule the follow-up when the value arrives. Keep `delay_min` until that works.
3. **Then:** add the fallback for failed calls, and match bookings by date.

I have not changed any project code.

## Sources

- [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing), opened 2027-01-01
- Project files: `data/*.csv`, `src/*.js`, `README.md`
- Local run of `src/dispatch.js` against a stand-in for the LLM that returned the logged notices. No texts or paid calls were made.
