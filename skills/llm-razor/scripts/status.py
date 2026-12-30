#!/usr/bin/env python3
"""Shows what the tap has collected and how far it is from a fair test.

    status.py .llm-razor                 show progress
    status.py .llm-razor --sample 50     also pick 50 random examples for a person to check

--sample writes a review file. Fill in "truth" on each line and run status again. The file does not
show the LLM's answer, because people tend to agree with an answer they can see.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from evaluate import percent, wilson


@dataclass
class Collected:
    examples: dict[str, dict[str, Any]] = field(default_factory=dict)
    corrections: dict[str, Any] = field(default_factory=dict)
    sampled: dict[str, Any] = field(default_factory=dict)  # id -> truth, or None if not checked yet
    unreadable: int = 0


def read(folder: Path) -> Collected:
    """Reads one tap's files. Damaged lines are counted and skipped."""
    data = Collected()
    for path in sorted(folder.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8-sig", errors="replace").split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                kind, key = entry["type"], entry["id"]
                if kind == "example":
                    date.fromisoformat(entry["time"][:10])
                    data.examples[key] = {"input": entry["input"], "label": entry["label"], **entry}
                elif kind == "correction":
                    data.corrections[key] = entry["label"]
                elif kind == "review":
                    truth = entry["truth"]
                    data.sampled[key] = truth.strip() or None if isinstance(truth, str) else truth
                else:
                    data.unreadable += 1
            except (ValueError, KeyError, TypeError):
                data.unreadable += 1
    return data


def write_sample(folder: Path, data: Collected, size: int, rng: random.Random) -> Path | None:
    """Picks random examples that were not picked before. Returns the review file."""
    left = [example for key, example in data.examples.items() if key not in data.sampled]
    chosen = rng.sample(left, min(size, len(left)))
    if not chosen:
        return None
    # Named after the oldest example inside, so the tap deletes it no later than that example.
    oldest = min(example["time"][:10] for example in chosen)
    number = 1
    while (path := folder / f"{oldest}-review-{number}.jsonl").exists():
        number += 1
    with path.open("w", encoding="utf-8", errors="backslashreplace") as file:
        for example in chosen:
            row = {"type": "review", "id": example["id"], "truth": "", "input": example["input"]}
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            data.sampled[example["id"]] = None
    return path


def describe(name: str, data: Collected, goal: int) -> str:
    out = [f"{name}", f"  Collected: {len(data.examples)} examples"]
    if data.examples:
        days = sorted(example["time"][:10] for example in data.examples.values())
        span = (date.fromisoformat(days[-1]) - date.fromisoformat(days[0])).days + 1
        rate = len(days) / span if span > 1 else None  # one day says little about the next
        out[-1] += f", {days[0]} to {days[-1]}, about {rate:.3g} a day" if rate else f", all on {days[0]}"
        labels = Counter(json.dumps(e["label"], ensure_ascii=False) for e in data.examples.values())
        shown = ", ".join(f"{label} {count}" for label, count in labels.most_common(8))
        more = f", and {len(labels) - 8} more" if len(labels) > 8 else ""
        out.append(f"  LLM labels: {shown}{more}")
        versions = {(e.get("model", ""), e.get("prompt", "")) for e in data.examples.values()}
        if len(versions) > 1:
            out.append(f"  Note: {len(versions)} combinations of model and prompt version are mixed in this data")
    corrected = sum(key in data.examples for key in data.corrections)
    out.append(f"  Corrected by users: {corrected}. Good for training, but not a fair test: people fix what they see")

    checked = {key: truth for key, truth in data.sampled.items() if truth is not None and key in data.examples}
    waiting = sum(truth is None and key in data.examples for key, truth in data.sampled.items())
    out.append(f"  Random sample checked by a person: {len(checked)} of {goal}, {waiting} waiting to be checked")
    if checked:
        right = sum(data.examples[key]["label"] == truth for key, truth in checked.items())
        low, high = wilson(right, len(checked))
        share = percent(right / len(checked))
        out.append(f"  LLM accuracy on that sample: {share} (95% range {percent(low)} to {percent(high)})")
    if data.unreadable:
        out.append(f"  Skipped {data.unreadable} damaged lines")

    out.append("  Stage: 1 of 4, collect")
    missing = goal - len(checked)
    if missing <= 0:
        out.append("  Goal reached. Next: build a first model and test it on the checked sample")
    elif not data.examples:
        out.append("  Nothing collected yet. Is LLM_RAZOR_TAP set to 1 where the app runs?")
    elif len(data.examples) < goal:
        short = goal - len(data.examples)
        pace = f"about {short / rate:.0f} days at this rate" if rate else "too early to say how long"
        out.append(f"  To goal: {short} more examples, {pace}, and {missing} checks")
        if rate and short / rate > 365:
            out.append("  That is over a year. Consider a smaller goal, or keeping the LLM")
    else:
        out.append(f"  To goal: {missing} more checks. There are enough examples to pick from")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="the tap's data folder, usually .llm-razor")
    parser.add_argument("--goal", type=int, default=900,
                        help="checked examples needed. 900 can usually confirm a 3-point limit, 300 a 5-point one")
    parser.add_argument("--sample", type=int, default=0, metavar="N", help="pick N random examples to check, per job")
    args = parser.parse_args(argv)
    if args.goal < 1 or args.sample < 0:
        parser.error("--goal must be at least 1 and --sample cannot be negative")
    try:
        taps = sorted(path for path in args.folder.iterdir() if path.is_dir())
        if not taps:
            print(f"error: no collected data in {args.folder}", file=sys.stderr)
            return 1
        for path in taps:
            data = read(path)
            review = write_sample(path, data, args.sample, random.Random()) if args.sample else None
            print(describe(path.name, data, args.goal))
            if review:
                print(f'  Now fill in "truth" on each line of {review}')
            elif args.sample:
                print("  Nothing left to sample")
    except OSError as error:
        print(f"error: cannot use {args.folder}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
