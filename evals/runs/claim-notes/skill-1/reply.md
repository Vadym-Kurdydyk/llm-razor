Only one job in this project needs an LLM today: **choosing the peril code** from what the policyholder wrote. I made no paid calls and changed no project code.

| Job | Verdict | Why |
|---|---|---|
| Reserve note | Delete | It is only written to a log; the reserve comes from `data/reserves.csv` |
| Issuing the claim number | No LLM | The number already exists before the model is called, but the page waits for the model anyway |
| Setting and correcting the reserve | No LLM | It is already a table lookup, and every amount in the export matches the table |
| Choosing the peril code | Keep an LLM, test a smaller one | The simpler methods either fail or are unproven |

**How each method did against the adjuster's codes (5,000 claims):**
- **Current model:** 87.7% correct. It often gives the same text different codes on different claims.
- **Old phrase lists:** 31.6% correct, so they aren't worth reviving.
- **Small local classifier:** 100% on wording it had seen before, but only 58–63% on new wording. The export has just 63 distinct wordings, so it can't show how this would do on real claims.

**What to do first:**
1. **Check the invoice.** I estimate about 0.4 million tokens a month, or roughly $0.40 for every $1 per million tokens. If the bill is much higher, something else is probably causing it.
2. **Make the simple change.** Delete the note and show the claim number before calling the model, which removes the wait. Save the claim first and retry failures, because the code and reserve will then arrive slightly later.
3. **Run one test.** Compare the current model, a smaller one and the local classifier on 300 random claims, raw from the portal. Get approval before sending policyholder text to a new provider.

**Two bugs I noticed:** if the model call fails, the policyholder gets no claim number. Claim numbers also start again from 48001 whenever the process restarts.

**Assumptions to confirm:** nobody reads the reserve-note log, the portal needs only the claim number straight away, and a replacement can be at most 3 points less accurate than today's model.

The full answer is in `<tmp>/claim-notes/report.md`.