# Which parts of this project don't need an LLM?

**None of it needs one. I recommend removing the model completely.**

- **Most requests are already structured.** 1,880 of your 2,000 sample messages (94%) are the fixed line your own web form writes, such as `HOLD FERRY 2027-01-18 2 P64828`. Ordinary code can read that exactly.
- **Choosing seats is a rule, and the code for it already exists.** `allocate()` in `src/seatmap.ts` finds free seats side by side in one row. Nothing calls it today.
- **The other 6% should go to you and your assistant.** That is about 36 messages a week at 600 requests. You already answer about 14 of those by hand.

This removes the model bill and leaves no model to look after. It also removes the cause of the split parties.

## Part by part

| Part | Today | Needs an LLM? | Use instead |
|---|---|---|---|
| Reading web form requests (94%) | Model | No | Match the fixed `HOLD` line |
| Reading requests in the patron's own words (6%) | Model, with 40% set aside for staff | No, at this volume | Your morning inbox |
| Choosing the seats | Model | No, and it does this badly | `allocate()` |
| Checking that seats are free | Code, after the model has answered | No | `loadTaken()`, before choosing |
| `suggested_upgrade` and `patron_note` | Model | No | Delete; they are saved to a log, but nothing in this folder uses them |
| Confirmation email (`mail/confirm.ts`) | Fixed template | No | Keep it |
| Web form (`site/hold.html`) | Plain page | No | Keep it, with the date change below |
| Releasing unpaid holds | Not in this folder | No | A daily date check, if you want it automated |

## What the 2,000 messages show

The README says patrons write in their own words. In this sample, few do.

| | Web form | Own words | All |
|---|---:|---:|---:|
| Messages | 1,880 | 120 | 2,000 |
| Set aside for staff | 0 | 48 | 48 |
| Booked by the model | 1,880 | 72 | 1,952 |
| Seats later changed | 275 | 7 | 282 |
| Model had split the party | 196 | 6 | 202 |

- **About 1 booking in 7 was changed** (282 of 1,952), or roughly 85 a week at 600 requests. 275 of the 282 were web form requests, where there was nothing to interpret.
- **The model split 202 parties.** Every hold you left in place was together, in one row.
- **The model always booked the right number of seats.** The trouble is which seats it picks.
- **The other 80 changes kept the party together.** 79 of them were single seats from the web form. The data does not say why they were changed.

### Why the model picks badly

It is choosing blind. The prompt in `src/hold.ts` says the house map is in the request, but it is not. Where the taken seats should be listed, the code sends the words "see the holds file for this performance". The prompt also says to keep the party together "when you can", while your house rule has no exceptions.

Fixing the prompt might help, but you would still be paying for a guess at something code can guarantee.

## What to build

1. **Read the form line.** If the message matches the fixed format exactly, take the show, date, seat count and patron number from it.
2. **Check the performance exists.** `shows.csv` has no dates, so add a short list of show codes and dates.
3. **Choose the seats** with `loadTaken()` and `allocate()`, then save the hold.
4. **If there is no block big enough, book nothing** and send the request to staff. Never split the party.
5. **Send everything else to staff.** This covers patrons' own words, edited form lines and unknown dates.
6. **Delete** `src/llm.ts`, the prompt, the two unused fields and the `LANTERN_LLM_KEY` secret.

The core is small:

```ts
const FORM = /^HOLD (WREN|ORCH|FERRY|LAMP) (\d{4}-\d{2}-\d{2}) ([1-6]) (P\d+)$/;

const m = FORM.exec(rawText.trim());
if (!m) return sendToStaff(rawText);
const [, show, date, count, patron] = m;
if (!performanceExists(show, date)) return sendToStaff(rawText);
const seats = allocate(loadSeats(), loadTaken(show, date), Number(count));
if (!seats) return sendToStaff(rawText);
return saveHold(show, date, seats, patron);
```

`sendToStaff`, `performanceExists` and `saveHold` still have to be written. This is a modest job for a contractor and should fit comfortably within your ten days.

### Why staff should take the patrons' own words

- It adds about 22 messages a week to your queue, or three to four a day. Against that, about 85 bookings a week are being changed now.
- Many of these messages include something a person should weigh: a mother who uses a stick, an aisle seat, seats near the middle. `allocate()` ignores all of that.
- Staff can still let `allocate()` choose the seats once they have the show, date and number.

The 120 messages follow only five wordings, so a few more patterns could read them too. I would not start there: a new wording could be misread, and the special requests would be lost. Putting the form link in the inbox's auto-reply should shrink this group instead.

## What I tested

I ran the existing `allocate()` without changing your project:

- The pattern read all 1,880 form messages. For each one, taken separately against the current `holds.csv`, `allocate()` found the right number of free seats together.
- I also filled the 18 houses with random parties of 1 to 6, for 54,000 attempts. It never split a party or reused a taken seat, and it never said "no room" when a block existed.

I did not run the live model or send any email.

## Things to settle during the work

- **Seat preference.** `allocate()` fills from A1, left to right. If you would rather fill the middle first, or keep some seats back, give the contractor that order. It is still a fixed rule.
- **The message history cannot be replayed as a seating plan.** Each performance has 230 to 332 seats held across the sample, in a 60-seat house, and most seats appear in several holds. Releases may explain some of it. Check that the same seat is not being held twice.
- **Releases need more data.** `holds.csv` does not record who holds a seat, when it was held or whether it is paid. Add those before automating releases.
- **The confirmation needs a name.** `confirm.ts` expects `patron_name`, but the form sends only a patron number. Look the name up, or add a name field to the form.
- **The form accepts any date.** Offer a list of real performances instead.
- **Two requests at once could take the same seat.** Process the inbox one message at a time.
- **Email signatures.** None of the sample messages has one. If real ones do, match the `HOLD` line alone and ignore the lines below it.

## Assumptions

- The 2,000 messages are typical of normal weeks. Weekly figures are scaled to 600 requests.
- A difference between `llm_seat_ids` and `staff_seat_ids` means the booking was changed. It may not always have been the model's mistake.
- The code that reads the inbox and sends mail is not in this folder, so I could not check it.

**When to reconsider:** if messages in patrons' own words grow beyond what the two of you can answer in a morning. Even then, a model should only read the show, date and number of seats. It should never choose the seats.
