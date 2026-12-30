import contextlib
import io
import json
import random
import tempfile
import unittest
from pathlib import Path

import scripts_path  # noqa: F401
from status import describe, main, read, write_sample
from tap import Tap


class StatusTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.job = self.root / "job"
        self.job.mkdir()

    def add(self, count, days=1, label="a", start=0):
        with (self.job / "2026-03-01-x.jsonl").open("a") as file:
            for n in range(start, start + count):
                time = f"2026-03-{n % days + 1:02}T10:00:00+00:00"
                row = {"type": "example", "id": str(n), "time": time, "input": f"text {n} \u2028", "label": label}
                file.write(json.dumps(row) + "\n")

    def fill(self, path, truths):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line]
        for row, truth in zip(rows, truths, strict=False):
            row["truth"] = truth
        path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8-sig")  # as Notepad saves it

    def test_reads_what_the_tap_writes(self):
        tap = Tap("other", folder=self.root, keep_days=5, enabled=True)
        key = tap.record({"text": "leak"}, "roads")
        tap.record("noise", "noise")
        tap.correct(key, "water")
        self.assertTrue(tap.flush())
        data = read(self.root / "other")
        self.assertEqual((len(data.examples), data.corrections, data.unreadable), (2, {key: "water"}, 0))

    def test_sample_hides_the_llm_answer_and_is_never_picked_twice(self):
        self.add(30)
        first = write_sample(self.job, read(self.job), 20, random.Random(1))
        self.assertNotIn("label", first.read_text(encoding="utf-8"))
        second = write_sample(self.job, read(self.job), 20, random.Random(1))
        data = read(self.job)
        self.assertEqual((len(data.sampled), data.unreadable), (30, 0))
        self.assertNotEqual(first, second)
        self.assertIsNone(write_sample(self.job, data, 20, random.Random(1)))

    def test_counts_checked_examples_and_accuracy(self):
        self.add(20)
        self.fill(write_sample(self.job, read(self.job), 10, random.Random(1)), ["a"] * 6 + ["b"] * 2 + ["  "])
        text = describe("job", read(self.job), 100)
        self.assertIn("checked by a person: 8 of 100, 2 waiting", text)
        self.assertIn("LLM accuracy on that sample: 75.0%", text)

    def test_user_corrections_do_not_count_as_checked(self):
        self.add(3)
        with (self.job / "2026-03-02-y.jsonl").open("w") as file:
            for key in ("1", "unknown"):
                file.write(json.dumps({"type": "correction", "id": key, "label": "b"}) + "\n")
        text = describe("job", read(self.job), 100)
        self.assertIn("Corrected by users: 1.", text)
        self.assertIn("checked by a person: 0 of 100", text)

    def test_distance_to_goal(self):
        self.add(100, days=10)
        text = describe("j", read(self.job), 300)
        self.assertIn("200 more examples, about 20 days at this rate, and 300 checks", text)
        self.assertIn("50 more checks", describe("j", read(self.job), 50))
        self.assertIn("over a year", describe("j", read(self.job), 5000))
        self.fill(write_sample(self.job, read(self.job), 50, random.Random(1)), ["a"] * 50)
        self.assertIn("Goal reached", describe("j", read(self.job), 50))

    def test_one_day_is_too_early_to_estimate(self):
        self.add(10)
        text = describe("job", read(self.job), 100)
        self.assertIn("10 examples, all on 2026-03-01", text)
        self.assertIn("90 more examples, too early to say how long", text)

    def test_damaged_lines_are_counted_and_skipped(self):
        self.add(2)
        with (self.job / "2026-03-02-y.jsonl").open("w") as file:
            file.write('{"type": "exam\n[1]\n"text"\n\n{"type": "example", "id": "9"}\n{"type": "new", "id": "1"}\n')
        data = read(self.job)
        self.assertEqual((len(data.examples), data.unreadable), (2, 5))

    def test_command_line(self):
        self.add(5)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(main([str(self.root), "--sample", "3"]), 0)
            self.assertEqual(main([str(self.root / "missing")]), 1)
            self.assertEqual(main([str(self.job)]), 1)
        self.assertIn('fill in "truth"', out.getvalue())
        self.assertIn("error: cannot use", err.getvalue())
        self.assertIn("error: no collected data", err.getvalue())


if __name__ == "__main__":
    unittest.main()
