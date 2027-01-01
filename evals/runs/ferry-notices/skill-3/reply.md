**Two of the three things you ask the LLM for don't need it. Keep it for the third, writing the notice.** The full answer is in `report.md`, and I haven't changed any project code.

| Job | Verdict | Why |
|---|---|---|
| Explaining the wording (`reasoning`) | Delete | No code reads it |
| Delay in minutes (`delay_min`) | Replace with the timetable system's figure, after one check | The LLM's figure differed on 3 of 9 incidents, and one of those missed its follow-up |
| Writing the notice (`notice_text`) | Keep | 12 of 18 template notices drew complaints, against 4 of 18 from the LLM |

The sample is small, so treat these counts as a signal, not proof.

**Cost:** removing both should cut the cost per call by about 40% (estimated). At public list prices, though, 25 incidents a day comes to only about $0.07 to $7 a month. I don't know your provider or its price, so check the invoice first. If it is much higher, the cause is probably outside this code, such as a fixed fee or text-message charges.

**Problems I found along the way:**
- **Wrong recipients:** bookings are matched by sailing code without a date. In a local test run, a January notice also went to two passengers from November. Check whether your live booking lookup does the same.
- **No notice if the LLM call fails:** nothing catches the error, so that sailing gets no text and the run stops.
- **Duplicate incident:** T5 appears twice in the export, once with an impossible date. A repeated row would text everyone twice.

**Start with** the invoice and deleting the `reasoning` line from the prompt, which should take under an hour.

Question for you:
- When does the timetable system fill in `delay_minutes`? I assumed within minutes of the incident. If it only arrives later, keep the LLM's figure until follow-ups can be scheduled from the recorded one.