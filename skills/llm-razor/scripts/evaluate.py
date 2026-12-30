#!/usr/bin/env python3
"""Compares methods with the current LLM on the same checked examples.

Input is a JSONL file with one example per line:

  {"id": "17", "truth": "water", "predictions": {"llm": "water", "rules": null},
   "cost": {"llm": 0.002, "rules": 0}, "seconds": {"llm": 1.4, "rules": 0.001}}

  truth        the correct answer, checked by a person
  predictions  one answer per method. null means the method was not sure and hands the
               example to the baseline, so it is scored with the baseline's answer.
  cost         optional, per method, for this example, in any one currency
  seconds      optional, per method, for this example
  hard         optional. true for hand-picked hard cases, which are reported separately
               because they would distort the figures for normal input.

This script reads one file, prints a report, and sends nothing anywhere.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Z = 1.96  # 95% ranges
Match = Callable[[Any, Any], bool]


class InputError(Exception):
    """The examples file cannot be used. The message says why."""


@dataclass
class Score:
    """Results for one method, with handed-over examples answered by the baseline."""

    n: int
    correct: int
    silent_errors: int
    handed_over: int
    cost: float | None
    seconds: float | None
    slowest: float | None


def wilson(successes: int, n: int) -> tuple[float, float]:
    """95% range for a share. Behaves well for small samples and for 0% and 100%."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    middle = p + Z * Z / (2 * n)
    spread = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    scale = 1 + Z * Z / n
    return max(0.0, (middle - spread) / scale), min(1.0, (middle + spread) / scale)


def paired_difference(gained: int, lost: int, n: int) -> tuple[float, float]:
    """95% range for the change in accuracy when both methods saw the same examples.

    `gained` counts examples only the new method got right, `lost` those only the baseline
    got right. This is the Bonett-Price adjusted interval. The plain formula gives a range of
    zero width when the methods never disagree, which would "prove" equality from 10 examples.
    """
    up, down = (gained + 1) / (n + 2), (lost + 1) / (n + 2)
    spread = Z * math.sqrt((up + down - (up - down) ** 2) / (n + 2))
    return max(-1.0, up - down - spread), min(1.0, up - down + spread)


def examples_needed(gained: int, lost: int, n: int, margin: float) -> int:
    """Examples needed to confirm the margin (80% power) if the methods are equally good."""
    disagreement = (gained + lost + 2) / (n + 2)
    return math.ceil((Z + 0.84) ** 2 * disagreement / margin**2)


def compare(low: float, high: float, margin: float) -> str:
    if low > 0:
        return "better"
    if low > -margin:
        return "not meaningfully worse"
    if high < -margin:
        return "worse"
    return "cannot tell"


def make_match(kind: str, tolerance: str) -> Match:
    """Returns the function that decides whether an answer is right."""
    if kind == "exact":
        return lambda answer, truth: answer == truth and isinstance(answer, bool) == isinstance(truth, bool)
    if kind == "text":

        def clean(value: Any) -> str:
            return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())

        return lambda answer, truth: clean(answer) == clean(truth)

    relative = tolerance.endswith("%")
    try:
        allowed = float(tolerance.rstrip("%"))
    except ValueError:
        raise InputError(f"--tolerance must be a number or a percentage, not {tolerance!r}") from None

    def near(answer: Any, truth: Any) -> bool:
        try:
            a, t = float(answer), float(truth)
        except (TypeError, ValueError):
            return False
        return abs(a - t) <= (allowed / 100 * abs(t) if relative else allowed) + 1e-12

    return near


def load(path: Path, baseline: str) -> list[dict[str, Any]]:
    try:
        lines = path.read_text(encoding="utf-8-sig").split("\n")
    except (OSError, UnicodeDecodeError) as error:
        raise InputError(f"cannot read {path}: {error}") from None

    examples: list[dict[str, Any]] = []
    seen: set[str] = set()
    methods: set[str] | None = None
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        where = f"{path}, line {number}"
        try:
            example = json.loads(line)
        except json.JSONDecodeError as error:
            raise InputError(f"{where}: not valid JSON ({error.msg})") from None
        if not isinstance(example, dict) or not isinstance(example.get("predictions"), dict):
            raise InputError(f'{where}: needs "id", "truth" and a "predictions" object')
        key = str(example.get("id", ""))
        if not key:
            raise InputError(f'{where}: "id" is missing')
        if key in seen:
            raise InputError(f"{where}: id {key!r} appears twice, which would count it double")
        seen.add(key)
        if example.get("truth") in (None, ""):
            raise InputError(f'{where}: "truth" is empty. A person has to fill in the correct answer')
        names = set(example["predictions"])
        if baseline not in names:
            raise InputError(f"{where}: no prediction for the baseline {baseline!r}, found {sorted(names)}")
        if methods is None:
            methods = names
        elif names != methods:
            raise InputError(f"{where}: methods differ from earlier lines: {sorted(names ^ methods)}")
        examples.append(example)
    if not examples:
        raise InputError(f"{path} has no examples")
    return examples


def outcome(example: dict[str, Any], method: str, baseline: str, match: Match) -> tuple[bool, bool, bool]:
    """Returns (correct, silently wrong, handed over) for one example."""
    answer = example["predictions"][method]
    handed_over = answer is None
    if handed_over:
        answer = example["predictions"][baseline]
    if answer is None:  # the baseline gave no answer either, so somebody will notice
        return False, False, handed_over
    correct = match(answer, example["truth"])
    return correct, not correct, handed_over


