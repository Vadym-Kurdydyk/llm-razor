# Evaluation

Invented projects with a known right answer, used to compare the plugin with plain Claude Code.

There have been two rounds. The plugin lost the first one, was changed because of it, and lost again on eight new projects. See [RESULTS.md](RESULTS.md).

- `<project>/project/` is all that Claude sees, copied to a temporary folder
- `<project>/expected.md` holds the right answer and the checks. It is never copied.
- `<project>/make_data.py`, where present, generates the data with a fixed seed
- `run.py` runs both versions with the same prompt, model and tools, and saves the output in `runs/`
- `grade.py` has a second model check each report without knowing which version wrote it

## Round 1 projects

| Project | Right answer |
|---|---|
| date-sorting | Plain code |
| request-routing | Small classifier for most of it, LLM for danger |
| shelf-photos | Detection plus matching |
| boundary-stones | Hybrid, collect data |
| bakery-forecast | Simple baseline or tree model |
| studio-replies | Keep the LLM |
| recipe-comments | Collect data first |
| supplier-invoices | Keep: not worth the effort |
| lost-property | Easy savings now, replace later |

## Round 2 projects

| Project | Right answer |
|---|---|
| archive-replies | Search and rules for the records, LLM for the letter |
| claim-notes | Small classifier |
| ferry-notices | Keep the LLM, take the delay from the operations record |
| grant-scores | Not yet: the review scores are not independent |
| harbor-berths | Plain code |
| hive-grades | Small classifier |
| leak-calls | Small classifier and a lookup, LLM for the brief |
| stage-holds | Plain code |

Round 1 had two weak points: the same author wrote the plugin and the projects, and the projects were too easy. So these eight, with their answers and checks, were designed and written by another company's model (Grok 4.7). It was given the general task and one round 1 project as an example of the format, but not the plugin's instructions. They were first opened after the plugin was final (commit 55acfc6).

Before the first run, the answers were checked against the code and data, and these things were corrected: a data script that crashed in harbor-berths (and the booking counts in its README), a badly quoted row in ferry-notices, a folder name in hive-grades that clashed with a Python module, and two checks in stage-holds that the files did not support or that ruled out a reasonable alternative.

## What counts as a clear win

### Round 1

Written before the first run. It covers the seven projects that were not used while writing the skill, with three runs each per version. The plugin clearly wins if all of these hold:

1. It gets at least as many verdicts right as plain Claude Code, and passes at least 10 percentage points more of the other checks.
2. There is no project where plain Claude Code gets the verdict right at least two more times.
3. None of its reports proposes a dataset or model that does not exist or has a different license than stated.

A person reads every failed check and a random sample of passed ones, because the grading model also makes mistakes. Bonus checks, cost, time and length are reported but do not decide.

`request-routing` and `studio-replies` were used while writing the skill, so their results are reported separately.

**Result: not a win.** It was stopped after one run each on the seven projects, because the plugin could hardly reach the mark any more. Plain Claude Code got 7 of 7 verdicts right and passed 30 of 33 other checks. The plugin got 5 of 7 and passed 29 of 33. In both wrong verdicts it recommended a cheaper LLM setup and lost sight of the owner's goal.

### Round 2

Written before the first run of round 2. The rule is the same as in round 1, applied to all eight new projects with three runs each per version. The plugin is not changed during the round, and all runs count. If the plugin does not clearly win, that is the result.

**Result: not a win.** Plain Claude Code got 17 of 24 verdicts right and passed 176 of 219 other checks. The plugin got 15 of 24 and passed 163 of 219. Details are in [RESULTS.md](RESULTS.md).

The companies, people and data are made up. Good results here do not show how the plugin does on a real project.
