**No part of this project needs an LLM.** Nearly all the requests it reads aren't free-form letters. The full answer is in `report.md`; I didn't change any code.

| Job | Share of requests | What to use instead |
|---|---|---|
| Read website form requests | 1,880 of 2,000 (94%) | A fixed pattern, because they all arrive in the same format |
| Read real letters | 120 of 2,000 (6%) | Simple matching fills in show, date and seat count, then you approve |
| Choose the seats | all | `allocate()` in `src/seatmap.ts`, already written but never used |
| Suggested upgrade, patron note | all | Delete them; no code here uses them |

**Fix these whatever you decide about the LLM:**
- **Taken seats aren't being recognised.** A line-ending problem in `holds.csv` means the seat-picking code spotted only 1 of 178 taken seats. The live booking code reads the file the same way. With that fixed, it spotted all 178.
- **The LLM picks seats blind.** It is never sent the house map or the list of taken seats.
- **Your house rule isn't checked.** The LLM split the party in 196 of the 1,880 form bookings (about 10%), and staff had to fix them.

I estimate 3–5 of your ten contractor days, with no model to look after. Before switching, run the new code alongside the old for a week, because I couldn't replay past bookings.

**The main trade-off:** your hand-checked queue would grow from about 14 to 36 letters a week. Most of those letters ask for something about seating, such as an aisle seat or a parent who uses a stick, so a person should decide. The report gives ways to shrink the queue if that's too many.

**Questions for you:**
1. Is demand really this high? Form requests ask for 223–324 seats per performance in a 60-seat house. Unless most holds are released, you'd also need an automatic "sorry, full" reply.
2. Is the sample typical? It averages about 250 requests a week, but you said 600. If the rest are mostly letters, your queue would grow much more.

**Next step:** have the contractor fix the taken-seats check first.