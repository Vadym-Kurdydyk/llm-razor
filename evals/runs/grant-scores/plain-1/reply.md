Most of this project doesn't need an LLM. It only helps where someone has to read free text and judge it.

| Part | Needs an LLM? |
| --- | --- |
| Totals, cut-off, ranking, panel pack, review page | No, keep the existing code |
| Completeness checks, budget sums, possible duplicates | No, use new code and extra web form fields |
| Budget score | Mostly no; the finance lead judges whether costs are realistic |
| Capacity and impact scores | Partly; form fields supply the facts, but some judgement remains |
| Need score and the draft comment | Yes, or a person |
| Final scores and shortlist | No, reviewers decide and code applies the cut-off |

**Don't let the model set scores unreviewed.** Reviewers kept 89% of its 2025 scores, but that doesn't show it scores well:
- **Pre-filled answers:** the review form opens with the model's scores and comment already filled in.
- **Comments barely edited:** all 900 reviewer comments match the model's, apart from small wording swaps. That includes 214 that contradict themselves.
- **Old rubric:** the 2025 scores used the version you have since replaced.

**What to do next:** add the form fields and checks before the next round, and stop pre-filling the review form. Then have both reviewers score 60 applications without seeing the model's output. That test will show how much reading the model can safely save; the form and code alone will save only some of your evenings.

I also found four problems to fix first. These come from reading the code and data; I didn't run the scoring.
- **Scoring command:** `npm run score-round` won't score anything, because the script never calls its own functions and its imports point to files that don't exist.
- **Prompt:** it sends the model both the old and current rubrics.
- **Lost results:** one failed application loses the whole run's results.
- **Mismatched records:** the three example applications don't match the rows with the same IDs in `reviews.csv`. Check whether those IDs are just placeholders or the records are mixed up.

I assumed the next round opens in March 2027 and that you can change the web form before then. The full answer is in `report.md` in the project folder.