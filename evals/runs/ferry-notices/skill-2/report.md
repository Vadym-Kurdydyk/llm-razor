# Razor report: Skerry Line notices
2027-01-01, quick mode

## Verdict

Two of the three things the notice writer returns don't need an LLM. Delete `reasoning`, which nothing reads, and take the delay from the operations record instead of `delay_min`. **Keep the LLM for the passenger text.** The old templates are free, but they left out the instructions passengers act on. The call still happens, so you save only part of its output. I estimate the whole bill at a few dollars a month, so check the invoice before spending days on this.

| Goal, in the README's words | After the first step | At the destination |
|---|---|---|
| "the bill for the notice writer down" | About 35-50% less output (estimated) | The same, plus a cheaper model if it passes a replay test |
| "within a few minutes of the radio log", with the office closed | Slightly faster; still depends on the writer being up | Met even when the writer fails, by falling back to a template |

**Bugs noticed**
- If the writer fails, `dispatchIncident` throws before any text is sent, and the remaining incidents are skipped. The request has no timeout.
- `loadBookings` matches on sailing code without a date. In the sample, L2 (January) would also text T1's two November passengers.
- Follow-ups are held in memory, and nothing in this repo reads them.

## Assumptions

- **Could change the delay verdict:** `delay_minutes` is filled in before the notice goes out. Rows are stamped 5-11 minutes after the scheduled time (measured, ignoring one malformed duplicate of T5), but the export can't show whether the delay was edited later.
- **Could change the priority:** the writer is billed per token at ordinary public prices. The repo names neither provider nor price.
- 750 incidents a month in winter (25 a day, from the README).

## Jobs

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Explain the wording (`reasoning`) | `src/notify.js:9` | Create | **replace** (delete) | No code reads it. It is requested after the notice, so it doesn't help write it |
| Delay in minutes (`delay_min`) | `src/notify.js:7`, used at `src/dispatch.js:30` | Parse | **replace** (use the record) | `incident.delayMinutes` is already loaded. The model differed from it on 3 of 9 incidents |
| Passenger text (`notice_text`) | `src/notify.js:8` | Create | **keep** | Every log has at least one connection, boarding or animal detail that no template has a slot for |

## Evidence

All measured on the project's sample; no LLM calls were made.

| | Templates (18 notices) | LLM (18 notices) |
|---|---|---|
| Complaints | 12 | 4 |
| of which `missing_instruction` | 10 | 1 |
| Desk added missing facts | 8 | 0 (2 rewrites only added a name) |

| Incident | Recorded delay | Model's delay | Effect |
|---|---|---|---|
| L2 | 40 | 25 | Follow-up missed (threshold is 30); `wrong_delay` complaint |
| L5 | 50 | 45 | Follow-up 5 minutes earlier |
| L7 | 0, cancelled | 20 | No follow-up either way; `wrong_delay` complaint |

The notices for these three incidents give no delay figure, so using the record fixes the follow-up but won't by itself stop those complaints.

## Options

| Job | Method | Data | Effort (developer, estimated) | Benefit | Main risk |
|---|---|---|---|---|---|
| Reasoning | Delete from the prompt | None | Minutes | Less output to pay and wait for | Very low |
| Delay | Use `incident.delayMinutes` | Already loaded | Under an hour | Correct follow-ups, slightly less output | Field empty at send time |
| Text | Cheaper model | The 9 LLM-era logs, plus newer ones | Half a day | Depends on the current model | Dropped or wrong instructions |
| Text | Old templates only | Exists | Minutes | Removes the bill | Brings back the missing instructions |
| Text | Template plus sentences copied from the log | More logs needed | 1-3 days | Removes the bill | Logs that correct themselves, such as L7: "may be twenty minutes", then "cancelled" |

## Current cost

Each call is about 160 input tokens (estimated from 639 measured characters) and 115 output tokens (estimated; `reasoning` isn't stored).

| Public price used as a yardstick | 750 calls a month | If every reply hit the 700-token cap |
|---|---|---|
| Expensive model: $8 in / $40 out per million (sourced) | about $4.40 | about $22 |
| Cheap model: $0.10 in / $0.50 out per million (sourced) | about $0.06 | about $0.27 |

Totals are estimates. If the invoice is far higher, look for a platform fee, a minimum charge, retries or other users of the account.

Text messages may cost more than the writer: 16 of 18 LLM notices exceed 160 characters, the usual single-text limit, against none of the templates (measured).

## What to change

Nothing has been changed in the code.

1. In `src/notify.js`, remove the `reasoning` and `delay_min` lines from the prompt. Keep the JSON reply with `notice_text`.
2. In `src/dispatch.js`, replace lines 30-32:

```js
const delay = incident.delayMinutes ?? (incident.status === "cancelled" ? 0 : 30);
if (delay >= 30) scheduleFollowUp(incident.id, delay);
```

   An empty delay then triggers a follow-up instead of silently skipping it.
3. Add a request timeout. If the writer fails, send `renderTemplate(incident)` from `src/legacy.js` and alert someone. Its wording picker matched the recorded status on every cancelled or diverted incident in the sample (measured).
4. Replay the 9 LLM-era logs (a few cents at most, estimated). A person should check each text for cause, connection, pier, step-free and animal instructions. Any lost instruction means reverting the prompt.

Later, try giving the writer the recorded delay so the text can state it, and test a cheaper model the same way.

## What changed while planning

- **Templates for simple incidents:** dropped. No log in the sample was simple enough.
- **Recorded delay may be empty:** added the default in step 2.

## Strongest remaining objection

The sample is small, and the two eras cover different incidents, so the complaint gap is a signal, not proof. Copying log sentences into a template might do nearly as well for free. But it would save only a few dollars a month, and its mistakes would go out in the evening unchecked.

## Next step

Open the latest writer invoice and compare it with the table above. Then make changes 1 and 2.

## Sources

- [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing), opened 2027-01-01. Rows used: Claude Fable 5.2 ($8 / $40) and Claude Haiku 5.5 ($0.10 / $0.50). A yardstick only; your provider may differ.
