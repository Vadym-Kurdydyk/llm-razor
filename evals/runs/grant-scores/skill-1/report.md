# Which parts of this project don't need an LLM?

31 December 2026. Numbers are measured from this folder unless marked as estimates.

## Verdict

**Totals, shortlisting, ranking and the panel pack don't need an LLM, and already don't use one. Basic budget and completeness checks could also be plain code. Scoring and the comment should stay with the LLM, as drafts that a person checks.**

Replacing the model wouldn't give you your evenings back. It already scores automatically; the evenings go on reviewing. Reviewing some applications more lightly would save time, but nothing here yet shows that is safe. A blind test on 60 applications, before March, would give a first answer.

| Your goal | After the first step (blind test) | At the destination |
| --- | --- | --- |
| "Get our evenings back" | No saving yet; costs about 10 hours each (estimate) | A short check instead of a full review for up to 364 of 900 applications (40%), if the test supports it |
| "A wrong score matters" | You learn how often the model is wrong | Everyone near or below the cut-off still gets a full review |
| "No budget for new software" | Met | Met |

## Jobs

| Job | Where | Needs an LLM? | Why |
| --- | --- | --- | --- |
| Weighted total, cut-off, ranking, panel pack | `src/panel.ts` | **No**, already code | Arithmetic and a template |
| Checking that scores are whole numbers from 1 to 5 | `src/score.ts`, `src/review-ui.ts` | **No**, already code | Simple rule |
| Do the costs add up? Is there other income, past work, a named partner? | Inside the scoring prompt | **No**, if the web form asks for them as separate fields | Code can check that facts are present, but not whether costs are realistic or evidence is convincing |
| Four rubric scores | `src/score.ts` | **Yes, keep** as a draft | Needs judgement, and there is no reliable data to train or test a replacement |
| Panel comment | `src/score.ts` | **Yes, keep**, but fix it | Must reflect what each application says |

## Why the 2025 reviews can't train or test a replacement

- **The reviewer scores aren't independent.** The form opens with the model's scores selected and its comment filled in (`src/review-ui.ts:36`). Reviewers left 3,202 of 3,600 scores (89%) unchanged. The model may be good, or people may accept what is already there.
- **They use the old rubric.** Weights, cut-off and the meaning of need, impact, capacity and budget have since changed. Applying the new weights and cut-off to the same reviewer scores changes 72 shortlist decisions.
- **The application text is missing or mismatched.** Only three texts are here, and all three name a different organisation, title and amount from the CSV row with the same ID.

Review still matters: reviewers' changes moved 48 of 900 applications across the 2025 cut-off.

## The comments need attention

- All 900 model comments are built from the same 12 sentences. None mentions a detail specific to the applicant.
- 143 contradict themselves, for example calling costs realistic and also saying budget lines have no quotes. All 143 survived review.
- Reviewers changed only wording ("It is" to "It's"), never the substance.

Ask the model to quote the application for each point. Plain code can then confirm each quote is really there.

## Problems to fix before the next round

1. **The model is sent both rubrics.** `src/score.ts:56` sends all of `rubric.md`. Move the old version to another file.
2. **`npm run score-round` doesn't work from this folder.** It stops with "Cannot find module `src/score.js`", and nothing calls `scoreRound` anyway.
3. **One failed request loses the whole run**, because results are saved only at the end (`src/round.ts:27`). Save after each application.

## Next step: the blind test

1. Pick 60 past applications at random and get their full text.
2. Both of you score all 60 separately on the current rubric, without seeing the model's scores or each other's. Note the minutes each one takes.
3. Run the model on the same 60 with only the current rubric.
4. Compare shortlist decisions: model against each of you, and the two of you against each other.

**Agree the rule first.** I suggest a short check only where the model's total is 3.5 or higher, and only if neither of you scored any such application below 3.0. In the 2025 data, on the new weights, reviewers put none of the model's 364 such applications below 3.0, but they had seen its scores.

**This would remove a safeguard:** today a person reviews every application. Keep full reviews for everything below 3.5, so nobody is turned down on the model's word. For those, open the form blank and show the model's scores after saving.

| Work for the volunteer | Effort (estimate) |
| --- | --- |
| Fix the three problems above | 1 weekend |
| Blank form, with model scores shown after saving | 1 weekend |
| Quotes in comments, checked by code | 1–2 weekends |
| Extra form fields and checks | 1–2 weekends, depending on the web form |

## Strongest objection to this plan

Sixty applications is a small test. About 25 would score 3.5 or higher (estimate), and even with no errors among them the true error rate could be about 11%. So a pass only justifies trying short checks for one round, with a random 1 in 10 still reviewed fully and blind.

## Assumptions

- **Could change the verdict:** the evenings go on reviewing, not on other admin. The timings in the test will show this.
- **Could change the verdict:** no reviews from 2026 exist. If they do, they may use the new rubric, but a pre-filled form would undermine them too.
- Time matters more than model cost, which I couldn't estimate: the project names no model or price.
- About 10 minutes to score one application.

No replacement was tested, and no project code was changed.
