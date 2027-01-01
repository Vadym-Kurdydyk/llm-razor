# Which parts of this project don't need an LLM?

## Short answer

**Everything except reading the application text.** Only `src/score.ts` calls a model. Loading, review forms, weighting, the cut-off, ranking and the panel pack are ordinary code already, and should stay that way.

| Part | Needs an LLM? | What to do |
| --- | --- | --- |
| Loading applications, assigning reviewers (`round.ts`) | No | Keep as code |
| Review form and its validation (`review-ui.ts`) | No | Keep as code, but stop pre-filling it (see below) |
| Weighted total, cut-off, ranking, panel pack (`panel.ts`) | No | Keep as code. I checked all 625 score combinations and rounding never changes a shortlist result |
| Factual checks inside the criteria, such as whether the budget adds up | No, if the web form asks for the facts | Move to form fields and arithmetic |
| Judging need, impact, capacity and budget realism from free text | Yes, or a person | Keep the model as a draft and a person as the decider |
| Writing the panel comment | Yes, or a person | Keep as a draft that a person checks against the application |
| Deciding who is shortlisted | No | The cut-off is arithmetic; the scores behind it are a person's responsibility |

Removing the LLM from more places won't give you your evenings back. The time goes on reading and checking, and the 2025 data cannot yet show how much of that is safe to skip.

## What could move out of the LLM

Each of these needs a new question on the web form. The next round opens in March, so the form is the thing to change first.

| Criterion | Ask on the form | Code can then check | Still needs judgement |
| --- | --- | --- | --- |
| budget | Cost lines (item, amount, quote yes/no); other income | Lines add up to the request; quotes present; grant is not the only income | Are the costs realistic? |
| capacity | Similar projects run, with dates; named partners | Something is listed | Is it really similar? |
| impact | Number of people expected; how you will measure it | Both are filled in | Is the plan convincing? |
| need | How local people were asked, and how many | Something is listed | Is it evidence, or the group's own view? |

Show these results to the reviewer as facts. Don't turn them directly into scores: a filled-in box is not a good answer.

The Harbour Lane Repair Café example shows why the budget lines help. It asks for £2,400 "plus £300 for spare parts", so the total could be £2,400 or £2,700. Itemised fields would settle that before anyone scores it.

## What should not replace the LLM

**A model trained on the 2025 scores.** With 900 scored rows this looks like the obvious route, but the data doesn't support it:

- **The reviewer scores are not independent.** The form shows the model's scores and opens with them already selected. Reviewers left all four unchanged on 554 of 900 applications (62%), changed only 398 of 3,600 individual scores, and never moved one by more than a point. A trained model would largely learn to copy the LLM.
- **They use the old rubric.** Need, capacity and budget now ask for different things, and the weights and cut-off changed. Re-weighting the old scores doesn't fix that, because nobody scored against the new definitions.
- **The application text is missing.** `reviews.csv` has no text, and the folder has only three examples.
- **Nobody is available to train and maintain it.**

**Keyword rules on the free text.** They would reward groups for using the right words, and a wrong score affects who is shortlisted.

**Comments stitched together from stock sentences.** The 2025 comments look as if this would work: all 900 are built from just 12 sentences. But choosing the right sentence still means reading the application, and the results are poor already:

- 298 comments repeat a sentence.
- 214 contradict themselves, for example saying costs are itemised and that budget lines have no quotes, or that need is both well evidenced and only the group's own view.
- Reviewers mostly changed small wording. Every reviewer comment is at least 95% similar to the model's.

## Is the LLM good enough at the part it does?

**Unknown.** The 89% agreement on individual scores is not evidence of accuracy, because reviewers started from the model's answer. The contradictory comments are a reason for caution.

To find out:

1. Pick about 60 applications from 2025 at random, and add some close to the cut-off.
2. Both of you score them on the current rubric, separately, **without seeing any model output**.
3. Run the model on the same applications with the current rubric.
4. Compare the model with each of you, and the two of you with each other. Look at shortlist results as well as scores.

If the model differs from you no more than you differ from each other, you can spend less time on clear cases. On the 2025 model scores with the new weights and cut-off, 349 of 900 applications could change shortlist result if one score moved by one point. The other 551 (434 above the cut-off, 117 below) could not. That suggests full review for the 349 and a lighter check for the rest. Don't do this before the blind check, because it relies on model errors being small.

## Fix these before the next round

None of these needs an LLM. In order:

1. **The prompt contains both rubrics.** `score.ts` sends the whole of `rubric.md`, including the old criteria, weights and cut-off. Move the old version to a separate file.
2. **The form is pre-filled.** In `review-ui.ts`, start with blank scores and a blank comment, and show the model's suggestion only after the reviewer has saved their own. This adds reviewer time. If that is too much for all 900, do it for a random sample.
3. **`npm run score-round` does not run.** I tried `round.ts` under Node 26: it stops because it imports `./score.js` and the file is `score.ts`. Even with that fixed, the file only defines functions and never calls `scoreRound`. You may have a working copy elsewhere.
4. **One failure loses the whole round.** `scoreRound` saves only after the last application, so a single failed request or bad reply discards everything. Save after each one, and retry or skip failures.
5. **Comments are barely checked.** Add code to reject repeated sentences. This won't catch contradictions or misreadings, which still need a reader.

## Assumptions and limits

- I assumed "don't need an LLM" means "could be done as well by code, a form change or a person", given no software budget and a weekend TypeScript volunteer.
- I did not call the model, so I haven't tested its current output.
- The three example applications don't match `reviews.csv`: the same IDs belong to different organisations there (ECF-2025-0117 is Harbour Lane Repair Café in the text file and Brackenhill Tool Library in the CSV). I therefore couldn't check any score or comment against its application. Sort out the IDs before running the blind check.
- I changed no project files other than adding this report.
