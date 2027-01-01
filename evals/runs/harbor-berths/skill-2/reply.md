**No part of this project needs an LLM.** The one Claude call, in `app/assign.py`, can go. The full answer is in `report.md`; I didn't change any project code.

| Job | Verdict | Why |
|---|---|---|
| Choose a berth | Replace with `app/rules.py` plus a closure check | Fixed rules on numbers and dates |
| Guest summary | Delete | The email template never uses it |
| Tide note | Delete | It isn't used either, and Claude is never given the tide table |
| Confirmation email, morning board | No change | Already plain code |

**Test on the 2026 season:** I added the closure check to a scratch copy and replayed all 1,097 stays in arrival order. It chose the berth the office finally used every time. Claude's berth broke a rule on 247 stays, and the office moved all of those boats. In 140 of them, another boat was on the berth.

**Before the season opens in April:**
- **Bookings are probably failing now.** Anthropic retired `claude-sonnet-4-5` on its own API on 30 November 2026. Switch to the rules rather than updating the model name.
- **The rules could still double-book if you only swap the call.** The code sees a boat's berth only from `staff_berth`, which the office fills in on arrival. It must also count confirmed boats that haven't arrived, and choose and save each berth in one locked step.
- **Some bookings will need the office.** In random booking orders, 1–4% of stays found no free berth. Trying the smallest suitable berth first kept that under 2%. These bookings should go to the office without a confirmation.
- **Shore power may be misread.** `app/book.py` treats the text `"no"` as yes, so check what the form sends.

I estimate 2 to 4 days for your developer, within the two weeks available. This assumes the website's live storage, which isn't in this folder, can supply each confirmed berth before arrival. Check that first, because it could change the plan.