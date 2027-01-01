# Which parts of first notice don't need an LLM

**Almost all of it.** The one job that involves reading text is choosing the peril code. A small trained classifier can do that for wording it has seen before, and the adjusters' codes already give you the training data. Keep a model call only for claims worded in a way the classifier doesn't recognise.

| Part | Needs an LLM? | What to do |
|---|---|---|
| Reserve note (`src/triage.js:31`) | No | Delete it. Nothing uses it |
| Opening reserve amount (`src/reserve.js`) | No | Keep the table lookup |
| Reserve correction after the visit (`src/close.js`) | No | Keep as is |
| Text length checks, claim number (`src/intake.js`) | No | Keep as is, but stop making the claim number wait for the model |
| Peril code, familiar wording | No | Classifier trained on adjuster codes |
| Peril code, unfamiliar wording | Yes, for now | Small hosted model that returns only the code |
| Phrase lists (`rules.json`, `src/keywords.js`) | No, but don't bring them back | Retire them. They are right on 32% of claims |

## Two changes to make first

Neither needs a classifier, and neither affects which code is chosen.

**1. Delete the reserve note.** The model writes one or two sentences on how large the reserve should be. `src/intake.js:33-37` adds them to `var/reserve-notes.log`, and nothing in the project reads that file. The actual amount comes from `data/reserves.csv`. The note is most of what the model writes on each call, so removing it should cut both output cost and waiting time. Before deleting it, check that nobody opens the log by hand.

**2. Show the claim number before classifying.** `openClaim` creates the number first and then waits for the model (`src/intake.js:31`). The number doesn't depend on the code, and the reserve is only due the same day. Save the claim, return the number, then classify in the background with retries. This removes the model wait from the confirmation page whatever does the classifying. It also fixes a worse problem: today, if the model call fails, `openClaim` throws and the policyholder gets no claim number.

## Choosing the peril code

I scored each method against the adjuster's code in `data/claims.csv`.

| Method | All 5,000 claims | Oct–Dec claims (1,237) | Wording never seen in training |
|---|---|---|---|
| Phrase lists | 32% | 33% | not applicable |
| Current model | **88%** | 86% | 88% (it isn't trained on this data) |
| Trained classifier | not applicable | **100%** (trained on Jan–Sep) | about **60%** |

The classifier is a logistic regression on single words and word pairs. It trained in about 2 seconds on an ordinary machine and has about 6,700 weights, so it could run inside the Node service from a JSON file with no API call.

**Don't read the 100% as what you will get live.** The export contains only about 63 distinct sentences, with the room name swapped in and out. Every sentence in the October–December test had already appeared in training. When I held whole sentences out of training, accuracy fell to 59–62%, well below the current model.

**Its confidence score separates the two cases.** With a cutoff of 0.9:

- It kept every October–December claim, all correct.
- It kept only about 4% of claims with unseen wording, and those were correct too. The other 96% would go to the model.

So use the classifier at 0.9 or above, and send everything else to the model.

### Why not the phrase lists

- They match nothing on 42% of claims.
- When they do match, they are right only 55% of the time. "After the burglary the landing was left open and the carpet is soaked" matches `theft`, but adjusters code it `storm`.
- Adding phrases won't fix this, because the same words appear under different perils.

### What the current model gets wrong

- It is wrong on 613 of 5,000 claims. Each wrong code sets the reserve off by about £4,600 on average until the visit (assuming the amounts are in pounds), with too high and too low about equally common.
- It is inconsistent. Of the 496 texts that appear more than once, 346 got more than one code from it, while adjusters gave every identical text the same code. A classifier always gives the same text the same code.

## Recommended order of work

This fits the constraints in the README: one contractor, no training cluster, and a hosted small-model API.

1. Delete the reserve note and move classification behind the claim number.
2. Pull the raw portal text for recent closed claims, and repeat the held-out wording test on it.
3. Run the classifier silently beside the current model on live claims. Log its code and confidence, then compare both with the adjuster's code after the visit.
4. Switch it on at a cutoff where its accuracy on real claims is at least the current model's. Start from 0.9.
5. For claims below the cutoff, test a small hosted model that returns only the code. Use it if it matches the current model against adjuster codes. Otherwise keep the current model for that share.
6. Retrain regularly on new adjuster codes with a script the claims team can run. About 400 new labelled claims arrive each week, so the share needing a model should shrink. Only replace the live version if the new one scores at least as well on the latest claims.

## What could change this answer

- **The export may not be raw portal text.** The README says policyholders write one to four sentences, but every row is a single sentence of at most 91 characters. None of the README's three example claims appears as a complete entry. In my test, two of those three scored below 0.9 and would have gone to the model, although the classifier's guesses looked right.
- **The share of live claims that still needs a model is therefore unknown.** Step 3 measures it. If most live wording is unfamiliar, the classifier saves little at first, and most of the saving comes from deleting the note and using a smaller model.
- **I did not measure cost or response time.** The project has no billing or timing data, and I made no calls to the model.

## Assumptions

- The adjuster's code is the correct answer.
- "Doesn't need an LLM" means another method does the job at least as well, not just more cheaply.
- I changed no project code. This report is the only file added.
