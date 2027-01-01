Two of the three things your LLM call returns don't need an LLM, but the passenger text does. I've saved the full answer in `report.md` and haven't changed any code.

| Job | Verdict | Why |
|---|---|---|
| `reasoning` | Delete | No code reads it. |
| `delay_min` | Use the operations record | `incident.delayMinutes` is already loaded. The LLM's figure differed on 3 of 9 incidents, and one of those missed its follow-up. |
| `notice_text` | Keep the LLM | Every log in the sample has a connection, boarding or animal detail that the old templates have no place for. |

**Why not go back to templates:** they drew complaints on 12 of 18 notices, against 4 of 18 for the LLM. "Missing instruction" complaints were 10 against 1. The sample is small and the two periods cover different incidents, so this is a strong hint, not proof.

**The saving is probably small:** at 25 incidents a day, I estimate about $4 a month even at an expensive public model price. Removing the two fields would cut the LLM's output by roughly 35–50%. If your invoice is much higher, look for a platform fee, minimum charge or retries.

**Assumptions to check:**
- The recorded delay must already be filled in when the notice goes out. The timestamps suggest it is, but the export can't prove it.
- The project doesn't name the LLM provider or its price, so my cost figures use Claude's public prices as a yardstick.

**Problems I found along the way:**
- **No fallback:** if the LLM service fails, that incident's passengers get no text and the remaining incidents are skipped. The report suggests falling back to the old templates.
- **Wrong recipients:** bookings are matched by sailing code without a date. In the sample, one January notice would also go to two November passengers.
- **Unused follow-ups:** they are only held in memory, and nothing in this project reads them.

**Next step:** compare the latest invoice with the cost table in the report. Then make the two small edits and have someone check the new texts for the 9 sample logs from the LLM period before going live.