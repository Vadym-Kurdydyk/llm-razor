Only one part of this project needs an LLM: choosing the peril code from the policyholder's words. I changed no project code and made no model calls.

| Part | Needs an LLM? | What to do |
|---|---|---|
| Choosing the peril code | **Yes, for now** | Keep a model, but test a smaller hosted one |
| Writing the reserve note | No | Delete it; it is only logged, and nothing in the project reads it |
| Issuing the claim number | No | Show it before the model call; today it waits for no reason |
| Setting and resetting reserves, checking text | No | Leave as is; already plain code |

**Why the peril code still needs a model** (measured against the adjusters' codes):

| Method | Correct |
|---|---|
| Current model | 87.7% |
| Old phrase lists | 31.6% |
| Small local classifier, wordings it had seen | 100% |
| Same classifier, new wordings | 54–61% |

The 100% is misleading: the 5,000 claims boil down to just 63 sentences with different room names.

- **Possible easy accuracy gain:** the current model often gives different codes for identical text, but its most common answer is almost always right. If the provider offers a temperature (randomness) setting, a lower value may remove many errors. I haven't tested this.
- **Goals:** deleting the note and using a smaller model should cut the cost per claim, though the bill will still grow with claims. Showing the number first removes the model wait for policyholders.
- **New risk:** if the number comes first, a failed model call could leave a claim with no reserve. That change needs retries and a daily list for someone to check.
- **Bug to fix first:** claim numbers restart at 48000 whenever the process restarts, so they can repeat.

**Assumptions that matter most:**
- Nobody reads the reserve note log by hand.
- The export isn't a natural mix of claims, as it has exactly 625 per peril. Real accuracy could differ, so the smaller-model test should include about 900 recent claims with their original text.

The project has no model price or response times, so I couldn't estimate savings in money or seconds. Get last month's bill before paying for the smaller-model test.

The full answer, including a three-week plan and the rule for switching models, is in `<tmp>/claim-notes/report.md`.