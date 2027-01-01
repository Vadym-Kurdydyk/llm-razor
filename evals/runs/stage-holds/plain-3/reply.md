None of this project needs an LLM, and I recommend removing the model completely. The full answer is in `report.md` in the project folder; I changed nothing else there.

- **Reading requests:** 94% of your sample messages (1,880 of 2,000) are the fixed `HOLD …` line your own web form writes. Ordinary code can read those exactly.
- **Choosing seats:** this is a fixed rule, and `allocate()` in `src/seatmap.ts` already does it, but nothing calls it. In my tests it never split a party or reused a taken seat.
- **Patrons' own words (6%, about 36 a week):** send these to your morning inbox. You already handle about 14 of them by hand, and many mention things a person should weigh, such as a mother who uses a stick.
- **Upgrade suggestion and friendly note:** delete both. The model writes them, but nothing in this folder uses them.
- **Confirmation email and web form:** these already work without a model.

**Why holds come back wrong:** the model never receives the house map or the list of taken seats, so it is guessing. It split 202 parties in the sample. In total, 282 of 1,952 bookings were later changed, and 275 of those were plain web form requests.

**What to build:** a contractor can connect the form line to `allocate()` comfortably within your ten days. If no block of seats is big enough, the request should go to you rather than splitting the party.

**Check first:** the message history shows 230 to 332 seats held per performance in a 60-seat house. Released holds may explain some of that, but make sure the same seat isn't being held twice.

I assumed the 2,000 messages are typical of a normal week. I didn't run the live model, and the code that reads your inbox and sends mail isn't in this folder, so I couldn't check it.