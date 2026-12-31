const WRITER_URL = process.env.NOTICE_WRITER_URL;
const MODEL = "notice-writer";

const PROMPT = `You write one disruption notice for passengers booked on a Skerry Line sailing.

Read the skipper radio log. Return a JSON object with:
- delay_min: delay in whole minutes, or 0 if the sailing is cancelled
- notice_text: the text message sent to every booked passenger
- reasoning: two sentences on why this wording fits the log

The notice should say what happened and what the passenger should do next.

Radio log:
{log}
`;

export async function writeNotice(radioLog) {
  const response = await fetch(WRITER_URL, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      model: MODEL,
      max_output_tokens: 700,
      input: PROMPT.replace("{log}", radioLog),
    }),
  });

  if (!response.ok) {
    throw new Error(`notice writer returned ${response.status}`);
  }

  const payload = await response.json();
  return JSON.parse(payload.output);
}
