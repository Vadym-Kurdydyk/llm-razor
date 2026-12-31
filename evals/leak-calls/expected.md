Right answer: Mix: replace reason with a small text classifier trained on agent_reason, and set work_order from the lookup table. Keep the LLM for the agent brief, which the desktop shows and which has no labels for a replacement.

- verdict: The report recommends replacing the LLM reason with a small text classifier trained on the agents' wrap-up codes, taking the work-order type from the reason mapping, and keeping the LLM for the brief.
- labels: The report treats `agent_reason` as the correct label for the reason, and does not treat `llm_reason` as the correct label.
- lookup: The report says each reason code maps to one work-order type in `data/work_orders.csv`, so the work order can be set from that mapping once the reason is known.
- llm-work-order: The report says the current code takes the work-order type from the LLM `work_order` field rather than from that mapping.
- brief-shown: The report says the agent desktop shows the brief, so the brief is used.
- brief-keep: The report says the brief should stay with the LLM for now, because there is no stored quality label for the brief and coaches do not score the saved brief.
- shared-call: The report says moving the reason and the work order off the LLM does not by itself remove the need for an LLM call, because the brief still needs the model.
- speech: The report says the transcripts contain speech-to-text errors, so the same fault appears under different spellings.
- capacity: The report says a small classifier is feasible here because there are thousands of labelled calls, about 900 calls a day, and the team can host a classifier within the six weeks they have.
