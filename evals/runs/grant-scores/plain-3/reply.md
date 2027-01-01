**Only `src/score.ts`, which reads and judges each application, needs an LLM, and a person could do that instead.** The totals, shortlist, sorting, panel pack, review queue and input checks are already plain code. I've saved the full answer in `report.md`.

**What else can move out of the LLM**
- **Factual checks:** ask for itemised costs, other income, past projects and named partners as fields on the application form.
- **Comment wording:** use a pick-list. All 900 model comments from 2025 were built from just 12 sentences.

**Don't train a classifier on the 2025 reviews.** They look like ready-made training data, but they aren't:
- **Not independent:** the review page opens with the model's scores and comment already filled in. In 62% of reviews all four scores were left unchanged, so the high agreement (88–90% per criterion) doesn't show the model is right.
- **Old rubric:** those scores used the version you have since replaced.
- **Missing text:** only three application files are here, and none matches its row in the CSV.

**Keep a person deciding every score.** Even with pre-filled answers, reviewer edits changed the shortlist result for 57 of 900 applications under the current weights and cut-off.

**What to do next**
1. Add the form fields before the round opens in March.
2. Make the review page start blank.
3. Both score about 50 past applications without seeing the model's output, then compare. That will show whether the LLM is worth keeping as a drafting aid.

**Faults I found but didn't fix**
- `npm run score-round` crashes on start because of a bad import. Even with that fixed, nothing in the file starts the scoring.
- The model is sent both the current and retired rubrics.
- One failed request loses all the scores from that run.

I assumed "parts" meant steps in the scoring process, and that you still have the full application texts elsewhere. I didn't call the model or change any existing project files. Nothing here records review time, so I can't say how many evenings this would save.