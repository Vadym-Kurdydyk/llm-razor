"""Reading-room desk: draft a reply, record the archivist's confirmation, send the letter."""

import json
from pathlib import Path

from answer import answer

OUTBOX = Path(__file__).resolve().parents[1] / "data" / "outbox"


def draft_path(request_id: str) -> Path:
    return OUTBOX / f"{request_id}.json"


def draft(request_id: str, request: str) -> dict:
    result = answer(request)
    OUTBOX.mkdir(parents=True, exist_ok=True)
    payload = {
        "request_id": request_id,
        "request": request,
        "record_ids": result["record_ids"],
        "restricted": result["restricted"],
        "letter": result["letter"],
        "confirmed_ids": None,
    }
    draft_path(request_id).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return result


def confirm(request_id: str, confirmed_ids: list[str]) -> None:
    path = draft_path(request_id)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["confirmed_ids"] = list(confirmed_ids)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def send(request_id: str) -> str:
    path = draft_path(request_id)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload["confirmed_ids"] is None:
        raise RuntimeError("an archivist must confirm the records before the letter is sent")
    return payload["letter"]


def main() -> None:
    request_id = "demo"
    request = "I am looking for the school log for Pell Quay in 1934."
    draft(request_id, request)
    print(f"draft saved for {request_id}; an archivist confirms the records before send")


if __name__ == "__main__":
    main()
