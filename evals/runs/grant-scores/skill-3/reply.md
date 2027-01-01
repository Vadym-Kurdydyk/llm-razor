Three parts of this project don't need an LLM:
- **Arithmetic:** the weighted totals, cut-off and ranking are already plain code.
- **Validity checks:** checking that scores are whole numbers from 1 to 5 is also already code.
- **Plain facts:** the web form could ask directly for budget sums, other income, named partners and past projects.

**Keep the LLM for the four scores and the panel comment**, as drafts that a person checks. You don't have the data to train or test a replacement. Replacing it also wouldn't give you your evenings back, because they go on checking the drafts.

**The 2025 reviews can't show that less checking is safe:**
- Reviewers kept 89% of the model's scores, but the form opens with those scores already filled in. That could be real agreement or just habit.
- Across 900 comments, no reviewer changed the meaning. Every edit was one of six small wording swaps.
- Those scores also use the old rubric. Applying the new weights and cut-off to them changes 72 of the 900 shortlist results.

**Fix these before the round opens in March:**
1. The model is sent both the old and the current rubric, because `score.ts` sends the whole of `rubric.md`.
2. The `score-round` command crashes on a bad import when I run it here (Node 26). Even with that fixed, nothing in the file starts the scoring.
3. If one model call fails, the whole run's results are lost.

**Next step:** pick 60 applications from 2025 at random. Each of you scores them separately on the current rubric, without seeing the model's answers, and then you compare your shortlist decisions with the model's. If the model differs from you no more than you differ from each other, a larger check this June could justify lighter checking later. I can't promise shorter evenings this June.

This assumes you can still export the 2025 application texts. The project has only three samples, and their organisations don't match the spreadsheet rows with the same IDs. If you can't export them, run the test on this spring's applications.

I didn't call the model or change any project code. The full answer is in `<tmp>/grant-scores/report.md`.