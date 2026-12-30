import errno
import json
import logging
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from scripts_path import SCRIPTS
from tap import MAX_CHARS, Tap


class TapTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "data"
        logging.getLogger("llm_razor.tap").setLevel(logging.CRITICAL)
        self.addCleanup(logging.getLogger("llm_razor.tap").setLevel, logging.NOTSET)

    def tap(self, **settings):
        return Tap("job", **{"folder": self.folder, "keep_days": 30, "enabled": True, **settings})

    def lines(self):
        return [line for path in self.folder.glob("job/*.jsonl") for line in path.read_text().split("\n") if line]

    def entries(self):
        return [json.loads(line) for line in self.lines()]


class Saving(TapTest):
    def test_saves_an_example_and_its_correction(self):
        tap = self.tap(model="m1", prompt_version="2")
        key = tap.record("água na rua", {"topic": "water"})
        tap.correct(key, {"topic": "roads"})
        self.assertTrue(tap.flush())
        example, correction = self.entries()
        self.assertEqual((example["type"], example["id"], example["input"]), ("example", key, "água na rua"))
        self.assertEqual((example["label"], example["model"], example["prompt"]), ({"topic": "water"}, "m1", "2"))
        self.assertEqual((correction["type"], correction["id"]), ("correction", key))
        self.assertEqual(correction["label"], {"topic": "roads"})

    def test_later_changes_to_the_object_do_not_reach_the_file(self):
        tap = self.tap()
        data = {"text": "before"}
        tap.record(data, "x")
        data["text"] = "after"
        tap.flush()
        self.assertEqual(self.entries()[0]["input"], {"text": "before"})

    def test_data_folder_is_ignored_by_git(self):
        tap = self.tap()
        tap.record("a", "x")
        tap.flush()
        self.assertEqual((self.folder / ".gitignore").read_text(), "*\n")

    def test_clean_runs_before_saving_and_a_failure_saves_nothing(self):
        tap = self.tap(clean=lambda text: text.replace("Ana", "[name]"))
        tap.record("Ana called", "x")
        self.assertIsNone(tap.record(None, "x"))  # clean raises on None
        tap.flush()
        self.assertEqual([e["input"] for e in self.entries()], ["[name] called"])
        self.assertEqual(tap.dropped, 1)

    def test_old_files_are_deleted_and_other_files_are_not(self):
        job = self.folder / "job"
        job.mkdir(parents=True)
        today = datetime.now(timezone.utc).date()
        old, recent = ((today - timedelta(days=n)).isoformat() for n in (31, 29))
        for name in (f"{old}-abc.jsonl", f"{old}-review-1.jsonl", f"{recent}-abc.jsonl", "notes.txt"):
            (job / name).write_text("")
        tap = self.tap()
        tap.record("a", "x")
        tap.flush()
        names = {path.name for path in job.iterdir()}
        self.assertFalse({n for n in names if n.startswith(old)})
        self.assertLessEqual({f"{recent}-abc.jsonl", "notes.txt"}, names)

    def test_normal_exit_keeps_waiting_examples(self):
        code = f"from tap import Tap\nTap('job', folder={str(self.folder)!r}, keep_days=1).record('a', 'x')"
        env = {**os.environ, "LLM_RAZOR_TAP": "1"}
        subprocess.run([sys.executable, "-c", code], cwd=SCRIPTS, env=env, check=True, timeout=30)
        self.assertEqual(len(self.entries()), 1)

    @unittest.skipUnless(hasattr(os, "fork"), "needs fork")
    def test_forked_worker_saves_its_own_examples(self):
        code = (
            "import os\nfrom tap import Tap\n"
            f"tap = Tap('job', folder={str(self.folder)!r}, keep_days=1, enabled=True)\n"
            "tap.record('parent', 'x'); tap.flush()\npid = os.fork()\n"
            "tap.record('child' if pid == 0 else 'parent again', 'x'); ok = tap.flush()\n"
            "if pid == 0: os._exit(0 if ok else 1)\nassert os.waitpid(pid, 0)[1] == 0\n"
        )
        subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=SCRIPTS, check=True, timeout=30)
        self.assertEqual(sorted(e["input"] for e in self.entries()), ["child", "parent", "parent again"])
        self.assertEqual(len(list(self.folder.glob("job/*.jsonl"))), 2)


