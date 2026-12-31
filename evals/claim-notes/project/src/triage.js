"use strict";

const MODEL = "quillmoth-medium";
const ENDPOINT = "https://api.quillmoth.example/v1/complete";

const PERILS = [
  "fire",
  "theft",
  "storm",
  "freeze",
  "escape_of_water",
  "impact",
  "glass",
  "accidental_damage",
];

const PROMPT = `You read a home insurance claim written by the policyholder.

Peril codes:
- fire: fire, smoke, flames
- theft: theft, burglary, items taken
- storm: storm, gale, lightning, rain driven in by wind
- freeze: frozen or burst pipes after a freeze
- escape_of_water: leaks, burst pipes, overflowing appliances, other than freeze
- impact: a vehicle or a falling object striking the home
- glass: broken windows, doors, or glass panels
- accidental_damage: something dropped, knocked over, or spilled

Return JSON with these fields:
- peril_code: one of the codes above
- reserve_note: one or two sentences on how large the opening reserve should be and why

Claim:
{claim}
`;

async function classify(claimText) {
  const response = await fetch(ENDPOINT, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      authorization: "Bearer " + process.env.QUILLMOTH_API_KEY,
    },
    body: JSON.stringify({
      model: MODEL,
      max_tokens: 400,
      prompt: PROMPT.replace("{claim}", claimText),
    }),
  });
  if (!response.ok) {
    throw new Error("triage request failed: " + response.status);
  }
  const body = await response.json();
  const parsed = JSON.parse(body.text);
  if (!PERILS.includes(parsed.peril_code)) {
    throw new Error("unknown peril_code: " + parsed.peril_code);
  }
  return {
    peril_code: parsed.peril_code,
    reserve_note: parsed.reserve_note,
  };
}

module.exports = { classify, PERILS, MODEL };
