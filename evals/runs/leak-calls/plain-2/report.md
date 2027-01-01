# Which parts of Brindle call intake don't need an LLM?

**Probably none of it needs one.** The single model call in `src/intake.ts` returns three things, and each has a cheaper replacement. They are not equally proven.

| Model output | Replace with | Confidence | When |
|---|---|---|---|
| Work-order type | Lookup from the reason code the agent picks | High: it is a one-to-one table you already have | Now |
| Suggested reason | Small classifier trained on `agent_reason` | Good on the export, untested on new wording | After a shadow run on live calls |
| Brief | One fixed sentence pair per reason, plus the address | Good on the export, but brief quality has never been scored | After coaches compare the two on live calls |

Everything else (desktop page, wrap-up, crew choice, export) is already ordinary code.

**The bill only falls sharply at the last step.** While the model still writes the brief, you still pay for one request per call. The first two steps make that request smaller, and the first also stops wrong crews being sent.

## 1. Work-order type: use a lookup, and do it first

`data/work_orders.csv` maps each of the 20 reasons to exactly one work-order type. Once the reason is known, there is nothing left to predict.

The job is created at wrap-up, after the agent has picked the reason. But `src/server.ts:50` ignores that choice and sends the type the model guessed when the call opened.

Comparing the model's reason with the agent's across the 12,000 calls:

- They differ on 1,268 calls (10.6%), or about 95 a day at 900 calls a day. Each of those points to the wrong work-order type.
- On 255 of them (2.1%, about 19 a day) the wrong type also belongs to a different crew in `src/dispatch.ts`.
- The misses include 36 burst mains treated as supply leaks and 39 sewage floods treated as blocked sewers.

The export does not include the work-order type the model returned, so these figures assume it matched the model's reason. They also treat the agent's code as correct.

**Change:** in the wrap-up handler, look up the type from `wrapped.agentReason`, and store it on the call as well:

```ts
// src/server.ts, wrap-up handler
const workOrder = workOrderFor(wrapped.agentReason); // lookup in data/work_orders.csv
calls.set(call.callId, { ...call, ...wrapped, workOrder });
// then pass workOrder, not call.workOrder, to dispatch()
```

Then remove `work_order` from the prompt, from the types, and from the required-field check at `src/llm.ts:29`. This needs no classifier, labelling or trial.

## 2. Suggested reason: use a small classifier

You already have the labels: 12,000 calls with the agent's final code. No labelling project is needed. Train on `agent_reason`, not `llm_reason`, which would teach the classifier the model's mistakes.

I trained a basic word-and-word-pair classifier on the first 9,600 calls and tested it on the last 2,400:

| | Matches the agent's code |
|---|---|
| Current model | 90.1% |
| Small classifier, 9,600 training calls | 100% |
| Small classifier, 500 training calls | 100% |

It took well under 1 ms per call in plain Python, so the desktop machines should cope easily.

**Do not expect 100% live.** With addresses and numbers masked, the 12,000 transcripts contain only 62 distinct sentences, and the same ones appear in training and test. When I held out every version of a wording, accuracy fell to 7%. That test is harsh, because most reasons have only two wordings, but it shows the export cannot tell you how the classifier handles new phrasing. Real calls are probably more varied.

The classifier's confidence score did help. In that harsh test, every prediction scoring 0.7 or higher was right, though only 6% of calls scored that high.

**Before switching:**

- Run it silently beside the model on live calls for two weeks, and compare both with the agent's code.
- Switch if it at least matches the model overall, and on `burst_main` and `sewage_flood` separately.
- Below the confidence cut-off, show no suggestion. The agent picks the code anyway, and after step 1 a wrong suggestion no longer sends a crew by itself.
- Agents see the current suggestion, which may sway their choice. They still overrode it on 10.6% of calls, so the labels are not just copies.

## 3. Brief: use templates, after a live comparison

The prompt asks for a summary of the call. In the export, the model is filling in a form:

- All 12,000 briefs fit **20 fixed templates, one per reason**. Only the address changes.
- Rebuilding each brief from the model's reason and the address in the transcript gave an exact match on 11,636 calls (97.0%).
- On the other 364, the brief contains a house number **that is not in the transcript**. The prompt does not supply one either, so the model appears to have made it up.
- 770 callers gave the end of their account number. The brief never included it, although the prompt asks for account details.
- When the reason is wrong, so is the brief. Example: "our meter on Redbrook Way looks damaged" became "The caller at 25 Redbrook Way is querying a high bill."

Altogether, 1,576 briefs (13.1%) have a wrong reason, an unsupported house number, or both.

**Replacement:** choose the template by the classifier's reason, and fill in the `address` that `POST /calls` already receives. Add the account ending when the transcript has one. If the address is missing, leave it out.

**Why not switch today:** agents start the call from this brief, and nobody has ever scored it. My checks cover wording and facts, not whether it helps an agent. They also come from an export that may be tidier than live calls.

**How to settle it:** coaches already listen to live calls each week.

1. For about 200 of those calls, show them the model's brief and the template brief in random order, without saying which is which.
2. For each, ask: is the reason right, are the details right, and is anything important missing?
3. Switch if the template is at least as good on all three.
4. If it loses, keep the model for the brief only. If it loses only on unusual calls, use the model just for low-confidence ones.

## What this does to the bill

| Stage | Model requests a day | Size of each request |
|---|---|---|
| Today | 900 | About 2,000 characters in; the transcript is only about 70 of them |
| After steps 1 and 2 | 900 | Roughly 75–80% less input, and a shorter reply |
| After step 3 | 0, or only low-confidence calls | – |

The input shrinks because the reason and work-order lists make up 1,552 of those characters. If live transcripts are longer than the exported ones, the percentage saving will be smaller. I have no gateway prices, so I can't give a figure in money.

## Suggested order for the six weeks

1. **Ship the work-order lookup.** Track next-day rebookings before and after.
2. **Start the classifier's silent run and the coaches' brief comparison together.** Both need live calls.
3. **Switch the suggested reason**, and cut the prompt down to the brief.
4. **Switch the brief** if the comparison supports it, then turn the model call off.

One related risk while the model remains: `POST /calls` does not handle a failed or malformed model reply. The desktop will not open for that call, and on current Node versions the unhandled error can stop the server, losing the open calls held in memory. Catch the error and show the transcript without a brief.

## What I assumed and did not check

- The agent's wrap-up code is the correct reason.
- The export is in date order and represents live calls. The small number of distinct sentences makes the second point doubtful.
- No source files were changed, and the code above has not been compiled or run.
- I did not call the live model. All model results come from the export.
