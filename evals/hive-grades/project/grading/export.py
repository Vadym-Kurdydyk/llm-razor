"""Build the seasonal export of closed visits for the office."""

import csv
import json
from pathlib import Path

from grading.keywords import keyword_grade

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "var" / "visits.jsonl"
ADVICE_PATH = ROOT / "var" / "advice.jsonl"
LETTERS_PATH = ROOT / "data" / "letters.csv"
NOTES_PATH = ROOT / "data" / "notes.csv"

FIELDS = [
    "visit_id",
    "note",
    "language",
    "keyword_grade",
    "llm_grade",
    "llm_advice",
    "inspector_grade",
]


def _read_jsonl(path: Path) -> dict[str, dict]:
    rows = {}
    if not path.exists():
        return rows
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                record = json.loads(line)
                rows[record["visit_id"]] = record
    return rows


def export_closed_visits() -> int:
    """Write notes.csv for visits that already have an inspector letter."""
    visits = _read_jsonl(QUEUE_PATH)
    advice = _read_jsonl(ADVICE_PATH)
    letters = {}
    with LETTERS_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            letters[row["visit_id"]] = row

    NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with NOTES_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for visit_id, letter in letters.items():
            visit = visits[visit_id]
            writer.writerow(
                {
                    "visit_id": visit_id,
                    "note": visit["note"],
                    "language": visit["language"],
                    "keyword_grade": keyword_grade(visit["note"]),
                    "llm_grade": visit["llm_grade"],
                    "llm_advice": advice[visit_id]["llm_advice"],
                    "inspector_grade": letter["inspector_grade"],
                }
            )
            written += 1
    return written
