**Only the notice text needs an LLM.** Everything else can be plain code. The full answer is in `report.md`; I didn't change any project code.

- **Keep the LLM for the notice text.** In the sample, the desk rewrote 8 of 18 template notices but only 2 of 18 LLM ones, and those two only gained the passenger's name. Missing-instruction complaints were 10 with templates and 1 with the LLM.
- **Take the delay from the timetable system, not the model.** The code already loads it. The model's figure was wrong in 3 of 9 incidents, and one of those meant a follow-up was never scheduled.
- **Delete the `reasoning` field.** Nothing reads it, and I estimate it's about a third of the visible output you pay for.
- **Use the old templates as the backup.** Today, one failed LLM call stops the run, and the remaining incidents get no text.

**Dropping the two fields only trims the bill.** At about 750 short calls a month, a large invoice probably has another cause. The first thing to check is repeat runs: the dispatcher keeps no record of what it has sent. When I ran it twice against a local stand-in for the writer, it made every call and sent every text again.

I also found two problems outside the LLM question:
- **Wrong recipients:** bookings are matched by sailing number with no date. In my test, a January notice also went to two passengers from November.
- **Follow-ups never sent:** they are only held in memory, and nothing in this project sends them.

**Check this before switching the delay source:** in four incidents the log gives no delay, yet the model's number exactly matches the recorded one. I assumed the recorded delay is independent of the model and available when the notice goes out, but the files don't prove either.

The report includes the proposed code edit, which I haven't run, and an order of work.