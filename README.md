# llm-razor

An experiment: can a Claude Code plugin find the parts of an AI app that don't need an LLM better than plain Claude Code does?

**In my tests it could not.** Development has stopped. The code, the test projects and the results stay here for anyone with the same idea.

## Results

Both versions got the same question: "Which parts of this project don't need an LLM?" The test projects were invented, each with an expected answer and a list of checks.

| | Right verdicts | Other checks passed |
|---|---|---|
| Round 1, plain Claude Code | 7 of 7 | 30 of 33 |
| Round 1, with the plugin | 5 of 7 | 29 of 33 |
| Round 2, plain Claude Code | 17 of 24 | 176 of 219 |
| Round 2, with the plugin | 15 of 24 | 163 of 219 |

After round 1 the plugin was changed, then tested on eight new projects. The rule for a win was written down before each round. In round 2 the plugin was also slower (3.1 minutes against 2.4) and cost more ($0.89 against $0.72 per run at list price).

The tests have limits: the projects are invented, some expected answers can be disputed, and a second model did the grading. [evals/RESULTS.md](evals/RESULTS.md) has the details of round 2, and [evals/README.md](evals/README.md) explains the method.

## Why it probably lost

The tested part of the plugin is mostly a long prompt: split each AI call into jobs, look for something simpler, measure it, argue against the plan, write a short report. Plain Claude Code already did much of this without being told.

Two other things may have hurt, but were not tested. The plugin asks for short reports, while the checks reward mentioning specific facts. And a tool built to find replacements may lean towards replacing.

## The scripts

The plugin also contains three small Python scripts that work without it. They need Python 3.10 or later and no other packages. **The evaluation did not test them.** They have unit tests, but have not been used in a real app.

- [`tap.py`](skills/llm-razor/scripts/tap.py) is copied into your app and records what an LLM call receives and answers, while the LLM keeps doing the work. Later you can test a simpler method on real examples. A prompt cannot do this part.
- [`status.py`](skills/llm-razor/scripts/status.py) shows what has been collected, and picks random examples for a person to check.
- [`evaluate.py`](skills/llm-razor/scripts/evaluate.py) compares other methods with the LLM on checked examples.

```python
from tap import Tap

tap = Tap("department", keep_days=90, model="my-model", prompt_version="3")

answer = ask_llm(text)
example_id = tap.record(text, answer)
tap.correct(example_id, "water")  # when a user fixes the answer
```

To see it work with a fake LLM and no API key:

    python3 examples/demo-app/demo.py

Before you use the tap:

- It saves nothing until you set `LLM_RAZOR_TAP=1`. The examples can contain personal data, so check first that you may store them.
- Examples not yet written are lost if the app is killed, and it does not suit serverless apps.
- Old files are deleted after `keep_days`, but only while an app with the tap switched on is running.
- `evaluate.py` cannot score positions in images.

## What is in this repository

- `skills/` and `agents/`: the plugin, as it was tested in round 2
- `evals/`: the test projects, the scripts that run and grade them, and the round 2 reports
- `examples/demo-app/`: the demo
- `tests/`: unit tests for the scripts

## License

[MIT](LICENSE)
