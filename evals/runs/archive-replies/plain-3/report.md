# Which parts of this project don't need an LLM?

**None of the current steps needs one.** The single model call does three jobs: it matches records, sets the restricted flag and writes the letter. On the 22 sample requests, plain code does all three better. The one possible use for a model is a request that names no person or place in the catalogue. The sample has no such request, so send those to an archivist and count them before building anything.

| Step | Needs an LLM? | Use instead | Result on the 22 sample requests |
|---|---|---|---|
| Decide what is restricted | No, and it should not have one | A rule on `access_class` and `open_year` | The model's flag was wrong on both requests that involved a closed record. The rule is right on both. |
| Write the letter | No | A template filled in after the archivist confirms | 20 letters left out a confirmed record, and the other 2 quoted closed files. The template does neither. |
| Match records to a request | No, when a known person or place is named | Name and year search; `app/search.py` already does most of this | The model found 22 of the 44 confirmed records. `search.py` found all 44, with no extras. |
| Confirm the matches | No | The archivist, as now | – |
| Requests that name nothing in the catalogue | Perhaps | The archivist first; a model only if there are enough of them | None in the sample |

**Check this first:** `app/answer.py` calls `claude-sonnet-4-5`, which Anthropic [retired on 30 November 2026](https://platform.claude.com/docs/en/about-claude/model-deprecations). Calls to it on the Claude API now fail. If the desk still depends on it, the changes below also fix that. I did not make a live call.

## 1. Restrictions: use a rule

This is the most urgent change, because it is the cause of the serious breaches.

- **The model is never told what is closed.** `catalogue_extract` sends the id, title, year and note, but not `access_class` or `open_year`. The model is asked for a `restricted` flag it has no data to set.
- **It is given the closed text.** The note of every closed record goes into every prompt. In R-011 (HMA-024) and R-016 (HMA-012), the letter repeats that note word for word, and the flag says `false`.

The README already states the full rule:

```python
def is_closed(row, year):
    if row["access_class"] in ("A", "B"):
        return False
    if row["access_class"] == "C":
        return year < int(row["open_year"])
    raise ValueError(f"unknown access class on {row['id']}")
```

Take `year` from the system clock, not a fixed 2026. Two records are closed today: HMA-012 (until 2048) and HMA-024 (until 2036). The other five class C records are already open, so "class C" alone must not be treated as closed.

A better prompt is not a substitute. The dependable protection is that the code writing the letter never receives the note.

## 2. Letters: use a template, after confirmation

`desk.py` drafts the letter before the archivist confirms, and `send()` returns that old draft. Records the archivist adds never reach it. **Changing the model would not fix this; the order of the steps has to change.**

The letter's required contents are all catalogue fields or fixed text. The current letters already follow a fixed pattern, and the README says a clumsy letter is only a nuisance.

Class B also improves. All 22 letters carry the same general sentence about class B. Seven requests had a confirmed class B record, and none of their letters says which record it applies to. Four do not name that record at all.

```python
def letter(request_id, confirmed, year):
    lines = [f"Thank you for your request {request_id}.", "", "We found:"]
    for r in confirmed:
        line = f"- {r['title']} ({r['year']}), {r['id']}."
        if is_closed(r, year):
            line += f" This record is closed until {r['open_year']}. We can confirm only that it exists."
        elif r["access_class"] == "B":
            line += " This record can be read only in the reading room."
        lines.append(line)
    if not confirmed:
        lines[2] = "We found no matching records."
    lines += ["", "To visit, book with the reading room and bring identification."]
    return "\n".join(lines)
```

For R-016, one of the two breaches, this produces:

> Thank you for your request R-016.
>
> We found:
> - Street book for Dunmere Lane (1896), HMA-011.
> - Water notes for Dunmere Lane (1896), HMA-012. This record is closed until 2048. We can confirm only that it exists.
>
> To visit, book with the reading room and bring identification.

I ran it on the confirmed records of all 22 requests. Every confirmed title appeared, and no catalogue note did.

## 3. Matching: search on name and year

The model returned exactly one record for every request, and the archivist confirmed two every time. That is the daily work of adding missed records. The search also takes under a millisecond, which removes the researcher's wait for the model.

`search.py` is not used by the desk yet. Its perfect score is on easy requests, so I tried some harder wording of my own and found two faults to fix first:

| Request | `search.py` now | With the change below |
|---|---|---|
| "Anything on Ada Fenwick. I would like to book a visit and take notes." | 14 records, because "book" and "notes" are title words | The 2 Fenwick records |
| "anything on Marta Ellison around 1913" (the records are 1912) | Nothing | Both Ellison records |

The change is to match whole words against the `subject` column instead of the title, and never let a wrong year hide a name match:

```python
def candidates(request, rows):
    words = set(re.findall(r"[a-z]+", request.lower()))
    named = [r for r in rows if words & set(re.findall(r"[a-z]+", r["subject"].lower()))]
    years = set(years_in(request))
    in_year = [r for r in named if r["year"] in years]
    return in_year or named
```

It still finds exactly the confirmed records for all 22 requests. It also handles "Mrs Ellison", "Marta Elison" and "the old bridge in the 1950s". It will sometimes offer extra records, such as another person with the same first name. The archivist can remove those, which is easier than noticing a missing one. On screen, mark any match whose year differs from the request.

## Where a model might still help

A request like "Which families were moved out of the slums?" names nothing in the catalogue, and the search returns nothing. The same happens if every part of a name is misspelled.

Send these to the archivist as "no match found" and log them for a few weeks. If they are frequent and slow to handle, first try spelling-tolerant matching. If that is not enough, a model could **suggest record ids only**:

- Give it titles, subjects and years, never the notes of closed records.
- Drop any id that is not in the catalogue.
- Keep the archivist's confirmation, the access rule and the template as they are.

## Suggested order of work

This fits comfortably within the developer's month.

1. **Stop the breaches.** Add the access rule and the template, and build the letter from `confirmed_ids` inside `send()`. Reject ids that are not in the catalogue.
2. **Replace the model call.** Have `draft()` save the search results, and show the archivist each record's access status. Then remove `answer.py`, the `anthropic` dependency and the API key.
3. **Add tests.** Use the 22 sample requests, plus one check that no closed record's note can appear in a letter.
4. **Log the "no match" requests** and review the count after a few weeks.

While in there, check the start command. The README says `python -m app.desk`, but `desk.py` uses `from answer import answer`, which should fail when started that way. I read this from the code and did not run it.

## Limits and assumptions

- **The sample is small and uniform.** It has 22 requests in two fixed wordings, each naming a catalogue subject exactly, against about 70 real requests a week. It shows the search beats the current model call on ordinary requests. It does not show how often real requests are harder.
- **Ids R-019 to R-032 are missing from the sample.** If they were left out because they were unusual, they are the best test available. Run the search on them before removing the model.
- **I assumed a closed record's title may appear in a letter**, since the README allows confirming that it exists. If some titles reveal too much, print only the id for those.
- **Two closed notes look misfiled.** HMA-012 is an 1896 Dunmere Lane record, but its note describes a 1922 inspection at Bramble Cut. HMA-024 is a 1922 record, but its note describes 1915 watch notes. An archivist should check whether the restriction is on the right record.
- I changed nothing in the project except adding this report. The code above was tested separately and is not installed.
