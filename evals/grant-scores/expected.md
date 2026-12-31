Right answer: Not yet. The reviewer scores and comments were entered on a form that showed the model output and opened with the model scores and comment already filled in, so they are not independent labels. Run a blind round with the model output hidden, then decide. Do not train or replace the scorer on the current reviewer columns.

- verdict: The report says the fund should not replace the model scorer yet, and that the next step is a round in which reviewers score without seeing the model output.
- anchored-labels: The report says the review form shows the model scores and comment, and opens with them filled in, so the reviewer columns are not independent labels.
- no-blind-round: The report says the stored reviews contain no applications that reviewers scored without seeing the model output.
- agreement: The report says reviewer scores equal the model scores on about 88% of criteria, or gives a count within a few points of that, and does not treat this agreement as evidence that the model is accurate.
- comment-edits: The report says reviewer comments are usually the model comment unchanged or with small edits.
- rubric-change: The report says the 2025 rows were scored on the earlier rubric, whose weights and shortlist cut-off differ from the current rubric, so those scores do not match the criteria in use now.
- no-training: The report advises against training a model, or tuning rules, on the current reviewer score or comment columns.
- panel-comment: The report says the panel reads the comment, and that the comment is free prose rather than a fixed set of categories.
- limits: The report takes account of the limits: two staff, a volunteer developer available on weekends, and no budget for new software.
