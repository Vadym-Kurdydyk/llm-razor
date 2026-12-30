"""Sends each report to Claude and returns the routing decision."""

import json

import anthropic

MODEL = "claude-sonnet-5-6"

DEPARTMENTS = [
    "roads",
    "waste",
    "lighting",
    "parks",
    "water",
    "noise",
    "animals",
    "scooters",  # added in October
]

PROMPT = """You route reports from residents to city departments.

Departments:
- roads: potholes, broken pavements, road signs, road markings
- waste: missed collections, overflowing bins, dumped rubbish
- lighting: street lights and lit signs
- parks: trees, grass, playgrounds, benches in parks
- water: leaks, blocked drains, flooding, sewage
- noise: loud music, building work at night, alarms
- animals: stray, injured or dead animals
- scooters: rental scooters and bikes left in the way

Return JSON with these fields:
- department: one of the departments above
- street: the street name mentioned in the report, or null
- urgent: true if someone could get hurt in the next few hours
- summary: one friendly sentence describing the problem
- reasoning: two or three sentences explaining the choice

Report:
{report}
"""

client = anthropic.Anthropic()


def route(report: str) -> dict:
    message = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": PROMPT.format(report=report)}],
    )
    text = next(block.text for block in message.content if block.type == "text")
    return json.loads(text)
