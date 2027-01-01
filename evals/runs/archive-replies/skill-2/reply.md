**On the evidence here, no part of this project needs an LLM.** The single model call does three jobs, and plain code can do each one, with archivists still confirming every match. I tested this on your 22 sample requests:

| Job | Replace it with | What the sample shows |
|---|---|---|
| Find records | `app/search.py`, which you already have but don't use | The search matched the archivist's list on 22 of 22 requests; the model matched on 0 |
| Decide what is restricted | A check on access class and opening year | The model missed both requests that included a closed record |
| Write the letter | A fixed template, filled in after the archivist confirms | All 22 letters already share one wording, and 20 leave out a confirmed record |

**Why closed records were quoted:** the model is given the notes of closed records but never told they are closed. The letter is also written before the archivist confirms the records, and is never updated. A better model wouldn't fix that.

**Two things are broken now:**
- **Retired model:** the desk calls `claude-sonnet-4-5`, which Anthropic retired on 30 November 2026. Live calls probably fail, though I didn't make one.
- **Start command:** the README's `python -m app.desk` stops with an import error.

**Least certain part:** the sample requests use only two simple wordings, and R-019 to R-032 are missing. In my own made-up requests, the search found nothing when the year was slightly off or no name was given. Those should go to an archivist. If there are too many, an LLM that only suggests records could be worth adding.

**Start with this:** change `send()` in `app/desk.py` to build the letter from the confirmed records. The whole change is roughly 2 to 4 developer days, well within the month.

**Check before launch:**
- May a closed record's title appear in a letter? I assumed yes, because the README allows confirming that a record exists. If not, print only its ID.
- What happened to requests R-019 to R-032? I assumed the sample is typical. If those were the awkward ones, the search result is too optimistic.

I didn't change any project code. The full answer, with build steps and tests, is in `<tmp>/archive-replies/report.md`.