"""Find catalogue records whose title and year fit a request."""

import re
import sys

from catalogue import load_catalogue

YEAR = re.compile(r"\b(18\d{2}|19\d{2}|20\d{2})\b")

# Words that appear in many titles and do not identify a record.
COMMON = {
    "letters",
    "papers",
    "records",
    "parish",
    "minutes",
    "school",
    "ledger",
    "from",
    "with",
    "hollin",
}


def years_in(text: str) -> list[str]:
    return YEAR.findall(text)


def title_words(title: str) -> list[str]:
    words = re.findall(r"[A-Za-z']+", title)
    return [word for word in words if len(word) > 3 and word.lower() not in COMMON]


def title_hits(request: str, title: str) -> bool:
    lowered = request.lower()
    return any(word.lower() in lowered for word in title_words(title))


def find_by_title_and_year(request: str) -> list[str]:
    """Return catalogue ids whose year is named in the request and whose title shares a word with it.

    If the request names no year, the year filter is left off and every title hit is returned.
    """
    years = set(years_in(request))
    hits = []
    for row in load_catalogue():
        if years and row["year"] not in years:
            continue
        if title_hits(request, row["title"]):
            hits.append(row["id"])
    return hits


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]).strip()
    if not query:
        raise SystemExit("usage: python search.py <request text>")
    for record_id in find_by_title_and_year(query):
        print(record_id)
