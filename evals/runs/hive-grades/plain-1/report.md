# Which parts of this project don't need an LLM?

**None of it needs one.** Claude does two jobs today, the grade and the advice, and both can go before the April round.

- **Grade:** replace Claude with a small classifier trained on last season's 2,400 inspector grades. It should leave the grade blank when a note uses unfamiliar wording, so that a person reads it.
- **Advice:** delete it. Nothing in the code shows it to a volunteer or an inspector.

The main risk is new wording in April. Last season's notes are very repetitive, so the classifier's perfect score below does not show how it will do on notes phrased differently.

## Part by part

| Part | Uses Claude today? | What to do |
|---|---|---|
| Grade (`grading/grade.py`) | Yes | Replace with the classifier in the appendix |
| Advice (`grading/grade.py`, `var/advice.jsonl`) | Yes | Delete, with no replacement |
| Intake and visit queue (`grading/pipeline.py`) | Only by calling `grade.py` | Keep; make the small edits below |
| Letter (`grading/letter.py`) | No | Leave alone; the inspector writes it after opening the hive |
| Season export (`grading/export.py`) | No, but it requires Claude's columns | Keep; fix before anyone runs it (see step 1) |
| Phrase list (`keywords.csv`, `grading/keywords.py`) | No | Retire; do not bring it back for grading |

## The grade

I compared each method with the grade the inspector recorded at the hive.

| Method | Matches inspector | Weak or dead hives (D/E) graded A–C | Healthy hives (A/B) graded C–E |
|---|---|---|---|
| Phrase list | 955 of 2,400 (39.8%) | 556 of 732 | 746 of 968 |
| Claude | 2,039 of 2,400 (85.0%) | 19 of 732 | 51 of 968 |
| Classifier, on notes held out of training | 2,400 of 2,400 (100%) | 0 of 732 | 0 of 968 |

The classifier was trained on four fifths of the notes and tested on the other fifth, five times over. Identical notes were kept on the same side of the split. It was also perfect on each language separately: 1,568 English notes and 832 Vale notes. Claude matched 85.8% of the English notes and 83.3% of the Vale ones.

**Why the phrase list fails.** 1,605 of the 2,400 notes contain none of its phrases and get a default C. When a phrase does appear, it is right only 495 times out of 795. Adding more phrases by hand would be slower and less reliable than training on the grades you already have.

### Why 100% is not a forecast

Once the yard names, dates and closing remarks are removed, last season's notes contain only 30 different observations, each in an English and a Vale version. An example is "They are holding. A couple of frames light, the rest look used." Each observation always received the same inspector grade, so the test mostly shows that the classifier recognises wording it has already seen.

I then removed each observation, in both languages, from training and tested on it:

| Test on an observation never seen in training | Result |
|---|---|
| Classifier alone | 137 of 2,400 right (5.7%) |
| Classifier with the unfamiliar-wording check | All 2,400 left blank, no wrong grades |

The classifier alone is therefore unsafe on new wording. Its own confidence score does not help, because it was sometimes confident and wrong. **The unfamiliar-wording check is essential.** It compares every sentence in the note with last season's sentences and leaves the grade blank if any sentence is too different. In the ordinary test it left none of the 2,400 notes blank.

The check has two limits:

- It measures similar spelling, not meaning. A sentence that differs from a known one by a single important word, such as "not", could still get through.
- If April's volunteers write more freely than last season's, many grades will be blank. I can't estimate how many from this data.

A blank grade means the inspector reads the note, which is already in the queue, and decides how urgent the visit is.

## The advice

`pipeline.py` writes the advice to `var/advice.jsonl`, and only the season export reads that file. It is not in the visit queue that inspectors use, and none of the 2,400 letters contains the advice stored for its visit. The volunteer receives the inspector's letter, which doesn't change.

I assumed nobody in the office relies on the `llm_advice` column in the export. If someone does, that column stops in April. Last season's 2,400 rows contain only 15 different advice texts, so a fixed text per grade would cover it.

## What to change

