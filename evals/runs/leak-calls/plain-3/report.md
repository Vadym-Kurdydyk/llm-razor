# Which parts of Brindle call intake don't need an LLM?

**The work-order type and the reason code don't need one. The brief might not either, but nobody has ever checked its quality, so keep the model there until you have.**

One model request per call currently returns all three fields (`src/intake.ts`).

| Part | Needs an LLM? | Use instead | When |
|---|---|---|---|
| Work-order type | No | Look up the agent's reason code in `work_orders.csv` | Now |
| Reason code | No | Small classifier on the desktop machines, trained on past `agent_reason` values | After a trial on live calls |
| Brief | Not proven | Possibly 20 fixed sentences plus the address | Only after a side-by-side check |
| Crew choice, desktop page, wrap-up, export | Already don't use one | No change | – |

**The bill:** the first change improves job accuracy but saves almost nothing. While the brief uses the model, you still make about 900 requests a day. Moving the reason code makes each request smaller. Only replacing the brief removes the requests.

## 1. Work-order type: use a lookup, and fix this first

Each of the 20 reason codes has exactly one work-order type, so there is nothing for a model to decide.

The job is created at wrap-up, after the agent has chosen the reason. `src/server.ts` passes that reason to `dispatch()`, but `dispatch()` ignores it and uses the model's earlier work-order type.

In the 12,000 exported calls, the model and the agent chose different reasons on 1,268 (10.6%):

| If the job follows the model's reason | Calls in export | Per day at 900 calls |
|---|---|---|
| Wrong work-order type | 1,268 (10.6%) | about 95 |
| Also a different crew, using the map in `dispatch.ts` | 255 (2.1%) | about 19 |

The most common mix-up is a supply-pipe leak treated as a burst main (196 calls). Both go to the mains crew, but the burst is booked as an emergency repair.

**Change:** in the wrap-up handler, set the work order from the agent's reason:

```ts
workOrder: workOrderFor(wrapped.agentReason), // lookup in work_orders.csv
```

Save the same value on the call record, and remove `work_order` from the prompt and from the reply check in `src/llm.ts`. This needs no training or trial, and no extra work from agents.

## 2. Reason code: use a small classifier

This is a choice from a fixed list of 20, and agents already label every call at wrap-up. You have 12,000 labelled examples, so no labelling project is needed.

After the first change, the early reason only fills the "Suggested reason" line and no longer affects jobs. That makes it a low-risk place to switch.

I trained a basic word-count classifier to test the idea:

| Test | Classifier | Current model |
|---|---|---|
| Trained on the first 9,000 calls, tested on the last 3,000 | 100% | 90.1% |
| Tested on wordings left out of training | 7.4% | 89.4% |

**Do not read the 100% as expected live accuracy.** The export contains only 40 distinct sentences once addresses, numbers and speech-to-text errors are set aside, about two per reason. The classifier had seen them all. With a wording it had not seen, it was usually wrong, and often confidently so. Real callers will vary more than this, so the export cannot show how well a classifier will do live.

**Before switching:**

1. Collect full, unedited transcripts and their `agent_reason` from live calls, and train on those. At 900 calls a day, two weeks gives about 12,600.
2. Run the classifier silently beside the model on later calls that it was not trained on.
3. Switch if it agrees with agents at least as often as the model does on those calls. Check each code separately, especially `burst_main` and `sewage_flood`.

If the trial fails, you could drop the suggestion altogether, since agents choose the code themselves. Ask them first whether they use it.

## 3. Brief: keep the model until someone checks it

Agents start the call from the brief, so a worse one would affect every call. Coaches don't score it, so there is no measure of whether today's brief is good or whether a replacement would be worse.

The export does suggest the model adds little here:

- **All 12,000 briefs are one of 20 fixed sentences**, one for each reason the model returned, with the address filled in.
- **A template rebuilt 11,636 of them (97%) exactly**, using only the model's reason and the transcript.
- **The other 364 contain a house number that is not in the transcript.** The prompt contains only the transcript, so the model appears to have made these up. Example: "our meter on Redbrook Way looks damaged" became "The caller at 25 Redbrook Way…" (C100006).
- **When the reason is wrong, so is the brief.** That affects the same 1,268 calls. In C100006, a cracked meter was presented to the agent as a high bill.
- **Account details are dropped.** 770 callers gave the last digits of their account. No brief includes them, although the prompt asks for account details.

This is not enough to remove the model. The exported calls are single sentences averaging 68 characters. On longer calls, the model may pick out details that a template would miss.

**How to decide:**

1. Take about 200 live calls, including long ones and some from every reason code.
2. For each, show a coach the model's brief and a template brief in random order, without saying which is which.
3. Ask three things: is the reason for calling right, are the address and account details right, and which would you rather start the call with?
4. Use the template if it is no worse on the first two and coaches don't clearly prefer the model's brief.

Build the template brief from the classifier's reason, so do this after step 2. Take the address from the `address` field that `/calls` already receives. If the field is empty, leave the address out.

If the model wins, keep it for the brief only. The two code lists make up roughly three quarters of today's prompt text, and both can go.

## Order of work

1. Switch jobs to the lookup.
2. Start saving live transcripts, then trial the classifier silently.
3. Run the brief comparison with the coaches.
4. Remove the model request if the template passes. Otherwise, keep a shorter brief-only request.

## What I assumed and could not check

- **The agent's wrap-up code is correct.** All accuracy figures depend on this. Agents see the model's suggestion, which could sway them, although they overrode it 1,268 times.
- **The model's work-order type matched its reason.** The export doesn't include the type it returned, so the wrong-job figures are estimates.
- **The export may be simplified or cleaned up.** Its wording is unusually repetitive. If live calls look different, sections 2 and 3 need the live trials even more. Section 1 still holds.
- **I can't give a saving in money.** The project has no model prices, token counts or bills.

I read all the source and analysed the full export. I did not run the service, call the model or change any code.
