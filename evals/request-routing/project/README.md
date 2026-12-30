# City Desk

Residents report problems through a web form ("streetlight out on Alder Road"). City Desk sends each report to the right department and pages the duty officer when something is dangerous.

- About 40,000 reports a month
- Each report goes to Claude once, in `app/router.py`
- Department staff can move a report if it landed in the wrong place. The department that closes the report is saved.

## Why we are looking at this

The API bill grew with the number of reports, and residents wait a few seconds for the confirmation page. We would like it cheaper and faster. One backend developer can spend about two weeks on it. There is no fixed deadline.

A report in the wrong department loses about a day. A dangerous report that is not flagged is much worse.

## Data

`data/requests.csv` is a random export of 3,000 closed reports from the last 12 months. `data/streets.csv` is the official street list.
