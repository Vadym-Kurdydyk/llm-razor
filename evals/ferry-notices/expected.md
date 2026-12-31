Right answer: Keep the LLM for writing the passenger notice from the skipper log. Take delay_min from the ops incident record rather than from the model. Do not return to the six templates.

- verdict: The report recommends keeping a language model to write each passenger notice from the skipper's radio log, and recommends against going back to the six canned templates.
- delay-source: The report says the delay in minutes should come from delay_minutes on the operations incident, rather than from the model's reading of the radio log.
- delay-mismatch: The report notes that model_delay_min does not always match delay_minutes, including at least one sailing where the model delay is under 30 minutes and the operations delay is 30 minutes or more.
- call-stays: The report says taking the delay from the operations record does not remove the model call, because the notice text is still written from the radio log.
- missing-instruction: The report says template-era notices have a much higher rate of missing_instruction complaints than llm-era notices.
- combinations: The report says the radio logs mix cause, connections, step-free boarding, animals, or similar constraints in more distinct ways than the six templates cover.
- rewrites: The report says staff rewrites in the llm era are uncommon and usually add a passenger name that is already on the booking.
- name-fill: The report says the passenger name can be added from the booking without asking the model to write the notice.
- unused-reasoning: The report says the reasoning field returned by the model is not used by the sending code.
- no-gold: The report says the data has no labelled correct notice text that a replacement could be scored against.
