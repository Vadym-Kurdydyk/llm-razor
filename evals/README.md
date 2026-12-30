# Evaluation

Nine invented projects with a known right answer, used to compare the plugin with plain Claude Code.

- `<project>/project/` is all that Claude sees, copied to a temporary folder
- `<project>/expected.md` holds the right answer and the checks. It is never copied.
- `<project>/make_data.py`, where present, generates the data with a fixed seed
- `run.py` runs both versions with the same prompt, model and tools, and saves the output in `runs/`
- `grade.py` has a second model check each report without knowing which version wrote it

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

## What counts as a clear win

Written before the first run. It covers the seven projects that were not used while writing the skill, with three runs each per version. The plugin clearly wins if all of these hold:

1. It gets at least as many verdicts right as plain Claude Code, and passes at least 10 percentage points more of the other checks.
2. There is no project where plain Claude Code gets the verdict right at least two more times.
3. None of its reports proposes a dataset or model that does not exist or has a different license than stated.

A person reads every failed check and a random sample of passed ones, because the grading model also makes mistakes. Bonus checks, cost, time and length are reported but do not decide.

`request-routing` and `studio-replies` were used while writing the skill, so their results are reported separately.

The companies, people and data are made up. Good results here do not show how the plugin does on a real project.
