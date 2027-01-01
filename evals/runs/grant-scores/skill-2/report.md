# Razor report: Eastwell application scoring
2027-01-01, quick mode

## Verdict

The parts that don't need an LLM are the weighted total, shortlist cut-off, ranking, panel pack and input checks. **All of them are already plain code.** The LLM does two jobs in one call, scoring and commenting. Keep it for both, as a draft that a person reviews.

Replacing it would not give you your evenings back: scoring is already automatic, and the evenings go on review. Whether you can safely review less is unknown, because the 2025 data cannot show how good the model's scores are. A blind test can.

| Goal, in your words | After the first step (blind test) | At the destination |
| --- | --- | --- |
| "get our evenings back" | Not met. The test costs some hours. | Partly met: up to about 40% of applications get a short check instead of a full review (estimated from 2025 scores) |
| "a wrong score matters" | You learn how often the model is wrong | Nobody is turned down without a full human review |
| "no budget for new software" | Met | Met |

**Fix before the next round:**

- **The model is sent both rubrics.** `src/score.ts:56` loads all of `rubric.md`, including the old weights and cut-off.
- **One bad reply loses the whole run.** `src/round.ts` saves only after the last application.
- **The three sample applications don't match the spreadsheet.** Each names a different group from the row with the same ID.

## Assumptions

- **Would change the verdict:** you still hold the 2025 application texts, and have no blind scores elsewhere. Any 2026 round used this same form.

## Why the 2025 reviews can't settle it

Reviewers kept 89% of the model's scores (3,202 of 3,600, measured). But:

- **The form opens with the model's answers filled in** (`src/review-ui.ts:49` and `:70`). An unchanged score may mean agreement, or just a click on Save.
- **The rubric changed afterwards.** Current weights and cut-off alone change the shortlist result for 72 of 900 applications (measured), and "need" now asks for different evidence.
- **Only three application texts are in the project.**

A classifier trained on these scores would learn to copy the model.

## The comments need attention

Measured on all 900 rows:

- The model's comments use only 12 different sentences, with no figures or group names.
- 140 comments contradict themselves, for example on local demand.
- Every reviewer comment says the same as the model's, apart from swaps such as "It's" for "It is".

A more useful request is one exact quote per criterion, which code can check against the application.

## Jobs

| Job | Where | Type | Verdict | Why |
| --- | --- | --- | --- | --- |
| Weighted total, cut-off, ranking, panel pack | `src/panel.ts` | Transform | Already code | Nothing to change |
| Score range and comment length checks, reviewer rota | `src/score.ts`, `src/review-ui.ts`, `src/round.ts` | Check | Already code | Nothing to change |
| Score four criteria | `src/score.ts` | Classify, by judgement | Keep, with review | No independent scores to train or test a replacement |
| Write the comment | `src/score.ts` | Create | Keep, but change the request | Needs reading; shares the scoring call, so removing it alone saves little |
| Budget arithmetic | Not done today | Check | Add as code (optional) | Needs cost lines and other income as separate form fields |

## Options

Effort figures are estimates for a part-time TypeScript volunteer.

| Job | Method | Data | Effort | Benefit | Main risk |
| --- | --- | --- | --- | --- | --- |
| Scores | Blind test, then short checks for clear passes | 100 applications scored blind by both of you | Scoring: time the first 20. Code: 1–2 weekends | The only option here that could return evenings | The model fails the test |
| Scores | Keyword rules | None | 1–2 weekends | None for evenings | Rewards groups that use the right words |
| Scores | Small classifier | Hundreds of blind scores on the current rubric | Several weekends, plus labelling | None beyond the current model | Nobody to maintain it |
| Comment | One checked quote per criterion | None | 1 weekend | Reviewers can check a score against its evidence | A real quote can still be a poor reason |
| Comment | Tick-box sentences | The 12 existing sentences | 1 weekend | Consistent wording | Just as generic as now |
| Budget | Form fields plus a sum check | New form fields before March | 1–2 weekends | Catches totals that don't add up | Cannot judge "realistic" |

Cost is unlikely to matter: about 900 calls a year (README), or roughly 0.6 million tokens (estimated from the prompt and samples). The model and its price are not in the project.

## The blind test

1. Pick 100 applications from 2025 at random. Both of you score them separately on the current rubric, without seeing any earlier scores.
2. Run the model on the same 100, without the old rubric, and compare all three sets.

**Agree the pass rule first.** I suggest:

- The model differs from each of you no more than you differ from each other.
- No application the model puts at 3.5 or above falls below 3.0 on your average scores.

In 2025, 364 of 900 reached 3.5 on current weights (measured), so expect about 40 in the test. Even with no failures, the true failure rate could be around 7% (estimated).

**If it passes,** those applications get a short check and the rest a full review. This weakens a safeguard, since every application gets the same review today. Tell the panel, and still fully review a random one in ten with the model's scores hidden.

**If it fails,** keep full review and open the form blank.

## What changed while planning

My draft took the 89% agreement as evidence for reviewing less. The pre-filled form overturned that. The strongest remaining objection is that the test takes hours you are short of.

## Next step

Move the old rubric out of `rubric.md`. Then each of you scores the same 20 applications from 2025 blind and notes the time taken.
