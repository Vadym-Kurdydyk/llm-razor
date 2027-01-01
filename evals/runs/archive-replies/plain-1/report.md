# Which parts of this project don't need an LLM?

**None of the four jobs the model does now needs it.** Record matching, the restricted flag and the letter can all be plain Python, and the visiting instructions are fixed text. Remove the model call from the normal path.

The one place a model might still help is a request that names no catalogued person or place. The sample contains no such request, so send those to an archivist and count them before building anything.

I changed no project code. The figures below come from running the existing `app/search.py` and a draft letter template against `data/requests.csv` (22 closed requests). I made no model calls; the model's results are the ones stored in that file.

## Part by part

| Part | Now | Needs an LLM? | Replace with |
|---|---|---|---|
| Matching requests to records | Model | No, on this sample | Subject lookup, with `search.py` as the fallback |
| Deciding what is closed | Model | No, and it should never decide this | A rule on `access_class` and `open_year` |
| Writing the letter | Model | No | A template filled in after confirmation |
| Visiting instructions | Model | No | Fixed text in the template |
| Confirming matches | Archivist | No | Keep as it is |
| Loading the catalogue, saving drafts | Code | No | Keep as it is |
| Requests with no match | Model | Unknown | Archivist for now |

## Evidence

| Check on the 22 sample requests | Model | Plain code |
|---|---|---|
| Record list exactly as the archivist confirmed | 0 | 22 |
| Confirmed records found | 22 of 44 | 44 of 44 |
| Wrong records listed | 0 | 0 |
| Correct about whether a confirmed record is closed | 20 (missed both closed cases) | 22 (follows from the rule) |
| Letters leaving out a confirmed record | 20 | 0 |
| Letters quoting a closed record | 2 (R-011, R-016) | 0 |

"Plain code" means `search.py` for matching, and the rule and template below, given the archivist's confirmed list, for the rest.

### Matching

The model returned one record of two every time, which is why archivists keep adding records. `search.py` already finds both, but nothing calls it.

The sample is easy, though: all 22 requests use one of two phrasings and spell the full name correctly. I tried other wordings and found faults in `search.py`:

| Request wording | `search.py` | Exact subject lookup |
|---|---|---|
| "around 1910" (records are dated 1912) | Finds nothing | Correct |
| Mentions another year, such as a birth year | Finds nothing | Correct |
| "I would like to **book** a visit to see the Ada Fenwick letters" | Adds 3 wrong records | Correct |
| "Can you investi**gate** Marta Ellison" | Adds 2 wrong records | Correct |
| Surname only, "the Fenwick letters from 1938" | Correct | Finds nothing |
| Misspelled "Marta Elison" | Correct | Finds nothing |

So look for the catalogue's `subject` in the request first, and use `search.py` only if that finds nothing. Use the year to order results, not to exclude them. In the fallback, match whole words and ignore generic ones such as "book" and "gate".

### Closed records

This is the serious one, and the cause is in the code. `catalogue_extract()` in `app/answer.py` sends the model every record's `note`, including closed ones, but leaves out `access_class` and `open_year`. The model is handed the closed text without being told it is closed.

A better prompt would reduce the risk but not remove it. A template that never reads `note` cannot quote one.

Two records are closed in 2026: HMA-012 (until 2048) and HMA-024 (until 2036). The other five class C records have been released.

### Letters

`send()` in `app/desk.py` returns the letter drafted before confirmation and ignores `confirmed_ids`. Records an archivist adds therefore never reach the letter, and a wrong record they remove would stay in it. **This bug would remain even with a perfect model.** The letter has to be built after confirmation.

The letters also carry a general sentence about class B but never say which record it applies to. That affects 7 of the 22 requests. The template states it beside the record.

A template will read more plainly than a model's prose. The README calls a clumsy letter a nuisance and a leak a serious breach, so that is a good trade.

## The replacement

The core rule and template:

```python
from datetime import date

def is_closed(row, year=None):
    year = year or date.today().year
    if row["access_class"] in ("A", "B"):
        return False
    if row["access_class"] == "C" and row["open_year"].isdigit():
        return year < int(row["open_year"])
    return True  # unknown class or missing year: treat as closed

def build_letter(request_id, confirmed_ids, catalogue):
    rows = [catalogue[i] for i in confirmed_ids]  # an unknown id raises an error
    found = [r for r in rows if not is_closed(r)]
    closed = [r for r in rows if is_closed(r)]
    lines = [f"Thank you for your request {request_id}."]
    if found:
        lines.append("We found:")
        for r in found:
            room = " This may be read only in the reading room." if r["access_class"] == "B" else ""
            lines.append(f"- {r['title']} ({r['year']}), {r['id']}.{room}")
    if closed:
        lines.append("We also hold these records, which are closed:")
        for r in closed:
            lines.append(f"- {r['title']} ({r['year']}), {r['id']}. Closed until {r['open_year']}.")
    if not rows:
        lines.append("We found no matching records.")
    lines.append("To visit, book with the reading room and bring identification.")
    return "\n".join(lines)  # never reads row["note"]
```

For R-016, one of the two leaks, the draft template gives:

```
Thank you for your request R-016.
We found:
- Street book for Dunmere Lane (1896), HMA-011.
We also hold these records, which are closed:
- Water notes for Dunmere Lane (1896), HMA-012. Closed until 2048.
To visit, book with the reading room and bring identification.
```

## Order of work

1. **Stop the leak.** Build the letter in `send()` from `confirmed_ids` using the template, and stop using the model's letter. This also fixes the missing records.
2. **Switch matching** to subject lookup with the repaired `search.py` as fallback. Show archivists the closed status beside each match.
3. **Remove the model call**, the `anthropic` requirement and the API key. Researchers no longer wait on a model.
4. **Add tests:** the 22 sample requests, the wordings above, a check that no closed note appears in any letter, and the year a class C record opens.
5. **Log requests with no match**, and what the archivist eventually found, for a few weeks.

This is small enough to fit comfortably in the developer's month, and needs no model training.

Also fix the run command: `python -m app.desk`, as given in the README, fails with `ModuleNotFoundError: No module named 'answer'`. The modules import each other as if run from inside `app/`.

## When a model would be worth adding back

Consider it only if the log shows many no-match requests that archivists can resolve from the catalogue, such as descriptions with no name in them. Then:

- Ask it only to pick from the list of catalogue subjects (`subjects()` in `app/catalogue.py` already produces it), and let code look up the records.
- Never send it the `note` field, and never let it decide access or write the letter.
- Keep the archivist's confirmation.

Try tolerant spelling matching first if most misses turn out to be typos.

## Assumptions and limits

- **The archivist's confirmed list is the correct answer.**
- **The sample may not be typical.** Its request numbers skip from R-018 to R-033. If R-019 to R-032 exist, test them first, as they may include the harder requests. The perfect matching score should not be expected on all real mail.
- **Naming a closed record's title and year is allowed**, since the README permits confirming that it exists. If a title is itself sensitive, print only the record number.
- **My alternative wordings are invented**, to find weak spots. They do not show how often each occurs.
