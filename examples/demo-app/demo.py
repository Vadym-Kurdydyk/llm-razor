#!/usr/bin/env python3
"""A pretend library help desk that shows the tap collecting data. Run: python3 demo.py

The "LLM", the visitors and the person checking answers are all simulated, so it needs no API key
and the numbers it prints mean nothing. It writes to .llm-razor next to this file. Delete that
folder to start again.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "llm-razor" / "scripts"
sys.path.insert(0, str(SCRIPTS))  # your own project has its own copy of tap.py instead

from tap import Tap  # noqa: E402

DATA = Path(__file__).resolve().parent / ".llm-razor"
QUESTIONS = {
    "loans": ["Can I renew {}?", "When is {} due back?", "I lost {}, what now?"],
    "rooms": ["Is a study room free on {}?", "How do I book the hall for {}?"],
    "printing": ["The printer ate my {}", "How much is a colour copy of {}?"],
}
WORDS = ["Dune", "my atlas", "Monday", "the choir", "a thesis", "Emma", "Friday night", "a poster"]


def fake_llm(question: str, topic: str) -> str:
    """Stands in for a real API call. Wrong about one time in ten."""
    return random.choice(list(QUESTIONS)) if random.random() < 0.15 else topic


def run_app(tap: Tap, visitors: int) -> dict[str, str]:
    """Answers questions. Returns the true topics, which only a demo can know."""
    truth = {}
    for _ in range(visitors):
        topic = random.choice(list(QUESTIONS))
        question = random.choice(QUESTIONS[topic]).format(random.choice(WORDS))
        answer = fake_llm(question, topic)
        example_id = tap.record(question, answer)
        if example_id:
            truth[example_id] = topic
        if answer != topic and random.random() < 0.3:  # some visitors point out the mistake
            tap.correct(example_id, topic)
    return truth


def pretend_to_check(truth: dict[str, str]) -> None:
    """Fills in the review files, as a person would."""
    for path in DATA.glob("topic/*-review-*.jsonl"):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line]
        for row in rows:
            row["truth"] = row["truth"] or truth.get(row["id"], "")
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def status(*options: str) -> None:
    sys.stdout.flush()
    subprocess.run([sys.executable, str(SCRIPTS / "status.py"), str(DATA), "--goal", "100", *options], check=True)


def main() -> None:
    print("1. Tap switched off: the app runs, nothing is saved")
    off = Tap("topic", folder=DATA, keep_days=7, enabled=False)
    run_app(off, 50)

    print("\n2. Tap switched on, 300 visitors")
    tap = Tap("topic", folder=DATA, keep_days=7, model="fake-llm", prompt_version="1", enabled=True)
    truth = run_app(tap, 300)
    tap.flush()
    status()

    print("\n3. Pick 60 random examples for a person to check")
    status("--sample", "60")

    print("\n4. After checking")
    pretend_to_check(truth)
    status()

    print("\n5. The disk fails: the app still answers every visitor")
    broken = Tap("topic", folder=Path(__file__) / "not-a-folder", keep_days=7, enabled=True)
    run_app(broken, 100)
    broken.flush()
    print(f"100 visitors answered, {broken.dropped} records dropped, no crash")


if __name__ == "__main__":
    main()
