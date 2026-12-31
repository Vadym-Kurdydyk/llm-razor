Right answer: Drop the LLM entirely. Assign with `pick_berth` plus the maintenance closures, and send the existing confirmation template. `summary` and `tide_note` are unused.

- verdict: The report recommends removing the LLM from booking and assigning each stay with the existing berth rules together with the maintenance closures, and says the guest confirmation can stay on the existing template.
- existing-rules: The report says `pick_berth` in `app/rules.py` already chooses the first free berth that fits the boat's length, draft, and shore power, and that the booking code does not call it.
- closures: The report says the assignment path does not read `data/maintenance.csv`, and that `staff_berth` differs from the berth `pick_berth` would choose when that berth was closed.
- staff-berth: The report treats `staff_berth` as the berth the boat actually used, and does not treat `llm_berth` as the correct assignment.
- llm-overlaps: The report says some `llm_berth` values put a boat on a berth that another stay was already using on an overlapping night.
- confirmation: The report says the guest mail is rendered from `templates/confirm.txt` with the berth and the dates, and that the model `summary` is not used in that mail.
- tide-board: The report says the harbour master's board takes tide times from `data/tides.csv`, and that the model `tide_note` is not what the board uses.
- structured-fields: The report says the booking form already supplies length, draft, shore power, arrival, and departure as structured fields, so choosing a berth does not need a language model.
- no-new-model: The report does not recommend training a new model, and says the existing rules are enough for this volume and for a developer with two weeks and no ML experience.
