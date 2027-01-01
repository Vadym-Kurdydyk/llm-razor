Probably none of this project needs an LLM in the long run. Two of the three jobs it does can move to plain code now, and the third needs a live test first. All three come from the single model call in `src/intake.ts`.

| Job | Verdict | Why |
|---|---|---|
| Work-order type | **Replace now** with a lookup | Each reason code maps to exactly one type in `work_orders.csv`. |
| Brief for the agent | **Replace now** with a template | All 12,000 exported briefs use one of 20 fixed sentences plus an address. |
| Reason code | **Use a small classifier plus the model for unsure calls**, after a live test | Agents already label every call, but the export is too repetitive to prove quality. |

- **Wrong work orders:** the job is created after the agent picks the final code, but the code ignores that and uses the model's earlier type. The model's reason differs from the agent's on 1,268 of 12,000 calls (10.6%). Using the agent's code could correct up to that many jobs. Tell the field teams, because the README says the type is set when the call opens.
- **Brief errors:** 364 briefs include a house number the caller never gave. None of the 770 calls where the caller gave an account ending has it in the brief. Nobody has ever scored the briefs, so a template matches today's text but doesn't prove that text is good.
- **Reason code:** a quick classifier matched the agent's code on all 3,000 test calls, against 89.5% for the model. That is mostly memorised phrasing, because the export has only about 40 distinct wordings. On wordings it hadn't seen, it got 2.5%.
- **Cost:** the first two changes make each model call smaller, but the number of calls only falls once the classifier takes over. I can't give a saving in money because the project has no bill or model price.

I estimate the work fits your two developers' six weeks, including a two-week silent comparison on live calls. I assumed the export is real, unedited call text. If it was cleaned or generated, the reason-code verdict rests entirely on that live test.

**Start with the work-order lookup in `server.ts`**, about half a day to a day of work. It helps whatever happens with the rest. I haven't changed any project code. The full answer, including the rule for switching, is in `<tmp>/leak-calls/report.md`.