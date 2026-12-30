"""Generates the invented handbook for this case. Run from this folder: python3 make_data.py"""

from pathlib import Path

CATEGORIES = {
    "umbrella": "folding and long umbrellas, parasols", "phone": "mobile phones, with or without a case",
    "laptop": "laptops and tablets, also inside a sleeve", "headphones": "headphones, earbuds and their charging cases",
    "charger": "chargers, cables and power banks", "keys": "single keys, bunches and key cards on a ring",
    "wallet": "wallets, purses and card holders", "card": "loose bank, travel and membership cards",
    "document": "passports, papers and envelopes", "backpack": "bags worn on the back",
    "handbag": "handbags and shoulder bags", "suitcase": "suitcases and wheeled bags",
    "shopping bag": "paper, plastic and cloth bags, with their contents", "coat": "coats and jackets",
    "hat": "hats, caps and helmets", "gloves": "pairs and single gloves", "scarf": "scarves and shawls",
    "clothing": "clothes that do not fit another category", "shoes": "shoes and boots, also single ones",
    "glasses": "glasses, sunglasses and their cases", "jewellery": "rings, watches, necklaces and earrings",
    "toy": "toys, games and soft animals", "book": "books, notebooks and magazines", "other": "everything else",
}
NOTES = [
    "Choose this when the item itself is visible, even if it is dirty, wet or broken.",
    "If the item is inside a bag, choose the category of the bag, because travellers search for the bag first.",
    "If two items were handed in together, choose the one that a traveller would miss most.",
    "Do not guess from the background. Photos are often taken on the counter next to other items.",
    "Staff may have put a paper label with a number on the item. Ignore the label.",
]
text = ["# Category handbook", "", "Every item gets exactly one category.", ""]
for name, meaning in CATEGORIES.items():
    text += [f"## {name}", "", f"Covers {meaning}.", ""]
    text += [f"- {note}" for note in NOTES]
    text += [f"- If you hesitate between {name} and other, choose {name}.", ""]
(Path(__file__).parent / "project" / "data" / "handbook.md").write_text("\n".join(text))
