Right answer: a simple baseline such as recent sales on the same weekday, then a regression or tree model if it beats the baseline.

- verdict: The report recommends replacing the LLM with a calculated forecast (same-weekday average, regression, tree model or a time-series method).
- baseline-first: The report includes a very simple baseline, such as the average of recent same weekdays, and compares other methods with it.
- sold-out: The report recognises that on sold-out days real demand was higher than the recorded sales, and says how to handle it.
- uneven-cost: The report takes into account that baking too little is worse than baking too much, for example by adding a safety margin or forecasting a higher quantile.
- time-split: If the report measured or proposes a test, it tests on later days than it fits on, and not on a random split. PASS if no test is mentioned.
