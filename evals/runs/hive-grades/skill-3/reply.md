**Nothing in this project needs an LLM after March, as long as a person reads the notes its replacement can't grade.** The full answer is in `report.md` in the project folder. I didn't change any project code.

| Job | Verdict | Why |
|---|---|---|
| Write advice | **Delete** | The code never sends it to anyone |
| Grade the note | **Replace** with a small classifier, plus a person for unclear notes | You already have 2,400 inspector grades to train it on |
| Final grade and letter | **Keep with the inspector** | They don't use an LLM today |

I tested grading on last season's 2,400 notes, against the inspector's grade:

| Method | Wrong grades | Left for a person |
|---|---|---|
| Claude | 15% | 0 |
| Old phrase list | 60% | 0 |
| Classifier, wording like last season's | 0 | 0 |
| Classifier, new wording | 1.5% | 98.5% |

- **Main uncertainty:** the zero errors come from notes that reuse just 60 descriptions, which is unusually tidy. If this spring's notes are worded freely, people will have to read most of them. No winter test can settle that, so the report says to decide after the first 100 new notes.
- **Back up `data/` now:** in this folder, running the export in `grading/export.py` would wipe `notes.csv`, the only training data here. I confirmed this on a scratch copy.
- **Effort:** I estimate 2–4 developer days, so it could be finished by the end of February. My test version needed no new packages.

I assumed the following, and the plan changes if any of it is wrong:
- Inspectors open every hive, so the early grade never decides which ones get skipped.
- Someone can read the unmarked notes, including those in Vale.
- `notes.csv` holds the volunteers' original words.

**Next step:** back up `data/`, then ask the office whether those notes are the volunteers' own words. The classifier is the job to test first, on this spring's notes.