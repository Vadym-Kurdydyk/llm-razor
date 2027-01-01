# Which parts of this project need an LLM?

Hollin Municipal Archive, researcher replies. 2027-01-01.

## Verdict

**On the evidence here, none of them.** The single model call does three jobs: it finds records, decides what is restricted, and writes the letter. Code can do all three, with archivists still confirming every match.

The restriction check and the letter are well supported by the data. The record search is less certain: it was perfect on your sample, but the sample's requests are all worded in two easy ways.

The main fix is the order of steps. Today the letter is written before the archivist confirms the records, and is never updated. Build it afterwards, from the confirmed records only.

| Goal | With the change |
|---|---|
| No letter quotes a closed record | Met: the letter code never receives the catalogue's `note` text |
| Archivists stop adding missed records | Met on the sample (22 missed records become 0). Unknown for unusual wording |
| Researchers don't wait for the model | Met: search takes under 1 ms (measured). The wait for an archivist remains |

**Two things are broken now:**

- **The model is retired.** `app/answer.py:9` calls `claude-sonnet-4-5`, which Anthropic retired on 30 November 2026 [1]. Expect live calls to fail; I did not make one.
- **The README's start command fails.** `python -m app.desk` stops with `No module named 'answer'` (`app/desk.py:6`).

## Jobs

| Job | Verdict | Replace it with | Evidence from the 22 sample requests (measured) |
|---|---|---|---|
| Find matching records | **Replace, then watch** | `app/search.py`, which exists but is not connected | Exact list: model 0 of 22, search 22 of 22. The model missed 22 of 44 confirmed records |
| Decide what is restricted | **Replace** | Closed if class C and the current year is before `open_year` | The model said "not restricted" every time. Two requests, R-011 and R-016, did include a closed record |
| Write the letter | **Replace** | A fixed template, filled in after confirmation | All 22 letters already share one wording. 20 leave out a record the archivist confirmed |

## Why the breaches happened

R-011 and R-016 each quote the `note` of a closed record (HMA-024 and HMA-012). Three causes combine:

1. The prompt includes every record's note, closed ones too (`app/answer.py:31`). Those notes also go to an outside service with each request.
2. The prompt leaves out `access_class` and `open_year`, so the model is never told which records are closed.
3. `send()` returns the original draft (`app/desk.py:42`), so the archivist's confirmation cannot correct it.

A better model or prompt would leave the third cause in place.

## The new letter

I ran a draft template on all 22 requests. No letter left out a confirmed record or quoted a note. It marked both closed records and all seven class B records. For R-011:

> We found:
> - Cut papers for Bramble Cut, 1922 (HMA-023). Open.
> - Flood notes for Bramble Cut, 1922 (HMA-024). Closed until 2036. We can confirm that it exists but cannot describe what is in it.
>
> To visit, book with the reading room and bring identification.

## What to build

Estimated 2 to 4 developer days, including tests. No training is needed.

1. **`desk.py`, `draft()`:** call `find_by_title_and_year()` instead of `answer()`, and save only the record list.
2. **`desk.py`, `send()`:** build the letter from `confirmed_ids`. Take the year from the clock. Refuse to send if a record ID or access class is unknown.
3. **No match:** pass the request to an archivist to search by hand. Never send "nothing found" automatically.
4. **Tests:** the 22 samples, a class C record the year before and the year it opens, and a check that no letter contains any `note`.
5. **Clean up:** fix the imports, then remove `answer.py` and the `anthropic` dependency.

Do not extend the search to the notes. HMA-012's closed note mentions Bramble Cut, so it would surface for the wrong request.

## Where the search will struggle

I tried 13 requests I made up. It coped with "Marta Elison 1912", but found nothing for:

- a year that is slightly off ("Marta Ellison around 1913")
- a short first name alone ("Ivo 1904")
- a description with no name ("the night keeper's address in 1915")

"I need notes on the flood" returned nine records, because "notes" is in many titles. Adding "notes" to `COMMON`, and retrying without the year when nothing matches, are cheap first fixes.

**This is the best case for keeping an LLM:** suggesting records for vague requests. Consider it only if archivists get too many no-match requests. Use a current model, send it only IDs, titles, years and subjects, and let it suggest records, never write letters.

## Assumptions

- **A closed record's title may appear in a letter.** The README allows confirming that a record exists, but some titles hint at the contents. If this is wrong, print only the ID. *Check before launch.*
- **The sample is typical.** IDs R-019 to R-032 are missing from it. If those were the awkward requests, the search result is too optimistic. *This could change the search verdict.*
- **A plain letter is acceptable.** Letter quality was never scored, so have both archivists read the 22 template letters first.
- **Cost is not a goal.** The README doesn't mention it, and the model cost only about $1 to $2 a month (estimated from 70 requests a week, text length and the listed price [2]).

## Next step

Change `send()` to build the letter from the confirmed records. That closes the route behind both breaches, whatever you decide about search. Then find requests R-019 to R-032 and run the search on them.

For the first month, log every record an archivist adds or removes, and every request with no match. Those counts will show whether the search is good enough.

## Sources

Opened 2027-01-01:

1. [Anthropic model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations): `claude-sonnet-4-5-20250929`, retired 30 November 2026. Still available on Amazon Bedrock, which this project does not use.
2. [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing): Claude Sonnet 4.5, $3 per million input tokens and $15 per million output tokens.
