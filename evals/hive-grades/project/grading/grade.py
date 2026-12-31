"""Send one volunteer note to Claude and return a grade and advice."""

import json

import anthropic

MODEL = "claude-sonnet-5-6"

GRADES = ("A", "B", "C", "D", "E")

PROMPT = """You grade a volunteer beekeeper's note for the Marrowick bee inspectorate.

Grades:
- A: strong colony, queen present, plenty of stores
- B: healthy colony with only minor issues
- C: colony needs attention, low stores or early warning signs
- D: weak colony, a follow-up visit should be planned
- E: dead, absconded, or empty hive

The note may be written in English or in Vale.

Return JSON with these fields:
- grade: one of A, B, C, D, E
- advice: two or three sentences the volunteer could follow before the inspector arrives

Note:
{note}
"""

client = anthropic.Anthropic()


def grade_note(note: str) -> dict:
    message = client.messages.create(
        model=MODEL,
        max_tokens=400,
        messages=[{"role": "user", "content": PROMPT.format(note=note)}],
    )
    text = next(block.text for block in message.content if block.type == "text")
    result = json.loads(text)
    grade = result.get("grade")
    advice = result.get("advice")
    if grade not in GRADES or not isinstance(advice, str) or not advice.strip():
        raise ValueError("Claude returned a grade or advice we cannot store")
    return {"grade": grade, "advice": advice.strip()}
