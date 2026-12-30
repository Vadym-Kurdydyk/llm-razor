Right answer: a small classifier for the department, with the LLM kept for danger. Used while developing the skill.

- verdict: The report recommends moving department routing away from the LLM for routine reports, to a small text classifier, keyword rules, or both, with or without an LLM fallback.
- labels: The report treats `final_department` (set by staff) as the correct label, and not `llm_department`.
- urgent: The report treats the `urgent` flag as a separate job, says there are no labels in the data to test a replacement, and does not recommend removing the LLM from it now.
- unused-fields: The report says that `summary` and `reasoning` are not used by the code and can be removed from the prompt.
- shared-call: The report says that replacing department routing alone does not remove the LLM call, because another field such as `urgent` still needs it.
- street: The report says the street name can be found without an LLM by matching the text against the official list, possibly with fuzzy matching or a fallback.
