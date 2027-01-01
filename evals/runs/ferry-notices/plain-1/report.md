# Which parts of Skerry Line notices don't need an LLM?

**Keep the LLM for one job: turning the radio log into the notice text.** The other two things you ask it for, `delay_min` and `reasoning`, should go. Everything else in the project is already plain code and should stay that way.

| Part | LLM? | What to do |
|---|---|---|
| Notice text (`notice_text`) | **Yes** | Keep one call per incident |
| Delay in minutes (`delay_min`) | No | Use the timetable system's `delay_minutes`, already loaded as `incident.delayMinutes` |
| `reasoning` | No | Delete it; nothing reads it |
| Whether and when to follow up | No | Already code; feed it the recorded delay |
| Finding bookings, sending texts | No | Already code |
| Backup when the writer fails | No | Use the old templates; today there is no backup |
| Passenger's name at the start | No | If you want it, add it in code |

I changed no code. The proposed edit is below.

## Take the delay from the timetable system

The model's delay differs from the recorded one in 3 of the 9 LLM-era incidents:

| Incident | Recorded | Model | Effect in `dispatch.js` |
|---|---|---|---|
| L2 | 40 | 25 | Below the 30-minute threshold, so no follow-up is scheduled |
| L5 | 50 | 45 | Follow-up set for 35 minutes instead of 40 |
| L7 | 0 (cancelled) | 20 | No effect at the 30-minute threshold, but the value is wrong |

The logs explain why. L2 says "about half an hour maybe a bit more", L5 says "under an hour", and L7 gives an estimate and then cancels. The only two `wrong_delay` complaints are on L2 and L7. Neither notice text states a delay, so the files don't show exactly what those passengers saw.

Also give the recorded status and delay to the writer as facts, so that any number in the text matches the timetable.

## Delete `reasoning`

`dispatch.js` uses only `notice_text` and `delay_min`. The model writes `reasoning` after the notice, so it cannot be improving the wording. I estimate it is around a third of the visible output.

## Why the notice text should stay with the LLM

Going back to templates would remove the whole bill, but the sample argues against it:

| Sample notices | Template era | LLM era |
|---|---|---|
| Sent | 18 | 18 |
| Rewritten by the desk | 8 | 2 |
| `missing_instruction` complaints | 10 | 1 |

- **Template rewrites added real content:** held buses, missed trains, ramp locations, animals. Both LLM-era rewrites only put the passenger's name in front.
- **Every log in the sample has at least one specific the templates cannot carry.** I found no group of incidents that could safely skip the LLM.
- **Booking fields don't fill the gap.** They show who needs a ramp or has a connection, but only the log says which berth, or whether the bus will wait.
- **The alternatives don't fit.** There is no form, no copywriter and no evening desk.

This is a small sample from different months, so treat the counts as strong direction, not precise rates.

## Proposed edit

In `src/notify.js`, change the signature to `writeNotice(incident)`, and have the prompt ask only for the text:

```js
const PROMPT = `You write one disruption notice for passengers booked on a Skerry Line sailing.

Read the skipper radio log. Return a JSON object with:
- notice_text: the text message sent to every booked passenger

The notice should say what happened and what the passenger should do next.
The recorded status and delay are correct. If the log disagrees, use the recorded values.

Recorded status: {status}
Recorded delay: {delay}

Radio log:
{log}
`;

// inside writeNotice(incident)
const delay = incident.delayMinutes === null ? "not known" : `${incident.delayMinutes} minutes`;
const input = PROMPT
  .replace("{status}", () => incident.status)
  .replace("{delay}", () => delay)
  .replace("{log}", () => incident.radioLog);
```

In `src/dispatch.js`:

```js
import { renderTemplate } from "./legacy.js";

let text;
try {
  text = (await writeNotice(incident)).notice_text;
  if (!text) throw new Error("empty notice");
} catch (err) {
  console.error(`writer failed for ${incident.id}: ${err.message}`);
  text = renderTemplate(incident);
}

// ...send `text` to each booking and return it, then:
if (incident.status !== "cancelled" && incident.delayMinutes >= 30) {
  scheduleFollowUp(incident.id, incident.delayMinutes);
}
```

Also add a timeout to the `fetch`, such as `signal: AbortSignal.timeout(20_000)`, so a hung writer reaches the backup. The backup is less helpful than a written notice, but today one failed call stops the run and the remaining incidents get no text.

Before release, run the 9 LLM-era logs through the new prompt. Check that each ramp, connection and animal instruction survives, and that L2, L5 and L7 agree with the timetable.

## What this does to the bill

**Dropping these two fields trims the bill; it does not transform it.** At 25 incidents a day there are about 750 calls a month. From text lengths, I estimate 200 input and 130 output tokens per call, or roughly 0.15M input and 0.1M output tokens a month. Multiply by your provider's rates. If the invoice is much higher, the cause is probably one of these:

1. **Repeat runs.** `dispatchCurrentIncidents()` processes every `llm` row and keeps no record of what was sent. Against a local stub, one run made 9 calls and a second run made the same 9 again, re-sending every text. If production runs this on a growing export, this could be the largest cost. Record sent incident IDs and skip them.
2. **Duplicate rows.** T5 appears twice in `incidents.csv`, once with the impossible date `2026-01-00`. A duplicate in the current era would mean two calls and two sets of texts. The same sent-ID check fixes this.
3. **Hidden charges.** Check the invoice for a minimum fee or hidden reasoning tokens.

## Other problems I found, not about the LLM

- **Texts can go to the wrong passengers.** Bookings are matched by sailing number with no date. In the stub run, the January SK-1405 notice (L2) also went to the two passengers booked on the November sailing (T1). If the live bookings data covers more than one day, add a date and match on it.
- **Follow-ups are never sent by this code.** They go into an in-memory list that nothing here reads, and it is lost when the process exits. Correcting the delay only helps passengers if something outside this repo sends them.

## Assumptions to check

- **The recorded delay is available when the notice goes out.** The code already loads it with the incident, but the export could contain values filled in later. If it arrives late, send the notice without a number and schedule the follow-up when it lands. Don't go back to the model's guess.
- **The recorded delay is independent of the model.** In L1, L4, L8 and L9 the log gives no delay, yet the model's number exactly matches the recorded one. The code shown sends only the log, so either production sends more than this or the recorded value was influenced by the model. Check this first, because the delay recommendation relies on it.

## Order of work

1. Confirm the two assumptions, and check whether production repeats runs.
2. Add the sent-ID check and the booking date match.
3. Switch the delay source, drop `reasoning`, and add the template backup.
4. Test on the 9 logs, then release.
