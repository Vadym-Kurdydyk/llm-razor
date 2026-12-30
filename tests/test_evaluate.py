import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import scripts_path  # noqa: F401
from evaluate import InputError, compare, examples_needed, load, main, make_match, paired_difference, report, wilson


def example(key, truth, llm, new, **extra):
    return {"id": key, "truth": truth, "predictions": {"llm": llm, "new": new}, **extra}


class Statistics(unittest.TestCase):
    def test_wilson_matches_published_values(self):
        # Worked examples from Newcombe (1998), Statistics in Medicine 17:857-872
        for successes, n, low, high in ((81, 263, 0.2553, 0.3662), (15, 148, 0.0624, 0.1605), (0, 20, 0, 0.1611)):
            got = wilson(successes, n)
            self.assertAlmostEqual(got[0], low, 4)
            self.assertAlmostEqual(got[1], high, 4)
        self.assertEqual(wilson(0, 0), (0.0, 1.0))

    def test_no_disagreement_in_a_small_sample_is_not_proof(self):
        low, high = paired_difference(0, 0, 50)
        self.assertEqual(compare(low, high, 0.03), "cannot tell")
        low, high = paired_difference(0, 0, 1000)
        self.assertEqual(compare(low, high, 0.03), "not meaningfully worse")

    def test_verdicts(self):
        for gained, lost, n, expected in (
            (60, 10, 500, "better"),
            (10, 80, 500, "worse"),
            (50, 50, 1000, "not meaningfully worse"),
            (5, 5, 100, "cannot tell"),
        ):
            self.assertEqual(compare(*paired_difference(gained, lost, n), 0.03), expected)

    def test_examples_needed_agrees_with_the_documentation(self):
        self.assertAlmostEqual(examples_needed(500, 500, 10_000, 0.03), 900, delta=50)
        self.assertAlmostEqual(examples_needed(500, 500, 10_000, 0.05), 300, delta=25)


class Matching(unittest.TestCase):
    def test_exact(self):
        match = make_match("exact", "0")
        self.assertTrue(match("a", "a") and match(5, 5.0) and match(["a"], ["a"]))
        self.assertFalse(match("a", "A") or match(True, 1) or match("5", 5))

    def test_text_ignores_case_and_spacing(self):
        self.assertTrue(make_match("text", "0")("  Straße  12", "STRASSE 12"))

    def test_number(self):
        self.assertTrue(make_match("number", "0.5")("10.5", 10))
        self.assertFalse(make_match("number", "0.5")(10.6, 10))
        self.assertTrue(make_match("number", "10%")(-110, -100))
        self.assertFalse(make_match("number", "10%")("about 100", 100))
        with self.assertRaises(InputError):
            make_match("number", "lots")


class Reporting(unittest.TestCase):
    def row(self, text, method):
        line = next(line for line in text.split("\n") if line.startswith(f"| {method} |"))
        return [cell.strip() for cell in line.strip("|").split("|")]

    def test_handed_over_examples_use_the_baseline_answer_and_cost(self):
        examples = [
            example(1, "a", "a", "a", cost={"llm": 1, "new": 0.1}),
            example(2, "a", "a", None, cost={"llm": 1, "new": 0.1}),  # handed over, baseline right
            example(3, "a", "b", None, cost={"llm": 1, "new": 0.1}),  # handed over, baseline wrong
            example(4, "a", "a", "b", cost={"llm": 1, "new": 0.1}),  # silently wrong
        ]
        text = report(examples, "llm", make_match("exact", "0"), 0.03, None)
        _, accuracy, _, silent, handed, cost, seconds = self.row(text, "new")
        self.assertEqual((accuracy, silent, handed, cost, seconds), ("50.0%", "50.0%", "50.0%", "0.6", "not given"))
        self.assertIn("Cost per example: 60.0% of llm", text)

    def test_no_answer_from_anyone_is_wrong_but_not_silent(self):
        text = report([example(1, "a", None, None)], "llm", make_match("exact", "0"), 0.03, None)
        _, accuracy, _, silent, *_ = self.row(text, "llm")
        self.assertEqual((accuracy, silent), ("0.0%", "0.0%"))

    def test_hard_cases_are_kept_apart(self):
        examples = [example(1, "a", "a", "a"), example(2, "a", "a", "b", hard=True)]
        text = report(examples, "llm", make_match("exact", "0"), 0.03, None)
        self.assertEqual(self.row(text, "new")[1], "100.0%")
        self.assertIn("new: 0 of 1 right, 1 silent errors", text)
        with self.assertRaises(InputError):
            report(examples[1:], "llm", make_match("exact", "0"), 0.03, None)

    def test_silent_error_limit(self):
        def state(wrong, total):
            rows = [example(n, "a", "a", "b" if n < wrong else "a") for n in range(total)]
            text = report(rows, "llm", make_match("exact", "0"), 0.03, 0.05)
            return next(line for line in text.split("\n") if "Silent errors:" in line)

        self.assertIn("within the limit", state(1, 400))
        self.assertIn("over the limit", state(60, 400))
        self.assertIn("cannot tell if within", state(1, 30))


class Loading(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "examples.jsonl"

    def write(self, *rows):
        self.path.write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows), encoding="utf-8")

    def test_errors_say_what_is_wrong_and_where(self):
        good = example(1, "a", "a", "a")
        for rows, message in (
            ((good, "{oops"), "line 2: not valid JSON"),
            ((good, "[1]"), "line 2: needs"),
            ((good, good), "appears twice"),
            ((example(1, "", "a", "a"),), "a person has to fill in"),
            (({"id": 1, "truth": "a", "predictions": {"new": "a"}},), "baseline 'llm'"),
            ((good, {"id": 2, "truth": "a", "predictions": {"llm": "a"}}), "differ from earlier lines: ['new']"),
            (("",), "no examples"),
        ):
            self.write(*rows)
            with self.assertRaises(InputError) as caught:
                load(self.path, "llm")
            self.assertIn(message.lower(), str(caught.exception).lower())

    def test_command_line(self):
        self.write(*(example(n, "a", "a", "a") for n in range(5)))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(main([str(self.path)]), 0)
            self.assertEqual(main([str(self.path) + ".missing"]), 1)
        self.assertIn("cannot tell", out.getvalue())
        self.assertIn("small sample", out.getvalue())
        self.assertIn("error: cannot read", err.getvalue())


if __name__ == "__main__":
    unittest.main()
