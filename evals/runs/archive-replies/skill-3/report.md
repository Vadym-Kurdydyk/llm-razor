# Which parts of the archive desk don't need an LLM?
2027-01-01, quick mode

## Verdict

**The access check and the letter don't need an LLM, and neither does most of the record matching.** Keep a model only for requests that a catalogue lookup can't place.

- **First step:** after the archivist confirms the records, have code write the letter from the title, year, `access_class` and `open_year`. It never reads `note`, so it cannot quote a closed file.
- **Destination:** a catalogue lookup lists the records first. The model only suggests records when the lookup finds nothing, and it never sees notes.

The matching result is promising but unproven, because the sample requests are unusually uniform.

| Goal, from the README | After the first step | At the destination |
|---|---|---|
| No letter quotes a closed record | Met: notes never reach the letter | Met, and notes no longer go to the model provider |
| Archivists stop adding missed records | Not met, but records they add now appear in the letter | Met for requests that name a catalogue subject |
| Researchers don't wait for the model | Not met | Met when the lookup finds a match; the archivist's check remains |

**Urgent: the model is retired.** `claude-sonnet-4-5` (`app/answer.py:9`) was withdrawn from Anthropic's own API on 30 November 2026 [1], so calls should now fail. I did not make a call to confirm this. The listed replacement is `claude-sonnet-5-6`. Changing the name does not fix the leaks.

## What goes wrong today

- **The model can't tell what is closed.** `catalogue_extract` (`answer.py:28-32`) sends every note but leaves out `access_class` and `open_year`. All 22 replies were marked unrestricted, including two that involved closed records.
- **Both closed records in the catalogue leaked.** Letters R-011 and R-016 quote the notes of HMA-024 (closed until 2036) and HMA-012 (closed until 2048) word for word.
- **Confirmation doesn't change the letter.** `send` (`desk.py:37-42`) checks that confirmation happened, then returns the original draft. 20 of 22 letters omit a record the archivist confirmed.
- **The documented start command should fail.** `python -m app.desk` can't find `answer`, because the imports expect `app/` on the path.

## Jobs

| Job | Where | Verdict | Why |
|---|---|---|---|
| Decide what is restricted | `answer.py:21` | **Replace** with code | It is a class and year comparison |
| Write the letter | `answer.py:22` | **Replace** with a template | All 22 sent letters already share one fixed wording |
| Match requests to records | `answer.py:20` | **Hybrid**: lookup first, model if nothing is found | The lookup beat the model on the sample, but unusual wording is untested |
| Confirm matches | `desk.py:30` | **Keep with archivists** | The README requires it |

## Tests on the 22 sample requests

All measured here. Archivist-confirmed lists are the correct answers.

| Matching method | Exact lists | Records missed | Wrong records added |
|---|---|---|---|
| Model (logged) | 0 of 22 | 22 of 44 | 0 |
| Existing `search.py`, currently unused | 22 of 22 | 0 of 44 | 0 |
| Look up the `subject` name, return all its records | 22 of 22 | 0 of 44 | 0 |

| Letter | Names every confirmed record | Quotes a closed note |
|---|---|---|
| Sent letters | 2 of 22 | 2 |
| Template | 22 of 22 | 0 |

The template's letter for R-016:

```
Thank you for your request R-016.
We found:
- Street book for Dunmere Lane (1896): open
- Water notes for Dunmere Lane (1896): closed until 2048
To visit, book with the reading room and bring identification.
```

**Use the subject lookup, not `search.py`, as the main method.** `search.py` demands an exact year, so "Marta Ellison around 1910" finds nothing, though her records are from 1912. It also matches ordinary words: "What notes do you have about my house file?" returned 13 records. The subject lookup handled both sensibly, but misses misspellings and "Ellison, Marta".

## Build plan

Effort is estimated for your developer: about 5 to 9 working days, within the month.

| Step | Change | Effort |
|---|---|---|
| 1. Letter | Build it in `send` from `confirmed_ids`. Use today's date for the year. Stop on an unknown class or record ID. Add wording for "nothing found". | 1–2 days |
| 2. Lookup | Match `subject` ignoring case and punctuation. Use the year to sort, not to exclude. Show close spellings as suggestions. | 2–3 days |
| 3. Model fallback | Update the model. Ask only for `record_ids`. Send ID, title, year and subject, never notes. | 1 day |
| 4. Tests | Listed below. | 1–3 days |

Tests: no closed note ever appears, closed records show their opening year, class B records say "reading room", and the letter follows records the archivist adds or removes.

The letter will no longer exist before confirmation, so show archivists the finished one before it goes out.

## Strongest remaining objection

**The sample may hide the hard requests.** It uses only two wordings, and every confirmed list is simply all records for the named subject. IDs R-019 to R-032 are absent, without explanation. Real letters may misspell names, describe a topic, or want just one item.

This doesn't affect the letter. For matching, run the lookup on 50 to 100 randomly chosen past requests, including the missing ones, and compare it with the archivists' lists. If almost all are placed, drop the model.

## Assumptions

- Titles of closed records may appear in letters, since staff may confirm that a record exists. **If a title itself is sensitive, the template needs a neutral label.**
- Letters need only the README's three points.
- Cost is not a goal. It was roughly $2 a month (estimated: 300 requests, 1,300 input and 100 output tokens each, at the old model's $3/$15 per million [2]).

## Next step

Build step 1. It closes the serious risk and depends on no model.

## Sources

Opened 2027-01-01:

1. https://platform.claude.com/docs/en/about-claude/model-deprecations
2. https://platform.claude.com/docs/en/about-claude/pricing
