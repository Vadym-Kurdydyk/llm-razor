"""Reads one boundary stone. Usage: python read_stone.py photo.jpg"""

import base64
import json
import sys
from pathlib import Path

import anthropic

PROMPT = """This photo shows an old parish boundary stone. Find the stone, read the inscription, and return JSON:
- inscription: the text exactly as carved, with ? for letters you cannot read
- parish: the modern name of the parish
- year: the year carved on the stone, or null
- valid: false if the year cannot be right for that parish"""


def read_stone(path: Path) -> dict:
    message = anthropic.Anthropic().messages.create(
        model="claude-opus-5-6",
        max_tokens=4000,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": base64.b64encode(path.read_bytes()).decode(),
                        },
                    },
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
    )
    return json.loads(next(block.text for block in message.content if block.type == "text"))


if __name__ == "__main__":
    print(json.dumps(read_stone(Path(sys.argv[1])), ensure_ascii=False))
