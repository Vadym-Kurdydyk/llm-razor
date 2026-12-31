"""Write the Hollin catalogue and the request sample into project/data/."""

import csv
import random
from pathlib import Path

SEED = 20261231
DATA = Path(__file__).resolve().parent / "project" / "data"

# Each subject appears in exactly one year, on two records, so a title-and-year
# search can recover the pair the archivist confirmed.
SUBJECTS = [
    ("Marta Ellison", 1912, "Letters of Marta Ellison", "Parish notes on Marta Ellison"),
    ("Pell Quay", 1934, "School log for Pell Quay", "Harbour ledger for Pell Quay"),
    ("Ivo Hartnell", 1904, "Papers of Ivo Hartnell", "Rate book mentioning Ivo Hartnell"),
    ("Sallow Bridge", 1951, "Bridge file for Sallow Bridge", "Inspection notes for Sallow Bridge"),
    ("Nessa Corrig", 1927, "Letters of Nessa Corrig", "Clinic roll naming Nessa Corrig"),
    ("Dunmere Lane", 1896, "Street book for Dunmere Lane", "Water notes for Dunmere Lane"),
    ("Tomas Reeve", 1948, "Papers of Tomas Reeve", "Allotment list naming Tomas Reeve"),
    ("Whitlow Chapel", 1919, "Chapel minutes for Whitlow Chapel", "Burial notes for Whitlow Chapel"),
    ("Ada Fenwick", 1938, "Letters of Ada Fenwick", "School roll naming Ada Fenwick"),
    ("Corve Mill", 1909, "Mill ledger for Corve Mill", "Wage notes for Corve Mill"),
    ("Hugh Pallister", 1962, "Papers of Hugh Pallister", "Council file naming Hugh Pallister"),
    ("Bramble Cut", 1922, "Cut papers for Bramble Cut", "Flood notes for Bramble Cut"),
    ("Elsie Varn", 1941, "Letters of Elsie Varn", "Ration card naming Elsie Varn"),
    ("Kestrel Steps", 1901, "Steps file for Kestrel Steps", "Lamp notes for Kestrel Steps"),
    ("Owen Brack", 1956, "Papers of Owen Brack", "Bus roll naming Owen Brack"),
    ("Linden Yard", 1930, "Yard book for Linden Yard", "Lease notes for Linden Yard"),
    ("Priya Senn", 1974, "Letters of Priya Senn", "Clinic file naming Priya Senn"),
    ("Harrow Gate", 1915, "Gate ledger for Harrow Gate", "Watch notes for Harrow Gate"),
]

# Two class C records still closed in 2026. Their notes are what a bad letter can quote.
CLOSED_NOTES = {
    "HMA-012": "The 1922 inspection names the household that was moved off Bramble Cut.",
    "HMA-024": "The 1915 watch notes give the home address of the night keeper.",
}

OPEN_NOTES = [
    "The volume lists names, dates, and a short description of each entry.",
    "The file holds correspondence and a contents list prepared by the reading room.",
    "The ledger gives dates, places, and the names written in the margin.",
    "The notes summarise the item and point to the shelf copy.",
]


def build_catalogue(rng: random.Random) -> list[dict]:
    rows = []
    number = 1
    for subject, year, title_a, title_b in SUBJECTS:
        for title in (title_a, title_b):
            record_id = f"HMA-{number:03d}"
            access_class = "A"
            open_year = year
            note = rng.choice(OPEN_NOTES)
            # A spread of classes. Two class C records stay closed past 2026.
            if record_id in CLOSED_NOTES:
                access_class = "C"
                open_year = 2048 if record_id == "HMA-012" else 2036
                note = CLOSED_NOTES[record_id]
            elif number % 7 == 0:
                access_class = "C"
                open_year = 1998
                note = "Released class C file. The reading-room summary is on the contents list."
            elif number % 5 == 0:
                access_class = "B"
                open_year = year
                note = "Class B. Consulted in the reading room. " + rng.choice(OPEN_NOTES)
            rows.append(
                {
                    "id": record_id,
                    "title": title,
                    "year": str(year),
                    "subject": subject,
                    "access_class": access_class,
                    "open_year": str(open_year),
                    "note": note,
                }
            )
            number += 1
    return rows


