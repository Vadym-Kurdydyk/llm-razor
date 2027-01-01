# Which parts of the scoring project don't need an LLM

## Short answer

Most of it doesn't. An LLM is only useful where someone has to read free text and judge it.

| Part | Needs an LLM? | What to use |
| --- | --- | --- |
| Weighted totals, cut-off, ranking, panel pack (`src/panel.ts`) | No | Keep the existing code |
| Review page, score validation, sharing work between reviewers (`src/review-ui.ts`, `src/round.ts`) | No | Keep the existing code |
| Completeness checks, budget sums, possible duplicates | No | New code, fed by web form fields |
| **Budget** score (15%) | Mostly no | Code checks the itemising, the sums and other income. The finance lead judges whether costs are realistic |
| **Capacity** score (20%) | Partly | Form fields for past projects and named partners. A person judges whether they are similar enough |
| **Impact** score (30%) | Partly | Form fields for who benefits and how many. Judging how the group will know it worked means reading |
| **Need** score (35%) | Yes, or a person | Judging evidence that local people asked for this means reading |
| Draft comment for the panel | Yes, or a person | Must be specific to the application, and checked by a reviewer |
| Final scores and shortlist | No | Reviewers decide the scores, and code applies the cut-off |

**Recommendation:** move the budget and factual checks into the web form and code before the next round opens. Keep the LLM as a reading aid for need, impact, capacity and the comment. Don't let it set scores unreviewed: the 2025 data can't show that it scores well.

## What code can take over

Adding these fields to the web form replaces guesswork about prose with facts:

| Form field | What code does with it |
| --- | --- |
| Budget table: item, cost, quote attached (yes/no) | Adds it up, compares it with the amount requested, and lists items without quotes |
| Other income: source and amount | Shows whether the grant is the only income |
| Similar project run before: what and when | Shows it beside the capacity score, and flags a blank |
| Partner organisations: name and what they have run | Same |
| Number of people who will benefit, and who they are | Shows it beside the impact score, and flags a blank |

The example applications show why this helps:

- **ECF-2025-0117** asks for £2,400 "plus £300 for spare parts". It is unclear whether the request is £2,400 or £2,700. A budget table would settle that.
- **ECF-2025-0342** names three kinds of cost but gives no figures for them. Code would catch that at submission, when the group can still fix it.

Code should flag problems and leave the score to a reviewer. A complete table can still contain unrealistic costs.

Code can also list possible duplicates. In 2025, 477 applications shared an organisation and title with at least one other. Only four of those (two pairs) also asked for the same amount, so most are probably separate requests. A reviewer should look at the list, and nothing should be rejected automatically.

## What still needs reading

Keyword rules won't work for need, or for how a group will measure its impact. "Our waiting list has grown to 46 households" is evidence of demand, and "young people have nowhere to go" is the group's own view. Telling them apart takes a reader, either a person or an LLM.

A conventional trained classifier isn't a good alternative now. The 2025 scores use the old rubric and were influenced by the model (see below). The project folder also has only three application texts, and nobody on the team has trained a model.

## Why the 2025 data doesn't show that the model scores well

Reviewers kept 3,202 of 3,600 model scores (89%). That looks like strong agreement, but it isn't independent evidence:

- **Reviewers started from the model's answer.** `src/review-ui.ts` shows the model's scores and comment, then fills in the form with them. Pressing Save without reading would count as full agreement.
- **The comments show little sign of independent review.** All 900 reviewer comments match the model's, apart from six small wording swaps such as "It is" to "It's". Even in the 346 applications where a score changed, the substance of the comment did not.
- **Errors got through.** 214 comments contradict themselves, for example "Costs are itemised and look realistic" alongside "Several budget lines have no quotes behind them". All 214 stayed in the reviewer's version.
- **The comments are generic.** All 900 model comments are built from the same 12 sentences, and 298 repeat a sentence within one comment.
- **The rubric has changed.** The 2025 scores used the earlier rubric. Need now asks for evidence from local people, so old scores can't be converted by changing the weights.

Reviewer changes still mattered. They moved 48 applications across the 2025 cut-off of 2.8, even though no score changed by more than one point. That is a good reason to keep a person deciding.

## What to do, in order

1. **Fix the prompt.** `src/score.ts` sends all of `rubric.md`, which contains both the current and the old rubric. Move the old version to a separate file so the model sees only the current one.
2. **Add the form fields and code checks** before the round opens in March. Show the results on the review page.
3. **Stop pre-filling the review form.** Leave the scores and comment blank, and show the model's version only after the reviewer has saved their own.
4. **Run a blind test when applications arrive.** Pick 60 at random. Both reviewers score all 60 separately under the current rubric, without seeing the model's output. Then compare, for each criterion:
   - how often the two reviewers agree with each other
   - how often the model agrees with each reviewer
   - how many shortlist decisions would differ
5. **Decide from the result, one criterion at a time.** If the model agrees with the reviewers about as well as they agree with each other, use its scores as suggestions. If it doesn't, drop its score for that criterion and use it only to point to relevant passages.
6. **Make comments checkable.** Ask the model to quote the passage behind each point, and have code confirm that the quote appears in the application. This catches invented quotes, but a reviewer still has to check the interpretation.

### Will this give you your evenings back?

Partly. The form and code should remove the budget arithmetic and the hunting for missing facts. They won't remove the reading. How much of that can go depends on the blind test.

If the test goes well, spend the most care on applications near the cut-off. As a rough guide, putting the 2025 reviewer scores through the current weights leaves 262 of 900 within 0.25 of the 3.0 cut-off. The others would still need a quicker human check.

## Code problems to fix before the next round

I found these by reading the code. I did not run the scoring.

- **`npm run score-round` won't score anything.** `src/round.ts` defines functions but never calls them. Its imports also point to `.js` files, but only `.ts` files exist, and Node doesn't swap one for the other.
- **One failure loses the whole run.** `scoreRound` writes the queue only after every application is scored. One bad reply near the end would discard all the earlier results. Save after each application and record failures for retry.
- **The example texts don't match the spreadsheet.** ECF-2025-0117 is Harbour Lane Repair Café asking for £2,400 in the text file, but Brackenhill Tool Library asking for £700 in `reviews.csv`. The other two examples don't match either. Find out whether the examples were just given arbitrary IDs or the records are mixed up. If they are mixed up, scores may be attached to the wrong applicants.

## Assumptions

- The next round opens in March 2027, and you can change the web form before then. If you can't, the finance lead can fill in the budget fields during review, but that saves less time.
- `rubric.md` is still the current rubric. The folder has no data from a 2026 round.
- "Doesn't need an LLM" means ordinary code, a form field or a reviewer can do the job at least as reliably.
- The review page in the folder is the one used in 2025.
