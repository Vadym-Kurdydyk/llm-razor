# Which parts of this project don't need an LLM?

**None of it needs one. I recommend removing the model entirely.**

- **94% of requests come from your own web form.** In `data/messages.csv`, 1,880 of 2,000 messages are one fixed line, such as `HOLD FERRY 2027-01-18 2 P64828`. Ordinary code can read that exactly.
- **Choosing seats is a counting job.** `src/seatmap.ts` already does it and keeps parties together, but nothing calls it.
- **The other 6% are written in the patron's own words.** That is about 36 a week at 600 requests. Send them to your staff queue. You already answer 40% of them by hand, so this adds about 22 a week, or three or four a day.

**Fix one bug first.** The check for seats already taken does not work with the data files as they stand (see "Fix before switching over").

## Part by part

| Part | Today | LLM needed? | Replace with |
|---|---|---|---|
| Reading show, date and party size from form messages | Model | No | An exact pattern match |
| Reading the same from free-written messages | Model | No, at this volume | Staff queue |
| Choosing seats | Model | No | `allocate()` in `src/seatmap.ts` |
| Checking seats are free | Code, but broken | No | The same code, fixed |
| `suggested_upgrade` | Model | No | Delete it: it is saved to a log and nothing in this project uses it |
| `patron_note` | Model | No | Delete it: the confirmation email does not include it |
| Confirmation email | Code template | No | Keep it |
| Releasing unpaid holds | Not in this project | No | A daily date check, if you want it automated |

## Why holds come back wrong

Staff changed 282 of the 1,952 booked holds (14%).

| | Booked | Changed by staff | Of those, party was split up |
|---|---|---|---|
| Form messages | 1,880 | 275 | 196 |
| Free-written messages | 72 | 7 | 6 |
| **Total** | **1,952** | **282** | **202** |

- **The problem is choosing seats, not reading the request.** The model booked the number of seats asked for on all 1,880 form messages. On the 72 free-written ones, its count matched the staff's every time.
- **202 of the 282 broke your house rule.** The seats were in different rows or had a gap. Staff corrected every one, and no final hold is split.
- **The other 80 were all single seats.** The data doesn't say why they were moved. A seat that was already taken is a likely reason.
- **The model chooses blind.** The prompt says the house map is included, but it isn't. Where the taken seats should be listed, the code sends the words "see the holds file for this performance" (`src/hold.ts:42`).

A better prompt or a bigger model could reduce these errors, but could not guarantee adjacent seats. `allocate()` only ever returns neighbouring seats in one row, or nothing.

## Fix before switching over

**1. Taken seats are not recognised.** The CSV files have Windows line endings, and the code does not strip them. It reads seat `C8` as `C8` plus an invisible character, so `C8` looks free. This affects `loadTaken()` in `src/seatmap.ts` and `takenSeats()` in `src/hold.ts`.

I ran the seat picker on all 1,880 form requests, each on its own against the current holds file:

| | Requests given a seat already taken | Requests given free seats together |
|---|---|---|
| Code as it stands | 360 | not counted |
| With line endings stripped | 0 | 1,880 |

Only 824 of those requests are for performances that have any holds on file, so the test is easier than a busy week. The fix is to split lines on `/\r?\n/` wherever a CSV is read. The same bug puts a stray character after the show title in the confirmation email (`mail/confirm.ts:8`). If your live files have different line endings from this copy, the bug may not show there, but the fix is still safe.

**2. There is no list of performances.** `shows.csv` has only show titles, and the form accepts any date. Add a `performances.csv` of valid show and date pairs. Fill the form's date choices from it, and check each request against it.

**3. The holds file looks incomplete.** It covers 8 performances, up to 15 January. The messages include bookings for 10 more, up to 25 January, with nothing on file. Also, the same seat for the same performance often appears in several closed requests. Released holds may explain some of that, but I can't tell from the data. Reconcile the file with your real bookings before code relies on it.

**4. The confirmation needs a patron name, but the form collects only a patron number.** Add a name box to the form, or look the name up from the number. Nothing in this project does either.

## What the new version does

1. Trim the message and match it against `HOLD <show> <date> <1-6> <patron number>`.
2. If it does not match exactly, or the performance is not on the list, put it in the staff queue. Never guess.
3. Load the taken seats and call `allocate()`.
4. If no run of seats is long enough, put it in the staff queue. Never split the party.
5. Save the hold and send the confirmation template. Handle one request at a time, so two requests can't take the same seats.

Then delete `src/llm.ts`, the prompt, the `LANTERN_LLM_KEY` setting and the two unused fields.

In the staff queue, staff should enter only the show, date and party size, and let `allocate()` offer the seats. Free-written messages can also mention a walking stick, the aisle or the middle of the house, which a person should weigh. Of 15 booked requests asking for the aisle, only 5 ended up with a seat at the end of a row. (I assumed the aisles are at the row ends, as the map doesn't say.)

## Should free-written messages keep the model?

I would not. It would cut the bill by roughly 94% instead of all of it, and leave you with a model, a key and a supplier to look after. To shrink the pile instead, put the form link in the inbox's auto-reply.

If the extra three or four a day proves too much, a small set of fixed rules is the next step. The 120 free-written messages here follow only five sentence patterns. Real patrons will vary more, so anything the rules can't read should still go to staff.

## For the contractor

This should fit within the ten days. In order:

1. Fix the line endings. Add tests for adjacent seats, taken seats and a full house.
2. Add the performance list and reconcile the holds file.
3. Add the form reader and connect it to `allocate()`.
4. Connect the staff queue and the confirmation email.
5. Run it beside the current system for a week without booking anything. Check that every proposed hold is the right size, together and free. Don't expect the same seats the staff chose, as several choices can be right.
6. Switch over, then cancel the model account.

After that there is no model to maintain. The upkeep is the performance list and the show list, including the show choices in the form and the form reader.

## What I assumed and could not check

- The 2,000 messages are typical of your mail, and `staff_seat_ids` is the correct final answer.
- Seats with consecutive numbers are physically side by side.
- I had no bill or prices, so the savings are shares of requests, not money.
- I could not replay the season in order, because the data does not record when holds were released. The seat test shows the picker follows the rules. It does not show how often the house will be too full.
- I did not call the model or change any code. This report is the only file I added to the project.