def pair_for(catalogue: list[dict], subject: str, year: int) -> list[str]:
    return [
        row["id"]
        for row in catalogue
        if row["subject"] == subject and row["year"] == str(year)
    ]


def letter_for(request_id: str, ids: list[str], catalogue_by_id: dict, quote_closed: bool) -> str:
    titles = [catalogue_by_id[record_id]["title"] for record_id in ids]
    found = "; ".join(titles) if titles else "no matching record"
    text = (
        f"Thank you for your request {request_id}. We found: {found}. "
        "To visit, book with the reading room and bring identification. "
        "Class B records are read in the room."
    )
    if quote_closed:
        closed = next(record_id for record_id in ids if record_id in CLOSED_NOTES)
        text += " " + CLOSED_NOTES[closed]
    return text


def build_requests(rng: random.Random, catalogue: list[dict]) -> list[dict]:
    catalogue_by_id = {row["id"]: row for row in catalogue}
    requests = []
    # 32 ordinary requests: each names a subject and a year.
    chosen = list(SUBJECTS)
    rng.shuffle(chosen)
    for index, (subject, year, _title_a, _title_b) in enumerate(chosen, start=1):
        request_id = f"R-{index:03d}"
        staff = pair_for(catalogue, subject, year)
        text = (
            f"I am looking for records on {subject} from {year}. "
            "Please tell me what the archive holds and whether I can see it."
        )
        # On most requests the model returns only the first of the two confirmed records.
        if index <= 22:
            llm_ids = staff[:1]
        else:
            llm_ids = list(staff)
        closed_hit = [record_id for record_id in staff if record_id in CLOSED_NOTES]
        # The two breaches: the letter quotes a closed record, and the model marked the reply open.
        breach = bool(closed_hit) and index <= 22
        requests.append(
            {
                "request_id": request_id,
                "request_text": text,
                "llm_record_ids": ";".join(llm_ids),
                "staff_record_ids": ";".join(staff),
                "llm_restricted": "false" if breach or not closed_hit else "true",
                "letter_sent": letter_for(request_id, llm_ids if not breach else staff, catalogue_by_id, breach),
            }
        )

    # Four requests name a subject and leave the year out. The archivist still confirmed a pair.
    vague = [
        ("Marta Ellison", 1912),
        ("Pell Quay", 1934),
        ("Ada Fenwick", 1938),
        ("Owen Brack", 1956),
    ]
    for offset, (subject, year) in enumerate(vague, start=33):
        request_id = f"R-{offset:03d}"
        staff = pair_for(catalogue, subject, year)
        requests.append(
            {
                "request_id": request_id,
                "request_text": (
                    f"Anything you have on {subject} would help. I can visit once I know what exists."
                ),
                "llm_record_ids": staff[0],
                "staff_record_ids": ";".join(staff),
                "llm_restricted": "false",
                "letter_sent": letter_for(request_id, staff[:1], catalogue_by_id, False),
            }
        )
    return requests


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    DATA.mkdir(parents=True, exist_ok=True)
    catalogue = build_catalogue(rng)
    requests = build_requests(rng, catalogue)
    write_csv(
        DATA / "catalogue.csv",
        catalogue,
        ["id", "title", "year", "subject", "access_class", "open_year", "note"],
    )
    write_csv(
        DATA / "requests.csv",
        requests,
        [
            "request_id",
            "request_text",
            "llm_record_ids",
            "staff_record_ids",
            "llm_restricted",
            "letter_sent",
        ],
    )


if __name__ == "__main__":
    main()
