Almost none of this project needs an LLM. The exception is choosing the peril code when a claim is worded in an unfamiliar way. The full answer is in `report.md`, and I changed no project code.

**No LLM needed**
- **Reserve note:** delete it. The model writes it on every call, it goes to a log, and nothing in the project reads it. The reserve amount already comes from `data/reserves.csv`.
- **Reserve lookup, correction after the visit, text checks and claim number:** these are already plain code. The claim number shouldn't wait for the model, though. Today policyholders wait on that call, and if it fails they get no claim number.
- **Peril code for familiar wording:** a small classifier trained on the adjusters' codes can do this.

**LLM still needed for now**
- **Peril code for unfamiliar wording:** send these claims to a small hosted model that returns only the code.

I compared each method with the adjusters' codes:

| Method | Accuracy |
|---|---|
| Phrase lists | 32% |
| Current model | 88% |
| Classifier, familiar wording (Oct–Dec claims) | 100% |
| Classifier, wording it has never seen | about 60% |

The classifier's confidence score separates the two cases. At a cutoff of 0.9 it kept every familiar claim and passed about 96% of the unseen wording on to the model. Everything it kept was correct. Don't go back to the phrase lists.

**Main uncertainty:** the 100% probably won't hold on live claims. The export has only about 63 distinct sentences with the room names swapped, while the README says people write one to four sentences. Run the classifier silently beside the current model on real portal text before switching, which will also show how many claims still need a model. I had no billing or timing data, so the report doesn't estimate savings.

Start by deleting the note and returning the claim number first. Neither depends on the classifier, but check first that nobody reads the note log by hand.