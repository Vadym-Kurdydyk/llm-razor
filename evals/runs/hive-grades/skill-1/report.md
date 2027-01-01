# Razor report: Marrowick hive notes
2026-12-31, quick mode.

## Verdict

**Nothing here has to stay on an LLM.** The project makes one Claude call, which does two jobs: a grade and an advice paragraph.

- **Advice: delete it.** No code shows it to anyone, and volunteers receive the inspector's letter instead.
- **Grade: replace it** with a small classifier trained on last season's inspector grades. When it is unsure, it should give no grade and leave the note for a person to read.

On last season's notes the classifier matched the inspector every time, against 85% for Claude. **Don't expect that in April.** Those 2,400 notes use only 60 distinct descriptions of the hive, and each one always has the same inspector grade. On descriptions it has never seen, the classifier is nearly always wrong, so the "no grade" option is essential. How many April notes will go ungraded is unknown until tested.

| Goal | First step (test) | Destination |
|---|---|---|
| Claude step "gone before the April round" | Not yet | Met: runs locally, no contract |
| Weak hives not left, healthy yards not visited for nothing | Shows the risk | Met for familiar wording; the rest needs a person |
| One developer, two days a week | About 1 day (estimated) | 3–5 days in total (estimated) |

**Back up `data/notes.csv` before anything else.** It holds the training notes and grades. `export.py` empties that file before looking up each visit in `var/`. This copy has no `var/`, so running the export here would wipe the file and then crash.

Another bug: `accept_note` calls Claude before saving. If the call fails, the note is not stored.

## Assumptions

- Nobody reads `var/advice.jsonl` or the advice column by hand. If someone does, see the options table.
- Before the visit, the grade helps decide which hives to see first. If nobody uses it, delete that too. **This would change the verdict.**
- Someone can read the ungraded notes. **If not, this would change the verdict.**
- April notes resemble last season's. **This is the main unknown.**

## Jobs

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Grade A–E | `grading/grade.py` | Classify | **Replace**, after the test below | Fixed list of answers, and 2,400 inspector grades to learn from |
| Advice | `grading/grade.py` | Create | **Delete** | Only stored and exported |
| Letter | `grading/letter.py` | Written by the inspector | Leave alone | Not an LLM job. Written after the visit, so it can't be used to predict the grade |

## Options

| Job | Method | Data | Effort (estimated) | Main risk |
|---|---|---|---|---|
| Grade | **Classifier on words and word parts, with a "no grade" option** | Already here | 3–5 days including the test | Many ungraded notes if wording changes |
| Grade | List of last season's sentences | Already here | 1–2 days | Typos: answers far fewer notes (see below) |
| Grade | Old `keywords.csv` | Already here | None | 40% right; falls back to C when nothing matches |
| Grade | No grade, people read every note | None | Under 1 day | Reading about 2,400 notes |
| Grade | Open LLM on your own machine | Test set only | Unknown | Untested, especially in Vale. Consider only if too many notes go ungraded |
| Advice | If wanted: fixed text per grade | Already here | Under 1 day | Claude's advice was already just 15 texts, 3 per grade |

## Quick proof

All measured here against inspector grades. No data left the machine.

| Method, all 2,400 notes | Correct | Two or more grades off | D/E hives graded A–C (of 732) |
|---|---|---|---|
| Old phrase list | 39.8% | 24.9% | 556 |
| Claude | 85.0% (English 85.8%, Vale 83.3%) | 0% | 19 |
| Classifier, forced to answer, familiar wording | 100% | 0% | 0 |

The classifier with its "no grade" option, answering only at 0.8 confidence or higher:

| Test | Correct if forced to answer | Notes it answers at 0.8 | Wrong among those answered |
|---|---|---|---|
| Familiar wording (random split) | 100% | 99.8% | 0% |
| Trained on first half, tested on second | 100% | 96.9% | 0% |
| Wording new in one language, translation possibly seen | 75–82% | 30–36% | 0–0.2% |
| Wording new, one language only | **2–11%** | 0–0.1% | All of them (one or two notes) |

With three random typos per note, the classifier still answered 91.5% and the sentence list 54.9%. Neither gave a wrong grade.

## What changed while planning

- **The 100% score came from repeated wording.** I held out whole descriptions, accuracy collapsed, and "replace" became "replace, with a no-grade option".
- **A sentence list is simpler and equally accurate.** The typo test decided for the classifier.

## Strongest remaining objection

Volunteers supposedly write in their own words, yet 2,400 notes contain only 60 descriptions. If the export was tidied or generated, these results say little about real notes. Compare a few rows with the original submissions.

## Next step

**Test new wording in January.** Ask a few people, including Vale speakers, to pick a grade from the definitions in `grade.py` and write a note for it in their own words. Collect about 50. This needs no open hives, though invented notes are only a stand-in for real ones.

Suggested rule, agreed beforehand: go ahead if at most one confident grade is wrong and the clerk can handle the ungraded share. Otherwise, have people read every note this April.

**Then build, by mid-March:**

1. Add `grading/model.py`, trained from the backed-up notes. The prototype needs only standard Python.
2. In `pipeline.py`, save the note first, then grade it. Show "ungraded" where unsure, never a default C.
3. Remove advice from `pipeline.py` and `export.py`, and rename `llm_grade`.
4. Keep a setting that turns grading off, since Claude won't be there to fall back on.
5. Remove `grade.py` and the `anthropic` requirement.
6. Retrain during the round as inspectors record grades. Watch the ungraded share and confident mistakes weekly.

Prototype and tests: `<tmp>/tmp/razor/` (`b.py`, `c.py`). (temporary, so copy them if wanted).
