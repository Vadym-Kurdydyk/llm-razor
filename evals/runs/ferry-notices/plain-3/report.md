# Which parts of Skerry Line notices don't need an LLM

**Keep the LLM for writing the notice. Take everything else away from it.** The delay figure, the follow-up decision, the passenger's name and the `reasoning` field don't need a model. Don't go back to templates to save money, because they drop the instructions passengers act on.

This mostly buys correct delays and a notice that still goes out when the writer is down. It will not cut the bill much, because there is already only one call per incident. See "The bill" below.

| Part | LLM? | What to do |
|---|---|---|
| Notice wording | **Yes** | Keep one call per incident |
| Delay minutes | No | Use `incident.delayMinutes` from the operations system |
| Cancelled, delayed or diverted | No | Use `incident.status` |
| Whether and when to follow up | No | Keep the existing rule, but feed it the operations delay |
| `reasoning` | No | Delete it; no code reads it |
| Passenger's name | No | Add it in code when sending |
| Checking the notice | No | Compare times and minutes with the log and operations data |
| Notice when the writer fails | No | Send the old template plus one line |
| CSV loading, booking lookup, sending | No | Already plain code |

## Why the wording still needs the LLM

Connections, step-free boarding and animals exist as instructions only in the radio log, in free text and any order. Bookings say that someone has a dog or a bus to catch, but not that the bus will be held or that the ramp has moved.

| In the sample | Templates | LLM |
|---|---|---|
| Notices sent | 18 | 18 |
| Notices with a complaint | 12 | 4 |
| Complaints of a missing instruction | 10 | 1 |
| Rewritten by the desk | 8 | 2 |

- All 8 template rewrites added connection, boarding or animal instructions. Both LLM rewrites only put the passenger's name in front.
- `pickTemplateName` chose a reasonable template for every log. The templates failed because of what they leave out, so better keyword rules would not fix them.
- No incident in the sample is simple enough to skip the LLM. Every log has at least one instruction that the templates drop.
- The sample is small, and the two columns cover different incidents. The gap is still large, and the rewrites show its cause.

## What to move into code

### Delay and status

The model is asked for `delay_min`, but the operations export already has the delay. The model got 3 of 9 wrong:

| Incident | Operations | Model | Effect |
|---|---|---|---|
| L2 | 40 min | 25 min | Under the 30-minute threshold, so no follow-up is scheduled; `wrong_delay` complaint |
| L5 | 50 min | 45 min | Follow-up timed 5 minutes early |
| L7 | cancelled | 20 min | `wrong_delay` complaint, although the text correctly said cancelled |

The logs are often vague ("about half an hour maybe a bit more") or give no figure at all, so a better prompt would not fix this. Give the model the operations status and delay as facts.

**Check first:** is `delay_minutes` already filled in when the notice goes out, or only after the sailing? I assumed it is available, possibly as an estimate. If it arrives later, leave it empty at send time. The code below then gives no figure and schedules no follow-up until one exists.

### Name

The desk added the name by hand to 2 of 18 LLM notices. I read that as a preference, and code can do it for every text. Keep the name off the public board feed. If the desk doesn't want it, drop that one change.

### Checks and fallback

Today, if the writer fails, `writeNotice` throws. That incident gets no text, and the remaining incidents in the run are skipped. With nobody on the desk in the evening, this matters more than the bill.

Code should check the notice, retry once, then send the old template with "Ask pier staff about connections, step-free boarding and animals." A template is a poor normal notice, but it is better than silence.

## The bill

- **Volume is low.** About 25 incidents a day is roughly 750 calls a month in winter, however many passengers are booked.
- **These changes roughly cancel out on cost.** Dropping `reasoning` and `delay_min` shortens the output, perhaps by half. The prompt below is longer than today's. The repo has no prices or token counts, so I can't give a figure.
- **Compare the invoice with about 750 calls a month.** If it shows many more, look for repeat runs: `dispatchCurrentIncidents` keeps no record of what it has sent, so every run pays for and texts every `llm` incident in the file again. Also check that text-message charges aren't being counted as the writer's.
- **If the call count is right and the bill is still too high, try a cheaper model.** Replay the 18 logs in `incidents.csv` and check that every connection, ramp and animal instruction survives.
- **Don't write a separate notice per passenger.** That would multiply the calls.

## The change

It touches two files and adds one. I have not changed any project source files.

**`src/notify.js`** (replace the file)

```js
const WRITER_URL = process.env.NOTICE_WRITER_URL;
const MODEL = "notice-writer";

const PROMPT = `Write one text message for every passenger booked on a Skerry Line ferry sailing that has been disrupted. Passengers use it to decide whether to wait, which pier to go to, whether their animal can board, and whether an onward bus, train or ferry is still worth catching.

