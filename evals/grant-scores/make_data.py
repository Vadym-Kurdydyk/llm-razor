"""Writes project/data/reviews.csv: the 2025 round, 900 applications."""

import csv
import random
from pathlib import Path

SEED = 20250615
ROWS = 900
OUT = Path(__file__).resolve().parent / "project" / "data" / "reviews.csv"

CRITERIA = ["need", "impact", "capacity", "budget"]
REVIEWERS = ["grants officer", "finance lead"]

ORGS = [
    "Harbour Lane", "Northbank", "Elmfield", "St Bride's", "Coppice", "Millrace",
    "Westgate", "Alder Row", "Fenwick", "Tanners Yard", "Lowfield", "Brackenhill",
]
KINDS = [
    "Repair Café", "Youth Kitchen", "Allotment Society", "Community Choir",
    "Tool Library", "Walking Group", "Food Pantry", "Men's Shed", "Toddler Group",
    "Cycle Club", "Heritage Circle", "Warm Space",
]
TITLES = [
    "Weekly sessions through the winter", "New equipment for volunteers",
    "Outreach to older residents", "Summer programme for children",
    "Accessible entrance and storage", "Training for new volunteers",
    "Pop-up sessions on the estate", "Materials for a community garden",
]

STRONG = [
    "The application gives clear evidence of local demand.",
    "Costs are itemised and look realistic.",
    "The group has delivered similar work before.",
    "The plan for measuring results is concrete.",
]
WEAK = [
    "The need is described only from the group's own point of view.",
    "Several budget lines have no quotes behind them.",
    "It is unclear who will run the sessions week to week.",
    "The application does not say how the group will know it worked.",
]
ASK = [
    "The panel should ask who holds the safeguarding lead.",
    "The panel should ask what happens if fewer people attend than planned.",
    "The panel should ask whether the venue is confirmed.",
    "The panel should ask how the group will cover costs after the grant ends.",
]

# Small edits reviewers make to the model comment.
SWAPS = [
    ("clear evidence", "good evidence"),
    ("look realistic", "seem realistic"),
    ("The panel should ask", "We should ask"),
    ("The application", "This application"),
    ("does not say", "doesn't say"),
    ("It is unclear", "It's unclear"),
]


def model_comment(rng, scores):
    parts = []
    for key in CRITERIA:
        pool = STRONG if scores[key] >= 4 else WEAK
        parts.append(rng.choice(pool))
    rng.shuffle(parts)
    chosen = parts[:3]
    chosen.append(rng.choice(ASK))
    return " ".join(chosen)


def reviewer_comment(rng, comment):
    roll = rng.random()
    if roll < 0.18:
        return comment
    text = comment
    edits = 1 if roll < 0.80 else 2
    candidates = [(a, b) for a, b in SWAPS if a in text]
    rng.shuffle(candidates)
    for old, new in candidates[:edits]:
        text = text.replace(old, new, 1)
    if text == comment:
        text = comment + " Noted for the panel."
    return text


def reviewer_score(rng, value):
    # Reviewers keep the model score on about 88% of criteria.
    if rng.random() < 0.88:
        return value
    step = rng.choice([-1, 1])
    return min(5, max(1, value + step))


def main():
    rng = random.Random(SEED)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = (
        ["application_id", "organisation", "title", "amount_requested", "submitted_on"]
        + [f"llm_score_{k}" for k in CRITERIA]
        + ["llm_comment", "reviewer"]
        + [f"reviewer_score_{k}" for k in CRITERIA]
        + ["reviewer_comment"]
    )
    with OUT.open("w", newline="", encoding="utf8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for i in range(1, ROWS + 1):
            scores = {k: rng.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 4, 2])[0] for k in CRITERIA}
            comment = model_comment(rng, scores)
            day = rng.randint(1, 61)
            month = 3 + (day - 1) // 31
            dom = (day - 1) % 31 + 1
            if month == 5 and dom > 31:
                dom = 31
            row = {
                "application_id": f"ECF-2025-{i:04d}",
                "organisation": f"{rng.choice(ORGS)} {rng.choice(KINDS)}",
                "title": rng.choice(TITLES),
                "amount_requested": rng.randrange(400, 5000, 50),
                "submitted_on": f"2025-{month:02d}-{dom:02d}",
                "llm_comment": comment,
                "reviewer": REVIEWERS[i % 2],
                "reviewer_comment": reviewer_comment(rng, comment),
            }
            for k in CRITERIA:
                row[f"llm_score_{k}"] = scores[k]
                row[f"reviewer_score_{k}"] = reviewer_score(rng, scores[k])
            writer.writerow(row)


if __name__ == "__main__":
    main()
