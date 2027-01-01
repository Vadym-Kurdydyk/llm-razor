On the calls in your export, none of the three things the model returns needs an LLM. Keep it as a fallback, though, because I can't tell how closely the export matches live calls.

| Job | Verdict | Why |
|---|---|---|
| Work order | Replace with a table lookup | Each reason maps to exactly one work-order type |
| Reason | Small local classifier, LLM when it's unsure | On 2,400 held-out calls it matched the agent's code 100% of the time; the LLM matched 90% |
| Brief | Fill-in template, LLM when the reason is unsure | All 12,000 stored briefs are one of 20 fixed sentences plus an address |

- **Main risk:** the export has only 62 different wordings in 12,000 calls. On wording it had never seen, the classifier's accuracy fell to 45%, and to 6% in the harshest test. It was never confidently wrong in those tests, so unsure calls can go to the LLM. I chose the confidence cut-off on the same data, so it needs checking on live calls.
- **Savings:** the bill falls roughly in line with the share of calls handled locally. That share is unknown until you run both side by side on live calls for two weeks. The model's price isn't in the project, so I give no money figure.
- **Effort:** I estimate 9–15 developer days, which fits your six weeks. No labelling project is needed, because agents already code every call.

**Start with the work order.** Jobs are created after the agent picks the final reason, but `src/server.ts:50` still uses the model's opening guess. The two reasons differ on 10.6% of calls. Looking the type up from the agent's code takes a day or two and adds no delay, but it barely changes the bill.

**Possible bug:** a failed model call isn't caught at `src/server.ts:20`. From reading the code, one gateway error could stop the server and lose every open call.

I assumed the export resembles live calls and that the agents' codes are correct; either could change the verdict. To check the first, compare a few hundred raw live transcripts with the export.

I didn't change any project code. The full report, with the rollout plan and the rule for when to switch, is in `report.md`.