# Brindle Water call intake

Brindle Water supplies drinking water to about 180,000 homes. Customers call one number for leaks, supply problems, meters and bills. The phone system writes a speech-to-text transcript of each call, and the agent desktop opens that call while the customer is still on the line.

- About 900 calls a day, seven days a week
- Each transcript goes to the model once, in `src/intake.ts`, before the agent picks up
- At wrap-up the agent picks one of 20 reason codes. That code is saved on the call as `agent_reason`
- Field teams work from a work-order type. The type on the job is the one chosen when the call was opened

## Why we are looking at this

The model bill has grown with call volume, and the contact-centre lead wants it down this quarter. Two backend developers can spend six weeks on this. We can host a small classifier on the machines that already run the desktop. We cannot take on a long labelling project.

A wrong work-order type sends the wrong crew, and the job is booked again the next day. Agents say the short brief at the top of the screen is how they start the call without reading the whole transcript. Coaches sit with agents and listen to a sample of live calls each week. They do not score the brief that was stored with the call, and we have never kept a score for it.

## Data

`data/calls.csv` is an export of 12,000 calls. Each row has the transcript, the reason the model returned, the reason the agent chose at wrap-up, and the brief the model wrote.

`data/work_orders.csv` is the list the field teams use: reason code, work-order type, and a short description of the reason.
