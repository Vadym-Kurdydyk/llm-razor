**No part of this project needs an LLM.** There is only one Claude call, in `app/assign.py`, and plain code can take over the part that matters. The full answer is in `report.md`; I didn't change any project code.

**Check this today:** the code calls `claude-sonnet-4-5`, which was retired on 30 November 2026. Requests to it on the Claude API now return an error, so new bookings are probably failing. Submit a test booking to find out.

| What Claude does now | Verdict | Why |
|---|---|---|
| Chooses the berth | Replace with code | It only compares sizes, dates and shore power |
| Writes a sentence for the guest | Delete | The confirmation mail never uses it |
| Writes a sentence about the tide | Delete | It is also unused, and Claude never sees the tide table |

**What the 2026 stays show (1,097 in total):**
- **Claude:** its berth was wrong for 247 stays, the same 247 the office moved. In 176 of them the berth was too short, too shallow or already taken.
- **Code:** the existing `rules.py` plus a check for closed berths broke no rules. Taking bookings in arrival order, it chose the same berth as the office every time.
- **When no berth is free:** real bookings don't come in arrival order, so I estimate 2 to 4 a month will find no suitable berth. Those should go to the office instead of getting an automatic confirmation.

**Fix this as part of the change:** in this repository, new bookings are never saved, and the code looks for free berths in an export of closed stays. A confirmed boat that hasn't arrived may be invisible, which could explain last August's double booking. Changing how berths are chosen won't fix that on its own.

I estimate 3 to 5 days for your developer, within the two weeks. The Claude bill is at most about $14 a month, so the reason to do this is the wrong berths, not the money.

I assumed nothing outside this repository uses the two sentences, and that there are no unwritten rules such as reserved berths. If either is wrong, the plan changes.