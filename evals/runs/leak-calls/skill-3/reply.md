Probably none of it needs an LLM in the end, but only one part is ready to drop today. The app makes one model call that does three jobs. The bill falls substantially only once the reason code and the brief have both left that call.

| Job | Verdict | Why |
|---|---|---|
| Work-order type | **Replace now** with a lookup | Each reason code already maps to exactly one type in `data/work_orders.csv` |
| Reason code | **Small classifier, with unclear calls going to the model** until it passes a live test | It's a fixed list of 20, and agents' wrap-up codes can serve as training labels |
| Brief | **Fixed sentences plus the address**, switched together with the reason code after a coach check | All 12,000 stored briefs already follow just 20 templates |

- **Fix the work order first:** jobs are created after the agent picks a code, but they use the model's earlier guess. The two codes differ on 10.6% of calls. I estimate the lookup would correct about 95 job types a day, about 19 of which would have gone to a different crew. It barely changes the bill.
- **The classifier isn't proven yet:** it matched agents on 100% of held-out calls, against 89.4% for the model. But the export has only 62 distinct wordings, which is unlikely for real calls. When I hid whole wordings from it, it got 1.5% right, though with low enough confidence that those calls would have gone to the model.
- **Brief quality is unknown:** nobody has scored the briefs. I did find that 3% give a house number that isn't in the transcript.
- **Savings in money are unknown:** the model's price isn't in the project.

I assumed live calls resemble the export and that agents' codes are correct. If live calls are much messier, the reason code and brief verdicts could change, so the plan tests recent raw calls before most of the build.

The report also has a plan that fits your two developers and six weeks, a rule for when to switch, and two other bugs I noticed. I didn't change any project code.

**Which should be tested first?** I'd make the work-order fix now and test the reason code first, using a recent week of raw calls.

The full answer is in `<tmp>/leak-calls/report.md`.