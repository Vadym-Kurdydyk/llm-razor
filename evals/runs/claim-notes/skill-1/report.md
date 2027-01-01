# Which parts of claim-notes don't need an LLM?

2026-12-31, quick mode (no paid calls, no project code changed)

## Verdict

Only one job needs a language model today: choosing the peril code from the policyholder's words. The reserve note can be deleted, and the claim number doesn't need to wait for the model.

- **First step:** delete the note, show the claim number before calling the model, and ask only for the code.
- **Destination:** a smaller hosted model that returns only the code, if it passes the test under "Next step". That is untested. A free local classifier is the other candidate.

| Goal | After the first step | At the destination |
|---|---|---|
| "a cheaper first pass" | Same price per token, fewer output tokens | Lower price per token as well |
| Policyholders "sit on the confirmation page for a few seconds" | Met: the page no longer waits for the model | Met |
| Right reserve before the visit (implied) | Probably unchanged (87.7% correct in the export); check, because the prompt changes | Must be no worse; the test decides |

**Bugs noticed**

- If the model call fails or returns an unknown code, `openClaim` throws and the policyholder gets no claim number (`src/triage.js:50-57`).
- Claim numbers restart at 48001 whenever the process restarts (`src/intake.js:10`).

## Assumptions

- Nobody reads `var/reserve-notes.log`. No code does. **If someone does, keep a note, but build it from a template.**
- The portal needs only the claim number straight away, not the code or reserve.
- An acceptable replacement is at most 3 percentage points worse than today's model.

## Jobs

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Write the reserve note | `src/triage.js:31` | Create | **Delete** | It is only written to a log. The reserve comes from `data/reserves.csv` |
| Issue the claim number | `src/intake.js:30-31` | Plain code | **No LLM** | The number exists before the model is called, but is returned after |
| Set and correct the reserve | `src/reserve.js`, `src/close.js` | Table lookup | **No LLM** (already so) | All 10,000 amounts in the export match the table (measured) |
| Choose the peril code | `src/triage.js:30` | Classify | **Keep an LLM, try a smaller one** | Phrase lists fail, and the local classifier is unproven on new wording |

## What I measured

Scored against the adjuster's code, on `data/claims.csv`:

| Method | Test | Correct |
|---|---|---|
| Current model | All 5,000 claims | 87.7% |
| Phrase lists | All 5,000 claims | 31.6% (42.5% got no code) |
| Local classifier (linear model on words, plain Node) | Random split, 5 folds | 100% |
| Local classifier | Fitted on Jan–Sep, tested on Oct–Dec | 100% (current model: 86.3%) |
| Local classifier | Wordings it had never seen, 3 runs | 58–63% |

**Don't trust the 100%.** The unseen-wording test overturned it. The export doesn't look like raw portal traffic:

- Ignoring room names, the 5,000 claims use only 63 wordings.
- Each peril has exactly 625 claims.
- Every text is a single sentence, while the README says one to four.

So the classifier had seen every wording before. Real traffic probably lands between the two results, and the current model's 87.7% may differ there too.

**Don't revive the phrase lists.** When they gave a code, it was right only 55% of the time.

**The current model is inconsistent.** Of 496 repeated texts, 346 received different codes on different claims. For all 63 wordings, its most common answer was the right one. The request sets no temperature, so try 0 if the provider supports it.

## Options for the peril code

| Method | Data | Contractor effort (estimated) | Benefit | Main risk |
|---|---|---|---|---|
| Smaller hosted model, code only | 300 raw claims for testing | 2–4 days | Cheaper per call, little upkeep | Accuracy unknown until tested |
| Local classifier, unsure cases to the LLM | Raw claims with adjuster codes | 1–2 weeks | Fewest paid calls | Confident mistakes on new wording |
| Current model, code only, temperature 0 | Same 300 claims | About 1 day | Possibly more accurate | Same price per token |

## Current cost

- **Calls:** 400 a week, about 1,730 a month.
- **Tokens:** about 185 in and 60 out per call, or 0.4 million a month (estimated from text length).
- **Bill:** about $0.40 a month for every $1 per million tokens (estimated).

Your price isn't in the project. **Compare this with the invoice first.** If the bill is much larger, something else is probably causing it. If not, token savings alone won't repay three weeks' work.

Wrong codes matter more. In the export, 613 claims opened with the wrong reserve, off by 4,629 on average (measured).

## Strongest remaining objection

If real claims are as repetitive as the export, the local classifier would be hard to beat, and it costs nothing per call.

## Next step

**Start with the first step** (estimated 1–3 days). The code and reserve would then arrive shortly after the claim number, so save the claim before calling the model, retry failures, and alert someone if a claim has no reserve by the end of the day.

**Then run one test.** Score the current model, a smaller model and the local classifier on 300 random closed claims, raw from the portal, with adjuster codes. Policyholder text would go to any new provider, so get approval first.

- Switch if a candidate is no more than 3 points worse and doesn't miss more fire claims, the costliest code to miss.
- 300 claims settle only a clear gap; a close one needs about 900.
- Keep the model choice in a setting so you can switch back.
