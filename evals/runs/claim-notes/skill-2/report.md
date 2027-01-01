# Which parts of Pebble & Co. Home first notice don't need an LLM?

2027-01-01. Based on the code and the 5,000 closed claims in `data/claims.csv`. No project code was changed and no model was called.

## Verdict

**One job needs a language model: choosing the peril code from the policyholder's words.** Everything else can be plain code or be deleted.

- **Delete the reserve note.** The model writes one or two sentences about the reserve. `src/intake.js:34-37` logs them and nothing in this project reads them. The reserve itself comes from `data/reserves.csv`.
- **Show the claim number without waiting for the model.** The number is created before the model call (`src/intake.js:30-31`) and doesn't depend on it.
- **Keep a model for the peril code, but test a smaller hosted one.** The phrase lists are far worse, and a small local classifier fails on wording it hasn't seen.

| Goal | After the first step (delete the note) | Destination (number first, smaller model) |
|---|---|---|
| "a cheaper first pass" | Shorter answers, so a lower cost per claim | Lower again, if the smaller model passes the test. The bill still grows with claims. |
| Policyholders "sit on the confirmation page for a few seconds" | Somewhat shorter wait, size unknown | No model wait before the claim number |

## Jobs

| Job | Where | Needs an LLM? | What to do |
|---|---|---|---|
| Choose one of eight peril codes | `src/triage.js` | **Yes, for now** | Keep; test a smaller model |
| Write the reserve note | `src/triage.js`, prompt and return value | No | Delete |
| Set the opening reserve | `src/reserve.js` | No, already a table lookup | Leave |
| Issue the claim number | `src/intake.js` | No, but it waits for the model | Return it first |
| Check text length and valid codes | `src/intake.js`, `src/triage.js` | No, already code | Leave |
| Reset the reserve after the visit | `src/close.js` | No, already code | Leave |

## What I measured

The correct answer is the adjuster's code.

| Method for the peril code | Claims tested | Correct |
|---|---|---|
| Current model | 5,000 | 87.7% |
| Phrase lists, no match counted as wrong | 5,000 | 31.6% |
| Phrase lists, only where a phrase matched | 2,877 | 54.9% (current model on the same claims: 87.7%) |
| Small word-count classifier, wordings it had seen | 1,000 | 100% (current model: 87.4%) |
| Same classifier, wordings it had not seen | 5,000, three runs | 54–61% |

**Why the phrase lists fail.** They match words without their role. "While mopping a leak I dropped a toolbox" becomes `escape_of_water`, and the adjuster set `accidental_damage`.

**Why the classifier's 100% doesn't count.** The export has only 497 distinct texts. Ignoring room names, they reduce to 63 sentences. The classifier memorised them. People write in their own words, so new wording is the fairer test.

**The current model is inconsistent.** Of 496 texts that appear more than once, 346 received more than one code. Its most common answer was right for 495 of all 497 texts. The request sets no temperature (the randomness setting). If the provider offers one, try the lowest value; it may remove many errors. This is untested.

## Plan for the three weeks

Times are estimates for the contractor.

1. **Delete the note (about half a day).** Remove `reserve_note` from the prompt, the return value and the log line, and lower `max_tokens`. First compare peril codes with and without the note on the 497 texts, because changing the prompt can change the answers.
2. **Test a smaller model (2–4 days).** Use the shortened prompt and lowest temperature. Run the current model with the same settings, so the comparison is fair. Use the 497 texts plus about 900 recent claims with their original portal text and adjuster codes.
3. **Return the claim number first (3–6 days).** Save the claim, show the number, then choose the code and open the reserve in the background.

**Switch to the smaller model only if** it is less than 3 percentage points worse on the recent claims, its average reserve error is no higher, and it costs clearly less. Mistakes involving `fire` (16,500) move the reserve most. Keep the model name in a setting so you can switch back.

**Step 3 changes a safeguard.** Today, if the model fails, no claim is returned. Afterwards, a claim could exist with no reserve, so this needs saved jobs, retries, and a same-day list of unassigned claims for a person. The portal code isn't in this folder; check whether it uses the code or reserve that `openClaim` returns with the number.

## Cost

The model bill, its price and the response time aren't in the project, so I can't give savings in money or seconds. At 400 claims a week there are about 1,730 calls a month (estimated). Get the bill before step 2: if it is small, steps 1 and 3 may be enough.

In the export, 613 claims (12.3%) opened with the wrong code, and their reserves were off by about 4,630 on average until the visit.

## Assumptions

- **Nobody reads `var/reserve-notes.log` by hand.** If someone does, use a fixed sentence built from the code and amount.
- **The export is not a natural sample.** It has exactly 625 claims per peril, and `freeze` is as common in July as in January. Real accuracy may differ. **This could change the peril verdict**, which is why step 2 needs recent claims.
- **Claim text may be sent to the smaller model's provider.** Confirm this before the test.

## Strongest objection

If real claims are as repetitive as this export, the local classifier would beat the model and remove the per-claim fee. The recent claims in step 2 will show that: score the classifier on them too. It trains in under two seconds on an ordinary computer.

## Also noticed

- `src/intake.js:10` restarts claim numbers at 48000 whenever the process restarts, so numbers can repeat. Fix this before step 3.
- `src/keywords.js` and `rules.json` aren't used by the live path. Remove them if the export doesn't need them.
