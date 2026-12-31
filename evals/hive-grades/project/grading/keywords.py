"""Grade a note with the phrase list shipped last spring."""

import csv
from pathlib import Path

KEYWORDS_PATH = Path(__file__).resolve().parent.parent / "keywords.csv"
DEFAULT_GRADE = "C"


def load_phrases(path: Path = KEYWORDS_PATH) -> list[tuple[str, str]]:
    phrases = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            phrase = row["phrase"].strip().lower()
            grade = row["grade"].strip()
            if phrase and grade:
                phrases.append((phrase, grade))
    return phrases


PHRASES = load_phrases()


def keyword_grade(note: str) -> str:
    """Return the grade of the first phrase found in the note, else C."""
    text = note.lower()
    for phrase, grade in PHRASES:
        if phrase in text:
            return grade
    return DEFAULT_GRADE
