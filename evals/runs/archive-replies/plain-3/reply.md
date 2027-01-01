**None of the current steps needs an LLM.** I checked each job the model does against the 22 sample requests, and plain code did better on all three:

| Job | What to use instead | Result on the sample |
|---|---|---|
| Decide what is restricted | A rule on `access_class` and `open_year` | The model's flag was wrong on both requests involving a closed record; the rule gets both right. |
| Write the letter | A template filled in after the archivist confirms | 20 letters left out a confirmed record, and the other 2 quoted closed files. The template does neither. |
| Match records | Name and year search | The model found 22 of the 44 confirmed records; your unused `app/search.py` found all 44 with no extras. |

- **Cause of the breaches:** the prompt includes the notes of closed records but never tells the model which records are closed. Fix this first.
- **Why added records go missing:** the desk sends the letter drafted before the archivist confirms. A better model would not fix that.
- **The desk may already be down:** `claude-sonnet-4-5` was retired on 30 November 2026, so calls to it on the Claude API now fail. I didn't make a live call to confirm.
- **Where a model might still help:** some requests may name no person or place in the catalogue. The sample has none, so send those to an archivist and count them before building anything.

**How far to trust this:** the sample is small and uses only two fixed wordings. Ids R-019 to R-032 are missing from it, so run the search on those before removing the model. `search.py` also needs two small fixes, because it stumbled on harder requests I made up.

An archivist should also check the notes on the two closed records, HMA-012 and HMA-024. Each seems to describe a different record.

The report includes short code for the rule, template and search, which I tested separately, plus a suggested order of work. I changed nothing else in the project. The full answer is in `<tmp>/archive-replies/report.md`.