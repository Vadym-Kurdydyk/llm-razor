# Which parts of first notice don't need an LLM

Only one step needs a model at all: reading the policyholder's text and choosing one of eight peril codes. That step doesn't need a general-purpose LLM writing prose. A small model that returns only a code should be able to do it, but this export can't prove that (see "The data problem").

| Step | Today | Needs an LLM? | What to do |
|---|---|---|---|
| Check the text, issue a claim number | `src/intake.js`, but the portal waits for the model first | No | Return the number immediately and choose the peril afterwards |
| Choose the peril code | `src/triage.js`, `quillmoth-medium` | It needs a model that understands the sentence, not a large one | Test a small hosted model that returns only the code |
| Write `reserve_note` | Same model call | No | Delete it |
| Set the opening reserve | `src/reserve.js`, table lookup | No, and it doesn't use one | Keep |
| Correct the reserve after the visit | `src/close.js`, adjuster's code plus the same table | No, and it doesn't use one | Keep |

## Change now, whichever model you use

**1. Stop making the policyholder wait.** `openClaim` creates the claim number before it calls the model, then holds it until the model answers. The reserve is only due the same day, so nothing requires the wait. Save the claim, return the number, and set the peril and reserve in a background job. This fixes the delay without changing the model.

It also fixes a worse problem. If the model call fails today, `openClaim` throws and the policyholder gets no claim number. In the background job, a failed call should be retried and then passed to a person.

Anything that reads `first_pass_code` or `opening_reserve` from the `openClaim` result will need to accept "pending". I can't see the portal code, so check that first.

**2. Delete `reserve_note`.** The model writes one or two sentences about the reserve amount, but the amount comes from `data/reserves.csv`. The note only goes to `var/reserve-notes.log`, and nothing in this project reads that file. It is probably most of the model's output. Before deleting it, check that nobody reads the log by hand.

## Choosing the peril code

I compared each method with the adjuster's code on the 5,000 closed claims.

| Method | Correct |
|---|---|
| Current model | 4,387 of 5,000 (87.7%) |
| Phrase lists, all claims | 1,580 of 5,000 (31.6%) |
| Phrase lists, only where a phrase matched | 1,580 of 2,877 (54.9%) |

**Don't go back to the phrase lists.** They match nothing on 2,123 claims. When they do match, they often pick up a word that isn't the cause:

- "the storm took the loft pane out" is coded `storm`; the adjuster said `glass`.
- "while mopping a leak I dropped a toolbox" is coded `escape_of_water`; the adjuster said `accidental_damage`.

Where the phrase lists and the model disagree, the model is right 1,137 times out of 1,463 and the lists 195 times. Adding more phrases won't fix this, because the right answer depends on what caused what.

**The current model isn't a high bar either.** It gives different codes to the same text: 346 of the 496 texts that appear more than once received more than one code, while the adjusters never varied. For all 63 sentence patterns in the export, its most common answer is the right one. So many of its errors look like inconsistency rather than misunderstanding. `src/triage.js` sets no temperature, which may be the cause. If the API has that setting, try 0 before replacing anything.

**What to use instead.** The contractor should test these on the same claims:

1. A small hosted model with a prompt that returns only the code.
2. The same model with adjuster-coded examples in the prompt, or tuned on them if the API offers that.

Neither needs a training cluster. `src/close.js` already pairs each claim text with the adjuster's code, so new test answers keep arriving at no extra cost.

## The data problem

**The export doesn't look like the text the README describes, so don't choose a model on it alone.**

- The 5,000 claims contain only 497 different texts. Ignoring the room name, there are 63 sentence patterns, and each always has the same adjuster code.
- The README says policyholders write one to four sentences. Every row here is a single short sentence of 91 characters or fewer.
- Each peril has exactly 625 claims. Real claims wouldn't split evenly, so this is a balanced sample or generated data. The live error rate could differ from 12.3%.

This makes a simple trained classifier look perfect when it isn't. I trained a basic word-count one to check:

| Test | Correct |
|---|---|
| Trained on January to September, tested on October to December | 1,237 of 1,237 (100%) |
| Tested on sentence patterns it had not seen (three random splits) | 53% to 60% |

The 100% is memorisation: 1,235 of the 1,237 test texts also appear in the training months. On new wording it does far worse than the current model. I don't recommend a word-count classifier on this evidence, and anyone showing you a near-perfect score from this file has probably hit the same trap.

## Plan for the three weeks

1. Move the model call to the background and delete `reserve_note`.
2. Export the original portal text for recent closed claims, in their natural mix, with adjuster codes. Keep the latest ones aside as the final test.
3. Run the current model, the current model at temperature 0, and the small-model options on that test set.
4. Run the winner alongside the live model, without using its answers, until adjuster codes come back. Then switch.

**Switch only if** the small model is at least as accurate as the current model on the real text, and its reserve errors are no larger in total. Check `fire` separately. Its reserve is 16,500 and the next highest is 5,100, so claims wrongly coded to or from `fire` are 143 of the 613 errors but 68% of the total reserve error. If no small model passes, keep the current one with steps 1 and 2 done.

## Check the bill first

At 400 claims a week, this is about 20,800 short calls a year. I estimate roughly 200 input tokens and under 100 output tokens per call, or about 4 million in and up to 2 million out per year. That is a small volume for a hosted model. I don't have Quillmoth's prices, so compare this with the invoice. If the invoice is much larger, something other than this code is using the key. If it isn't, a cheaper model will save little, and the better reasons for this work are the wait and the wrong reserves.

## Also worth fixing

- **Claim numbers can repeat.** `src/intake.js` counts up from 48000 in memory, so every restart begins again at PC-48001. Use a stored sequence. This matters more once the number is returned first.
- **`freeze` and `escape_of_water` overlap.** The prompt puts pipes that burst after a freeze under `freeze`. Adjusters coded "the pipe froze and then gave way" as `escape_of_water`, but "the pipes froze and the floor is wet" as `freeze`. Ask Mara Ellison for the rule adjusters follow and put it in the prompt.

## What I checked and assumed

- I read all the source files and ran the phrase lists and reserve lookup over the export. Both reproduced all 5,000 rows.
- I didn't call the live model or any small model, so nothing here measures a small model's accuracy, speed or price.
- I treated the adjuster's code as correct, and took "LLM" to mean the hosted model call in `src/triage.js`.
- I changed no project code. This report is the only file added.
