**The work-order type and the reason code don't need an LLM. The brief might not either, but nobody has ever checked its quality, so keep the model there for now.** I read all the source and analysed the 12,000 exported calls, but I didn't run the service or change any code.

- **Work-order type: use a lookup now.** Each reason code has exactly one work-order type. The agent has already picked the reason when the job is created, but `dispatch()` ignores it and uses the model's earlier choice. The two disagree on 10.6% of calls, so about 95 jobs a day probably get the wrong type, and about 19 of those go to the wrong crew.
- **Reason code: use a small classifier, after a live trial.** Past agent codes are the training labels, so you don't need a labelling project. My test classifier matched agents on 100% of held-out calls, against 90% for the model. Don't rely on that score: the export has only about 40 distinct sentences, and on wording it hadn't seen the classifier got just 7% right.
- **Brief: compare before replacing.** Every exported brief is one of 20 fixed sentences with an address filled in. In 364 of them, the house number isn't in the transcript, so the model appears to have made it up. Agents rely on the brief to start calls, so have coaches compare about 200 live calls without knowing which brief is which.

**Effect on the bill:** the lookup makes jobs more accurate but saves almost nothing. Moving the reason code makes each request smaller. You only stop paying for about 900 requests a day if the brief also moves off the model. I can't put a figure on the savings because the project has no prices or token counts.

These figures assume the agents' wrap-up codes are correct. They also assume the model's work-order type matched its reason code, because the export doesn't include the type.

The full answer, with the trial steps and order of work, is in `<tmp>/leak-calls/report.md`.