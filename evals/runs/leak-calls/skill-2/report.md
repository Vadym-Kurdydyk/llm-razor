# Which parts of Brindle Water call intake don't need an LLM?

2027-01-01. Based on the code and the 12,000-call export. No project code was changed.

## Verdict

**On the calls in your export, none of the three jobs needs the LLM.** The work order is a table lookup, the reason can come from a small local classifier, and the brief is one of 20 fixed sentences.

**Keep the LLM as a fallback for calls the classifier is unsure about.** The export contains only 62 different wordings, and the classifier is poor on wording it has not seen. The share of live calls needing the fallback decides the saving, and is unknown until tested.

**First step: fix the work order this week.** Dispatch uses the model's opening guess even when the agent has since chosen a different reason. This sends fewer wrong crews but barely changes the bill, which falls only when the reason and brief both leave the model.

| Goal | After the first step | At the destination |
|---|---|---|
| Lower model bill this quarter | Slightly shorter prompt | Falls roughly in line with the share of calls handled locally |
| Fewer wrong crews | Type follows the agent's final code | Same |
| Keep the brief | Unchanged | Same sentences, filled in by code |
| No long labelling project | None needed | None needed: agents already label every call |

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Work order | `src/server.ts:50` | **Replace** with a lookup | `work_orders.csv` maps each reason to exactly one type |
| Reason | `src/intake.ts:55` | **Hybrid**: classifier, LLM when unsure | Beat the LLM on familiar wording, failed on new wording |
| Brief | `src/intake.ts:57` | **Hybrid**: template, LLM when the reason is unsure | All 12,000 stored briefs fit 20 templates, one per reason |

## What I measured

The agent's wrap-up code is treated as the right answer.

| Test | Small classifier | Current LLM |
|---|---|---|
| Random 20% held out (2,400 calls) | 100% (99.8–100) | 90.3% (89.0–91.4) |
| Last 20% of the file (2,400 calls) | 100% (99.8–100) | 90.1% (88.8–91.2) |
| Exact wording never seen, 62 groups | 44.5% | 89.4% |
| Wording and its mis-transcribed variants never seen, 40 groups | 5.9% | 89.4% |

- **Confidence is a usable gate.** At a 0.8 cut-off, the classifier made no wrong confident answers in either unseen-wording test. It accepted 43% and 0% of those calls, and every call in the random test. I picked the cut-off on these same tests, so confirm it on live calls.
- **Which row resembles live traffic?** The first two, if live calls look like the export. The last two are deliberately harsh.
- **Work orders:** the model's reason differs from the agent's on 1,268 calls (10.6%), each implying a different work-order type. On 255 (2.1%) the crew differs too. The export omits the model's work order, so this assumes it matched the model's reason.
- **Briefs:** filling the template from the transcript reproduces 10,932 of 12,000 exactly. The other 1,068 differ only by a house number. In 364 of those, the brief gives a number the transcript lacks. The model sees only the transcript, so those numbers look invented.
- **Speed:** about 0.01 ms per call, in plain JavaScript with no libraries.

## Plan

Effort is estimated in developer days, and fits the six weeks.

| Step | Work | Effort |
|---|---|---|
| 1. Work order | At wrap-up, look the type up from `agentReason`. Then drop `work_order` from the prompt and the reply check in `src/llm.ts` | 1–2 days |
| 2. Classifier and templates | Word and word-pair classifier in TypeScript, trained on agent codes. Fill the brief from the 20 templates, using the `address` field the phone system already sends | 5–8 days |
| 3. Shadow run | Run both on live calls for two weeks. Agents still see the LLM's answer | 2–3 days of work |
| 4. Switch | Behind a setting that returns every call to the LLM | 1–2 days |
| Upkeep | Retrain monthly, and watch agreement with agents and the fallback share | About half a day a month |

Step 1 adds no delay: jobs are already created at wrap-up, after the agent picks the code.

**Switch when**, on the live shadow calls the classifier would handle:

- it agrees with agents at least as often as the LLM does on the same calls
- it misses no more `burst_main` and `sewage_flood` calls than the LLM does (the LLM missed 75 of 821 in the export)
- about 100 side-by-side briefs, checked by a few agents, show no loss

If too few calls pass the cut-off to matter, retrain on the shadow calls. If that fails, keep the LLM for the reason and brief.

## Cost

About 27,000 calls a month (estimated from the README's 900 a day). The price of `bw-call-1` is not in the project, so I give no money figure:

`monthly saving ≈ current bill × share of calls handled locally`

Step 1 cuts roughly a sixth of the prompt (estimated from character counts).

## Strongest objection

The export may not represent live calls. Its transcripts average 14 words and never exceed 18, and every wording always gets the same agent code. If the export was cleaned or shortened, the 100% will not hold. The shadow run tests this before agents depend on it.

Brief quality has also never been scored. The template matches today's briefs, which does not prove today's briefs are good.

## Assumptions

- **Could change the verdict:** the export resembles live transcripts.
- **Could change the verdict:** agent codes are right. Agents see the model's suggestion first, which may sway them.

## Problems noticed in the code

Found by reading, not by running it.

- `src/server.ts:20` does not catch a failed model call. With Express 4 and current Node defaults, one gateway error can stop the server and lose every open call.
- The prompt asks for account details, but none of the 770 transcripts with account digits has them in its brief. The template can add them.

## Next step

Change `src/server.ts:50` to look up the work order from the agent's code, with a test where the agent overrides the model. Meanwhile, pull a few hundred raw live transcripts and check whether they look like the export.
