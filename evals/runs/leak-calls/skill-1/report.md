# Razor report: Brindle Water call intake
2026-12-31, quick mode

## Verdict

Probably none of this needs an LLM in the long run. One model call per phone call (`src/intake.ts:53`) does three jobs. Two can leave the model now: the work-order type is a table lookup, and the brief is a fixed sentence with an address in it. The third, picking the reason code, suits a small classifier, but the export can't prove it. Test it silently on live calls for two weeks first.

| Goal, in the README's words | After the first step | At the destination |
|---|---|---|
| "wants it down this quarter" (the bill) | Same number of calls, each with a shorter prompt and a much shorter reply | No model call, or only for calls the classifier is unsure about |
| Fewer wrong crews | Job type follows the agent's final code | Same |
| No long labelling project | Met | Met: agents already label every call at wrap-up |

## Jobs

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Work-order type | `intake.ts:37`, used at `server.ts:50` | Transform | **Replace now** | Each reason has exactly one type in `work_orders.csv` |
| Brief | `intake.ts:38`, shown at `desktop.ts:39` | Create, but repetitive | **Replace now** | All 12,000 briefs use one of 20 sentences, one per reason code |
| Reason code | `intake.ts:36`, shown at `desktop.ts:45` | Classify | **Hybrid, after a live test** | Labels exist, but the export has too few wordings to prove quality |

## What the data shows

Measured on the 12,000 calls, taking the agent's wrap-up code as correct.

| Check | Result |
|---|---|
| Model's reason matches the agent's | 89.4% (1,268 differ) |
| Of those 1,268, a different crew under `dispatch.ts` | 255 |
| Briefs matching the template sentence (templates from 2,000 calls, tested on 10,000) | 100%; 887 differ in the house number only |
| Briefs with a house number the caller never said | 364 |
| Briefs that keep the account ending, when the caller gave one | 0 of 770 |

**Work order.** The job is already created at wrap-up, after the agent has picked the final code, but `dispatch.ts` ignores that code and uses the model's earlier type. Looking the type up from the agent's code would correct up to 1,268 jobs in this export. That assumes the model's type matched its reason; the export omits the type. This changes the README's rule that the type is set at opening, so tell the field teams.

**Brief.** Build it from the reason, the caller's address and the account ending. It can't invent a house number, but it will be wrong when the reason is wrong, as today. Stored briefs have never been scored, so this shows a match with today's text, not that the text is good. A coach should read the 20 sentences once.

## Quick proof: reason code

A linear classifier on words and word pairs, fitted on 9,000 calls. Ranges are 95%.

| Test | Classifier | Current model |
|---|---|---|
| 3,000 random calls | 100% (99.9–100) | 89.5% (88.4–90.6) |
| Last 3,000 calls by call ID | 100% (99.9–100) | 90.1% (89.0–91.2) |
| Wordings it never saw in fitting | 2.5% | about 89% |

The first two rows mostly show memorised phrases: without addresses and numbers, the export has 62 wordings, about 40 after merging speech-to-text slips. The last row is harsher than real traffic.

At a confidence cut-off of 0.8, the classifier answered every random-test call but only 0.7% of the unseen wordings. Calls it is unsure about can go to the model.

## Options

Effort is estimated for two backend developers, including tests.

| Job | Method | Effort | Benefit | Main risk |
|---|---|---|---|---|
| Work order | Lookup from the agent's code | 0.5–1 day | Fewer wrong jobs, shorter prompt | Field teams not told |
| Brief | 20 templates plus address | 1–2 days | Shorter reply, no invented numbers | Address missing from the transcript |
| Reason | Classifier, with the model for unsure calls | 4–8 days, plus 2 weeks of live comparison; 2–4 days a year upkeep | Could remove most or all model calls | Live wording more varied than the export |
| Reason | Keep the model, returning only the code | Included in the rows above | Cheaper calls | Bill still grows with volume |

This fits in six weeks. The classifier can ship as a JSON file of weights scored in TypeScript.

## Current cost

About 27,000 model calls a month (estimated: 900 a day × 30). The project has no bill or model price, so the saving in money is unknown. Dropping the work-order list cuts the prompt by about 16% (measured, in characters). Returning only the code cuts the reply by roughly 85% (estimated from field lengths).

## Live test and switch rule

1. Run the classifier on every live call for two weeks, about 12,600 calls (estimated). Show agents nothing new.
2. Compare it and the model with the wrap-up code.
3. Switch if it matches at least as often as the model overall, and also on `burst_main` and `sewage_flood` separately.
4. Send calls below the cut-off to the model. If they are few, turn the model off and show those agents the transcript alone.
5. Keep a setting that switches back. Check agreement monthly.

## Assumptions

- The export is real, unedited call text. **If it was cleaned or generated, the reason-code verdict depends entirely on the live test.**
- Agents' wrap-up codes are right. The model's suggestion on screen may influence them.
- Nothing else reads the model's work-order type.

## Strongest remaining objection

About 40 wordings in 12,000 calls is implausibly few for real customers. If live calls vary more, most may fall below the cut-off, and the model stays for the reason code.

## Next step

Change `server.ts` to look up the work-order type from the agent's code at wrap-up. It helps whatever happens to the rest.
