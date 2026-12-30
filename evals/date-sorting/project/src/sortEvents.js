import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();

const PROMPT = `Here is a JSON list of events. For each event:
1. Turn "when" into an ISO date (YYYY-MM-DD). Day comes before month. If the year is missing, use the next time that date comes round after TODAY.
2. Remove events that are in the past.
3. Remove duplicates (same title and same date).
4. Sort by date, then by title.
Return only the JSON list, with the same fields plus "date".`;

/** Returns the events with an ISO "date", sorted, without past events or duplicates. */
export async function sortEvents(events, today = new Date()) {
  const response = await client.messages.create({
    model: "claude-sonnet-5-6",
    max_tokens: 16000,
    messages: [
      {
        role: "user",
        content: `${PROMPT}\n\nTODAY: ${today.toISOString().slice(0, 10)}\n\n${JSON.stringify(events)}`,
      },
    ],
  });
  const text = response.content.find((block) => block.type === "text").text;
  return JSON.parse(text);
}
