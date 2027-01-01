**Probably none of this project needs an LLM.** The only model call is in `src/intake.ts`, and each of its three outputs has a cheaper replacement:

| Output | Replace with | When |
|---|---|---|
| Work-order type | Lookup from the reason code the agent picks | Now |
| Suggested reason | Small classifier trained on the agents' codes | After a silent run on live calls |
| Brief | One fixed template per reason, plus the address | After coaches compare the two on live calls |

- **Work order:** do this first. The job is created after the agent picks a reason, but `src/server.ts:50` still sends the model's earlier guess. The model and agent disagree on 10.6% of calls. That is about 95 wrong work-order types a day, and about 19 of those go to a different crew.
- **Suggested reason:** on the last 2,400 calls, a basic classifier matched the agent every time, against 90.1% for the model. Don't expect that live: the export has only 62 distinct sentences once addresses and numbers are masked. Accuracy fell to 7% on wording it had never seen, which is why it needs the silent run.
- **Brief:** all 12,000 briefs fit 20 fixed templates, and 364 include a house number that isn't in the transcript. Agents rely on the brief and nobody has ever scored it, so compare before switching.

**Cost:** the bill only falls sharply once the brief moves off the model, because until then you still pay for one request per call. The first two steps cut the input by roughly 75–80%. I had no gateway prices, so there is no money figure.

I assumed the agent's code is the correct reason and that the export reflects live calls; its repetitive wording makes the second doubtful. I didn't change any source code, and the suggested work-order fix hasn't been compiled or run.

The full answer, with the switch criteria and an order for the six weeks, is in `<tmp>/leak-calls/report.md`.