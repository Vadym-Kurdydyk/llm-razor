# Which parts of hive-grades don't need an LLM?

2027-01-01, quick mode

## Verdict

**None of it needs an LLM for the April round.** The project makes one Claude call, which does two jobs:

- **Advice: delete it.** Nothing in this repo shows it to a volunteer or an inspector.
- **Grade: replace it with a small local classifier that leaves the grade blank when unsure.** The inspector then reads the note and grades at the hive, as they do now.

The catch is that the classifier only recognises wordings like last season's. On those it beat Claude. On new descriptions it is useless, but almost always stays blank. How many April notes will get a suggestion is unknown.

| Goal | First step: delete advice | Destination: local grade or blank |
|---|---|---|
| Claude gone before April | No, the grade still calls it | Yes |
| One developer, two days a week | Yes, hours | Yes, about 3–5 days (estimated) |
| No new grades or re-reading | Yes | Yes, uses last season's inspector grades |
| Avoid wrong grades | No change | Yes for familiar wordings; others get no suggestion |

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Write advice | `grading/grade.py:24` | **Delete** | Stored in `advice.jsonl`, read only by the export. 2,400 notes produced just 15 different texts (measured) |
| Suggest a grade | `grading/grade.py:23` | **Replace**, blank when unsure | 2,400 inspector grades already exist to learn from |
| Phrase-list grade | `grading/keywords.py` | **Retire** | No LLM, but right on only 40% |
| Inspector's letter | `grading/letter.py` | **Leave alone** | Already written by a person, with no LLM involved |

## Quick proof

All measured on `data/notes.csv`, against the inspector's grade. The classifier is logistic regression on words and word pairs, always tested on notes it was not trained on. "Weak hives missed" means an inspector's D or E was suggested as A, B or C.

| Method | Exact grade | Weak hives missed (of 732) |
|---|---|---|
| Always "C" | 29% | 732 |
| Phrase list | 40% | 556 |
| Claude | 85% (English 86%, Vale 83%) | 19 |
| Classifier, familiar wording | 100% in both languages | 0 |
| Classifier, new descriptions, forced to answer | 12–15% | 455–503 |

With a rule to answer only at 70% confidence or more:

| Notes | Gets a suggestion | Wrong suggestions |
|---|---|---|
| Familiar wording | 2,399 of 2,400 | 0 |
| Familiar, 1 in 10 longer words misspelled | 2,363 of 2,400 | 0 |
| New descriptions | 0–6 of 2,400 | 0–6 |

Ranges cover five splits. The 70% cut-off was picked on this same data, so treat it as a starting point.

**Why the two results differ so much:** ignoring yard names, weekdays and small talk, the 2,400 notes contain only about 30 descriptions of a hive, most in an English and a Vale version. Each one always has the same inspector grade.

**That is unusually tidy for volunteers' own words.** If `notes.csv` was cleaned up or generated, the 100% will not carry over to April.

## Options for the grade

| Method | Effort (estimated) | Main risk |
|---|---|---|
| **Classifier, blank when unsure** (recommended) | 3–5 days | Many blanks if wording changes |
| No suggestion at all | About 1 day | Inspectors lose the hint. This is the fallback |
| Exact-sentence lookup | 2–3 days | Brittle: the same misspellings cut coverage to 1,639 of 2,400 |
| Open model on county hardware | Unknown, not tested | Might handle new wording, but is more to run and maintain |
| Keep Claude | – | Ruled out by the contract |

## Assumptions

- The pre-visit grade is only a hint. Every note in the file also has an inspector's grade, and no code here acts on Claude's. **If the office uses it to decide which hives to visit, a blank must mean "visit". This could change the verdict.**
- No system outside this repo reads `advice.jsonl` or `llm_grade`.
- The contract may end as early as 1 March, leaving about 16 developer days before permit-site work.

## Fix first

- **Back up `data/notes.csv` before running the export.** `export.py:50` empties the file before looking up visits. This copy has no `var/visits.jsonl`, so the export would crash and wipe the only training data.
- **A failed Claude call loses the note.** `pipeline.py:23` calls Claude before saving anything. Save the note first.

## Build plan

1. Back up `notes.csv` and confirm it is raw text.
2. Remove `advice` from the prompt, validation, pipeline and export.
3. Add a training script and a local grader. My test version needed only standard Python.
4. Save the note first, then store a suggested grade or a blank. Show blanks as "read the note".
5. Add a setting: `local`, `claude` (until the contract ends) or `none`.
6. Remove the phrase list, including its use in `export.py:60`.
7. Test blanks, both languages and the export, then remove `anthropic` and the key.

**In April,** count blanks in the first 100 notes, which needs no inspector grades. If more than about half are blank, switch to `none`. Once hives are opened, compare suggestions with inspector grades weekly and retrain on the new ones.

## What changed while planning

My first test on new wordings gave 60–80%, because the Vale twin of a held-out English sentence was still in training. Holding out both gave 12–15%, so staying blank became essential.

## Strongest remaining objection

Claude may handle new wording far better. Last season's file has too few descriptions to show how much is lost.

## Next step

Back up `notes.csv`, then compare 20 rows with the original submissions.