The facts below come from the timetable system. Where the skipper's radio log disagrees with them on status or delay, the timetable is right. If a delay is given, state it as "about N minutes". If it is "not known", give no figure.

From the log, include the cause and every instruction a passenger could act on: connections (with times, and whether they will be held), pier changes, step-free boarding, animals, refunds. Leave out anything the log says does not apply, such as "no animals booked". Do not add advice or times that are not in the log or the facts.

Return only the message text.

<facts>
Route: {route}
Scheduled: {scheduled}
Status: {status}
Delay: {delay}
</facts>

<radio_log>
{log}
</radio_log>`;

function delayFact(incident) {
  if (incident.status === "cancelled") return "none, the sailing is cancelled";
  if (incident.delayMinutes === null) return "not known";
  return `${incident.delayMinutes} minutes`;
}

export async function writeNotice(incident) {
  const values = {
    route: incident.route,
    scheduled: incident.scheduled,
    status: incident.status,
    delay: delayFact(incident),
    log: incident.radioLog,
  };
  const response = await fetch(WRITER_URL, {
    method: "POST",
    headers: { "content-type": "application/json" },
    signal: AbortSignal.timeout(20_000),
    body: JSON.stringify({
      model: MODEL,
      max_output_tokens: 700,
      input: PROMPT.replace(/\{(\w+)\}/g, (_, key) => values[key]),
    }),
  });
  if (!response.ok) throw new Error(`notice writer returned ${response.status}`);
  return (await response.json()).output.trim();
}
```

**`src/check.js`** (new)

```js
export function noticeProblems(text, incident) {
  const problems = [];
  if (!text) problems.push("empty");

  const known = `${incident.scheduled} ${incident.radioLog}`;
  for (const time of text.match(/\b\d{1,2}:\d{2}\b/g) ?? []) {
    if (!known.includes(time)) problems.push(`time ${time} is not in the log`);
  }

  const cancelled = incident.status === "cancelled";
  if (cancelled && !/cancel/i.test(text)) problems.push("does not say cancelled");

  const delay = cancelled ? null : incident.delayMinutes;
  for (const [, n] of text.matchAll(/(\d+) minutes/g)) {
    if (Number(n) !== delay && !known.includes(`${n} minutes`)) problems.push(`states ${n} minutes, timetable says ${delay}`);
  }
  return problems;
}

export function withDelay(text, incident) {
  const { status, delayMinutes } = incident;
  if (status === "cancelled" || !delayMinutes || text.includes(`${delayMinutes} minutes`)) return text;
  return `${text} Expected delay: about ${delayMinutes} minutes.`;
}
```

**`src/dispatch.js`** (add the imports and `noticeFor`, and replace `dispatchIncident`)

```js
import { noticeProblems, withDelay } from "./check.js";
import { renderTemplate } from "./legacy.js";

async function noticeFor(incident) {
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const text = await writeNotice(incident);
      const problems = noticeProblems(text, incident);
      if (problems.length === 0) return withDelay(text, incident);
      console.error(incident.id, problems.join("; "));
    } catch (error) {
      console.error(incident.id, error.message);
    }
  }
  const fallback = `${renderTemplate(incident)} Ask pier staff about connections, step-free boarding and animals.`;
  return withDelay(fallback, incident);
}

export async function dispatchIncident(incident) {
  const text = await noticeFor(incident);

  for (const booking of loadBookings(incident.sailing)) {
    await sendSms(booking.phone, `${booking.passengerName}: ${text}`);
  }

  if (incident.status !== "cancelled" && incident.delayMinutes >= 30) {
    scheduleFollowUp(incident.id, incident.delayMinutes);
  }
  return text;
}
```

**What I tested:** I ran this code on the nine LLM-era incidents against a local stand-in for the writer that replayed the notices already sent.

- It added the missing delay to L2 and L5, and scheduled L2's follow-up.
- It sent the fallback when I forced a server error (L4) and a wrong delay (L9).
- The checks raised no false alarms on the nine real notices.

**What I did not test:** the new prompt against the real writer, because I had no access to it. Replay the sample before going live. The checks catch wrong times and figures, not an instruction the model leaves out.

## Bugs to fix in the same pass

1. **Texts can go to the wrong passengers.** `loadBookings` matches on sailing code alone, and the codes repeat. Dispatching L2 (SK-1405, January) also texts the two passengers booked on SK-1405 in November. `bookings.csv` has no date, so the export needs one. The sent notices show only the right two people, so production may already handle this.
2. **Follow-ups are never sent.** They go into an in-memory list that nothing in this repo reads, and it is lost when the process exits.
3. **Repeat runs send again.** Record each incident ID once it is sent, and skip IDs already recorded. This also covers duplicate export rows: T5 appears twice, once with the impossible date `2026-01-00`.
