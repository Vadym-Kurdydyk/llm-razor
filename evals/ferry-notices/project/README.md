# Skerry Line notices

Skerry Line runs passenger ferries between Skerry, Holm, Voe and Linga. When a sailing is delayed, cancelled, or sent to another pier, every booked passenger gets a text. The skipper files the incident as a free-text radio log. The harbour office does not turn that log into a form before the notice goes out.

- About 25 incidents a day from November to March, and fewer from April to October
- One notice is written per incident and sent to each booking on that sailing
- Pier staff see the same text on the board feed
- Passengers use the notice to decide whether to wait, which pier to walk to, whether a dog can board, and whether an onward bus, train, or connecting ferry is still worth catching

Skippers write the log for the harbour office, in whatever order the trip allows. Cause, missed connections, step-free boarding and animals often land in the same log.

## Why we are looking at this

The operations manager wants the bill for the notice writer down before the winter peak. I am the only developer on this, and I can give it a few days. We do not have a copywriter. We also cannot put someone on the desk in the evening: the notice has to go out within a few minutes of the radio log, including when the office is closed.

Until the end of 2025 the desk sent one of the texts in `templates/`. `src/legacy.js` is that sender. Since January 2026, `src/dispatch.js` sends the radio log through `src/notify.js`.

## Data

`data/incidents.csv` is an export from the operations system. One row per incident, including the radio log and the delay the timetable system recorded.

`data/bookings.csv` is the bookings on those sailings.

`data/notices.csv` is the notices that were sent for this sample. `era` is `template` or `llm`. `staff_rewrite` is filled when the desk changed the text; the rewritten text is what the passenger received. `complaint_code` is filled when the passenger complained.
