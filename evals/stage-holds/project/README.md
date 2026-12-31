# Lantern Playhouse — seat holds

I run the box office at Lantern Playhouse. Patrons ask us to hold seats, and this code reads each request and books the seats.

Patrons write to us in their own words. Someone asks for three seats on the Friday of *The Wren Letter*, someone else wants the Saturday matinee and says they are bringing a child. The request arrives as an email to the holds inbox. `src/hold.ts` reads the message and books whatever seats come back.

- About 600 hold requests a week, more in the two weeks before a new show opens
- One performance at a time: a show on a date, in our single auditorium
- A hold is released if the patron has not paid by the day before the performance
- I and one part-time assistant work the holds inbox in the morning

## House rule

Everyone in a party sits together. The seats in one hold are next to each other, in the same row, with no empty seat between them. Ushers cannot move people once the house is open, and a party split across rows complains at the door.

## Why I am asking

The bill for reading these messages has gone up with the season, and some holds come back wrong. A patron then writes again, or finds out at the door. I can pay a contractor for ten days of work. I cannot look after a model afterwards. I sell tickets and answer the phone; I do not train software, and nobody else here does either.

A hold that has to be redone costs me a phone call. A party seated apart costs us the evening.

## Data

`data/seats.csv` is the house map: every seat, its row, and its place in that row.

`data/holds.csv` is what is already held or sold for the performances still ahead.

`data/messages.csv` is 2,000 recent hold requests. `raw_text` is the message as it arrived. `llm_seat_ids` is what the current code booked. `staff_seat_ids` is the hold we left in place when the request was closed. `status` is `held` when seats were booked and `staff_queue` when the request was set aside for me to answer by hand.

`data/shows.csv` lists the show codes.
