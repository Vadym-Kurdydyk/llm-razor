"""Saves examples of what an LLM call receives and answers, so a simpler method can be tested later.

Copy this file into your project. It needs Python 3.10 or later and nothing else.

    tap = Tap("department", keep_days=90, model="my-model", prompt_version="3")

    answer = ask_llm(text)
    example_id = tap.record(text, answer)      # returns at once, never raises
    ...
    tap.correct(example_id, "water")           # when a user fixes the answer

Nothing is saved until the environment variable LLM_RAZOR_TAP is set to 1. Before you set it, make
sure you may store this data, and decide how long to keep it.

What to expect:
- A background thread does the writing. If the disk is slow, full or read-only, examples are
  dropped and counted in `tap.dropped`, and the app carries on.
- Examples still waiting when the process is killed are lost. A normal exit waits up to a second.
  In a multiprocessing worker, call `tap.flush()` before it ends.
- It does not suit serverless functions, which may freeze before the thread has written anything.
- For images, audio or long documents, pass a path or an ID as the input, not the content.
- Files are deleted after `keep_days`, but only while an app with the tap switched on is running.
  To delete everything, delete the folder.
"""

from __future__ import annotations

import atexit
import json
import logging
import os
import queue
import re
import threading
import uuid
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

log = logging.getLogger("llm_razor.tap")

MAX_CHARS = 100_000  # per example, so that a full queue cannot use up the memory
DATED_FILE = re.compile(r"(\d{4}-\d{2}-\d{2})-.+\.jsonl")


class Tap:
    def __init__(
        self,
        name: str,
        *,
        keep_days: int,
        folder: str | Path = ".llm-razor",
        model: str = "",
        prompt_version: str = "",
        clean: Callable[[Any], Any] | None = None,
        enabled: bool | None = None,
        queue_size: int = 500,
    ) -> None:
        """Sets up the tap. Mistakes in these settings raise an error here, at startup.

        name            the job, such as "department". Used as a folder name.
        keep_days       delete examples after this many days
        clean           removes private details from the input before it is saved. If it fails,
                        the example is dropped, never saved uncleaned.
        enabled         overrides LLM_RAZOR_TAP
        """
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise ValueError(f"tap name may only contain letters, digits, - and _: {name!r}")
        if keep_days < 1:
            raise ValueError("keep_days must be at least 1")
        if queue_size < 1:
            raise ValueError("queue_size must be at least 1")
        self.enabled = os.environ.get("LLM_RAZOR_TAP") == "1" if enabled is None else enabled
        self.dropped = 0
        self._root = Path(folder).absolute()  # the app may change its working directory later
        self._folder = self._root / name
        self._keep_days = keep_days
        self._about = {"model": model, "prompt": prompt_version}
        self._clean = clean
        self._queue_size = queue_size
        self._reset()
        if self.enabled:
            if hasattr(os, "register_at_fork"):
                os.register_at_fork(after_in_child=self._reset)
            atexit.register(self.flush, 1.0)

    def record(self, input: Any, label: Any) -> str | None:
        """Saves one example. Returns its ID, or None if it was not accepted."""
        if not self.enabled:
            return None
        try:
            example_id = uuid.uuid4().hex
            cleaned = self._clean(input) if self._clean else input
            accepted = self._put({"type": "example", "id": example_id, "input": cleaned, "label": label, **self._about})
            return example_id if accepted else None
        except Exception as error:  # the app matters more than the example
            self._drop(error)
            return None

    def correct(self, example_id: str | None, label: Any) -> None:
        """Saves the right answer for an earlier example, as given by a user."""
        if not self.enabled or example_id is None:
            return
        try:
            self._put({"type": "correction", "id": example_id, "label": label})
        except Exception as error:
            self._drop(error)

    def flush(self, timeout: float = 5.0) -> bool:
        """Waits until everything so far is written. Returns False if that took too long."""
        if not self.enabled or self._thread is None:
            return True
        done = threading.Event()
        try:
            self._queue.put(done, timeout=timeout)
        except queue.Full:
            return False
        return done.wait(timeout)

    # Everything below runs in the background thread, except _put, _drop and _reset.

    def _reset(self) -> None:
        """Starts clean. Also called in a forked child, which does not inherit the thread."""
        self._queue: queue.Queue[str | threading.Event] = queue.Queue(self._queue_size)
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._process = uuid.uuid4().hex[:8]  # each process writes its own files
        self._torn = False
        self._warned = False
        self._cleaned_on = ""

    def _put(self, entry: dict[str, Any]) -> bool:
        text = entry.get("input")
        if isinstance(text, str) and len(text) > MAX_CHARS:  # skip the work of encoding it
            raise ValueError(f"input is longer than {MAX_CHARS} characters, pass a reference instead")
        entry["time"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # Encoded here and not in the thread, because the app may change the object afterwards.
        line = json.dumps(entry, allow_nan=False)
        if len(line) > 6 * MAX_CHARS:  # one character can take six when escaped
            raise ValueError("example is too large, pass a reference instead")
        if self._thread is None:
            with self._lock:
                if self._thread is None:
                    thread = threading.Thread(target=self._run, args=(self._queue,), name="llm-razor-tap", daemon=True)
                    thread.start()
                    self._thread = thread
        try:
            self._queue.put_nowait(line)
        except queue.Full:
            self._drop(RuntimeError("the queue is full, the disk may be too slow"))
            return False
        return True

    def _drop(self, error: Exception, count: int = 1) -> None:
        with self._lock:
            self.dropped += count
            first, self._warned = not self._warned, True
        if first:  # once, so a full disk does not also flood the log
            try:
                log.warning("llm-razor tap dropped an example, further ones are only counted: %r", error)
            except Exception:  # a log handler of the app may itself fail
                pass

    def _run(self, waiting: queue.Queue[str | threading.Event]) -> None:
        while True:
            batch = [waiting.get()]
            while len(batch) < 100:
                try:
                    batch.append(waiting.get_nowait())
                except queue.Empty:
                    break
            lines = [item for item in batch if isinstance(item, str)]
            try:
                if lines:
                    self._write(lines)
            except Exception as error:
                self._torn = True  # part of a line may have been written
                self._drop(error, len(lines))
            for item in batch:
                if isinstance(item, threading.Event):
                    item.set()

    def _write(self, lines: list[str]) -> None:
        today = datetime.now(timezone.utc).date().isoformat()
        if self._cleaned_on != today or not self._folder.is_dir():  # someone may delete the folder
            self._folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            (self._root / ".gitignore").write_text("*\n")  # collected data must not reach git
            self._delete_old()
            self._cleaned_on = today
        text = "\n".join(lines) + "\n"
        with self._path(today).open("a", encoding="utf-8") as file:
            file.write("\n" + text if self._torn else text)
        self._torn = False

    def _path(self, day: str) -> Path:
        return self._folder / f"{day}-{self._process}.jsonl"

    def _delete_old(self) -> None:
        oldest = (datetime.now(timezone.utc).date() - timedelta(days=self._keep_days)).isoformat()
        for path in self._folder.iterdir():
            dated = DATED_FILE.fullmatch(path.name)
            if dated and dated[1] < oldest:
                path.unlink(missing_ok=True)
