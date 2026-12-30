"""Saves reports. `final_department` is set by staff when a report is closed."""

import sqlite3

db = sqlite3.connect("citydesk.db", check_same_thread=False)
db.execute(
    """CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        text TEXT,
        llm_department TEXT,
        final_department TEXT,
        street_id TEXT,
        urgent INTEGER
    )"""
)


def save(text: str, llm_department: str, street_id: str | None, urgent: bool) -> int:
    cursor = db.execute(
        "INSERT INTO reports (text, llm_department, street_id, urgent) VALUES (?, ?, ?, ?)",
        (text, llm_department, street_id, int(urgent)),
    )
    db.commit()
    return cursor.lastrowid


def close(report_id: int, department: str) -> None:
    db.execute("UPDATE reports SET final_department = ? WHERE id = ?", (department, report_id))
    db.commit()
