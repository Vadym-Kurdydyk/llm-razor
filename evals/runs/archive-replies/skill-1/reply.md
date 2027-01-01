**On the evidence in the sample, nothing in this project needs an LLM.** The one model call does three jobs, and simpler code can do each of them. The full answer is in `report.md`. I didn't change any project code or make any model calls.

| Job | Verdict | Replacement |
|---|---|---|
| Find matching records | Replace, after a one-week test | Name lookup on the catalogue's `subject` column |
| Decide what is restricted | Replace | Compare `access_class` and `open_year` with today's year |
| Write the letter | Replace | Template filled in after the archivist confirms |
| Requests with no name in them | Archivist | Show "no match found" and count how often it happens |

- **Matching:** on the 22 closed requests, the lookup reproduced the archivists' record list every time. The model never did, and missed 22 of 44 records.
- **Closed-file breaches:** the prompt sends the model every closed record's note without saying the record is closed. Both leaked letters copy such a note word for word.
- **Archivists' additions:** the letter that goes out is the one drafted before confirmation, so 20 of 22 letters leave out a record the archivist confirmed.
- **Existing search:** `app/search.py` also scores 22/22, but don't connect it as it is. It returns nothing if the year is slightly off, and it matches parts of words ("please" contains "lease").
- **Start command:** `python -m app.desk` currently fails with an import error.

**Main uncertainty:** the sample has only two request wordings, and every name is spelled exactly as in the catalogue. Real letters will be messier, so run the lookup beside the model for about 70 requests before switching. The access rule and the letter template don't depend on that test.

**Do this first, today:** in `app/answer.py:28`, leave out the notes of records that are still closed. That removes the source of both breaches. I estimate 4 to 8 working days for the full replacement, with no model training.