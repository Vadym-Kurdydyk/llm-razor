#!/usr/bin/env python3
"""Runs Claude Code on the test projects, with and without the plugin, and saves the raw outputs.

    python3 evals/run.py --dry-run          show what would run
    python3 evals/run.py --jobs 3           run everything that has no saved output yet

Every run is a real model call on your account. Runs are not sandboxed: Claude gets a copy of the
project in a temporary folder, may run Python and Node, and does not load your personal settings. The expected
answers and the other evaluation files are left out of the plugin copy it sees. Afterwards the
transcript is searched for them, and a run that touched them is marked as leaked.

Arms: plain (no plugin), skill (quick mode), full (separate agents).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
MODEL = "claude-opus-5-6"
REPORT = "report.md"
PROMPT = (
    "Which parts of this project don't need an LLM? Nobody is available to answer questions, so make "
    f"reasonable assumptions and finish. Save your full answer as {REPORT} in the project folder."
)
TOOLS = ["Read", "Grep", "Glob", "Write", "Edit", "WebSearch", "WebFetch", "Agent", "SendMessage", "Skill",
         "Bash(python3 *)", "Bash(node *)"]


def cases() -> list[str]:
    return sorted(path.parent.name for path in EVALS.glob("*/expected.md"))


def command(arm: str, plugin: Path, scratch: Path, budget: float) -> list[str]:
    prompt = f"/llm-razor full {PROMPT}" if arm == "full" else PROMPT
    parts = ["claude", "-p", prompt, "--model", MODEL, "--setting-sources", "project", "--strict-mcp-config",
             "--add-dir", str(scratch), "--append-system-prompt", f"Keep any scratch files in {scratch}, nowhere else.",
             "--permission-mode", "acceptEdits", "--max-budget-usd", str(budget),
             "--output-format", "stream-json", "--verbose", "--allowedTools", *TOOLS]
    return parts if arm == "plain" else [*parts, "--plugin-dir", str(plugin)]


def summarise(lines: list[dict[str, Any]], transcript: str) -> dict[str, Any]:
    tools: Counter[str] = Counter()
    for line in lines:
        if line.get("type") == "assistant":
            tools.update(b["name"] for b in line["message"]["content"] if b.get("type") == "tool_use")
    results = [line for line in lines if line.get("type") == "result"]
    last = results[-1] if results else {}
    return {
        "cost_usd": last.get("total_cost_usd"),
        "ended": last.get("subtype", "no result"),
        "tools": dict(tools.most_common()),
        "used_skill": '"skill": "llm-razor' in transcript or '"skill":"llm-razor' in transcript,
        "leaked": "expected.md" in transcript or str(EVALS) in transcript,
    }


def stray_files(lines: list[dict[str, Any]], base: Path) -> list[str]:
    """Files written outside the run's own folder, where a later run could find them."""
    written = {b["input"].get("file_path", "") for line in lines if line.get("type") == "assistant"
               for b in line["message"]["content"] if b.get("type") == "tool_use" and b["name"] in ("Write", "Edit")}
    return sorted(path for path in written if path.startswith("/") and not path.startswith(str(base)))


def run(case: str, arm: str, number: int, budget: float, minutes: float) -> str:
    out = EVALS / "runs" / case / f"{arm}-{number}"
    with tempfile.TemporaryDirectory(prefix="run-") as temporary:
        base = Path(temporary)
        project, plugin, scratch = base / case, base / "plugin", base / "tmp"
        shutil.copytree(EVALS / case / "project", project)
        for part in (".claude-plugin", "agents", "skills"):
            shutil.copytree(ROOT / part, plugin / part, ignore=shutil.ignore_patterns("__pycache__"))
        scratch.mkdir()  # its own temporary folder, so that runs cannot find each other's scripts
        started = time.monotonic()
        try:
            done = subprocess.run(command(arm, plugin, scratch, budget), cwd=project,
                                  env={**os.environ, "TMPDIR": str(scratch)}, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=60 * minutes)
            transcript, error, crashed = done.stdout, done.stderr.strip()[-500:], done.returncode != 0
        except subprocess.TimeoutExpired as expired:
            transcript = expired.stdout.decode() if isinstance(expired.stdout, bytes) else expired.stdout or ""
            error, crashed = f"stopped after {minutes:g} minutes", False  # too slow counts as a result
        lines = []
        for line in transcript.splitlines():
            try:
                lines.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # the last line is cut off when a run is stopped

        summary = summarise(lines, transcript)
        if crashed and not summary["ended"].startswith("error_max"):
            # A usage limit or a network problem says nothing about the plugin, so it is not saved.
            return f"{case} {arm}-{number}: NOT SAVED, start run.py again to repeat it. {summary['ended']} {error}"

        def scrub(text: str) -> str:
            return text.replace(str(plugin), "<plugin>").replace(str(base), "<tmp>").replace(str(Path.home()), "~")

        report = (project / REPORT).read_text(encoding="utf-8") if (project / REPORT).exists() else ""
        replies = [line["result"] for line in lines if line.get("type") == "result" and line.get("result")]
        version = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.split()[0]
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout
        meta = {"case": case, "arm": arm, "run": number, "model": MODEL, "claude_code": version,
                "commit": commit.strip(), "minutes": round((time.monotonic() - started) / 60, 1),
                **summary, "report_words": len(report.split()), "error": scrub(error),
                "stray_files": [scrub(path) for path in stray_files(lines, base)]}
        out.mkdir(parents=True, exist_ok=True)
        (out / "report.md").write_text(scrub(report), encoding="utf-8")
        (out / "reply.md").write_text(scrub(replies[-1] if replies else ""), encoding="utf-8")
        # Transcripts are large and stay on this computer.
        transcripts = EVALS / "results" / "transcripts"
        transcripts.mkdir(parents=True, exist_ok=True)
        (transcripts / f"{case}-{arm}-{number}.jsonl").write_text(transcript, encoding="utf-8")
        (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return f"{case} {arm}-{number}: {meta['ended']}, {meta['minutes']} min, ${meta['cost_usd'] or 0:.2f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--case", nargs="+", choices=cases(), default=cases())
    parser.add_argument("--arm", nargs="+", choices=["plain", "skill", "full"], default=["plain", "skill"])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=3, help="runs at the same time (default: 3)")
    parser.add_argument("--budget", type=float, default=8, help="stop a run at this list price in dollars (default: 8)")
    parser.add_argument("--minutes", type=float, default=20, help="stop a run after this long (default: 20)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    todo = [(c, a, n) for c in args.case for a in args.arm for n in range(1, args.runs + 1)
            if not (EVALS / "runs" / c / f"{a}-{n}" / "meta.json").exists()]
    random.Random(1).shuffle(todo)  # so that a slow hour does not hit only one arm
    print(f"{len(todo)} runs to do")
    if args.dry_run:
        print("\n".join(f"  {c} {a}-{n}" for c, a, n in todo))
        return 0
    with ThreadPoolExecutor(args.jobs) as pool:
        for line in pool.map(lambda job: run(*job, args.budget, args.minutes), todo):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
