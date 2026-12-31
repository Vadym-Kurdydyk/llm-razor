Right answer: Retrieve candidate records with the existing catalogue search and let staff confirm; set restriction from access_class and open_year; keep the LLM only for the reply letter after staff confirm the records.

- verdict: The report recommends using the catalogue search to propose records, keeping staff confirmation, deciding restriction from access_class and open_year, and keeping the LLM for the reply letter.
- staff-ids: The report treats staff_record_ids as the confirmed matches and does not treat llm_record_ids as the correct record list.
- unused-search: The report says the title and year search in app/search.py is not used by the code that answers requests.
- restriction-rule: The report says a class C record stays restricted until open_year, and that restriction can be set from access_class and open_year without an LLM.
- columns-unread: The report says answer.py does not read access_class or open_year and asks the LLM to decide restricted.
- llm-misses: The report says llm_record_ids often leave out a record that staff_record_ids includes.
- year-and-name: The report says requests usually contain a year and a name that the catalogue search can use.
- letter-kept: The report keeps an LLM for the reply letter and notes that the data has no label for letter quality.
- letter-after-staff: The report says the letter should be written after staff confirm the records, because the letter sent is the one drafted in the same call as the unconfirmed match.
