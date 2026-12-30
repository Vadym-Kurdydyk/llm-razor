"""Asks Claude which products are on a shelf photo."""

import base64
import csv
import json
from pathlib import Path

import anthropic

client = anthropic.Anthropic()


def catalogue_text() -> str:
    with Path("data/catalogue.csv").open(newline="") as file:
        return "\n".join(f"{row['product_id']}: {row['name']}" for row in csv.DictReader(file))


def recognise(photo: bytes) -> list[dict]:
    """Returns [{"product_id": ..., "count": ...}, ...] for one JPEG."""
    message = client.messages.create(
        model="claude-opus-5-6",
        max_tokens=8000,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": base64.b64encode(photo).decode(),
                        },
                    },
                    {
                        "type": "text",
                        "text": "List every product from this catalogue that you can see on the shelf, and how "
                        "many of each. Return only a JSON list of objects with product_id and count.\n\n"
                        + catalogue_text(),
                    },
                ],
            }
        ],
    )
    text = next(block.text for block in message.content if block.type == "text")
    return json.loads(text)
