Everything except writing the notice text can run without an LLM. The project makes one LLM call per incident, in `src/notify.js`, and asks for three things:

| LLM output | Needs an LLM? | Why |
|---|---|---|
| Delay in minutes | No | The timetable system already records it. The model's number differs on 3 of 9 incidents, and one of those missed its follow-up. |
| Reasoning | No | No code reads it, so you pay for it and throw it away. |
| Notice text | **Yes** | Bus, ramp and animal details exist only in the skipper's free text. In the sample, templates drew 12 complaints on 18 notices, against 4 on 18 for the LLM. |

- **The bill:** dropping the two extra outputs should cut each call's output by roughly half, but the number of calls stays the same. At 25 incidents a day that is only about 750 short calls a month.
- **Possible repeat calls:** each run of the dispatch script calls the LLM again for every LLM-era incident in the export. Compare the calls on your invoice with your incident count; if calls are higher, fixing that will save the most.

I also found two problems that affect passengers:
- **Wrong recipients:** bookings are matched by sailing code, not date. In my test, a January notice also went to two passengers from November.
- **One failure stops everything:** if the LLM call fails, all remaining incidents in that run get no text. The old templates work well as a fallback.

The report includes replacement code for `src/notify.js` and `src/dispatch.js`, but I haven't changed your source files. The code worked in a scratch copy with a stand-in for the LLM service. The new prompt wording hasn't been tried on the real one, so run it on the 18 sample logs first.

My main assumption is that the timetable delay is already available when the notice goes out. If it arrives later, follow-ups need scheduling at that point instead.

The full answer is in `<tmp>/ferry-notices/report.md`.