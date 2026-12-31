"""Record the letter an inspector writes after opening the hive."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LETTERS_PATH = ROOT / "data" / "letters.csv"
GRADES = ("A", "B", "C", "D", "E")

FIELDS = ["visit_id", "inspector", "inspector_grade", "letter"]


def save_letter(visit_id: str, inspector: str, inspector_grade: str, letter: str) -> None:
    """Write the letter the inspector composed. The text is stored as given."""
    if inspector_grade not in GRADES:
        raise ValueError("inspector grade must be A, B, C, D, or E")
    text = letter.strip()
    if not visit_id or not inspector or not text:
        raise ValueError("visit, inspector, and letter text are required")

    LETTERS_PATH.parent.mkdir(parents=True, exist_ok=True)
    new_file = not LETTERS_PATH.exists()
    with LETTERS_PATH.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(
            {
                "visit_id": visit_id,
                "inspector": inspector,
                "inspector_grade": inspector_grade,
                "letter": text,
            }
        )


def letter_for(visit_id: str) -> dict | None:
    if not LETTERS_PATH.exists():
        return None
    with LETTERS_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["visit_id"] == visit_id:
                return row
    return None
