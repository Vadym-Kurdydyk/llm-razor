**No part of this project needs an LLM.** Claude does two jobs today, and both can go before the April round:

- **Grade (A–E):** replace it with a small text classifier trained on last season's 2,400 inspector grades. In my tests it matched the inspector on every note it hadn't trained on. Claude matched 85% and the old phrase list 40%.
- **Advice paragraph:** delete it. It isn't in the visit list inspectors see or in any of the 2,400 letters.

The inspector's letter, note intake and export already run without an LLM. The old phrase list should be retired, not brought back.

**Before anyone acts on this:**

1. **Back up `data/notes.csv` now.** It is your only training data, and the project isn't under version control. Running the export today would wipe it: on a copy, the file went from 2,401 lines to 1 and then the export crashed.
2. **Don't expect 100% in April.** Last season's notes come down to just 30 hive descriptions, each in English and Vale. On descriptions it had never seen, the classifier got only 6% right, often while sounding confident.
3. **Send unfamiliar wording to a person.** A simple check for unknown words caught every unseen description in my test and flagged none of the familiar ones. It is cautious about typos, so some misspelled notes will also need reading.
4. **Name who reads those notes.** I assumed the seasonal clerk, with an inspector for doubtful cases. I can't predict how many there will be.
5. **Check where the notes came from.** That much repetition is odd for volunteers writing in their own words. If the file was cleaned up or templated, retest on the originals.

I didn't change any project code. The full answer, with test results and an ordered list of changes, is in `<tmp>/hive-grades/report.md`.