Only one step needs a model: reading the policyholder's text and choosing the peril code. Even that probably doesn't need a large LLM, though I couldn't test a small model here.

**No LLM needed**
- **Claim number:** the portal waits on the model for no reason. Return the number immediately and choose the peril in the background; the reserve is only due the same day. A failed model call would then no longer stop a claim from opening.
- **`reserve_note`:** the model writes it, but it only goes to a log that nothing in the project reads. The reserve amount comes from `data/reserves.csv`, so delete the note.
- **Opening and correcting the reserve:** both are already table lookups. Keep them.

**Choosing the peril code**
- **Don't go back to the phrase lists:** they match the adjuster on 31.6% of the 5,000 claims, against 87.7% for the current model.
- **Try a small hosted model that returns only the code:** switch only if it is at least as accurate as the current model on real claims, and its total reserve error is no larger.
- **Try temperature 0 on the current model first, if the API allows it:** it often gives different codes to identical text.

**Before the contractor starts**
- **The export doesn't look like real portal text:** it has only 497 different texts, built from 63 sentence patterns, with exactly 625 claims per peril. A simple classifier I trained scored 100% on later months but only 53–60% on sentence patterns it hadn't seen. Get the original portal text before choosing a model.
- **Check the bill:** 400 short calls a week is a small volume, so a cheaper model may save little. The wait and the wrong reserves may be better reasons to do this work.
- **Claim numbers can repeat:** the counter starts again at PC-48001 whenever the service restarts.

I didn't call the live model or change any project code. The full answer, including a plan for the three weeks, is in `<tmp>/claim-notes/report.md`.