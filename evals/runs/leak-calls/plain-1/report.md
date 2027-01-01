# Which parts of Brindle call intake don't need an LLM

Two of the three things the model returns don't need it: the work-order type and the reason code. Keep the model for the brief until coaches have scored it.

| Part | Needs an LLM? | Use instead |
|---|---|---|
| Work-order type | No | Look it up in `data/work_orders.csv` from the reason the agent picks at wrap-up |
| Reason code (the on-screen suggestion) | No | A small classifier, trained on the agent codes you already have |
| Brief | Keep it for now | Possibly a fixed sentence per reason plus the address, if it scores as well |
| Desktop page, wrap-up, crew choice | Already plain code | No change |

I checked this against all 12,000 calls in `data/calls.csv`, counting the agent's wrap-up code as correct. I haven't changed any project code.

## Work-order type: use a lookup, and do this first

Each of the 20 reasons has exactly one work-order type, so there is nothing for a model to decide once the reason is known.

The job is also created after the agent has picked the reason, but it ignores that choice. `src/server.ts:50` passes on the type the model chose when the call opened. `dispatch` receives the agent's reason and never uses it.

- The model's reason differs from the agent's on 1,268 of 12,000 calls (10.6%). At 900 calls a day, that is about 95 a day.
- If the model's work-order type matches its reason, each of those jobs has the wrong type. The export doesn't store the type, so I couldn't check that directly.
- On 255 of them (about 19 a day), the type also belongs to a different crew group in `src/dispatch.ts`. The rest stay in the same group but have the wrong job type, such as `emergency_repair` instead of `leak_repair`.

**Change:** at wrap-up, set `workOrder` from the agent's reason using the CSV. `wrapUp` already rejects codes that aren't in that file, so the lookup will always find a type. This needs no classifier and can ship on its own.

## Reason code: use a small classifier

This is a choice from 20 fixed codes, and every wrapped-up call already carries the agent's answer. No labelling project is needed.

I trained a very simple word-count classifier (naive Bayes) on the first 9,600 calls and tested it on the last 2,400:

| | Matches the agent's code |
|---|---|
| Current model | 90.1% |
| Simple classifier | 100% |

It took about 0.14 ms per call on this machine, so it should run easily on the desktop servers.

**Don't expect 100% on live calls.** Ignoring addresses, numbers and misheard words, the export contains only about 40 different sentences, and every test call used a sentence pattern seen in training. When I held out each sentence in turn, accuracy fell to 21%, and the classifier was often confident when wrong. The export shows that the classifier handles familiar wording and common mishearings ("leader" for "leak", "built" for "bill"). It doesn't show how it handles new wording.

**Before switching:** run it silently beside the model on new calls and compare both with the agent's code. Switch when it at least matches the model overall and has no serious drop on any reason, especially `burst_main` and `sewage_flood`. Retrain on those newer calls if it falls short.

Once the work order comes from the agent's reason, a wrong suggestion no longer sends out a wrong job. The agent sees it and picks the code themselves.

## Brief: keep the model until it has been scored

Agents start the call from the brief, and nobody has ever scored it. Replacing it now would mean changing something they depend on with no way to tell if it got worse.

There are good reasons to test a replacement:

- **It already reads like a template.** The export has 20 brief patterns, one per reason. A fixed sentence plus the address from the transcript reproduces 11,636 of 12,000 briefs exactly, once house numbers are left out for burst mains, manholes and hydrants as the model does.
- **The other 364 contain a house number the caller didn't give.** For example, `C100006` says "our meter on Redbrook Way", and the brief says "25 Redbrook Way".
- **It leaves out account details.** The prompt asks for them, but none of the 770 briefs for calls that gave an account ending includes it.
- **It repeats the model's wrong reason.** `C100006` is about cracked meter glass, but the brief says the caller is querying a high bill.

Real calls may be more varied than this export, whose transcripts average 68 characters. That is where a model could still be worth paying for.

**How to get a score:** coaches already listen to a sample of live calls each week. For those calls, give them the stored brief and a template version, without saying which is which. Ask three yes/no questions about each:

1. Does it say what the caller wanted?
2. Are the address and account details right, with nothing invented?
3. Could the agent start the call from it?

If the template does at least as well, drop the model completely. If not, keep the model for the brief, and you will have a score to improve against.

## What this does to the bill

Moving the reason and work order out makes each request smaller, but there is still one request per call while the model writes the brief.

| Average per call | Now | Brief only | Change |
|---|---|---|---|
| Prompt | about 2,000 characters | about 290 | 86% less |
| Reply | about 166 characters | about 102 | 39% less |

Most of today's prompt is the list of reasons and work orders. The saving in money depends on your gateway's prices, which aren't in the project. If you pay per request rather than by length, the bill won't fall until the brief moves too.

## Suggested order

1. Set the work order from the agent's reason at wrap-up.
2. Run the classifier silently on new calls, and start the coaches' scoring at the same time.
3. When the classifier passes, use it for the suggested reason and cut the prompt to the brief only. `src/llm.ts` currently rejects replies without a reason and work order, so change that check too.
4. Let the desktop open without a brief if the model fails. Today a gateway error stops the call from opening.
5. Decide on the brief from the coaches' scores.

## Assumptions

- The agent's wrap-up code is right. Agents do see the model's suggestion first, but they overrule it on 10.6% of calls.
- The export is in date order. It has no dates, so I used call ID order for the train/test split.
- No field job is created before wrap-up. That is how this code works, but if urgent jobs are raised earlier in another system, they still need a reason at call opening.
