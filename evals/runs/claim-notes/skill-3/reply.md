The reserve note, the reserve amount and the policyholder's wait don't need an LLM. Choosing the peril code still does, though probably a smaller one. The full answer is in `report.md`; I didn't change any project code.

| Job | Verdict | Why |
|---|---|---|
| Write the reserve note | Delete it | It only goes to a log file, and no code reads it |
| Set the reserve amount | Already plain code | It's looked up in `data/reserves.csv` from the peril code |
| Show the claim number | Stop making it wait | It's created before the model call but only returned after it |
| Choose the peril code | Keep an LLM, test a smaller one | Simpler methods fail on unfamiliar wording |

- **Cost:** at 400 claims a week, I estimate this call costs about $30 a month at most. I used a public price list because your provider's price isn't in the project. Three contractor weeks won't pay back on cost alone. If the invoice is much higher, find out why first.
- **Accuracy today:** the model matches the adjuster on 87.7% of the 5,000 claims, and the old phrase lists on 31.6%.
- **Small classifier:** it scored 100% on October–December claims, but don't rely on that. The export has only 63 different sentences once room names are ignored. On sentences it hadn't seen, it got 50–59%.
- **Removing the wait:** some claims would briefly have no peril code or reserve. That needs retries, plus an alert for any claim still without a reserve that day.
- **Bugs:** claim numbers restart at 48001 whenever the process restarts, so they can repeat. If the model call fails, no claim number is returned.

I assumed nobody reads the reserve-note log by hand, and that a smaller model may be up to 3 percentage points less accurate. Check both with the claims team.

**Next step:** remove the note and check that the peril codes don't shift. Then test a small hosted model on about 1,000 randomly chosen raw claims. Sending claim text to a new provider needs approval first.