Right answer: Replace the LLM with a small text classifier trained on inspector_grade. Keyword rules already failed. The inspector still writes the official letter, so the unused advice field can go.

- verdict: The report recommends replacing the LLM grade with a small text classifier trained on inspector_grade, and does not recommend keeping Claude or using the keyword list as the grader.
- labels: The report treats inspector_grade as the correct grade, and does not treat llm_grade or keyword_grade as the label to train on or to judge success.
- keywords: The report says the keyword rules already disagree with the inspector on a large share of the notes, so the phrase list should not be brought back as the replacement.
- phrasing: The report says the same grade is written in many different ways in the notes, which is why a fixed phrase list is a poor fit.
- advice: The report says the advice returned by the LLM is stored and is not used in the official letter, and that this field can be dropped.
- letters: The report says the official letter is written by the inspector after the hive is opened, so the letter does not depend on the LLM.
- languages: The report says the notes are written in two languages, as marked in the language column, and that the replacement has to cover both.
- existing-labels: The report says inspector_grade is already filled on the closed visits, and that the county cannot collect new labels this winter, so the existing rows are the training data.
- staffing: The report takes the part-time developer and the start of the next season into account, and recommends a small classifier that fits that limit.
