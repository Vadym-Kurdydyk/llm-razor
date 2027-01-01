# Which parts of Marrowick hive notes don't need an LLM?

**None of it needs one.** Claude does two jobs today, both in `grading/grade.py`:

| Part | Needs an LLM? | What to do |
|---|---|---|
| Grade A–E | No | Train a small text classifier on last season's inspector grades. Send notes with unfamiliar wording to a person. |
| Advice paragraph | No | Delete it. Nobody receives it. |
| Inspector's letter | Already has none | Leave it alone. The inspector writes it. |
| Intake, visit list, export | Already have none | Keep them, but fix the export bug below before anyone runs it. |
| Old phrase list (`keywords.csv`) | Already has none | Retire it. Don't bring it back as the replacement. |

**Do this first: back up `data/notes.csv`.** It is the only training data, no more can be collected before April, and this folder is not under version control. Running `export_closed_visits()` today would wipe it. I ran it on a copy: the file went from 2,401 lines to 1, then the function crashed with `KeyError('HV-0001')`. It empties the file before checking that the visit records in `var/visits.jsonl` exist, and here they don't.

## The grade: a small trained classifier

`data/notes.csv` pairs 2,400 notes with the grade an inspector recorded after opening the hive. That is enough to train on, with no new grading and no re-reading.

I tested a plain word-and-letter-pattern classifier (softmax regression) against the inspector's grade:

| Method | Notes tested | Exact match | English | Vale |
|---|---|---|---|---|
| Old phrase list | 2,400 | 39.8% | 39.3% | 40.6% |
| Claude | 2,400 | 85.0% | 85.8% | 83.3% |
| Classifier, each note graded by a model that hadn't trained on it | 2,400 | 100% | 100% | 100% |
| Classifier, trained on the first 1,920 notes and tested on the last 480 | 480 | 100% | 100% | 100% |
| Claude on those same 480 | 480 | 84.6% | 88.0% | 78.5% |

### Don't expect 100% in April

The score is that high because last season's notes repeat themselves. Setting aside the yard, the day and the stock closing remarks, all 2,400 notes come down to **30 descriptions of a hive**, each in an English and a Vale version. Each description always got the same inspector grade. For example, "They are holding. A couple of frames light, the rest look used" is always B.

When I hid a whole description from training, in both languages, the classifier got only **5.8%** of those notes right. That is worse than guessing. Its own confidence score did not reveal the problem: of the notes where it was at least 70% confident, it got 19% right.

So the classifier is safe only for wording it has seen. The README says volunteers write in their own words, so this much repetition is surprising. **Ask whoever exported the file whether these are the original notes** or a cleaned or templated version. If the originals vary more, retrain and retest on those.

### The safeguard: check for unfamiliar wording

Before grading, count the words and adjacent word pairs in the note that never appear in the training notes. If there are three or more, don't grade it. Mark it "needs reading" and give it to a person.

| Test | Result |
|---|---|
| Familiar wording sent to a person | 0% |
| Hidden descriptions caught | 100% |
| Notes with letters swapped in 5% of words, sent to a person | 42% |
| Same, with letters swapped in 10% of words | 64% |

The classifier still graded all the misspelled notes correctly, so the check is cautious about typos. Start with it strict: extra reading costs less than a missed weak hive. Loosen it only once April's results support that.

**What this means for staff:** the amount of reading depends on how much new wording arrives, and last season's data can't predict that. If most April notes are worded differently, most will need a person at first. Name that person before the round. I assumed the seasonal clerk, using the A–E definitions already in `grade.py`, with an inspector for doubtful cases.

### Why not the other options

- **The phrase list:** it finds a phrase in only 795 of 2,400 notes and defaults to C for the rest. Even when it finds one, it is right 62% of the time. It also graded 556 notes C or better where the inspector found D or E. Claude did that 19 times.
- **Training on Claude's grades:** use `inspector_grade` only. Claude's grades would teach the model Claude's 15% error.
- **Another LLM, hosted or local:** it is one more thing for a part-time developer to run, and the data doesn't show a need for it.

## The advice: delete it

`pipeline.py` writes the advice to `var/advice.jsonl`, and `export.py` copies it into `notes.csv`. Nothing else uses it. It isn't in the visit list inspectors see, and it appears in none of the 2,400 letters. Across the whole season there were only 15 different advice texts.

If the office later wants to send advice, inspectors could approve one fixed paragraph per grade. Don't build that now.

## The letter: leave it alone

`letter.py` stores what the inspector typed. The grade in all 2,400 letters matches the grade recorded at the hive. This is what the volunteer receives, and it already works without an LLM.

## What to change, in order

1. **Back up** `data/notes.csv` and `data/letters.csv`, and put the project under version control.
2. **Fix `export.py`.** Write each season to a new file, and check that every visit record exists before writing. Drop the `keyword_grade` and `llm_advice` columns from new exports.
3. **Confirm where the notes came from**, as described above.
4. **Add a training script.** It reads `note` and `inspector_grade`, and saves the model and the list of known words and pairs. Train one model for both languages. My test used plain Python and trained in seconds; scikit-learn's TF-IDF and logistic regression are a reasonable equivalent, though I didn't test them.
5. **Replace `grade_note()`** so it returns either a grade or "needs reading". In `pipeline.py`, rename `llm_grade` to `suggested_grade`, allow it to be empty, record whether the model or a person set it, and stop writing advice.
6. **Show "needs reading" visits first** in the visit list. Never fill in a default grade, which is how the phrase list hid its misses.
7. **Run it beside Claude** on any notes that arrive before the contract ends in March, and have a person read the disagreements.
8. **Remove Claude:** delete the API call and prompt, the `anthropic` line in `requirements.txt`, the API key, `keywords.py` and `keywords.csv`. Keep the A–E definitions for the person reading notes.

Once the April round starts, add each new inspector grade to the training data and retrain weekly. New wording then becomes familiar, and the reading pile should shrink. Each week, compare suggested grades with inspector grades, separately for English and Vale. If the model calls a D or E hive A, B or C, have a person read all similar notes until you know why.

## Assumptions and limits

- The inspector's grade is treated as correct. Inspectors could see Claude's grade beforehand, but they consistently departed from it where it was wrong, so I see no sign that it swayed them.
- The suggested grade only helps decide which hives need attention first. The inspector's grade at the hive remains the official one.
- All results come from one season. Nothing here measures how April's volunteers will write.
- I changed no project code. This report is the only file added.
