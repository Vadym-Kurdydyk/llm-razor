# Which parts of archive-replies don't need an LLM?

2026-12-31, quick mode. No model calls were made and no project code was changed.

## Verdict

**On this evidence, none of the three jobs in the model call needs an LLM.** A name lookup can find the records, the catalogue's access columns can decide what is closed, and a template can write the letter after the archivist confirms.

The access check and the letter follow written rules, so those verdicts are firm. The lookup still needs a test, because the sample contains only two request wordings.

**Do this first, today:** in `catalogue_extract` (`app/answer.py:28`), leave out the note of any class C record whose `open_year` is after the current year.

| Goal | After the first step | At the destination |
|---|---|---|
| No letter quotes a closed record | Source of both breaches removed; the model still writes the letter | Met: the letter code never reads notes |
| Archivists stop adding missed records | No change | Met on the sample; real wordings untested |
| Researcher doesn't wait for the model | No change | Model wait gone; the wait for an archivist remains |

## What goes wrong today

- **The model gets the closed text and isn't told it is closed.** The prompt includes every record's note but not `access_class` or `open_year`. Both breaches (R-011, R-016) copy a closed record's note word for word. Closed notes also go to the model provider with every request.
- **The `restricted` flag is useless.** It is false in all 22 rows, including both breaches.
- **Archivists' additions never reach the researcher.** `send()` returns the letter drafted before confirmation. 20 of 22 letters omit a confirmed record.
- **Filtering the model's ID list would not have stopped the breaches.** Both letters describe a record that is missing from the model's own list.

## Jobs

| Job | Verdict | Replacement | Why |
|---|---|---|---|
| Find matching records | **Replace, after a test** | Name lookup on the `subject` column | 22/22 lists correct, against 0/22 for the model |
| Decide what is restricted | **Replace** | Compare `access_class` and `open_year` with today's year | The README states the full rule |
| Write the letter | **Replace** | Template filled from the confirmed records | All 22 sent letters already share one skeleton |
| Handle requests with no name in them | **Archivist** | Show "no match found" | Frequency unknown; count it before paying for a model |

## Quick proof

Measured on the 22 closed requests, using the archivists' lists as the correct answer:

| Method | Lists fully correct | Records missed (of 44) | Wrong records |
|---|---|---|---|
| Current model | 0/22 | 22 | 0 |
| `app/search.py` (already written, not connected) | 22/22 | 0 | 0 |
| Name lookup | 22/22 | 0 | 0 |

Harder requests I invented, as illustrations and not a score:

| Request | `search.py` | Name lookup |
|---|---|---|
| "Marta Ellison, about 1910" (catalogue says 1912) | Nothing | Correct |
| "Can I book a visit to see the file on Pell Quay?" | 9 records, 7 wrong | Correct |
| "Records of Martha Elison please" | Wrong record ("please" contains "lease") | Correct |
| "Pell Quay and the Ellison family" | Not run | Correct |
| "I want school records from 1934" | Nothing | Nothing |

Don't connect `search.py` unchanged. A test template listed every confirmed record for all 22 requests and included no note text. Letter quality was not measured.

## Build plan

About 4 to 8 working days (estimated), with no training.

1. **Lookup.** Match the full `subject` name, then add close spellings and partial names, except words like "Bridge". Use the year to sort, never to exclude. Search names only, not notes.
2. **Access rule.** One function: closed if class C and the current year is before `open_year`. Stop on an unknown class.
3. **Letter.** Build it from `confirmed_ids` after confirmation:
   - Closed: title, "closed until YEAR", nothing else.
   - Class B: "can be read only in the reading room", on that record's line.
   - Always: book, bring identification.
4. **Change to the desk.** Today the letter exists before confirmation. This plan writes it afterwards, so show archivists the finished letter before it goes out.
5. **Tests.** No note text in any letter; every confirmed ID appears; unknown IDs are rejected.
6. **Switch.** Keep the model matcher behind a setting for a few weeks. Don't keep the model's letter.

**Test that decides the lookup:** run it beside the model on the next 70 or so requests, about one week. Switch if it misses fewer confirmed records than the model. If "no match" is common, consider a model for those requests only, sending titles without notes and accepting only IDs back.

## Assumptions

- **Could change the lookup verdict:** the sample resembles real requests. IDs R-019 to R-032 are absent, reason unknown.
- **Could change the letter:** a closed record's title may be shown. If titles reveal too much, use IDs.

## Strongest remaining objection

The 22/22 may flatter the lookup: every sample request spells the name exactly as the catalogue does. Real letters may use old place names or themes. The one-week test would show this.

## Also noticed

`python -m app.desk`, the documented start command, fails with `No module named 'answer'`. Use `from app.answer import ...` style imports.
