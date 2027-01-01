# Which parts of Brindle call intake don't need an LLM?

2027-01-01, quick mode. No project code was changed.

## Verdict

**Probably none of it needs an LLM, and one part can go today.** The app makes one model call that does three jobs.

The bill falls substantially only when the reason **and** the brief both leave, because they share one call.

**The main doubt is the export.** It contains only 62 distinct wordings once addresses and digits are masked, and each wording always has the same agent code. Real calls are unlikely to be that tidy, so the perfect classifier score below is not a forecast. Live accuracy is unknown until tested.

| Goal | After the first step (lookup) | At the destination |
|---|---|---|
| Model bill down this quarter | Barely changes | No model calls, or only the unclear share |
| Right crew sent | Job type always follows the agent's code | Same |
| Agents keep their opening brief | Unchanged | Same style, with no invented house numbers |
| No long labelling project | Met | Met: wrap-up codes are the labels |

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Work-order type | `src/intake.ts`, used in `src/server.ts` and `src/dispatch.ts` | **Replace now** | Each reason has exactly one type in `data/work_orders.csv` |
| Reason code | `src/intake.ts`, shown by `src/desktop.ts` | **Hybrid, then replace if the live test passes** | Fixed list of 20; agents' wrap-up codes can train a small classifier |
| Brief | `src/intake.ts`, shown by `src/desktop.ts` | **Replace together with the reason, after a coach check** | One fixed sentence pair per reason, plus the address, covers all 12,000 stored briefs |

## What I measured

| Check on the 12,000-call export | Result |
|---|---|
| Model's reason matches the agent's | 89.4% (1,268 differ) |
| Differences that would also change the crew | 255 calls (2.1%) |
| Agent chose burst main or sewage flood, model said something else | 75 of 821 |
| Distinct brief templates | 20, one per model reason |
| Briefs giving a house number that is not in the transcript | 364 (3.0%) |
| "Account ending" digits given by the caller that reached the brief | 0 of 325 |

| Method for the reason code | Matches agent | Model on the same calls |
|---|---|---|
| Keywords from the code descriptions, untuned | 74.8% | 89.4% |
| Classifier, random 20% held out | 100% | 89.4% |
| Classifier, misheard words ("leader" for "leak") never seen in training | 100% | 89.9% |
| Classifier, each whole wording held out | 1.5% | 89.4% |

The last row is deliberately harsh: each reason has only two basic wordings, so hiding one removes half of what the classifier can learn. No answer there reached 70% confidence, so a cut-off would have sent every unfamiliar call to the model.

## Work order: fix this first

Today the job is created at wrap-up, after the agent has chosen a code, but it uses the type the model picked when the call opened. Look up the type from `agentReason` instead. Dispatch happens no later than now.

At 900 calls a day, that is about 95 corrected job types a day, of which about 19 would have gone to a different crew (estimates). This assumes the model's work order matches its reason, because the export omits it. Then remove `work_order` from the prompt and reply check.

## Brief: what is and isn't known

Templates reproduce today's text apart from the unsupported house numbers, and a better reason code means fewer wrong briefs. But nobody has scored whether today's briefs are good. Before switching, have a coach compare about 200 random live pairs without knowing which is which, marking anything false or missing: about two hours (estimate).

Wording fixes:

- The "no water" brief says the neighbours are affected too. In 404 of 697 cases the transcript doesn't say so. Make it a question.
- Copy the address exactly as the caller gave it.

## Plan for two developers, six weeks

Start today with step 1, and request the export for step 2.

| Step | Effort (estimated) | Move on when |
|---|---|---|
| 1. Work-order lookup | 0.5–1 day | Every code maps to the right job in tests |
| 2. Export recent raw calls with agent codes, and repeat the tests | 1–3 days | Real variety is known |
| 3. Classifier and templates, behind a setting that switches back | 5–8 days | Runs beside the model without being shown |
| 4. Silent comparison on live calls | 2 weeks elapsed | The switch rule below is met |
| 5. Switch, with unclear calls going to the model | 3–5 days | Fallback share and agent corrections stay steady |

**Switch rule**, to agree before step 4:

- On at least 6,300 calls (one week), the classifier matches agents at least as often as the model does.
- It misses no more burst mains and sewage floods than the model.
- The coach check finds the template briefs no worse.

Afterwards, track how often agents change the suggested code, and retrain when that rises. Drop the model once unclear calls are rare enough to show agents only the transcript.

## Current cost

About 27,000 calls a month, at roughly 500 input and 40 output tokens each (estimated from character counts). The price of `bw-call-1` isn't in the project, so the saving in money is unknown. If 10% of calls still need the model, the bill falls by about 90% (estimate).

## Assumptions

- **Could change the verdict:** live calls resemble the export, and stored briefs are what agents actually saw.
- Agents' codes are correct, although they see the model's suggestion first.
- You may train on stored transcripts.

## Strongest remaining objection

If live callers ramble or raise two problems, many calls may still go to the model, and templates may lose useful detail. Step 2 tests this early.

## Other bugs noticed

- A failed model call isn't caught in `POST /calls`. The desktop doesn't open, and the server may stop, losing open calls held in memory (read from the code, not run).
- Submitting wrap-up twice creates two jobs.
