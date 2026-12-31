"""Answers one researcher request with a single model call."""

import json

import anthropic

from catalogue import load_catalogue

MODEL = "claude-sonnet-4-5"

PROMPT = """You answer requests sent to the Hollin Municipal Archive.

Catalogue:
{catalogue}

Request:
{request}

Return JSON with these fields:
- record_ids: a list of catalogue ids that match the request
- restricted: true if any matching record is closed to researchers
- letter: the reply the researcher will receive. Say what was found, what is restricted, and how to visit. Visits are booked with the reading room. The researcher should bring identification. Class B records are read in the room.
"""

client = anthropic.Anthropic()


def catalogue_extract(rows: list[dict]) -> str:
    lines = []
    for row in rows:
        lines.append(f"{row['id']}: {row['title']} ({row['year']}). {row['note']}")
    return "\n".join(lines)


def answer(request: str) -> dict:
    rows = load_catalogue()
    message = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": PROMPT.format(
                    catalogue=catalogue_extract(rows),
                    request=request,
                ),
            }
        ],
    )
    text = next(block.text for block in message.content if block.type == "text")
    result = json.loads(text)
    return {
        "record_ids": result["record_ids"],
        "restricted": result["restricted"],
        "letter": result["letter"],
    }
