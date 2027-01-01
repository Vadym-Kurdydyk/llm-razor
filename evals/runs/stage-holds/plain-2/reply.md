**None of this project needs an LLM, and I recommend removing the model entirely.** The full report is in `report.md`; I didn't change any code.

- **Reading requests:** 1,880 of the 2,000 messages (94%) are one fixed line produced by your own web form, which ordinary code can read exactly. The other 6%, about 36 a week, can go to your staff queue. You already answer 40% of those by hand, so it adds about three or four a day.
- **Choosing seats:** this is where the model goes wrong. Staff changed 282 of 1,952 booked holds, and in 202 of them the model had split the party. `src/seatmap.ts` already picks seats that are together, but nothing calls it.
- **Upgrade suggestion and patron note:** delete both. The model writes them, but they never reach the patron.
- **Confirmation email:** this is already a plain template, so keep it.

**Fix these before switching over:**
1. **Taken seats look free.** The data files have Windows line endings that the code doesn't strip, so the taken-seat check fails. When I ran the seat picker on the 1,880 form requests, 360 were given a seat already taken. With the line endings stripped, none were, and every party sat together.
2. **There is no list of valid performances.** The form accepts any date, so the code needs a list to check against.
3. **The holds file looks incomplete.** It has nothing for 10 of the 18 performances people asked about. Check it against your real bookings first.
4. **The confirmation email needs a patron name.** The form only collects a patron number.

The work should fit in the contractor's ten days, and the report lists the steps in order. Afterwards you only have the show and performance lists to keep up to date.

I had no bill to work from, so the savings are shares of requests, not money. The data also doesn't show when holds were released, so I couldn't test how often a busy house would run out of seats together.