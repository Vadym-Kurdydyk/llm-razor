**None of this project needs an LLM for the April round.** It makes one Claude call, which does two jobs, and both can go. I haven't changed any project code.

| Job | Verdict | Why |
|---|---|---|
| Advice paragraph | Delete | Only the export reads it; 2,400 notes produced just 15 different texts |
| Grade suggestion | Replace with a small local classifier that stays blank when unsure | You already have 2,400 inspector grades to train it on |
| Old phrase list | Retire | No LLM, but it matched the inspector on only 40% of notes |
| Inspector's letter | Leave alone | A person already writes it |

**How the classifier compares:** Claude matched the inspector's grade on 85% of last season's notes. The classifier matched 100% on notes worded like ones it had trained on, in both English and Vale.

On descriptions it had never seen, it managed only 12–15% when forced to answer. Allowed to stay blank when unsure, it gave at most 6 wrong suggestions in 2,400. Inspectors would grade the blank ones at the hive, as they do now.

**What could change this:**
- **The notes look too tidy.** They contain only about 30 distinct hive descriptions, which is odd for volunteers writing in their own words. If `notes.csv` was cleaned up or generated, the 100% won't hold in April.
- **I assumed the pre-visit grade is only a hint.** If the office uses it to choose which hives to visit, a blank must mean "visit".

**Before anyone runs the export, back up `data/notes.csv`.** `export.py` empties that file before it looks up the visits. The visits file is missing from this copy, so the export would crash and wipe your only training data.

I estimate 3–5 developer days for the change, which fits before April at two days a week. If more than about half of the first 100 April notes come back blank, switch the suggestion off.

**Start with the grade:** after the backup, compare 20 rows of `notes.csv` with the original submissions to see whether the 100% can be trusted.

The full results, build plan and assumptions are in `<tmp>/hive-grades/report.md`. My test scripts are in `<tmp>/tmp`.