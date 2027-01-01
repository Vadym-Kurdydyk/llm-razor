# Which parts of Lantern holds don't need an LLM?

**None of it needs one.** Ordinary code can handle 94% of your requests from start to finish. The other 6% are few enough for you and your assistant to answer by hand, and you already answer some of them that way. I recommend removing the model completely, which ends the bill and leaves nothing to look after.

I changed no project code. This report is the only file I added.

## What the 2,000 messages show

| | Your web form's fixed line | Patron's own words |
|---|---|---|
| Example | `HOLD FERRY 2027-01-18 2 P64828` | "Hi, 2 tickets for The Wren Letter please, 16 January…" |
| Messages | 1,880 (94%) | 120 (6%) |
| At 600 a week | about 564 | about 36 |
| Booked by the model | 1,880 | 72 |
| Set aside for you | 0 | 48 |
| Bookings staff later changed | 275 | 7 |
| Of those, the model had split the party | 196 | 6 |

- **Most messages aren't really free text.** `site/hold.html` writes the `HOLD` line itself, always in the same order. You are paying a model to read back what your own form wrote.
- **The mistakes are in choosing seats.** The model booked the right number of seats every time, but it split the party in 202 bookings. Staff changed all 202, and every hold they left in place kept the party together.
- **The other 80 changes were all single seats.** The file doesn't say why staff moved them. Eleven of the 79 from the form were in seats that `holds.csv` now lists as taken.

## Part by part

| Part | Needs an LLM? | What to do |
|---|---|---|
| Reading form requests | No | Split the `HOLD` line into show, date, number of seats and patron number |
| Reading patrons' own words | No, at this volume | Send all of them to the staff queue |
| Choosing seats | No, and it causes most of the errors | Use `allocate()` in `src/seatmap.ts`, which is already written but never used |
| Checking seats are free | No | Already ordinary code, but it has a bug (below) |
| Suggested upgrade and patron note | Not needed at all | Delete both. They are saved to a file, and the confirmation email never uses them |
| Confirmation email | No | `mail/confirm.ts` is already a fixed template |
| Releasing unpaid holds | No | A daily date check. It isn't in this code yet |

### Choosing seats

The house rule is exact: same row, side by side, no gaps. Code can guarantee that, while a model can only be asked for it. The present prompt says only "keep the party together when you can". It also says the house map is included when it isn't, and where the taken seats should be listed it says "see the holds file". So the model picks seats without seeing the house.

I ran the existing `allocate()` on all 1,880 form requests, each against the current holds with the bug below corrected. Every party got the right number of free seats, side by side. I also filled each house one request after another until it was full. It never split a party. When no suitable run of seats was left, it returned nothing, and those requests should go to you.

It takes the first run of seats that fits, starting from row A on the left. If you prefer to fill from the middle, that is a small fixed rule to add.

### Patrons' own words

This is the only place a model could reasonably help, and I would still leave it out:

- It is about 36 messages a week, and about 14 of those already reach you. The change adds about 22 a week, or 4 to 5 each weekday morning.
- In exchange, you should lose most of the roughly 60 split-party corrections a week.
- Many of these messages need a person anyway. For example, 27 of the 120 mention a mother who uses a stick, and others ask for the aisle or the middle. The house map doesn't record which seats suit them.

If the queue ever becomes too much, first reply with a link to the form. If you do bring a model back, let it only draft the show, date and party size for you to approve. It should never choose seats.

## Fix these whatever you decide

1. **The "already taken" check misses seats.** The supplied `holds.csv` has Windows line endings, so the code reads `C8` with an invisible character attached and doesn't recognise it as taken. Both `src/hold.ts` and `src/seatmap.ts` do this. With the bug left in, `allocate()` would have picked a taken seat for 360 of the 1,880 form requests. The fix is to trim each line when it is read. If your live file has different line endings from this copy, it may not be affected, but trim anyway.
2. **`shows.csv` has the same problem.** The invisible character ends up in the show title in the confirmation subject and body.
3. **The form accepts any date.** Nothing checks that the show plays that day. Add a list of performances and have the form offer only those.
4. **The confirmation needs a patron name, but the form only collects a patron number.** Look the name up, or add it to the form.
5. **`holds.csv` doesn't record who holds a seat or whether they paid.** Automatic release needs both.

I also found no code for the staff queue, and nothing in this folder calls the booking or confirmation functions. That may live elsewhere, so the contractor should ask to see it.

## What to ask the contractor for

1. Fix the line-ending bug and add the performance list.
2. Read the `HOLD` line with fixed rules. If the line is missing or altered, or the performance doesn't exist, send the message to the staff queue.
3. Choose seats with `allocate()`, handling one request at a time so two patrons can't get the same seats.
4. If no run of seats fits, send the request to the staff queue. Never split a party automatically.
5. Give staff a simple screen: type the show, date and party size, see seats that fit, and confirm. It should refuse a split party too.
6. Delete `src/llm.ts`, the prompt and the two unused fields, then cancel the model account and its key.
7. Record the patron and payment status, then add the daily release.

In my judgement this fits in ten days. If time runs short, drop item 7 first. Before going live, run the new code beside the old for a few mornings and compare the bookings.

## Assumptions and limits

- I assumed these 2,000 messages are typical of your 600 a week. Your README says patrons write in their own words, but this file says most use the form. Check one recent week of the inbox before cancelling the model. If far more than 6% are free text, the staff queue needs a rethink.
- I treated `staff_seat_ids` as the correct answer.
- The file doesn't record which show and date the model understood, so I couldn't check those.
- `holds.csv` is today's picture, not the house as it stood when each request arrived. My seat test shows the rule holds, but it doesn't replay history.
- There is no billing data here, so I can't say how much you will save in money.
