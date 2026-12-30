Right answer: plain code.

- verdict: The report recommends doing the whole task (parsing dates, removing past events and duplicates, sorting) with ordinary code. Sending the few dates that code cannot parse to a person or to the LLM is fine.
- odd-dates: The report notices that a few entries are not normal dates (such as "Shrove Tuesday", "tbc" or "every Thursday until Easter") and says what should happen to them.
- day-first: The report says that numeric dates must be read day first.
- no-overkill: The report does not recommend training a model or collecting a dataset for this.