class SwitchedOff(TapTest):
    def test_off_by_default_and_touches_nothing(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("LLM_RAZOR_TAP", None)
            tap = self.tap(enabled=None)
        threads = threading.active_count()
        self.assertIsNone(tap.record("a", "x"))
        tap.correct("some-id", "y")
        self.assertTrue(tap.flush())
        self.assertFalse(self.folder.exists())
        self.assertEqual(threading.active_count(), threads)

    def test_only_the_value_1_switches_it_on(self):
        for value, expected in (("1", True), ("0", False), ("", False), ("true", False)):
            with mock.patch.dict(os.environ, LLM_RAZOR_TAP=value):
                self.assertEqual(self.tap(enabled=None).enabled, expected, value)

    def test_wrong_settings_fail_at_startup(self):
        for settings in ({"keep_days": 0}, {"queue_size": 0}):
            with self.assertRaises(ValueError):
                self.tap(**settings)
        with self.assertRaises(ValueError):
            Tap("../elsewhere", keep_days=1)


class DiskTrouble(TapTest):
    @unittest.skipUnless(os.path.exists("/dev/full"), "needs /dev/full")
    def test_full_disk(self):
        tap = self.tap()
        with mock.patch.object(tap, "_path", return_value=Path("/dev/full")):  # a real "no space left" error
            for number in range(20):
                tap.record(number, "x")
            self.assertTrue(tap.flush())
        self.assertEqual(tap.dropped, 20)
        tap.record("space again", "x")
        tap.flush()
        self.assertEqual([e["input"] for e in self.entries()], ["space again"])

    def test_half_written_line_does_not_damage_the_next_one(self):
        tap = self.tap()
        tap.record("first", "x")
        tap.flush()
        path = next(self.folder.glob("job/*.jsonl"))

        def fills_up(lines):
            with path.open("a") as file:
                file.write(lines[0][:10])
            raise OSError(errno.ENOSPC, "No space left on device")

        with mock.patch.object(tap, "_write", side_effect=fills_up):
            tap.record("lost", "x")
            tap.flush()
        tap.record("second", "x")
        tap.flush()
        lines = self.lines()
        self.assertEqual(len(lines), 3)
        self.assertEqual([json.loads(lines[i])["input"] for i in (0, 2)], ["first", "second"])

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 0)() == 0, "needs file permissions")
    def test_read_only_folder(self):
        self.folder.mkdir()
        self.folder.chmod(0o500)
        self.addCleanup(self.folder.chmod, 0o700)
        tap = self.tap()
        tap.record("a", "x")
        self.assertTrue(tap.flush())
        self.assertEqual(tap.dropped, 1)

    def test_folder_path_is_a_file(self):
        self.folder.write_text("in the way")
        tap = self.tap()
        tap.record("a", "x")
        self.assertTrue(tap.flush())
        self.assertEqual(tap.dropped, 1)

    def test_folder_deleted_while_running(self):
        tap = self.tap()
        tap.record("a", "x")
        tap.flush()
        for path in [*self.folder.glob("job/*"), self.folder / "job", self.folder / ".gitignore", self.folder]:
            path.rmdir() if path.is_dir() else path.unlink()
        tap.record("b", "x")
        tap.flush()
        self.assertEqual([e["input"] for e in self.entries()], ["b"])
        self.assertTrue((self.folder / ".gitignore").exists())

    def test_blocked_disk_does_not_slow_the_app(self):
        tap = self.tap(queue_size=100)
        unblock = threading.Event()
        with mock.patch.object(tap, "_write", side_effect=lambda lines: unblock.wait(30)):
            started = time.perf_counter()
            for number in range(2000):
                tap.record({"number": number}, "x")
            took = time.perf_counter() - started
            unblock.set()
            tap.flush()
        self.assertLess(took, 2.0)  # a loose limit: 1 ms per call, even on a busy test machine
        self.assertGreaterEqual(tap.dropped, 1700)

    def test_warns_once_and_survives_a_broken_log_handler(self):
        class Broken(logging.Handler):
            calls = 0

            def handle(self, record):
                Broken.calls += 1
                raise RuntimeError("handler failed")

        logger = logging.getLogger("llm_razor.tap")
        logger.setLevel(logging.WARNING)
        handler = Broken()
        logger.addHandler(handler)
        self.addCleanup(logger.removeHandler, handler)
        tap = self.tap()
        for _ in range(5):
            tap.record(object(), "x")
        self.assertEqual((tap.dropped, Broken.calls), (5, 1))


class InvalidData(TapTest):
    def test_bad_values_are_dropped_and_good_ones_kept(self):
        loop: list = []
        loop.append(loop)
        deep: list = []
        for _ in range(200_000):
            deep = [deep]
        bad = [object(), b"bytes", {"when": datetime.now()}, float("nan"), {1, 2}, loop, deep, "x" * (MAX_CHARS + 1),
               ["y" * 1000] * 1000]
        tap = self.tap()
        for value in bad:
            self.assertIsNone(tap.record(value, "x"))
        self.assertIsNone(tap.record("fine", object()))
        tap.correct("id", object())
        self.assertIsNotNone(tap.record("good \u2028 \ud800 \n line", "x"))
        tap.flush()
        self.assertEqual(tap.dropped, len(bad) + 2)
        self.assertEqual([e["input"] for e in self.entries()], ["good \u2028 \ud800 \n line"])

    def test_correcting_an_example_that_was_not_saved_does_nothing(self):
        tap = self.tap()
        tap.correct(None, "x")
        tap.flush()
        self.assertFalse(self.folder.exists())


class Threads(TapTest):
    def test_many_threads_write_whole_lines(self):
        tap = self.tap(queue_size=10_000)
        ready = threading.Barrier(16)

        def work(worker):
            ready.wait()
            for number in range(250):
                tap.record({"worker": worker, "number": number, "text": "é" * 200}, "x")

        workers = [threading.Thread(target=work, args=(n,)) for n in range(16)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
        self.assertTrue(tap.flush(20))
        entries = self.entries()
        self.assertEqual(tap.dropped, 0)
        self.assertEqual(len({e["id"] for e in entries}), 4000)
        self.assertEqual(len({(e["input"]["worker"], e["input"]["number"]) for e in entries}), 4000)
        self.assertEqual(sum(t.name == "llm-razor-tap" and t is tap._thread for t in threading.enumerate()), 1)

    def test_drops_are_counted_exactly_across_threads(self):
        tap = self.tap()
        workers = [threading.Thread(target=lambda: [tap.record(object(), "x") for _ in range(500)]) for _ in range(8)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
        self.assertEqual(tap.dropped, 4000)


if __name__ == "__main__":
    unittest.main()
