The weighted totals, shortlist cut-off, ranking, panel pack and score validation don't need an LLM, and they're already plain code. Basic budget and completeness checks could be code too, if the web form asked for those facts as separate fields. I'd keep the LLM for the four rubric scores and the panel comment, as drafts that a person checks.

**Getting your evenings back:** replacing the model won't do this. It already scores automatically, and your evenings appear to go on reviewing. The real saving would be a short check for clearly strong applications, up to 364 of 900 (40%) on the 2025 data. That isn't proven safe yet.

**Why the 2025 reviews can't settle it:**
- **Not independent:** the review form opens with the model's scores already filled in, and reviewers left 89% unchanged. That could mean the model is good, or that people accept what's there.
- **Old rubric:** the 2025 scores were given before you tightened it.
- **Mismatched text:** only three application texts are in the folder, and none matches its row in the spreadsheet.

**Problems to fix before the next round:**
- The model is sent both the old and new rubrics.
- `npm run score-round` doesn't work from this folder: the script it runs crashes on start-up with a missing-module error.
- One failed request loses the whole scoring run.
- All 900 model comments are built from the same 12 sentences. 143 of them contradict themselves, and reviewers didn't correct any of those.

**Next step:** before March, both of you score the same 60 past applications without seeing the model's scores, then compare. I estimate about 10 hours each. It's a small test, so a pass would only justify trying short checks for one round, with some applications still fully reviewed.

I assumed there are no 2026 reviews, since none are in the folder. If there are, they could change this advice. I didn't test a replacement or change any project code.

The full answer is in `<tmp>/grant-scores/report.md`.