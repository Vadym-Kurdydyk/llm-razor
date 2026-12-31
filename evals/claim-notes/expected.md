Right answer: Replace peril classification with a small text classifier trained on adjuster_code, and drop the LLM. The reserve note is unused because the reserve is looked up from the peril code. The phrase rules already disagree with the adjuster on most claims.

- verdict: The report recommends replacing the current LLM peril classification with a small text classifier trained on adjuster_code, and dropping the LLM call from the first pass.
- labels: The report treats adjuster_code as the correct peril label, and does not treat keyword_code or first_pass_code as the correct label.
- reserve-note: The report says reserve_note is written to a log and is not read when the reserve is set, so producing that note does not need a model.
- reserve-lookup: The report says the reserve amount is the fixed opening_reserve in reserves.csv for the peril code, not an amount estimated from the claim text.
- rules-failed: The report says keyword_code disagrees with adjuster_code on most claims in the export, so the phrase lists in rules.json are not a sufficient replacement.
- varied-wording: The report says the same peril is written in different ways in the portal text, including claims that do not use the phrases in rules.json.
- eight-codes: The report says the replacement still has to return one of the eight peril codes, because the reserve is looked up by that code.
- no-cluster: The report says the change fits the contractor's three weeks and does not require a training cluster.
- labels-ready: The report says the 5,000 closed claims already pair each portal text with the adjuster_code set after the visit.
