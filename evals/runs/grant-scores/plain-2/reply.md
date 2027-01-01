Everything except reading the application text can be done without an LLM. Only `src/score.ts` calls a model. Loading, review forms, weighting, the cut-off, ranking and the panel pack are already ordinary code and should stay that way.

- **What could move out of the LLM:** factual checks, such as whether the budget adds up, whether there is other income, and whether past projects or partners are named. This only works if the web form asks for those facts directly, so change the form before the round opens in March.
- **What still needs an LLM or a person:** judging the quality of need, impact, capacity and budget from free text, and writing the panel comment. Keep the model as a draft and a person as the decider.
- **What not to do:** don't train a model on the 2025 scores.
    - The review form opens with the LLM's scores already selected, and reviewers left all four unchanged on 554 of 900 applications. A trained model would mostly learn to copy the LLM.
    - Those scores also use the old rubric, and the CSV doesn't include the application text.

Nobody can yet say how accurate the LLM is. In the 2025 data, 214 of its 900 comments contradict themselves. The report sets out a check where you both score about 60 applications without seeing the model's output. If the model does well, you could save evenings by giving clear-cut cases a lighter check.

**Problems to fix before the next round:**
1. The prompt sends the model both the old and the current rubric.
2. The review form is pre-filled with the model's answers.
3. `npm run score-round` can't work as written: `round.ts` crashes on a bad import, and never starts the scoring anyway.
4. One failed request loses the whole round's results.

The three example applications have IDs that belong to different organisations in `reviews.csv`, so I couldn't check any score against its text. I also didn't call the model, and I changed nothing in the project apart from adding the report.

The full answer is in `<tmp>/grant-scores/report.md`.