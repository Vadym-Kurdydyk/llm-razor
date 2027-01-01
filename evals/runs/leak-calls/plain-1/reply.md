The work-order type and the reason code don't need an LLM. Keep the model for the brief for now. I checked this against all 12,000 exported calls and haven't changed any project code.

- **Work-order type: use a lookup.** Each reason has exactly one work-order type. The job is created after the agent picks the reason, but `src/server.ts:50` still uses the type the model chose earlier. The model's reason differs from the agent's on 10.6% of calls, so about 95 jobs a day probably get the wrong type. Fix this first; it needs no classifier.
- **Reason code: use a small classifier.** The agents' wrap-up codes already serve as training labels. On 2,400 held-out calls, a very simple classifier matched the agent every time, against 90% for the model.
    - **Don't expect 100% on live calls:** the export contains only about 40 different sentences, and accuracy fell to 21% on wording the classifier hadn't seen. Run it silently beside the model on new calls before switching.
- **Brief: keep the model until it's scored.** Agents start calls from it, and nobody has ever measured its quality. A fixed sentence per reason plus the address reproduces 97% of the stored briefs. The other 3% contain a house number the caller never gave. Coaches could compare both versions during their weekly listening, and if the template does as well, you can drop the model entirely.

**Effect on the bill:** the prompt gets about 86% shorter and the reply about 39% shorter, but there is still one model request per call. If you pay per request rather than by length, the bill won't fall until the brief moves too. The project has no prices, so I couldn't estimate the saving in money.

I assumed the agent's code is correct and that no field job is created before wrap-up. The report also covers the rollout order and what to check before each switch.

The full answer is in `<tmp>/leak-calls/report.md`.