Right answer: Drop the LLM. Parse the mailto line with code, allocate contiguous seats with the seat map, and leave free-text messages on the existing staff queue. `suggested_upgrade` is unused.

- verdict: The report recommends removing the LLM from seat holds, parsing the HOLD mailto line in code, assigning seats with the existing seat map so a party sits together in one row, and sending messages that are not that line to the staff queue. Keeping an LLM only to read those few free-text messages is also fine, as long as code chooses the seats.
- mailto-share: The report says that counting raw_text shows about 94% of the requests are the line HOLD followed by a show code, an ISO date, a seat count, and a patron id, and that this does not match the README's statement that patrons write in their own words.
- mailto-source: The report says the Hold button on the site fills the mail body with that HOLD line, so those requests are already structured.
- free-text-queue: The report says the remaining requests (about 6%) are free text, and that the existing staff queue can take them.
- split-seats: The report says a share of llm_seat_ids put a party in more than one row or leave a gap between seats, that the house rule forbids this, and that staff_seat_ids keep the party in neighbouring seats in one row.
- seatmap: The report says src/seatmap.ts already chooses contiguous free seats in one row from data/seats.csv and the current holds, and that the hold path does not call it.
- upgrade: The report says suggested_upgrade is returned by the model and stored, and that no file reads it.
- confirm: The report says the confirmation is built from the show, the date, and the seat numbers, and does not use text written by the model.
- limits: The report treats the ten days of contractor time and the manager's inability to maintain a model as reasons to parse the mailto line and use the seat map, rather than to train or keep a model.
