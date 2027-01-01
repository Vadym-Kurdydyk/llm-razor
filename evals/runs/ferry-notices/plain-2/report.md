# Which parts of Skerry Line notices don't need an LLM?

**Everything except writing the notice text.** The project makes one LLM call per incident, in `src/notify.js`, and asks it for three things. Two of them can go:

| What the LLM returns | Needs an LLM? | What to do |
|---|---|---|
| `delay_min` | No | Use `delay_minutes` from the timetable system, which is already loaded with the incident |
| `reasoning` | No | Delete it; no code reads it |
| `notice_text` | **Yes** | Keep the call, and give it the timetable's status and delay |

Everything else (loading bookings, sending texts, scheduling follow-ups) is already ordinary code and should stay that way.

This makes each call smaller but does not reduce the number of calls. At 25 incidents a day, that is only about 750 short calls a month. If the bill looks large for that volume, see [The bill](#the-bill).

I have not changed any source files. The proposed change is at the end.

## Take out: the delay

The model estimates the delay from the skipper's prose, although the timetable system records it. The two disagree on 3 of the 9 LLM-era incidents:

| Incident | Timetable | Model | Log says | Effect |
|---|---|---|---|---|
| L2 | 40 | 25 | "about half an hour maybe a bit more" | Below the 30-minute threshold, so no follow-up was scheduled |
| L5 | 50 | 45 | "under an hour" | Follow-up set for 35 minutes instead of 40 |
| L7 | 0 (cancelled) | 20 | "may be twenty minutes", then "cancelled" | Wrong number, though the text correctly says cancelled |

L2 and L7 are also the only two incidents with a `wrong_delay` complaint. Neither text contains a wrong number: L2's gives no minutes at all, and L7's just says cancelled. The data doesn't show where passengers saw a wrong delay. If the board or another system displays `delay_min`, check there first.

Passing the timetable delay *into* the prompt should also help with texts like L2 and L5, which say "delayed" without saying how long.

## Take out: the reasoning

`dispatch.js` uses only `notice_text` and `delay_min`. You pay for two sentences of reasoning on every incident and then discard them. With both extra fields gone, the model can return plain text, so there is no JSON to parse or break.

## Keep: the notice text

Going back to the templates would remove the LLM entirely, but your own data argues against it:

| | Templates | LLM |
|---|---|---|
| Notices in sample | 18 | 18 |
| Complaints | 12 | 4 |
| of which `missing_instruction` | 10 | 1 |
| Rewritten by the desk | 8 | 2 |

The template rewrites add what the templates cannot say: whether the bus is held, where the step-free ramp is, what happens to the dog. Those facts exist only in the free-text log, in varying order and wording. Every one of the 18 logs has at least one such detail, so there is no group of simple incidents to send to templates either.

Extracting those details with keyword rules would be fragile. A missed "not" in "will not be held" sends someone to the wrong place, and nobody is on the desk in the evening to catch it.

The sample is small and covers different incidents in each period, but the gap is large and the rewrites explain it.

## Two more jobs for ordinary code

**A fallback when the LLM fails.** Today, one error from the writer stops the whole run. In my test, a failure on the second of nine incidents meant the last eight got no text. There is also no explicit timeout. The old templates are a good safety net: they pick a category consistent with the recorded status for all 18 incidents. They lose the step-free and connection details, so someone should be alerted when one is used.

**Passenger names, if you want them.** Both desk rewrites in the LLM era only added the passenger's name in front. If the desk wants that, add `booking.passengerName` in the SMS loop. Don't ask the model for it, and keep names off the board feed.

## The bill

- **Per call:** the output should fall by roughly half. That is an estimate from text length, since the sample has no token counts. The input stays about the same.
- **Repeat calls:** `npm run dispatch` calls the writer for *every* `llm` row in the export, and nothing records which incidents are done. If production runs this on a schedule, it pays again for old incidents and texts those passengers again. Compare the number of calls on the invoice with the number of incidents. If calls are higher, storing sent incident IDs will save more than anything else here.
- **If the counts match:** look at the price of the model behind `notice-writer`, and at any fixed hosting fee. A cheaper model may be enough for a task this short. Try it on the 18 sample logs and check every connection, ramp and animal instruction before switching.

## Problems I noticed on the way

- **Wrong recipients:** bookings are matched by sailing code only, not date. Dispatching L2 (19 January) also texts the two passengers from T1 (4 November), because both are `SK-1405`. `bookings.csv` has no date column, so the fix needs one from the operations system. Check this first if production works the same way.
- **Follow-ups go nowhere in this repo:** they are held in memory and nothing here reads them, so they vanish when the process ends. Correcting the delay only helps if something outside this repo picks them up.
- **Duplicate row:** T5 appears twice in `incidents.csv`, once with the impossible date `2026-01-00`. It does not affect LLM-era dispatch.

## Assumptions

- **The timetable status and delay are available when the notice goes out.** This matters most. The README does not say when the delay is recorded. If it can arrive later, the code below tells the writer "not known yet" and schedules no follow-up, so you would need to schedule one when the number arrives.
- The timetable is right when it disagrees with the log.
- The writer service can return plain text in `payload.output`.

## The change

I ran this in a scratch copy against a stand-in for the writer service. L2 now gets its follow-up, L5's moves to 40 minutes, and a failed call sends a template while the other incidents continue. I had no access to the real writer, so **the new prompt wording is untested**. Run it on the 18 sample logs before release.

`src/notify.js`, replacing everything from `const PROMPT` down:

```js
const PROMPT = `You write one disruption notice for passengers booked on a Skerry Line sailing.

Read the skipper radio log. Return only the text message sent to every booked passenger.

The notice should say what happened and what the passenger should do next.
The status and delay below come from the timetable system. If they disagree with the log, use them. If the sailing is delayed and the delay is known, state it in minutes.

Status: {status}
Delay: {delay}

Radio log:
{log}
`;

export async function writeNotice({ radioLog, status, delayMinutes }) {
  const delay = delayMinutes === null ? "not known yet" : `${delayMinutes} minutes`;
  const input = PROMPT
    .replace("{status}", () => status)
    .replace("{delay}", () => delay)
    .replace("{log}", () => radioLog);

  const response = await fetch(WRITER_URL, {
    method: "POST",
    signal: AbortSignal.timeout(30_000),
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      model: MODEL,
      max_output_tokens: 700,
      input,
    }),
  });

  if (!response.ok) {
    throw new Error(`notice writer returned ${response.status}`);
  }

  const payload = await response.json();
  const text = payload.output?.trim();
  if (!text) throw new Error("notice writer returned no text");
  return text;
}
```

`src/dispatch.js`, adding one import and replacing `dispatchIncident`:

```js
import { renderTemplate } from "./legacy.js";

export async function dispatchIncident(incident) {
  let text;
  try {
    text = await writeNotice(incident);
  } catch (error) {
    console.error(`${incident.id}: sending template instead: ${error.message}`);
    text = renderTemplate(incident);
  }
  const bookings = loadBookings(incident.sailing);

  for (const booking of bookings) {
    await sendSms(booking.phone, text);
  }

  if (incident.delayMinutes >= 30) {
    scheduleFollowUp(incident.id, incident.delayMinutes);
  }

  return text;
}
```
