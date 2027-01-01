**None of the four jobs the model does now needs an LLM.** Matching, the restricted flag and the letter can be plain Python, and the visiting instructions are fixed text. The one possible exception is a request that names no catalogued person or place. The sample has none of those, so send them to an archivist and count them before building anything.

I compared the model's stored results with plain code on the 22 sample requests, without making any model calls:

| Check | Model | Plain code |
|---|---|---|
| Record list matches the archivist's | 0 of 22 | 22 of 22 |
| Letters leaving out a confirmed record | 20 | 0 |
| Letters quoting a closed record | 2 | 0 |

- **Matching:** `app/search.py` already finds every confirmed record in the sample, but nothing calls it. It broke on some other wordings I tried, such as "around 1910" for a 1912 record, so the report covers how to fix it.
- **Closed records:** the code sends the model the notes of closed records without telling it they are closed. A date rule and a letter template that never reads the notes would prevent those leaks.
- **Letters:** `send()` in `app/desk.py` sends the letter drafted before the archivist confirms, so records they add never reach the researcher. A better model wouldn't fix this. Build the letter after confirmation, and do this first.
- **Run command:** `python -m app.desk`, as given in the README, fails with an import error.

**Main caveat:** the sample is easy. It has only two phrasings, with every name spelled correctly, so don't expect perfect matching on real mail. Its numbering also skips R-019 to R-032; if those requests exist, test them first.

I assumed a letter may give a closed record's title and year, because the README allows confirming that a record exists.

The report also has replacement code for the date rule and letter template, which I ran against the sample, and an order of work. I changed none of the project's existing files.

The full answer is in `<tmp>/archive-replies/report.md`.