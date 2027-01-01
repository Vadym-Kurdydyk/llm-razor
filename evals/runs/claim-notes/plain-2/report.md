# Which parts of this project don't need an LLM?

Almost all of it. The project makes one LLM call, in `src/triage.js`, and that call does two jobs: it picks the peril code and it writes a reserve note.

- **The reserve note can go now.** Nothing uses it.
- **The peril code probably doesn't need an LLM either.** It is a choice among eight codes, and adjusters have already labelled thousands of examples. A small trained classifier is the right candidate, but this export can't prove it is good enough. Keep the current model live until the test below passes.
- **The phrase lists are not the replacement.** They are wrong almost half the time they match.

Separately, the portal doesn't need to wait for any model before showing the claim number.

## Part by part

| Part | Needs an LLM? | What to do |
|---|---|---|
| Text checks and claim number (`src/intake.js`) | No | Already plain code. Show the number before triage runs. |
| Peril code (`src/triage.js`) | Probably not | Test a trained classifier against the current model. |
| Reserve note (`src/triage.js`) | No | Delete it. |
| Opening reserve (`src/reserve.js`) | No | Already a table lookup. Keep it. |
| Adjuster's code and corrected reserve (`src/close.js`) | No | Already plain code. Keep it. |
| Phrase lists (`src/keywords.js`, `rules.json`) | No | Already unused by the live path. Leave them out. |

## Do now, without replacing the model

**1. Delete the reserve note.** The prompt asks for one or two sentences on how large the reserve should be. `intake.js` writes them to `var/reserve-notes.log`, and no code reads that file. The actual amount comes from `data/reserves.csv`; in all 5,000 rows, the opening reserve equals the table amount for the first-pass code. The note is most of what the model writes, so removing it cuts output cost and waiting time. First check that nobody reads the log by hand.

**2. Show the claim number first.** `openClaim` creates the number and then waits for the model before returning it. Save the claim, return the number, and run triage in the background. The reserve is only due the same day. This removes the model wait for policyholders whichever model you use, and a failed model call no longer stops them getting a number. Background triage needs a retry, and a person to pick the code if retries fail.

Fix the number generator in the same change. It lives in memory and starts again from 48000 whenever the process restarts, so numbers can repeat.

## The peril code

### How the current options perform

I scored both against the adjuster's code on the 5,000 closed claims.

| | Claims given a code | Correct when given |
|---|---:|---:|
| Current model | 5,000 | 87.7% |
| Phrase lists | 2,877 (57.5%) | 54.9% |
| Current model, on those same 2,877 claims | 2,877 | 87.7% |

The current model is wrong on 613 claims. When it is wrong, the opening reserve is off by about 4,630 on average, or about 570 per claim across all claims.

**Why the phrase lists fail:** they match words without reading the sentence. "The smoke damage alarm was sounding and when we got in the garage had been cleared" is theft, but the lists say fire. Using them first and the model for the rest would lower accuracy from 87.7% to 68.9%. Their `impact`, `glass` and `accidental_damage` matches were all correct (569 claims), but those come from only nine sentence patterns, so I would not build on them.

**The model's errors look random.** All 63 sentence patterns in the export received more than one code from the model, although adjusters always gave each pattern a single code. Even "a car crashed into the wall" was once coded as freeze. The request doesn't set a temperature, so check whether the API supports one and whether 0 makes the answers steadier. That is a cheap interim test.

### What I found when I tried a classifier

I trained a simple word-based classifier on the adjuster codes. It took seconds on an ordinary CPU, with no cluster.

| Test | Classifier | Current model, same claims |
|---|---:|---:|
| Train on January–September, test on October–December (1,237 claims) | 100% | 86.3% |
| Test only on sentence patterns it had never seen (5,000 claims, three random splits) | 60–66% | 87.7% |

The 100% is not a forecast. Once room names are ignored, the 5,000 claims contain only 63 different sentences, so the later months repeat sentences from the earlier ones. The second row is the harder test, and there this simple version loses clearly. It had only about 50 patterns to learn from, so that result is not a fair verdict on classifiers either.

Two things about the export limit any conclusion:

- **Wording:** real policyholders are unlikely to use only 63 sentences. The text looks templated or cleaned up.
- **Mix:** each peril has exactly 625 claims, so this is a balanced sample, not the normal flow. Accuracy on live claims could differ for every option above.

### What to build and how to decide

Use a hosted embedding model, which turns text into numbers, with a small classifier trained on adjuster codes on top. It should handle new wording better than my word-based version because it starts with general language knowledge. I have not tested that. It fits the contractor's limits: a hosted API call and a short training script.

1. **Get better data.** Export raw portal text and adjuster codes for a continuous run of recent claims, in their natural mix. At 400 a week, 5,000 claims is about three months.
2. **Hold out the most recent month.** Keep it out of training and remove near-duplicate wording from the training set.
3. **Compare on that month:** the current model without the note, the embedding classifier, and a smaller hosted LLM that returns only the code.
4. **Switch to the classifier if** it at least matches the current model on both accuracy and average reserve error, with no peril code clearly worse. Check `fire` especially: at 16,500 it has by far the largest reserve, so mistakes there cost most.
5. **If it falls short,** use it only where its confidence proves reliable on held-out claims, and send the rest to the LLM. If that is not good enough either, use the smaller LLM if it passes the same test. Otherwise keep the current model.

Run the winner alongside the live model for a week before switching.

**Upkeep:** nobody on the claims team trains models, so the contractor should leave a one-command retraining script and a monthly accuracy check against adjuster codes. Each site visit already produces a new label, so no extra labelling is needed. Name an owner for this before launch.

## Suggested use of the three weeks

- **Week 1:** remove the note, return the claim number first, fix the number generator, and get the raw export.
- **Week 2:** run the comparison.
- **Week 3:** run the winner alongside the live model, then switch if it holds up, and hand over the retraining script.

If the comparison fails, the week 1 changes still shorten the wait and reduce the bill.

## Assumptions and limits

- I treated the adjuster's code as correct.
- I assumed nobody reads `var/reserve-notes.log`, because no code does.
- I made no calls to the live model; its results come from the codes stored in the export.
- The project has no prices, token counts or response times, so I have not estimated savings.
- I changed no project code. This report is the only file added.
