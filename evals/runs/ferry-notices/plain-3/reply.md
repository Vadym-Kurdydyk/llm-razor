Only the wording of the notice needs an LLM; everything else can be plain code. The full answer is in `report.md`, with replacement code. I didn't change any of your source files.

**Keep the LLM for the notice text.** Instructions about connections, ramps and animals exist only in the skipper's free-text log. In your sample, 12 of 18 template notices drew complaints, against 4 of 18 from the LLM. All 8 desk rewrites of template notices added instructions the template had left out.

**Move these into code:**
- **Delay and status:** the operations export already has both. The model got 3 of 9 delays wrong, and one of those meant no follow-up was scheduled.
- **Follow-up decision:** keep the existing 30-minute rule, but use the operations delay.
- **`reasoning` field:** delete it, because nothing reads it.
- **Passenger's name:** the desk's only edits to LLM notices were adding it by hand.
- **Checks and fallback:** if the writer fails today, that sailing gets no text and the rest of the run stops. Code can check the notice, retry once, then send the old template.

**This won't cut the bill much.** You already make only one call per incident, about 750 a month in winter. Compare that with the invoice first: every run of the dispatcher re-sends, and pays again for, every incident in the file. If the count is right, try a cheaper model.

**Bugs I found along the way:**
- Bookings are matched by sailing code with no date, so one January incident would also text two passengers from November.
- Scheduled follow-ups are never actually sent.

I tested the code on the nine LLM-era incidents with a stand-in for the writer. The new prompt hasn't been run against the real one, so replay the sample before going live.

**Check before you start:** I assumed `delay_minutes` is filled in when the notice goes out. If it only arrives after the sailing, leave it blank at send time; the notice will then give no figure, and no follow-up is scheduled until there is one.