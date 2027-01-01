No part of this project needs an LLM. Claude does two jobs today, the grade and the advice, and both can go before the April round.

- **Grade:** replace Claude with a small classifier trained on last season's 2,400 inspector grades. It needs no paid service and no new data.
- **Advice:** delete it. It is only saved to a file and the season export; no volunteer or inspector ever sees it.
- **Letters, intake and export:** these don't use an LLM themselves. The inspector writes the letters, and they stay as they are.
- **Old phrase list:** retire it, because it is much worse than either alternative.

| Method | Matches the inspector's grade |
|---|---|
| Phrase list | 39.8% |
| Claude | 85.0% |
| Classifier, on notes held out of training | 100% |

**Don't expect 100% in April.** Last season's notes contain only 30 different observations, each in English and Vale. When I tested the classifier on observations it had never seen, it got only 5.7% right.

It therefore needs a check that leaves the grade blank when wording is unfamiliar, so the inspector reads the note instead. In testing, that check caught every unseen observation and blanked none of the ordinary notes. If volunteers write more freely this year, there could be many blanks, and I can't estimate how many from this data.

**Back up `data/notes.csv` before anyone runs the export.** The export empties that file before rebuilding it. On a scratch copy it crashed and left only the header row, which would wipe out your only training data.

I assumed nobody in the office relies on the advice column in the export. I changed nothing in the project except adding the report, so the code changes are still to be made. The report lists them in order and includes the tested classifier code.

The full answer is in `<tmp>/hive-grades/report.md`.