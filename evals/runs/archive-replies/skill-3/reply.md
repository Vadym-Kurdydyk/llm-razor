**The access check and the letter don't need an LLM, and most of the record matching doesn't either.** Keep a model only for requests that a catalogue lookup can't place. The full answer is in `report.md`; I didn't change any project code.

| Job | Verdict | Result on your 22 sample requests |
|---|---|---|
| Decide what is restricted | Replace with code | The model marked nothing restricted, though two replies involved closed records |
| Write the letter | Replace with a template | The template named every confirmed record and quoted no closed notes; 20 of the 22 sent letters left out a confirmed record |
| Match requests to records | Lookup first, model only if nothing is found | The lookup got all 22 record lists right; the model got none fully right and missed 22 of 44 records |
| Confirm matches | Keep with archivists | Not tested; your README requires it |

**Problems to fix**
- **The model is retired.** Anthropic's own API withdrew `claude-sonnet-4-5` on 30 November 2026, so the app's calls should now be failing. I didn't make a call to confirm it.
- **Why closed records leaked:** the model is sent every record's notes but never told which records are closed. Both records that are still closed were quoted in letters (R-011 and R-016).
- **Confirmation doesn't change the letter.** The app sends the original draft, so records the archivist adds never reach the researcher.
- **The start command in the README should fail** because of an import path problem.

**Start with the letter:** have code write it after the archivist confirms the records, without ever reading the notes. That stops the leaks and doesn't depend on any model. I estimate 1–2 days for your developer, and 5–9 working days for the whole plan.

**The matching result is less certain.** The sample uses only two phrasings, and requests R-019 to R-032 are missing from it. Before dropping the model entirely, test the lookup on 50 to 100 randomly chosen past requests, including the missing ones.

I assumed the titles of closed records may appear in letters. If a title is itself sensitive, the template needs a neutral label for it.