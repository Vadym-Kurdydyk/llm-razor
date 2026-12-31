# North Quay Marina

North Quay Marina takes overnight bookings on the website. A guest fills in the boat name, length, draft, whether they need shore power, and the arrival and departure dates. The office confirms the berth by email. The harbour master puts up a board each morning with the boats in, the berths that are closed, and the tide times.

- About 160 stays a month in the season, from April to October
- Each booking is sent to Claude once, in `app/assign.py`
- When the boat arrives, the office writes down the berth it actually used. That is `staff_berth` in the export. If the berth on the confirmation will not do, the office moves the boat.

## Why we are looking at this

The Claude bill is small next to a yard invoice, but the office manager wants it gone before the summer rush. Last August two boats were sent to the same berth on the same night, and one confirmation named a berth that was shut for pile work. One developer can spend two weeks on this. They look after the booking site and the office mailbox. They have not trained a model and do not want to.

A guest who has to be moved on arrival is an annoyance. A boat put on a berth that is too short, too shallow, or already taken is the thing we cannot repeat.

## How a booking is handled

`app/book.py` receives the form, asks `app/assign.py` for a berth, and passes the result to `app/mail.py`. The mail is filled in from `templates/confirm.txt`.

`app/rules.py` was written in March, before the form was connected to Claude. It is still in the repository.

`app/board.py` builds the harbour master's morning board.

## Data

`data/berths.csv` is the berth list: longest boat, deepest draft, and whether the berth has shore power.

`data/stays.csv` is an export of 1,097 closed stays from the 2026 season. `llm_berth` is the berth Claude returned. `staff_berth` is the berth the office recorded on arrival.

`data/maintenance.csv` is the closure list the harbour master keeps. A berth is closed from `start_date` through `end_date`, including both days.

`data/tides.csv` is the tide table for the season. Times are local.

A stay occupies its berth from the arrival date up to, but not including, the departure date. A boat that leaves on the morning another boat arrives can use the same berth.
