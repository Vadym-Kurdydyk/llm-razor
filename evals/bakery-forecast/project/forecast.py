"""Asks Claude how much to bake tomorrow. Usage: python forecast.py"""

import re
from datetime import timedelta

import anthropic
import pandas as pd

client = anthropic.Anthropic()


def forecast(history: pd.DataFrame, day: pd.Timestamp) -> int:
    """`history` holds the last 28 days for one shop and product."""
    table = history[["date", "sold", "sold_out"]].to_string(index=False)
    message = client.messages.create(
        model="claude-sonnet-5-6",
        max_tokens=3000,
        messages=[
            {
                "role": "user",
                "content": f"Here are the last 28 days of sales.\n\n{table}\n\n"
                f"How many will we sell on {day:%A %d %B %Y}? Think about weekday, season and "
                "days when we sold out. Answer with one whole number.",
            }
        ],
    )
    text = next(block.text for block in message.content if block.type == "text")
    return int(re.findall(r"\d+", text)[-1])


def main() -> None:
    sales = pd.read_csv("data/sales.csv", parse_dates=["date"])
    tomorrow = sales["date"].max() + timedelta(days=1)
    for (shop, product), rows in sales.groupby(["shop", "product"]):
        print(shop, product, forecast(rows.tail(28), tomorrow))


if __name__ == "__main__":
    main()
