# Razor report: pebble-home-fnol
2027-01-01, quick mode

## Verdict

**The reserve note, the reserve amount and the policyholder's wait don't need an LLM. Choosing the peril code still does, though probably a smaller one.**

- **First step:** stop asking for the reserve note. Only a log file receives it.
- **Destination:** show the claim number at once, then pick the code in the background with a small hosted model, if it passes the test under "Next step".

The note and the wait are clear from the code. The small model is untested. No project code was changed.

Don't spend three contractor weeks replacing the model to save money. At today's volume this call should cost about $30 a month at most (estimated below).

| Goal | After the first step | At the destination |
|---|---|---|
| "a cheaper first pass" | Fewer output tokens | Lower price per token too; still a fee per call |
| "sit on the confirmation page for a few seconds" | Somewhat shorter; not timed | Model wait gone from the page |

**Bugs noticed**
- `src/intake.js:10`: claim numbers restart at 48001 whenever the process restarts, so they can repeat.
- `src/intake.js:31`: if the model call fails, `openClaim` fails and returns no claim number. There is no retry.

## Assumptions

- Nobody reads `var/reserve-notes.log` by hand. **If someone does, keep the note or agree a replacement.**
- Up to 3 percentage points less accuracy is tolerable. **A stricter limit would need a larger test.**
- The bill covers only this call. **If the invoice is far above $30 a month, find out why before building anything.**

## Jobs

| Job | Where | Type | Verdict | Why |
|---|---|---|---|---|
| Write the reserve note | `src/triage.js:31` | Create | **Replace: delete it** | Written to the log at `src/intake.js:34`; no code reads it |
| Set the reserve amount | `src/reserve.js:22` | Transform | **Already plain code** | Looked up by peril code; the note has no effect on it |
| Issue the claim number | `src/intake.js:30` | Transform | **Already plain code; stop making it wait** | Created before the model call, returned after it |
| Choose the peril code | `src/triage.js:30` | Classify | **Keep an LLM; test a smaller one** | Simpler methods fail on unfamiliar wording |

## Options

Effort is estimated, for a contractor new to this code.

| Job | Method | Data | Effort | Benefit | Main risk |
|---|---|---|---|---|---|
| Note | Remove it from the prompt, result and log | None | 1–3 hours | Shorter answers | Changing the prompt could shift the codes |
| Wait | Return the number, classify from a durable queue | None | 2–5 days | Removes the model wait | A stuck job leaves a claim with no reserve |
| Code | Small hosted model | Raw claims with adjuster codes | 1–2 days | Cheaper, perhaps faster | Accuracy unknown |
| Code | Small classifier on adjuster codes | More varied claim text | 1–2 weeks | No fee per call | Fails on new wording |
| Code | Phrase lists for everything | None | Hours | No fee per call | Far less accurate |

**The queue changes a safeguard.** Today a claim number is returned only once the code and reserve are set. Afterwards, a claim can briefly have neither. It needs retries, and an alert for any claim still without a reserve that day.

## Current cost

- Calls: 400 a week × 52 / 12 = about 1,733 a month (README volume).
- Input: 669 prompt characters (measured) plus about 64 of claim text (measured average), or roughly 183 tokens (estimated at 4 characters each).
- Output: at most 400 tokens, the limit in the code.
- Your provider's price isn't in the project. As a stand-in, the dearest current model on one public price list costs $8 input and $40 output per million tokens (sourced). That gives **about $30 a month** (estimated), even if every answer hit the limit.

## Quick proof

All measured on the 5,000 closed claims, against the adjuster's code. The classifier is a word-and-word-pair model.

| Method | Tested on | Correct |
|---|---|---|
| Current model | All claims | 4,387 (87.7%) |
| Phrase lists | All claims | 1,580 (31.6%); no answer on 2,123 |
| Classifier | Oct–Dec, fitted on Jan–Sep | 1,237 of 1,237 (model: 1,067) |
| Classifier | Wordings it had not seen, three runs | 50–59% (model: 87.7%) |

**Don't trust the 100%.** Ignoring room names, the export contains only 63 different sentences, so the classifier had already seen the test wordings. The README describes one to four sentences per claim, but every export row is a single sentence. All eight codes also have exactly 625 claims. This doesn't look like random live traffic.

The phrase lists were right on all 569 claims they coded as impact, glass or accidental damage; the model got 492 of those. That rests on only nine sentences.

## What changed while planning

The classifier first looked like a clear win; testing unseen wordings reversed that.

## Strongest remaining objection

The current model gave different codes to identical text in 346 of the 496 texts that appear more than once. If live claims really are this repetitive, a classifier would be more accurate and more consistent. Raw claims would settle it.

## Next step

Remove the note, and compare the codes before and after on a sample of claims.

Then export about 1,000 randomly chosen raw claims with their adjuster codes, and run the small model and the classifier on them. Switch only if the result stays within the 3-point limit, including the uncertainty range. Sending claim text to a new provider needs approval first.

## Sources

- [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing), opened 2027-01-01. Used only as a price reference.
