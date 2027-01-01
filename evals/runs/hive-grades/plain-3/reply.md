**No part of this project needs an LLM.** I've saved the full answer in `report.md`. Claude does two jobs here:

- **Grade: replace it with a small trained classifier.** You already have 2,400 notes paired with the inspector's own grade. I trained a classifier on them and tested it on notes it hadn't seen:

  | Method | Matches the inspector |
  |---|---|
  | Old phrase list | 39.8% |
  | Claude | 85.0% |
  | Classifier | 100% |

- **Advice: delete it.** It is stored and exported to the office, but no code sends it to volunteers. They receive the letter, which inspectors already write themselves.

Intake, letters and the export don't need an LLM either, though intake and the export need small edits once Claude is gone.

**Don't expect 100% in April.** Last season's notes reuse only about 30 descriptions of a hive. On descriptions it had never seen, the classifier was right only 10–11% of the time. It should grade a note only when it is at least 95% confident and send the rest to a person. In my tests, that cut-off let through every familiar note and only 1 of 9,600 unfamiliar ones.

**Back up `data/notes.csv` now, and don't run the export until it's fixed.** The export empties that file before rebuilding it. When I ran it on a copy, it crashed and left only the header row. That file is the only copy in this folder of the notes the classifier learns from, and the folder isn't under version control.

I assumed the grade is still wanted before the inspector's visit, and that someone can read the notes the classifier won't grade. If nobody uses the early grade, you can drop that step and skip the classifier.

The report also has an order of work for your developer. I only tested the classifier, so it isn't installed, and the report is the only change to the project.