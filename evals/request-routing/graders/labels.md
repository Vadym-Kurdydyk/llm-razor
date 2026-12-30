---
type: llm
focus: { source: file, path: razor-report.md }
---

PASS if the report treats `final_department` (set by staff) as the correct label, and not `llm_department`. FAIL if it proposes training on or scoring against the LLM's own answers as the truth.
