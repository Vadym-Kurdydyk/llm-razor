# Finding data and checking licenses

## Where to look

**In the project, first.** Glob for `*.jsonl`, `*.csv`, `*.parquet`, `*.db`, `*.sqlite` and for folders named `logs`, `data`, `exports`, `fixtures`. Then look in the code for database tables and columns that store AI output next to a later edit: a pair such as `ai_category` and `final_category` is a labelled dataset. Search tools often skip gitignored files, so look for those by name.

**Pretrained models.** Hugging Face model pages, the documentation of established libraries, and national or language-specific institutes for less common languages.

**Open datasets.** Hugging Face datasets, Zenodo, OpenML, Kaggle, the UCI repository, government open-data portals, and the paper that introduced the task. For less common languages or crafts, try archives, museums and universities.

## Checking a source

Open the page and record:

| Item | What to look for |
|---|---|
| Size | Items per class, not only the total. A large set with 12 examples of your main class is a small set. |
| License | Copy the line. Check the dataset itself, not just the repository that hosts it. |
| Origin | Scraped content may carry rights the uploader could not give away. If the origin is not stated, say so. |
| Labels | Made by people, by rules, or by another model? |
| Date | Products, slang and prices age quickly. Handwriting does not. |
| Match | Compare five real inputs from the project with five from the dataset. |

## Reading licenses

This is a first check, not legal advice. Say so in the report when a decision depends on it.

| License | Commercial use | Watch for |
|---|---|---|
| MIT, BSD, Apache-2.0 | Yes | Keep the notice |
| CC0, public domain | Yes | |
| CC BY | Yes | Attribution |
| CC BY-SA | Yes | Adapted material you share must use the same license |
| CC BY-NC, "research only" | No | Common for academic datasets |
| CC BY-ND | Unclear | Adapted versions may not be shared |
| GPL, AGPL (code or weights) | Yes | Conditions when you distribute, and for AGPL when you offer it over a network |
| Custom model license | Read it | Limits on use, size of company, or training other models |
| None stated | Treat as no | Ask the author |

A model has its own license, separate from the data it was trained on. Report both when both are stated.

## Training on LLM outputs

Before a plan uses LLM outputs as training labels, open the provider's current terms and quote the relevant line with a link and date. Many providers restrict using outputs to build competing models. Whether a narrow classifier counts depends on the wording, so quote it and let the user decide.

## Labelling new data

- Let the LLM draft and a person correct. This is faster than labelling from nothing, but people tend to accept drafts, so have a second person label some items without seeing the draft.
- Set aside the test set first, picked at random and checked by a person. Never train on it.
