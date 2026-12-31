# Eastwell Community Fund — application scoring

The Eastwell Community Fund gives small grants to neighbourhood groups: tool libraries, youth clubs, community kitchens, repair cafés. Groups apply through a web form. Each application is scored on four rubric criteria, and the panel reads a short comment with the scores before it meets.

- About 900 applications a year, in one round that opens in March and closes in May. Decisions go out in July.
- Two of us run the round: me (grants officer) and the finance lead. Scoring takes most of our evenings in June.
- `src/score.ts` sends each application to the model once and stores `llm_score_need`, `llm_score_impact`, `llm_score_capacity`, `llm_score_budget` and `llm_comment`.
- A reviewer then records `reviewer_score_*` and `reviewer_comment`. Those are the scores the panel sees. `src/panel.ts` builds the panel pack from them.
- The review screens are in `src/review-ui.ts`.

We tightened the rubric in June 2025, after the 2025 round had closed. `rubric.md` is the version we score against now.

## Why we are looking at this

Scoring 900 applications by hand is the part of the year we dread. If the scores could be produced automatically, we would get our evenings back. A volunteer developer helps us on weekends, a few hours at a time, and knows TypeScript. We have no budget for new software and no one who has trained a model before.

The scores decide who is invited to the panel shortlist, so a wrong score matters. A comment that misreads an application matters too, because the panel reads it.

## Data

`data/reviews.csv` is every application from the 2025 round: 900 rows, with the model output and the reviewer scores and comments. `data/applications/` holds the application text for a handful of them, as examples.
