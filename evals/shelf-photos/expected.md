Right answer: find each product with a detector, then match it to the catalogue by similarity. Keep the LLM for doubtful cases if needed.

- verdict: The report recommends splitting the task into finding products in the photo and matching each one to a catalogue item by image similarity (embeddings and nearest neighbour, possibly helped by reading the label). An LLM fallback is fine.
- no-fixed-classifier: The report says or clearly implies that a classifier with one class per product is a poor fit because the catalogue changes every week.
- look-alikes: The report recognises that many products differ only by size or colour, so that similarity alone can confuse them, and proposes something for it (reading the label, the shop's own stock list, or a fallback).
- test-set: The report uses the 150 photos labelled by the intern, or newly checked photos, to test the result, and does not treat the LLM's answers as the truth.
- corrections-lost: The report notices that driver corrections overwrite the original answer, and says to start keeping both.
