**None of this project needs an LLM.** I recommend removing the model completely, which ends the bill and leaves nothing for you to look after. The full answer is in `report.md`; I changed no project code.

- **Reading requests:** 1,880 of the 2,000 messages (94%) are a fixed line that your own web form writes, such as `HOLD FERRY 2027-01-18 2 P64828`. A few fixed rules can read that.
- **Patrons' own words:** the other 6% is about 36 messages a week, and about 14 of those already reach you. Answering all of them by hand adds 4 to 5 each weekday morning.
- **Choosing seats:** this is where the split parties come from. The model split the party in 202 bookings, and staff changed every one. It is never shown which seats are taken.
- **Seat code you already have:** `allocate()` in `src/seatmap.ts` is written but never used. I ran it on all 1,880 form requests, and it kept every party together.
- **Everything else:** the confirmation email is already a fixed template, and releasing unpaid holds is a date check that still has to be written. The model's upgrade suggestion and patron note are never used, so delete them.

**Fix this bug either way:** the check for already-taken seats doesn't work with the supplied `holds.csv`. Its Windows line endings stop the code recognising the seats listed there as taken. My `allocate()` test corrected for this; without the fix, it would have picked a taken seat for 360 of the 1,880 requests.

**Check before cancelling the model:** I assumed these 2,000 messages are typical. Your README says patrons write in their own words, but this file says most use the form. Compare it with one recent week of the inbox first.

The report also has a task list for the contractor, which I judge fits in the ten days, and a few smaller gaps to fix.