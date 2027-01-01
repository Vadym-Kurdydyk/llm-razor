# Which parts of this project don't need an LLM?

**Everything except reading the application.** Only `src/score.ts` calls a model. The totals, shortlist, sorting, panel pack, review queue and input checks are already plain code and should stay that way.

Two parts of what the model does now can also move to plain code:

- **Factual checks**, by asking for the facts as fields on the application form.
- **Comment wording**, by letting reviewers pick from a list of standard sentences.

What remains is judging free text against the rubric. That needs a person, or an LLM drafting for a person. **Don't train a classifier on the 2025 reviews to replace it.** Those 900 rows look like ready-made training data, but they aren't (see below).

## Part by part

| Part | Needs an LLM? | What to do |
| --- | --- | --- |
| Weighted total, 3.0 cut-off, sorting (`src/panel.ts`) | No | Keep as is. |
| Panel pack (`src/panel.ts`) | No | Keep as is. |
| Queue and reviewer assignment (`src/round.ts`) | No | Keep the logic; fix the start-up fault below. |
| Review page and score checks (`src/review-ui.ts`) | No | Keep, but stop pre-filling the answers. |
| Facts: itemised costs, other income, past projects, named partners, number of people helped | No, if the form asks for them | Add form fields. Code can then add up costs, compare them with the amount requested and flag gaps. |
| Comment wording | No | Offer a pick-list plus a free-text box. |
| Choosing which comments are true of an application | Yes, or a person | This requires reading it. |
| The four scores | Yes, or a person | Form fields help most with budget and capacity. Need and impact still rest on judging evidence. |

**Why a pick-list is enough for the wording:** all 900 model comments in 2025 were assembled from just 12 distinct sentences. Eight are observations and four are questions for the panel. The choice of sentences is less reliable: 295 comments contain a directly opposed pair, such as "Costs are itemised and look realistic" with "Several budget lines have no quotes behind them". A pick-list can block those pairs.

## Why the 2025 reviews can't train or prove a replacement

Reviewers and the model gave the same score 88–90% of the time on each criterion, and never differed by more than one point. That looks like strong evidence, but it isn't:

1. **The reviewer scores are not independent.** The review page opens with the model's scores already selected and its comment already in the box. Saving without changes counts as agreement. In 554 of 900 reviews (62%) all four scores were left unchanged. Every reviewer comment is a near copy of the model's, and 148 are identical. A classifier trained on this would largely learn to copy the old model.
2. **The rubric has changed.** The 2025 scores used the earlier version. Need now asks for evidence that local people asked for the project, and budget now asks about other income. The old scores don't answer those questions, and changing the weights doesn't fix that.
3. **The application text is mostly missing here.** There are three example files for 900 rows, and none matches its row. For example, `ECF-2025-0117` is Harbour Lane Repair Café in the text file but Brackenhill Tool Library in the CSV.

For the same reasons, this data can't show that the LLM's scores are good enough to use unreviewed. Even with pre-filled answers, reviewer edits changed the shortlist result for 57 of 900 applications (6%) under the current weights and cut-off: 37 dropped off and 20 were added. **Keep a person deciding every score.**

## What to do, in order

1. **Before the round opens in March, add the form fields:** a cost table, other income, similar past projects, named partners, number of people helped, and how local people were consulted. This needs no model and makes each application quicker to check.
2. **Change the review page** so scores and comment start blank, and the model's suggestion appears only after the reviewer saves their own. Add the comment pick-list.
3. **Test the LLM on a small blind sample.** Take about 50 past applications with their full text. Both of you score them separately on the current rubric without seeing any model output, then run the model on them. Compare the model's disagreement with each of you against your disagreement with each other, especially on who gets shortlisted.
4. **Then decide about the LLM:**
   - If it disagrees with you no more than you disagree with each other, keep it as a drafting aid. Fifty applications is too few to justify removing review.
   - If it does worse, drop it. The rest of the system works without it once reviewers enter their own scores.

Blank forms may make reviewing slower at first. In exchange, the scores become your own judgement, and you get data that can show whether the model helps. Nothing in this project records review time, so I can't say how many evenings any option would save.

## Faults found along the way

- **The scoring command doesn't start.** `npm run score-round` runs `node --experimental-strip-types src/round.ts`, which fails with `ERR_MODULE_NOT_FOUND` because the code imports `./score.js` and only `score.ts` exists. Even with that fixed, the file only defines functions and never calls `scoreRound`, so nothing would be scored.
- **The model is sent both rubrics.** `score.ts` puts all of `rubric.md` in the prompt, including the retired version and its cut-off. Move the old version to another file.
- **One failure loses the whole run.** `scoreRound` saves only after the last application, so a single bad reply discards every score before it. Save after each one.

## Assumptions and limits

- I assumed "parts" means the steps of the scoring process, and that the full application texts still exist in your web form system.
- I read all the source files and the three example applications, and ran counts over all 900 CSV rows. I did not call the model, and I changed no project files other than adding this report.
- The CSV covers 2025 only. If a later round used the same pre-filled page, its scores have the same independence problem.
