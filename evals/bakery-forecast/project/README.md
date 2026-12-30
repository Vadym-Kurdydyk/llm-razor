# Tomorrow's bread

Three bakeries. Every evening this script asks Claude how much of each product to bake for the next day.

- 3 shops, 8 products, one call per shop and product each evening
- Baking too much is thrown away. Baking too little loses customers. Too little is worse.
- The shop managers say the numbers feel random: the same week can give a different answer twice.

We want forecasts we can trust and explain. Cost is not the issue. One of the owners knows Excel and some Python, and can spend a few weekends on it.

`data/sales.csv` has every day since January 2025: the forecast from that evening, how much was baked, how much was sold, and whether the product sold out before closing. Shops bake a tenth more than the forecast, and when it looks wrong the manager picks a different amount.
