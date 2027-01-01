**None of the three jobs the model does today needs an LLM.** All three can be ordinary code, with archivists still confirming every match. I checked this against the 22 sample requests:

| Part | Use instead | Evidence |
|---|---|---|
| Finding records | The lookup already in `app/search.py`, which nothing calls | The model found 22 of the 44 confirmed records; the lookup found all 44, with no extras |
| Deciding what is restricted | A date check on `access_class` and `open_year` | The model was wrong on both requests involving a closed record |
| Writing the letter | A template filled in after the archivist confirms | 20 of 22 sent letters omit a confirmed record; the other 2 quote a closed one |

- **Cause of the leaks:** the model is sent the notes of closed records but never their access class or opening year. Fix this first, by building letters in code that never sees the notes. My trial template gave correct access lines and no notes in all 22 letters.
- **Lookup limits:** the sample uses only two phrasings. In my own test wordings, the lookup returned too many records for "notes on Pell Quay" and none when the year was slightly off. The report gives fixes for both.
- **Where an LLM might help later:** suggesting records when the lookup finds nothing. No sample request needed that, so log those cases before building anything.

Two faults affect the desk now:
- **Start command:** the one in the README fails with an import error.
- **Retired model:** Anthropic's model list shows `claude-sonnet-4-5` was retired on 30 November 2026, so calls should be failing. I didn't make a live call to confirm.

I assumed a letter may name a closed record's title, because the README lets you confirm that the record exists. Some titles name people, so an archivist should approve that.

I didn't change any project code. The full answer, including the order of work, is in `report.md` in the project folder.