def totals(examples: list[dict[str, Any]], field: str, method: str, baseline: str) -> list[float] | None:
    """Cost or time per example, adding the baseline's share when it had to step in."""
    values = []
    for example in examples:
        numbers = example.get(field) or {}
        used = [method]
        if method != baseline and example["predictions"][method] is None:
            used.append(baseline)
        if any(not isinstance(numbers.get(name), (int, float)) for name in used):
            return None
        values.append(float(sum(numbers[name] for name in used)))
    return values


def score(examples: list[dict[str, Any]], method: str, baseline: str, match: Match) -> Score:
    results = [outcome(example, method, baseline, match) for example in examples]
    cost = totals(examples, "cost", method, baseline)
    seconds = totals(examples, "seconds", method, baseline)
    n = len(examples)
    return Score(
        n=n,
        correct=sum(r[0] for r in results),
        silent_errors=sum(r[1] for r in results),
        handed_over=sum(r[2] for r in results),
        cost=sum(cost) / n if cost else None,
        seconds=sum(seconds) / n if seconds else None,
        slowest=sorted(seconds)[math.ceil(0.95 * n) - 1] if seconds else None,
    )


def percent(value: float) -> str:
    return f"{100 * value:.1f}%"


def report(examples: list[dict[str, Any]], baseline: str, match: Match, margin: float, limit: float | None) -> str:
    normal = [e for e in examples if not e.get("hard")]
    hard = [e for e in examples if e.get("hard")]
    if not normal:
        raise InputError('every example is marked "hard", so there is nothing to say about normal input')
    methods = [baseline, *sorted(set(normal[0]["predictions"]) - {baseline})]

    out = [f"{len(normal)} examples, compared with {baseline}. Ranges are 95%.", ""]
    out.append("| Method | Accuracy | Range | Silent errors | Handed to baseline | Cost each | Seconds (mean / p95) |")
    out.append("|---|---|---|---|---|---|---|")
    scores = {m: score(normal, m, baseline, match) for m in methods}
    for m, s in scores.items():
        low, high = wilson(s.correct, s.n)
        cost = "not given" if s.cost is None else f"{s.cost:.6g}"
        speed = "not given" if s.seconds is None else f"{s.seconds:.3g} / {s.slowest:.3g}"
        handed = "-" if m == baseline else percent(s.handed_over / s.n)
        out.append(
            f"| {m} | {percent(s.correct / s.n)} | {percent(low)} to {percent(high)} "
            f"| {percent(s.silent_errors / s.n)} | {handed} | {cost} | {speed} |"
        )

    base = scores[baseline]
    for m in methods[1:]:
        pairs = [
            (outcome(e, m, baseline, match)[0], outcome(e, baseline, baseline, match)[0]) for e in normal
        ]
        gained = sum(new and not old for new, old in pairs)
        lost = sum(old and not new for new, old in pairs)
        low, high = paired_difference(gained, lost, len(normal))
        verdict = compare(low, high, margin)
        out += ["", f"{m}: {verdict} (limit {100 * margin:g} points)"]
        out.append(f"  Change in accuracy: {100 * low:+.1f} to {100 * high:+.1f} points")
        out.append(f"  Only {m} was right on {gained}, only {baseline} on {lost}")
        if verdict == "cannot tell":
            needed = examples_needed(gained, lost, len(normal), margin)
            out.append(f"  Confirming the limit would take roughly {needed} examples if they are equally good")
        spent = scores[m].cost
        if spent is not None and base.cost:
            out.append(f"  Cost per example: {percent(spent / base.cost)} of {baseline}. Excludes hosting and checking")
        if limit is not None:
            low, high = wilson(scores[m].silent_errors, len(normal))
            state = "within" if high <= limit else "over" if low > limit else "cannot tell if within"
            out.append(f"  Silent errors: {percent(low)} to {percent(high)}, {state} the limit of {percent(limit)}")

    if hard:
        out += ["", f"Hard cases, picked by hand ({len(hard)}, not included above):"]
        for m in methods:
            s = score(hard, m, baseline, match)
            out.append(f"  {m}: {s.correct} of {s.n} right, {s.silent_errors} silent errors")
    if len(normal) < 200:
        out += ["", "This is a small sample. Treat the result as a signal, not proof."]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("examples", type=Path, help="JSONL file with checked examples")
    parser.add_argument("--baseline", default="llm", help="method to compare with (default: llm)")
    parser.add_argument("--match", choices=["exact", "text", "number"], default="exact",
                        help="text ignores case and spacing, number uses --tolerance (default: exact)")
    parser.add_argument("--tolerance", default="0", help="for --match number, such as 0.5 or 10%%")
    parser.add_argument("--margin", type=float, default=3.0,
                        help="largest acceptable drop in accuracy, in percentage points (default: 3)")
    parser.add_argument("--max-silent-errors", type=float, metavar="PERCENT",
                        help="largest acceptable share of wrong answers that nothing flags")
    args = parser.parse_args(argv)
    if args.margin <= 0:
        parser.error("--margin must be above 0")
    limit = None if args.max_silent_errors is None else args.max_silent_errors / 100
    try:
        examples = load(args.examples, args.baseline)
        print(report(examples, args.baseline, make_match(args.match, args.tolerance), args.margin / 100, limit))
    except InputError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
