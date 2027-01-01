# Razor report: Eastwell application scoring
2027-01-01, quick mode

## Verdict

**Three parts don't need an LLM: the arithmetic, the validity checks, and facts the web form could ask for.** The first two are already plain code. The four scores and the comment should stay with the LLM, as drafts that a person checks. Nothing in this project can train or test a replacement.

Replacing the LLM would not return your evenings, because it already drafts every score. The evenings go on checking the drafts, and the 2025 data can't show whether that checking can safely shrink. **First step:** score 60 applications without seeing the model's answers. **Destination:** the LLM drafts, and people concentrate on the doubtful cases, if that test and a larger one support it. I can't promise shorter evenings this June.

| Goal | After the first step | At the destination |
|---|---|---|
| "Get our evenings back" | No; costs a few hours | Partly; 330 of 900 applications might get a lighter check (estimated from 2025 model scores) |
| "Scores produced automatically" | Already happens, as drafts | Drafts only; people still decide |
| No new software, no ML skills | Met | Met |

## Why the 2025 scores can't settle it

Reviewers kept 89% of the model's scores (3,202 of 3,600, measured). That looks like proof that the model is good, but it isn't:

- **Reviewers saw the answer first.** The form opens with the model's scores selected and its comment filled in (`src/review-ui.ts:36-70`). Agreement and habit look identical.
- **The comments suggest light checking.** No reviewer changed a comment's meaning. Every edit in 900 comments was one of six wording swaps, such as "clear" to "good". In 69 model comments, "clear evidence of local demand" appears beside need "described only from the group's own point of view".
- **The rubric has changed.** The 2025 scores use the old definitions. Applying the new weights and cut-off to the same reviewer scores changes 72 of 900 shortlist results (measured).
- **The application texts are missing.** There are three samples, and their organisations don't match the CSV rows with the same IDs.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Weighted total, cut-off, ranking | `src/panel.ts:25-50` | **No LLM** (already code) | Fixed arithmetic |
| Check scores are whole numbers from 1 to 5 | `src/score.ts:39-53`, `src/review-ui.ts:78-92` | **No LLM** (already code) | Simple rule |
| Budget sums, other income, named partners, past projects | Inside the LLM call | **No LLM for the facts**, if the form asks | Form fields and addition; whether costs are realistic still needs judgement |
| Four scores | `src/score.ts` | **Keep**, as drafts | Needs judgement; no trustworthy labels |
| Panel comment | `src/score.ts` | **Keep**, and check properly | Needs reading; a template built from scores can't know the reasons |

## Options

| Job | Method | Data | Effort (estimated) | Benefit | Main risk |
|---|---|---|---|---|---|
| Scores | Keep LLM, run blind test | 60 texts, scored by both of you | Developer: 1 weekend. You: time the first 10, then multiply | Shows whether checking can shrink | 60 gives a signal, not proof |
| Facts | New form fields, totals in code | None | 1–2 weekends, depending on the form | Less hunting through text | More work for applicants |
| Scores | Small trained model | Hundreds of blind scores on the current rubric, plus texts | Weeks, including learning | None beyond today's drafts | Learns to copy the LLM |
| Scores | Keyword rules | Same test set | 1–2 weekends | None shown | Rewards wording over substance |

Cost isn't a reason to switch: it is one short call per application, about 900 a year. The price of your endpoint is unknown.

## Fix before March

1. **The model is sent both rubrics.** `score.ts` sends all of `rubric.md`, including the old version and cut-off. Move the old version to another file.
2. **The scoring command doesn't start.** The `score-round` command failed here on Node 26: `round.ts` imports `score.js`, which doesn't exist. Nothing in that file calls `scoreRound` either.
3. **One failed call loses the run.** `round.ts` saves only after every application succeeds. Save after each one.

## Next step

Before March:

1. Export the 2025 application texts and pick 60 at random.
2. Each of you scores all 60 separately on the current rubric, with the model's output hidden.
3. Fix the rubric file, then run the model on the same 60.
4. Compare shortlist decisions: you against each other, then the model against each of you.

**If the model disagrees with you clearly more than you disagree with each other,** keep full checking and hide its scores until the reviewer has entered their own. That is a change from today and may lengthen June.

**If it disagrees about as much or less,** keep full checking this June, but hide the suggestions on a random 300 to confirm the result. Only then consider lighter checks for model totals above 3.5. Someone should still read every comment the panel sees, and every application below the cut-off.

## Assumptions

- The 2025 texts can still be exported. **If not, run the test on this spring's applications.**
- No blind scores exist elsewhere, including from 2026. **If they do, start with those.**
- Evenings go mainly on reading and checking; no timings are recorded.

## What changed while planning

The 89% agreement first suggested trimming checks now. The pre-filled form overturned that.

## Strongest remaining objection

The test adds work and may only confirm that full checking is needed.

## Sources

Project files only, counted locally. I did not search for public datasets, because none would contain your judgements on your rubric. The model was not called, and no project code was changed.
