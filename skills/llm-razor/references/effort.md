# Estimating effort and benefit

## Effort

Estimate four parts separately. A single total hides the part that will go wrong.

| Part | Includes | Often forgotten |
|---|---|---|
| Data | Collecting, cleaning, labelling, permission | Agreeing what each label means |
| Build | Code, fitting, integration, fallback to the LLM | The setting that switches back |
| Test | Checked test set, comparison, hard cases | A person's time to check answers |
| Upkeep, per year | New categories, drift, library updates | Someone has to notice that quality dropped |

Give a range. If the high end is more than four times the low end, name the unknown that causes it and the quickest way to remove it.

**Labelling:** time it. Ask someone to label 20 items, then multiply: `items x seconds per item / 3600 = hours`. Without a timing, mark the number as estimated and say what it assumes. Labelling usually takes longer than building.

**Skills:** estimate for the person who will do the work, not for an expert. If the project shows no sign of machine-learning code, say that the estimate includes learning time.

## Current cost

```
monthly cost = calls x (input tokens x input price + output tokens x output price)
```

Count images and cached tokens separately, since they are priced differently. Look up the price and record the link and date.

## Benefit

Judge against the goal the user gave:

| Goal | What counts |
|---|---|
| Cost | Total monthly cost, including LLM fallback calls, hosting and human checking |
| Speed | Time the user waits, including the slow cases, not just the average |
| Offline or privacy | Whether any input still leaves the machine. A hybrid that sends 5% of inputs to an API is not private. |
| Consistency | Same input, same output |

**Hybrids have a floor.** If a share `f` of inputs still goes to the LLM, cost can never fall by more than `1/f` times. At 15% fallback that is about 6.7 times, even if the small model is free.

## Break-even

```
months to break even = build effort in money / monthly saving
```

Without an hourly rate, turn it round: "this saves 40 a month, so over a year it is worth building only if it costs less than 480 of someone's time". Subtract upkeep from the saving. If upkeep is larger than the saving, it never breaks even.

## Now, next, later

- **now:** hours to days. Code, pretrained models, cheaper LLM use, or a small classical model fitted in under a minute on labels that already exist.
- **next:** days to weeks. Fine-tuning, or a modest amount of labelling.
- **later:** the data does not exist yet. See bridge mode.
