**None of this project needs an LLM.** Your README says patrons write in their own words, but 1,880 of the 2,000 logged requests (94%) are one fixed line written by your own web form. Plain code can read that line exactly.

| Job | Share of requests | Instead of the LLM |
|---|---|---|
| Read form requests | 94% | Exact match on the `HOLD` line |
| Choose the seats | All | The unused `allocate()` function in `src/seatmap.ts` |
| Read free-written requests | 6% | Your morning queue, about 22 more emails a week (estimated) |
| Suggest an upgrade, write a friendly note | All | Nothing: the confirmation email doesn't use them |
| Write the confirmation | All | Already plain code |

- **Why holds come back wrong:** the prompt mentions the house map and the taken seats, but neither is sent, so the LLM is guessing. You changed 282 of 1,952 booked holds (14%), and 202 of those were split parties.
- **What I tested:** I ran `allocate()` on all 1,880 form requests, each on its own. It found seats together every time, while the LLM split 196 of those parties. It fills from row A, lowest number first, so agree the row order you want.
- **Effort:** about 3 to 5 of your ten contractor days (estimated), with no model to look after. There would be no LLM bill. I couldn't put the saving in money because the bill isn't in the project.

**Check before building:** `holds.csv` looks incomplete. Ten of the 18 performances in the log have no rows in it, although you left holds in place for all of them. If that isn't just a partial export or cancelled holds, you may already have double bookings, and the new code would add more.

**Start here:** for *The Wren Letter* on 16 January, compare `holds.csv` with your real list of held and sold seats.

I assumed the log is typical of your mail and that no aisle falls between neighbouring seat numbers. I didn't change any project code. The build plan and the fallback if the queue gets too long are in `report.md`, in the project folder.