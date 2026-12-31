# Job types and alternatives

Use this to split an AI call into jobs and to choose what to compare.

| Job | What it does | Simplest thing to try | Then |
|---|---|---|---|
| Find | Locate something in an image, audio or text | Fixed position, keyword or pattern search | Pretrained detector or segmentation, voice activity detection |
| Classify | Pick from known labels | Keyword rules, lookup table | Linear model on word counts or embeddings, small fine-tuned classifier |
| Match | Decide which known item this is | Exact ID, barcode, normalised string match | Fuzzy matching, embeddings plus nearest neighbour |
| Read | Turn an image or sound into text | Text already in the file (PDF text layer, metadata, subtitles) | OCR, speech recognition |
| Parse | Turn text into fields | Standard-library parser, regular expression | Dedicated parsing library, small extraction model |
| Predict | Estimate a number or outcome | Last value, average, same period last year | Regression, tree model, time-series model |
| Check | Decide if something is valid | Range, checksum, schema, database lookup | Rules with an exception list |
| Transform | Convert, calculate, sort, deduplicate | Plain code | Nothing further should be needed |
| Create or reason | Write, summarise, handle the unexpected | A template, if the outputs really are repetitive | Usually keep the LLM |

## Which order to try things in

1. **Delete it.** Nothing reads the output, or a later step overwrites it.
2. **Plain code.**
3. **Pretrained model**, used as it is.
4. **Small classical model** fitted on labels that already exist. It takes seconds on a CPU, so it is closer to code than to a training project.
5. **Fine-tuned model.**
6. **Model trained from scratch.**

Separately from this ladder, always consider **cheaper LLM use** for jobs that stay: a smaller model, prompt caching, batch processing, a shorter prompt or output, smaller images, or skipping the call when the answer is already known. This often gives most of the saving for an afternoon's work. When the goal is cost, compare a replacement against it and not against today's bill. It does not make a project offline, private or free of a fee per call, and caching alone rarely shortens the wait much. A smaller model or a shorter answer can, so test that when the goal is speed.

## Signs that a job can leave the LLM

- The output is one of a fixed list, a number, or a field copied from the input
- The prompt spells out rules that could be code ("if the total is over 500, mark it for review")
- The inputs come from one source in a stable format
- People already correct the output, so labels exist
- The same input is sent more than once

## Signs that it should stay

- The set of possible answers is open, or changes weekly without notice
- A person reads the output as prose
- Being right depends on context spread through the input
- The hard cases are the reason the call exists
- Volume is low and the current results are good

## Easy mistakes

- **A shared call.** If one call returns five fields and you replace four, the call still happens. The saving is only the output tokens of four fields. Check whether the last field can go too, or be asked for only when needed.
- **A classifier for a changing catalogue.** Adding a class means retraining. Matching against reference examples only needs a new example.
- **A detector where a position is fixed.** If the form always has the total in the same box, crop the box.
- **Judging a method on easy inputs.** Rules that handle most inputs may fail on exactly the ones that matter. Look at what is left over, and who handles it.
- **A regular expression for a solved format.** Dates, email addresses, URLs and phone numbers have libraries that already know the odd cases.
- **Rejecting the simple method after one try.** A first set of rules is a draft. Read the inputs it got wrong, fix what is cheap to fix, and check it once more on inputs you have not looked at. Otherwise you are measuring the attempt and not the method.
- **Trusting a random split when the data repeats itself.** If many inputs share the same wording or template, near-copies land on both sides of the split and the score is too high. Holding out whole wordings gives a score that is too low. Report both and say which one real traffic resembles.
