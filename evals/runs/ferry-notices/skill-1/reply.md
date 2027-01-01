Keep the LLM for writing the notice text; everything else in that call can go. I've saved the full report as `report.md` and changed no project code.

| Job in the call | Verdict | Why |
|---|---|---|
| `reasoning` | Delete | Nothing reads it |
| `delay_min` | Replace with the timetable's `delay_minutes` | The model's number was wrong in 3 of 9 incidents, and one error meant a follow-up was missed |
| Cancelled, delayed or diverted | Check in code | `status` is already loaded |
| Passenger's name | Code, if you want it | It's the only thing staff added to LLM notices |
| Cause, connections, step-free access, animals, what to do | **Keep the LLM** | `missing_instruction` complaints fell from 10 of 18 notices with templates to 1 of 18 |

**The bill:** these changes fix wrong delays but probably won't save much. I estimate about $6 a month in winter, even at a deliberately high price I made up, because the project doesn't give one. Check the invoice first. If it includes SMS, look there: 8 of 9 LLM notices are over 160 characters, so they probably cost more than one text each. None of the old templates are that long.

**Problems to check now:**
- **Wrong recipients:** bookings are matched by sailing code with no date. In a dry run, one incident also texted two passengers from a November sailing. Check whether your live bookings feed is limited to one day.
- **Outages:** if the writer fails, that incident and all later ones in the run go unsent. The report suggests a fallback.

**What could change the verdict:**
- **Delay timing:** I assumed `delay_minutes` is filled in before the notice goes out. If it's only filled in after docking, the model's number has to stay.
- **How messy real logs are:** simply copying the relevant sentences kept the key instructions in all 18 sample logs. Those logs are tidy, and I chose the keywords after reading them. A blind test on 50–100 real logs would show whether you need the LLM at all.

I'd test the delay job first. Allow one to two days of your time for all the changes, including the outage fallback.