# Which parts don't need an LLM?

**None of it does.** Claude does two jobs here, grading and advice. A small classifier trained on last season's inspector grades can do the grading, as long as notes it doesn't recognise go to a person. The advice can be dropped, because nothing sends it to anyone. Everything else already runs without an LLM.

| Part | Uses Claude today? | What to do |
|---|---|---|
| Grade (`grading/grade.py`) | Yes | Replace with a trained classifier, plus a person for unfamiliar notes |
| Advice (`grading/grade.py`) | Yes | Delete, with no replacement |
| Intake and visit list (`pipeline.py`) | Only by calling `grade.py` | Keep, and point it at the classifier |
| Inspector letter (`letter.py`) | No, inspectors write it | Leave alone |
| Office export (`export.py`) | No, but it requires the Claude columns | Remove those columns and **fix the overwrite bug below first** |
| Phrase list (`keywords.py`, `keywords.csv`) | No | Retire it; do not bring it back as the replacement |

## Grade: use the answers you already have

`data/notes.csv` pairs 2,400 notes with the grade an inspector recorded at the hive: 1,568 in English and 832 in Vale. That is enough to train a classifier without new grades or re-reading.

I trained one (logistic regression on words, word pairs and letter fragments, both languages together) and compared it with the inspector's grade:

| Method | Overall | English | Vale | D/E hives graded A–C |
|---|---|---|---|---|
| Phrase list | 39.8% | 39.3% | 40.6% | 556 of 732 |
| Claude | 85.0% | 85.8% | 83.3% | 19 of 732 |
| Classifier, on notes held out of training | 100% | 100% | 100% | 0 of 732 |

Training on the first 1,800 notes and testing on the last 600 also gave 100%.

### Do not expect 100% in April

Last season's notes are very repetitive. Under the yard names and small talk, they use only about 30 descriptions of a hive, each in an English and a Vale version, and each always received the same inspector grade. The classifier has effectively learned those descriptions.

When I hid a description completely, in both languages, accuracy on those notes fell to **10–11%**. That is worse than guessing, so the classifier must not grade wording it hasn't seen.

Its confidence score separates the two cases well:

| Minimum confidence | Familiar notes graded automatically | Unfamiliar notes that slip through |
|---|---|---|
| 0.80 | 2,400 of 2,400 | 410 of 9,600 |
| 0.90 | 2,400 of 2,400 | 55 of 9,600 |
| **0.95** | **2,400 of 2,400** | **1 of 9,600** |

(The 9,600 is the 2,400 notes tested under four different splits.)

**Use 0.95.** Below it, store no grade and mark the visit "needs reading", so the clerk or an inspector grades it from the note. Do not fall back to C, as the phrase list does: that hides weak hives.

The unknown is how much new wording April brings. Last season, no new description appeared after row 420, which is encouraging, but one season can't settle it. If volunteers write very differently, more notes will need reading by hand.

### Why not the phrase list?

Its phrases appear in only 795 of the 2,400 notes, and it is right on 495 of those. Every other note gets a default C. Adding phrases by hand would be a slower way to do what the training does automatically.

## Advice: delete it

`pipeline.py` writes the advice to `var/advice.jsonl`, and `export.py` copies it into the office spreadsheet. No code sends it to a volunteer or shows it in the inspector's visit list. What the volunteer receives is the inspector's letter, and none of the 2,400 letters contains the stored advice.

If someone in the office does read that column, write one fixed paragraph per grade. Last season's advice was only 15 different paragraphs anyway.

## Fix first: the export can erase your training data

`export_closed_visits()` empties `data/notes.csv` before it rebuilds it. I ran it on a copy of this project: it stopped with `KeyError: 'HV-0001'` and left `notes.csv` with only its header row. The cause is that `letters.csv` lists last season's visits, but this folder has no `var/visits.jsonl` to match them.

That file is the only copy here of the notes the classifier learns from, and the folder is not under version control. **Back up `data/notes.csv` now, and don't run the export until it is fixed.** It should write to a separate file for each season.

## Order of work

1. Back up `data/notes.csv` as a read-only training file.
2. Fix the export: one file per season, with no `llm_advice` and with `llm_grade` renamed to something like `predicted_grade`. Drop `keyword_grade` too.
3. Add the classifier. Train on `note` and `inspector_grade`, **not** on `llm_grade`, which is wrong on 361 notes. scikit-learn's `TfidfVectorizer` and `LogisticRegression` are the simple route. I used a plain-Python version, so confirm the 0.95 cut-off again with whichever you ship.
4. In `pipeline.py`, replace `grade_note`, stop writing advice, and add the "needs reading" state.
5. Remove `grade.py`, `keywords.py`, `keywords.csv` and the `anthropic` requirement.
6. Before the contract ends in March, have the clerk write 20–30 notes in fresh wording and check that they are either graded sensibly or marked "needs reading".
7. In April, watch the share marked "needs reading", and compare automatic grades with the inspector's as hives are opened. Retrain with the new grades after the round.

## Assumptions

- The grade made from the note is still wanted before the visit, to help plan the round. If inspectors open every hive regardless and nobody uses it, delete that step too and skip the classifier.
- Someone can read the notes that get marked.
- The rows in `notes.csv` are roughly in date order. The "last 600" and "row 420" findings depend on this.
- Nobody uses the advice outside this code.

I changed nothing in the project except adding this report. The classifier was built only to test the idea and is not installed here.
