**Nothing in this project has to stay on an LLM.** The single Claude call does two jobs, and both can go before April. The full answer is in `report.md`; I didn't change any project code.

| Job | Verdict | Why |
|---|---|---|
| Advice paragraph | **Delete** | It is only stored and exported. Volunteers receive the inspector's letter instead. |
| Grade A–E | **Replace** with a small local classifier, after one test | You already have 2,400 inspector grades to train it on. |
| Letter | **Leave alone** | Inspectors write it, so no LLM is involved. |

**How the grades compare with the inspectors', on last season's notes:**
- **Old phrase list:** 40% correct.
- **Claude:** 85% correct.
- **Classifier:** 100% correct on wording like last season's.

**Don't expect 100% in April.** The 2,400 notes use only 60 distinct descriptions of a hive, 30 in each language. On wording that was completely new to it, the classifier got only 2–11% right. It therefore needs a "no grade" option that passes unsure notes to a person. In my tests that caught nearly all the unfamiliar notes, but I can't tell how many April notes would go ungraded.

**Back up `data/notes.csv` now.** It holds the training notes and grades, and running the export in this copy would wipe it and then crash.

**Assumptions that could change the verdict:**
- The early grade helps decide which hives to visit first. If nobody uses it, delete it too.
- Someone has time to read the ungraded notes.

**Test the grade first, in January.** Ask a few people, including Vale speakers, to write about 50 notes in their own words, each for a grade they pick. This needs no open hives. If it goes well, I estimate 3–5 developer days in total, including the test. If not, the fallback for April is people reading every note.

Also check a few rows against the original submissions. Only 60 descriptions is surprisingly few for notes written in people's own words, and if the export was tidied, these results say little about real notes.