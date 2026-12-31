# Marrowick hive notes

The county bee inspectorate asks volunteer beekeepers for a short note on each hive before the spring round. An inspector later opens the hive and records a grade from A to E. The grade decides whether the yard is left alone, visited again, or closed.

Last season we took in 2,400 notes. Volunteers write in their own words. Some notes are in English and some are in Vale, the county's second language. The `language` column marks which.

## What runs today

Each note goes through `grading/grade.py`, which calls Claude and asks for a `grade` and an `advice` paragraph. The grade is stored on the visit. The advice is stored with it.

Last spring, before the Claude step, we shipped `keywords.csv`. It is a fixed list of phrases, each tied to a grade. On the closed visits it disagreed with the inspector on a large share of the notes, so we stopped using it for the grade. The phrase list is still in the repo.

After the inspector opens the hive, the inspector writes the letter to the volunteer. Those letters are in `data/letters.csv`. The grade on the letter is the grade recorded at the hive.

## Why we are asking

The Claude contract ends in March, and the county will not renew it. The seasonal clerk wants the Claude step gone before the April round. We have one developer, two days a week, and that person also looks after the permit site. Inspectors will not re-read last year's notes, and the hives stay shut until April, so we cannot collect any new grades this winter.

A wrong grade means a weak hive is left, or a healthy yard is visited for nothing. The letter is what the volunteer actually receives.

## Data

`data/notes.csv` is every closed visit from last season: the volunteer note, the language, the grade the old phrase list gave, the grade Claude gave, the advice Claude gave, and the grade the inspector recorded after opening the hive.

`data/letters.csv` is the letter sent for each of those visits.

`keywords.csv` is the phrase list from last spring.
