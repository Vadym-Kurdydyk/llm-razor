# Which parts of this project don't need an LLM?

**None of the three things the model does today needs an LLM.** Matching records, deciding what is restricted and writing the letter can all be ordinary code, with the archivist confirming matches as now. The one place a model might earn a role later is suggesting records when the lookup finds nothing. The sample contains no such request, so don't build that yet.

| Part | Today | Use instead | Evidence from the 22 sample requests |
|---|---|---|---|
| Find matching records | Model reads the whole catalogue | The lookup already in `app/search.py`, which nothing calls | Model found 22 of 44 confirmed records. The lookup found 44 of 44, with no extras |
| Decide what is restricted | Model returns `restricted` | A date comparison on `access_class` and `open_year` | Model was wrong on both requests that involved a closed record (R-011, R-016) |
| Write the letter | Model writes it before confirmation | A template filled in after confirmation | 20 of 22 sent letters omit a confirmed record. The other 2 quote a closed one |
| Confirm matches | Archivist | Archivist, unchanged | n/a |
| Load the catalogue, save drafts, send | Code | Code, unchanged apart from the fixes below | n/a |

## Why each part can be code

### 1. Access: do this first

The access rule is fully written down in the README, so there is nothing for a model to judge:

- A: open.
- B: open, reading room only.
- C: closed while the current year is earlier than `open_year`, otherwise open.

The current design cannot apply this rule reliably. `catalogue_extract()` in `app/answer.py:28` sends the model each record's ID, title, year and note, but **not** its `access_class` or `open_year`. It also sends the notes of closed records, and those notes are what leaked:

- **R-011** quoted the note of HMA-024, closed until 2036.
- **R-016** quoted the note of HMA-012, closed until 2048.

In both cases the model returned `restricted: false` and left the closed record out of `record_ids`, although the letter named it. Checking the model's own list or flag would therefore not have caught either breach.

A better prompt would reduce this risk. Keeping notes out of the letter code removes it.

### 2. Matching

Requests name a person or place and usually a year, and the catalogue has those as fields. `find_by_title_and_year()` matched the archivists' list exactly on all 22 requests, including the 4 with no year. The model missed one of the two records every time.

The sample uses only two phrasings, so 22 of 22 does not show how the lookup handles real variety. I tried other wordings, and these need attention:

| Request | Result | Fix |
|---|---|---|
| "Do you have notes on Pell Quay?" | 11 records, 2 of them right, because "notes" is in many titles | Match the full `subject` name first; use title words only if that finds nothing |
| "Could I see a file on Owen Brack?" | 6 records, 2 of them right | Same |
| "Marta Ellison around 1913" (records are 1912) | Nothing | If the year gives no hits, retry without it and tell the archivist |
| "Pell Quay between 1930 and 1940" | Nothing | Same |
| "Who was night keeper in 1915?" | Nothing | Send to the archivist to search by hand |

Matching on the full `subject` name also scored 44 of 44 on the sample, and returned only the 2 right records for both the "notes" and "file" requests. It misses surnames alone and misspellings, which is why the title-word fallback should stay.

Do not extend the lookup to search the `note` column. For a closed record, even a match could reveal what is in it.

### 3. The letter

The letter has three fixed jobs: what was found, what is restricted, how to visit. All of it comes from the confirmed records and standard wording.

Timing matters as much as the wording. `send()` in `app/desk.py:37` returns the letter drafted *before* confirmation, so records the archivist adds never reach the researcher. That happened in 20 of 22 letters. In 4 of those (R-002, R-006, R-013, R-036), the missing record was class B, so the researcher was not told about an item they can read only in the room.

I built a trial template and ran it on all 22 confirmed lists. Every confirmed record appeared with its correct access line, and no catalogue note appeared in any letter. For R-011 it gives:

> Thank you for your request R-011.
>
> We found:
> - Cut papers for Bramble Cut (1922). Open to researchers.
> - Flood notes for Bramble Cut (1922). We hold this record. It is closed until 2036, and we cannot describe what is in it before then.
>
> To visit, book with the reading room and bring identification. Any item marked as reading room only must be read on site.

It will read more stiffly than a model's letter. The README calls a clumsy letter a nuisance and a closed quote a serious breach, so that is a good trade. If a request needs a personal sentence, the archivist can add it.

## Where an LLM could still help

A model could suggest records for requests the lookup cannot place, such as a description with no name. Consider it only if logs show enough of these to matter. If you add it:

- Give it only the request and the IDs, titles, years and subjects. Never send notes.
- Have it return candidate IDs only, for the archivist to confirm.
- Keep it away from the access decision and the letter.

## What to change, in order

1. **Access function and letter template.** Build the letter from `confirmed_ids` and never pass `note` to it. Take the year from the system clock, and stop with an error on an unknown access class. The core is small:

   ```python
   def access(row, year):
       if row["access_class"] == "A":
           return "open"
       if row["access_class"] == "B":
           return "reading_room"
       if row["access_class"] == "C":
           return "closed" if year < int(row["open_year"]) else "open"
       raise ValueError(f"{row['id']}: unknown access class")
   ```

2. **Generate the letter after confirmation,** and show it to the archivist before it goes out.
3. **Replace the model call with the lookup,** including the subject-first and year-retry fixes. Show the archivist access status beside each match.
4. **Log lookup results against confirmed lists** for a few weeks: records added, records removed, and requests with no match. This is the evidence for or against a model fallback.
5. **Remove `app/answer.py`, the `anthropic` dependency and the API key.**

This is well within the developer's month and needs no model training. It also removes the wait for the model. I did not time the current call.

Step 1 should not wait for the rest. Until it is live, archivists should check every outgoing letter against the access class of each record it names.

## Two faults that affect the desk now

- **The README's start command fails.** Importing `app.desk` from the project folder gives `ModuleNotFoundError: No module named 'answer'`, because the files import each other as if run from inside `app/`.
- **The model is retired.** `app/answer.py` uses `claude-sonnet-4-5`. Anthropic's model list shows it retired on 30 November 2026 on its own API, so calls should now fail. I did not make a live call to confirm. If the desk must run before the change is finished, it needs a current model, but the leak risk stays until step 1 is done.

## Assumptions and limits

- The archivist's confirmed list is treated as correct.
- The sample is 22 requests, about a third of a week, and the request IDs skip from R-018 to R-033. The skipped requests may be the harder ones, so check them if they exist.
- I assumed a closed record's **title** may appear in a letter, since you may confirm that it exists. Some titles name people, so an archivist should approve this. If titles are not allowed, use "a closed record" plus the opening year.
- I changed no project code. This report is the only file added.
