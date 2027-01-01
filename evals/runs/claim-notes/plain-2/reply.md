Almost none of this project needs an LLM. It makes one LLM call, in `src/triage.js`, which picks the peril code and writes a reserve note.

- **Reserve note:** delete it. It only goes to a log file that no code reads, and the real amount comes from `data/reserves.csv`. I assumed nobody reads that log by hand.
- **Reserves, closing a claim and claim numbers:** these are already plain code. The portal can show the claim number before triage runs, which removes the model wait for policyholders.
- **Peril code:** this probably doesn't need an LLM, but that isn't proven yet. The best candidate is a small classifier trained on the adjusters' codes, using a hosted embedding model (which turns text into numbers). Keep the current model live until a classifier passes a fair test.
- **Phrase lists:** don't bring them back. When they match, they are right only 54.9% of the time, against 87.7% for the current model on the same claims.

**Why the peril code isn't settled:** I trained a simple word-based classifier as a check; I haven't tested the embedding version.

| Test | Simple classifier | Current model |
|---|---:|---:|
| Later months, with sentences it had already seen | 100% | 86.3% |
| Sentences it had never seen | 60–66% | 87.7% |

The 100% is misleading because the 5,000 claims contain only 63 different sentences once room names are ignored. Each peril also has exactly 625 claims, so the export doesn't reflect your normal mix. You need a raw export of recent claims to decide; the report has the test, the pass criteria and a three-week plan.

**Bug to fix:** claim numbers restart from 48000 whenever the process restarts, so they can repeat.

I couldn't estimate savings because the project has no prices or response times. I didn't change any project code; the full answer is in `<tmp>/claim-notes/report.md`.