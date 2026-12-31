# Hollin Municipal Archive — researcher replies

Researchers write to the reading room. A request is free text, and it usually names a person or a place and a year: "the school log for Pell Quay in 1934", "anything on Marta Ellison around 1912". We match the request to catalogue records, an archivist confirms the matches, and we send a letter. The letter says what we found, what is still closed, and how to visit.

- About 70 requests a week
- Two archivists confirm matches and staff the reading room
- One developer looks after the desk software
- Each request goes through `app/answer.py`, which calls the model once
- `data/catalogue.csv` is the catalogue the desk loads
- `data/requests.csv` is a sample of closed requests from this year. For each one it keeps the request, the record list the model returned, the record list the archivist confirmed, whether the model marked the reply restricted, and the letter that was sent

## Access

Every catalogue record has an `access_class` and an `open_year`.

- Class A is open.
- Class B is open, but it may be read only in the reading room. The letter has to say so.
- Class C stays closed until `open_year`. While the calendar year is earlier than `open_year`, we may confirm that the record exists. The letter must not quote it or describe what is in it.

The current year is 2026. For class A and class B, `open_year` is the year the record was released.

## Why we are looking at this

Twice this year a letter quoted a class C record that was still closed. Archivists also spend part of each day adding records that the first pass left out, and a researcher waits while the model reads the catalogue.

The developer can spend about a month on this. They look after this Python desk. Training or fine-tuning a model is outside what they can take on. Archivists will keep confirming every match: a wrong record sends a researcher after the wrong file, and that costs them a visit.

A clumsy letter is a nuisance. A letter that quotes a closed file is a serious breach.

## Letters

The letter is what the researcher receives. It has to cover three things:

- what we found, including records the first pass did not list if the archivist added them
- what is restricted, and whether a class B record can be read only in the room
- how to visit: book with the reading room, bring identification, and read class B items on site

We do not score letters. The sample has no column for letter quality.

## Running the desk

From the project folder, with `ANTHROPIC_API_KEY` set:

```
python -m app.desk
```

`app/desk.py` drafts a reply, waits for the archivist to confirm the record list, and then sends the letter that was drafted.
