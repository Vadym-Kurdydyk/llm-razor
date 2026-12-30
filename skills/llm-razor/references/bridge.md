# Bridge mode

Use this when a job looks replaceable but there isn't enough data to build or test the replacement. The LLM keeps doing the job, and a small module called the **tap** saves examples while the app runs. The skill reads them on the next visit, because a skill only runs when someone calls it.

Version 1 covers stage 1, for Python projects. The later stages are described so the plan can aim at them.

| Stage | Who answers | What happens | Move on when |
|---|---|---|---|
| 1. Collect | LLM | The tap saves examples and labels | Enough checked examples for a first model |
| 2. Shadow | LLM | The small model answers silently and is compared | It meets the switch rule on the test set |
| 3. Hybrid | Small model, LLM for doubtful cases | Hard cases keep feeding the dataset | Few cases need the LLM and quality holds |
| 4. Replace | Small model | A random sample is still checked | Go back a stage if quality drops |

Stopping at stage 3 for good is a fine result.

## Choosing the label format

Start from what the replacement needs, not from what the LLM returns today.

| Replacement | Label |
|---|---|
| Classifier | One label from a fixed list, plus "other" |
| Matcher | The item's ID in the catalogue, or "not in catalogue" |
| Extractor | Field values copied exactly as they appear in the input |
| Detector | Positions, in a stated coordinate system |
| Predictor | The real outcome, recorded later. The LLM's guess is not a label. |

- Extra fields in the prompt cost tokens and can change the main answer. Compare answers with and without them on a small sample first. If quality drops, use a separate labelling call on a sample of inputs.
- Check that the LLM can produce the label at all. Its positions in images are often imprecise.
- Do not rely on the LLM's own confidence score until you have compared it with checked answers.

## Keeping the data honest

- **LLM labels are drafts.** A model trained only on them learns to copy the LLM, mistakes included.
- **User corrections are valuable but biased.** People correct what they notice, so corrections alone make the LLM look worse than it is and say nothing about errors nobody saw.
- **The test set is a random sample checked by a person.** It is never used for training.
- In the hybrid stage, keep sending a small random share to the LLM or a person. Otherwise the dataset fills with hard cases only.

## Before switching the tap on

The tap is off by default. Ask the user to confirm:

1. They are allowed to store these inputs, and where
2. How long to keep them, and who deletes them
3. Whether some fields must be removed before saving
4. That the LLM provider's terms allow the planned use of its outputs

The tap writes a `.gitignore` into its data folder, so the data cannot be committed by accident.

## Using the scripts

`tap.py` explains its settings at the top of the file. Connect `record` right after the LLM answers and `correct` wherever a user can fix the answer. Set `keep_days` to what the user agreed. Checked examples are deleted with the rest, so collection and checking must both fit inside that time.

`status.py <folder> --sample 50` picks random examples and writes a file for a person to fill in. It hides the LLM's answer, because people tend to agree with an answer they can see.

## The switch rule

Set it before collecting, so the result cannot shape the rule. All numbers are measured on the checked test set.

- **Not meaningfully worse** means the quality drop is under 3 percentage points, and the uncertainty range stays under 3 points too. The user can change this number.
- **Silent errors:** the user sets a limit. It always applies.

| The user wants | Switch when |
|---|---|
| Lower cost, full replacement | Not meaningfully worse, and total cost at least 10 times lower |
| Lower cost, hybrid | Not meaningfully worse, and the saving pays back the build within the period the user sets |
| Better quality | Clearly better, and total cost no higher |
| Speed, offline use or privacy | Not meaningfully worse, and the target the user set is met |

Total cost includes LLM fallback calls, hosting and human checking.

**How many checked examples?** If the two methods disagree on about 10% of inputs, confirming a 3-point limit takes roughly 900 examples, and a 5-point limit roughly 300. With 50 to 100, expect "cannot tell".

## Knowing when to stop

If collection is so slow that the test set would take longer to fill than the user is willing to wait, say so and recommend keeping the LLM. While collecting, take the easy wins: plain code for the simple jobs, caching, a smaller model.
