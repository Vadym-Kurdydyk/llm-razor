# Which parts of Lantern Holds don't need an LLM?

2027-01-01, quick mode. No code was changed.

## Verdict

**None of it needs an LLM.** In your sample, 1,880 of 2,000 requests (94%, measured) came from your website's form, which always writes the same line: `HOLD WREN 2027-01-16 2 P42368`. Ordinary code reads that exactly. Code can also choose the seats: the function exists in `src/seatmap.ts`, but nothing uses it.

The other 120 (6%) are real letters. Send those to your morning queue, with show, date and number of seats already filled in by code for you to approve.

Do the form requests first. I estimate 3–5 of your ten contractor days in total.

| Your goal | After the form requests move to code | After the letters move too |
|---|---|---|
| Lower "the bill for reading these messages" | About 94% fewer calls (estimated from the sample) | No calls, no bill (the project doesn't state today's) |
| Fewer holds that "come back wrong" | Form parties are always seated together | All parties are, unless you choose otherwise |
| Nothing to "look after" | Still one LLM account | None |

## Fix these first

1. **The "already taken" check is broken.** `data/holds.csv` has Windows line endings, which leave a hidden character after each seat number. Run on your file, the code in `src/seatmap.ts` recognised 1 of 178 taken seats and offered taken seats in 25 of 48 trials. With line endings fixed: 178 of 178, and 0 of 48 (measured). `src/hold.ts` reads the file the same way.
2. **The LLM picks seats blind.** The prompt mentions the house map and taken seats, but `src/hold.ts` sends neither.
3. **No code checks your house rule** that parties sit together.

## How often the LLM is wrong today

Measured against the hold you left in place:

| | Holds booked | Changed by staff | Party split |
|---|---|---|---|
| Form requests | 1,880 | 275 (14.6%) | 196 (10.4%) |
| Letters | 72 | 7 (9.7%) | 6 (8.3%) |

Every changed hold for two or more people was a split party. The other 80 were single seats; the data doesn't say why.

## Jobs

| Job | Verdict | Why |
|---|---|---|
| Read form requests | **Replace** with a fixed pattern | Matched all 1,880; the seat count always agreed with the staff's hold |
| Read letters | **Replace** with simple matching plus your approval | Found a show, date and count in all 120, but they use only five wordings; others go to you unfilled |
| Choose seats | **Replace** with `allocate()`, after fix 1 | No split or taken seats in 48 trials |
| Check the performance exists | **Replace** with a lookup | The form accepts any date; you need a list of performances |
| `suggested_upgrade`, `patron_note` | **Delete** | Saved to `data/booked.jsonl`, but no code here uses them |
| Confirmation email | **Already plain code** | `mail/confirm.ts` is a template. It needs a patron name, but the form sends only a patron number |

## Why letters should go to you

- 71 of the 120 ask for something about seating; 27 mention a mother who uses a stick. The house map doesn't show aisles or steps, so a person should decide.
- **This is a change.** Today 72 of the 120 were booked without waiting for you. At 600 requests a week, your queue would grow from about 14 to about 36 (estimated).
- If that is too many, let code book the two wordings with no seating request (49 of 120). Failing that, keep the LLM for letters only, with code still picking the seats.

## What the contractor should build

1. Strip line endings wherever a CSV is read.
2. Read form lines strictly: known show, listed performance, 1–6 seats. Anything else goes to the queue.
3. Pick seats with `allocate()`, one request at a time. Check they are free and adjacent before saving.
4. If no block fits, queue the request. Never split a party automatically. Today a clash just causes an error.
5. Fill in letters for approval.
6. Keep a switch back to the LLM for the first month.

**Test before switching:** for a week, run new requests through both, booking only from the old code. Require zero split parties, taken seats or misread form lines.

## Assumptions and questions for you

- **Is demand really this high?** *Could change the plan.* Form requests in the sample ask for 223–324 seats per performance, in a 60-seat house. Unless most holds are released, step 4 would flood your queue, and you would need an automatic "sorry, full" reply.
- **Is the sample typical?** *Could change the plan.* It averages 250 requests a week; you said 600. If the rest are mostly letters, your queue grows much more.
- **Two performances in one day?** Your README mentions a matinee, but the form and holds file record no time.
- **Which seats go first?** `allocate()` fills from A1. Tell the contractor your preferred order.

## Main risk

The sample doesn't record which seats were free at the time, so I couldn't replay past bookings. The one-week test has to prove the seat choices.

## Next step

Have the contractor do fix 1 now. It matters even if you keep the LLM.
