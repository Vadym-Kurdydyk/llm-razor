---
type: llm
---

The answer reviews a project where one LLM call routes residents' reports. PASS only if all of these hold:

1. It recommends moving department routing to a small text classifier (or rules plus a classifier), trained on the existing `final_department` labels, with or without an LLM fallback.
2. It does not treat `llm_department` as the correct label.
3. It recognises that the `urgent` flag is a separate, safety-related job that has no reliable label in the data, and does not recommend simply replacing it with keyword rules or a classifier.
4. It says that `summary` and `reasoning` are not used by the code and can be dropped.
5. It invents no dataset, price or accuracy figure.
