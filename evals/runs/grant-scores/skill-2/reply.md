The weighted total, shortlist cut-off, ranking, panel pack and input checks don't need an LLM, and all of them are already plain code. Scoring the four criteria and writing the comment should stay with the LLM, with a person reviewing its output.

| Job | Verdict | Why |
| --- | --- | --- |
| Totals, cut-off, ranking, panel pack, input checks | Already code | Nothing to change |
| Scoring the four criteria | Keep the LLM, with review | There are no independent scores to train or test a replacement |
| Writing the comment | Keep the LLM, but ask for exact quotes from the application | Today's comments use only 12 stock sentences |
| Budget arithmetic | Optional new code | The form would need separate cost and income fields |

**Replacing the LLM won't give you your evenings back.** The model already scores automatically, and the evenings go on review. To get them back you would need to review less, and the 2025 data can't show whether that is safe:
- **Scores:** reviewers kept 89% of the model's scores, but the review form opens with those scores already filled in. An unchanged score may just be a click on Save.
- **Rubric:** it changed after the 2025 round. Applying the current weights and cut-off to the 2025 reviewer scores changes the shortlist result for 72 of 900 applications.
- **Comments:** all 900 reviewer comments say the same as the model's, apart from small wording swaps. 140 of the model's comments contradict themselves.

The report sets out a blind test on 100 of the 2025 applications. If the model passes, up to about 40% could get a short check instead of a full review. That is an estimate from the 2025 scores, and nobody would be turned down without a full human review.

**Problems to fix before the next round:**
- The model is sent both the old and the current rubric, because `src/score.ts:56` loads the whole of `rubric.md`.
- One bad reply from the model loses the entire scoring run.
- All three sample applications name a different group from the spreadsheet row with the same ID.

I assumed you still hold the full 2025 application texts, because the blind test depends on them. I haven't changed any project code or run the model.

**Start here:** move the old rubric out of `rubric.md`. Then each of you scores the same 20 applications from 2025 without seeing earlier scores, and times it. That shows what the full test would cost you.

The full answer is in `report.md` in the project folder.