**No part of this project needs an LLM.** Of your 2,000 messages, 1,880 (94%) are not in the patron's own words. They come from your web form in one fixed format, which plain code can read exactly. The full answer is in `report.md`; I didn't change any project code.

| Job the model does now | What to do instead |
|---|---|
| Read form requests | Match the fixed format with plain code |
| Read free-text requests (120 of 2,000) | Send them to your staff queue |
| Choose seats | Use `allocate()` in `src/seatmap.ts`, which is already written but never used |
| Suggest an upgrade, write a friendly note | Delete both; nothing in the project uses them |

The check for taken seats and the confirmation email are already plain code, so keep them.

**Why holds come back wrong:** the model is never told which seats are taken, and nothing checks that a party sits together. It split 196 of the 1,880 form parties (10.4%). `allocate()` split none when I ran it on the same requests, each tested separately against today's holds. Staff also moved another 79 holds that were already together. The data doesn't say why, so some corrections may remain.

**What it costs you:**
- **Handwork:** you would answer about 22 more messages a week by hand, on top of about 14 now. That is estimated from your 600 requests a week.
- **Contractor:** I estimate 2–4 of your ten days. That includes building or connecting the staff queue, because I found no code for it here.

**Two things I assumed:**
- **Typical messages:** if free text is more common than in these 2,000, the handwork grows.
- **One performance per date:** holds don't record a time, so a matinee and an evening show on the same day would share seats. If you run both, fix that first.

**Main uncertainty:** requests with no block of seats left would also go to your queue, and I can't say how many. The past holds add up to far more seats than the house has, possibly because cancelled ones are included.

**Next step:** have the contractor start with form requests and test the new code on `data/messages.csv` before it goes live.