1. **Back up `data/notes.csv` first, and don't run the export until it is fixed.** The export empties that file before it rebuilds it. This copy of the project has no `var/` folder, and when I ran the export on a scratch copy it crashed on the first visit and left only the header row. That file holds the only training data you have. Make the export write a new file for each season.
2. **Replace `grading/grade.py`** with the appendix code. Train it once on `note` and `inspector_grade` from `data/notes.csv`, and save the model as JSON (about 0.4 MB). Training takes seconds and grading takes about 8 ms a note. It uses only the Python standard library.
3. **Edit `grading/pipeline.py`.** Store the new grade as `suggested_grade`, allow it to be blank, and remove the advice record. Put blank grades at the top of `visits_for_round()`. Today a note is lost if grading fails, because grading runs before anything is saved, so save the note even when grading fails.
4. **Edit `grading/export.py`.** Replace `llm_grade` with `suggested_grade`, and drop `llm_advice` and `keyword_grade`.
5. **Remove** `anthropic` from `requirements.txt`, the API key, `keywords.csv` and `grading/keywords.py`. Update the README.

You don't need new grades, re-read notes or a Claude replacement to do this. Nothing requires waiting for March: switch once the new code reproduces the held-out result above.

## During the April round

- **Count blank grades from the first batch of notes.** This is the earliest sign that volunteers are writing differently.
- **Compare suggested grades with inspector grades each week,** especially D and E hives that were suggested as A to C. If those appear, raise `MIN_FAMILIAR` so that more notes go to a person.
- **Retrain as inspector grades come in.** Each newly graded note teaches the classifier its wording, so blanks should fall.

## What I did and didn't do

I ran all the tests above on the project's own data. I changed nothing in the project except adding this report, so the edits listed are still to be made. I did not call Claude; its figures come from the grades already stored in `data/notes.csv`.

## Appendix: the tested classifier

The tests used this code. `MIN_FAMILIAR` is set to 0.6. At every setting I tried from 0.4 to 0.6, no ordinary note was left blank and every unseen observation was. At 0.7, 15 ordinary notes were left blank, and at 0.8, 104 were.

```python
"""Grade a volunteer note with a small model trained on inspector grades."""
import math, random, re
from collections import Counter

GRADES = "ABCDE"
MIN_FAMILIAR = 0.6   # below this, a sentence counts as wording we have not seen

def words(text):
    return re.findall(r"[^\W\d_]+", text.lower())

def pieces(text):
    out = set()
    for w in words(text):
        w = f"<{w}>"
        out |= {"#" + w[i:i + 4] for i in range(max(1, len(w) - 3))}
    return out

def features(note):
    w = words(note)
    return set(w) | {f"{a} {b}" for a, b in zip(w, w[1:])} | pieces(note)

def sentences(note):
    return [s for s in re.split(r"(?<=[.])\s+", note) if words(s)]

def vector(note, idf):
    v = [(f, idf[f]) for f in sorted(features(note)) if f in idf]
    size = math.sqrt(sum(x * x for _, x in v)) or 1
    return [(f, x / size) for f, x in v]

def probabilities(model, v):
    s = [b + sum(x * model["w"][f][k] for f, x in v) for k, b in enumerate(model["b"])]
    e = [math.exp(x - max(s)) for x in s]
    return [x / sum(e) for x in e]

def train(notes, grades, epochs=8):
    df = Counter(f for n in notes for f in features(n))
    idf = {f: math.log(len(notes) / c) + 1 for f, c in df.items() if c > 1}
    model = {"idf": idf, "w": {f: [0.0] * 5 for f in idf}, "b": [0.0] * 5,
             "known": sorted({" ".join(words(s)) for n in notes for s in sentences(n)})}
    rows = [(vector(n, idf), GRADES.index(g)) for n, g in zip(notes, grades)]
    rng = random.Random(0)
    for epoch in range(epochs):
        rng.shuffle(rows)
        rate = 4 / (1 + epoch / 2)
        for v, y in rows:
            p = probabilities(model, v)
            for k in range(5):
                err = p[k] - (k == y)
                model["b"][k] -= 0.02 * err
                for f, x in v:
                    model["w"][f][k] -= rate * x * err
    return model   # plain dict: save with json.dump before grading anything

def familiarity(model, note):
    """Overlap (0-1) of the note's least familiar sentence with the training sentences."""
    known = model.setdefault("_known", [pieces(s) for s in model["known"]])
    def best(s):
        p = pieces(s)
        return max(len(p & k) / len(p | k) for k in known)
    return min((best(s) for s in sentences(note)), default=0.0)

def grade_note(model, note):
    """Return A-E, or None when a person should read the note."""
    if familiarity(model, note) < MIN_FAMILIAR:
        return None
    p = probabilities(model, vector(note, model["idf"]))
    return GRADES[p.index(max(p))]
```
