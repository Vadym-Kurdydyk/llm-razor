# Pebble & Co. Home — first notice

Policyholders open a home claim in the portal and write one to four sentences about the damage. Examples from last week: "water through the ceiling after the thaw", "burst pipe in the loft", "the pane in the back bedroom cracked in the night".

We assign a peril and open a reserve the same day. An adjuster visits, usually within a few days, and sets the peril code that stays on the claim. There are eight codes: `fire`, `theft`, `storm`, `freeze`, `escape_of_water`, `impact`, `glass`, `accidental_damage`.

- About 400 claims a week
- Each new claim goes through `src/intake.js`, which calls the model in `src/triage.js`
- The portal waits on that call before it shows the claim number
- `src/reserve.js` opens the reserve from the peril code. The amounts are in `data/reserves.csv`
- After the visit, `src/close.js` stores the adjuster's code. If it differs from the first pass, the reserve is set again from `data/reserves.csv` for the adjuster's code
- A wrong first-pass code leaves the reserve at the wrong amount until the visit

## Why we are looking at this

The model bill grew with the number of claims, and policyholders sit on the confirmation page for a few seconds. The claims lead, Mara Ellison, wants a cheaper first pass.

A contractor can spend three weeks on this. They can call a hosted small-model API. They cannot run a training cluster. Nobody on the claims team trains models. There is no fixed deadline beyond those three weeks.

Last year we shipped phrase lists in `rules.json`, matched by `src/keywords.js`. The export still has the code those lists produced. The live path has used the model since January.

## Data

`data/claims.csv` is 5,000 closed claims from 2026. Each row has the portal text, the peril the first pass assigned, the code from the phrase lists, the code the adjuster set, the reserve opened on the day, and the reserve after the visit.

`data/reserves.csv` is the opening amount for each peril code.
