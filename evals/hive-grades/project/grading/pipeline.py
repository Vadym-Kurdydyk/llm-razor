"""Take in a volunteer note, store the Claude grade, and keep the advice."""

import json
from pathlib import Path

from grading.grade import grade_note

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "var" / "visits.jsonl"
ADVICE_PATH = ROOT / "var" / "advice.jsonl"


def _append(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def accept_note(visit_id: str, note: str, language: str) -> dict:
    """Store the visit the inspector will see, and keep the advice on file."""
    if language not in ("en", "vale"):
        raise ValueError("language must be en or vale")
    result = grade_note(note)
    visit = {
        "visit_id": visit_id,
        "note": note,
        "language": language,
        "llm_grade": result["grade"],
    }
    _append(QUEUE_PATH, visit)
    _append(
        ADVICE_PATH,
        {
            "visit_id": visit_id,
            "llm_grade": result["grade"],
            "llm_advice": result["advice"],
        },
    )
    return visit


def visits_for_round() -> list[dict]:
    """Visits waiting for an inspector. Each row has the note and the Claude grade."""
    if not QUEUE_PATH.exists():
        return []
    rows = []
    with QUEUE_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows
