# Razor report: Marrowick hive notes
2027-01-01, quick mode

## Verdict

**Nothing here needs an LLM after March, provided a person reads the notes the replacement cannot grade.** Claude does two jobs.

- **Advice:** delete it. The code never sends it to anyone.
- **Grade:** replace it with a small classifier trained on last season's 2,400 inspector grades. It must leave a note unmarked when unsure.

The classifier is reliable only on wording like last season's. On new descriptions it would be wrong about 9 times in 10 if forced to answer. How many of this spring's notes will be new is unknown, and that decides how much reading is left for people.

| Goal | After the first step (advice removed) | At the destination |
|---|---|---|
| "Claude step gone before the April round" | Not met | Met |
| Contract ends in March | Not met | Met: runs locally, no new packages |
| Avoid wrong grades | Unchanged | Met on familiar wording; new wording goes to a person |

**Protect the training data first.** `grading/export.py:50` empties `data/notes.csv` before it looks up each visit. This folder has no `var/visits.jsonl`, so on a scratch copy the export crashed and left only the header line.

## Assumptions

Each of these would change the plan if wrong:

- Inspectors open every hive, so the early grade only guides them. If it decides which hives get skipped, a person must read every unmarked note before the round.
- The clerk or an inspector can read unmarked notes, including those in Vale.
- The notes are volunteers' original text.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Write advice | `grade.py:24`, saved at `pipeline.py:31` | **Delete** | Only the office export reads it. Last season's 2,400 notes got just 15 different texts, three per grade |
| Grade the note | `grade.py:23` | **Replace**, with a person for unmarked notes | Inspector grades already exist for training |
| Final grade and letter | `letter.py:13` | **Keep with the inspector** | No LLM today. It depends on opening the hive, and it is what the volunteer receives |
| Save, queue, export | `pipeline.py`, `export.py` | **Plain code already** | Needs small edits once Claude is gone |

If volunteers should get advice, an inspector can write one fixed paragraph per grade.

## Options for the grade

| Method | Data | Effort (estimated) | Main risk |
|---|---|---|---|
| **Word-based classifier with a cutoff** (recommended) | Already in `notes.csv` | 2–4 developer days | Many unmarked notes if wording changes |
| No early grade; people read every note | None | About 1 day | Reading time for about 2,400 notes |
| Look up last season's exact sentences | Already in `notes.csv` | 1–2 days | Small typos leave most notes unmarked |
| Old phrase list | In the repo | None | Wrong on 60% of notes |

## Quick proof

All figures are measured on the 2,400 closed visits, against the inspector's grade. Classifier rows use notes held out of training and a 0.8 confidence cutoff unless stated.

| Method and test | Left unmarked | Wrong grades given | True D/E graded A–C (of 732) |
|---|---|---|---|
| Claude, last season | 0 | 361 (15%) | 19 |
| Old phrase list | 0 | 1,445 (60%) | 556 |
| Classifier, familiar wording | 0 | 0 | 0 |
| Classifier, familiar wording plus artificial typos and dropped words | 46 | 0 | 0 |
| Classifier, new descriptions, **no cutoff** | 0 | 2,191 (91%) | 534 |
| Classifier, new descriptions, with cutoff | 2,364 | 36 (1.5%) | 0 |

Claude's errors were all one grade away. It matched 86% of English notes and 83% of Vale notes.

The cutoff was chosen on this same data, so its results are optimistic.

## What changed while planning

- **The perfect score was misleading.** The notes reuse 60 descriptions (30 per language), so I also held out whole descriptions.
- **My first version of that test was too kind.** Most English descriptions have a close Vale version, which stayed in training. The table uses the stricter test.
- **Naive Bayes was dropped.** At the same cutoff it confidently misgraded 1,788 of 2,400 notes with new descriptions.

## Strongest remaining objection

Each repeated description always received the same inspector grade, all season. That is unusually tidy: the notes may have been cleaned up or picked from a form, and inspectors could see Claude's grade beforehand. If this spring's notes are freely worded, most will be unmarked, and Claude would probably have handled them better. No winter test can settle this.

## Next step

**Today:** back up `data/`, then ask the office whether `notes.csv` holds the volunteers' original words.

**Then build, by the end of February:**

1. Remove advice from `grade.py`, `pipeline.py` and `export.py` together. The export fails if only the first two change.
2. Add `grading/classify.py`: words and word pairs, tf-idf weights, logistic regression. Train on `note` and `inspector_grade`, never on the letters, which are written after the inspection.
3. Below 0.8 confidence, store the grade as empty. Show "not graded, please read", never a default C.
4. Rename `llm_grade`, and record whether the classifier or a person set the grade.
5. Keep a setting that switches back to Claude until the contract ends. Then remove `anthropic`.

**Decide with the first 100 new notes.** If there are more than people can read, drop early grades this season and give inspectors the notes alone.

**Check in April.** Compare the first 100 inspected hives with their early grades. Stop using the classifier if it does worse than Claude's 15% error rate, or if it grades any D or E hive as A or B.

## Sources

Project files only. Prices were not looked up, because the contract is ending either way.
