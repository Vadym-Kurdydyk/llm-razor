/** Sends one prompt to the hosted model and returns the reply text. */

const ENDPOINT = "https://llm.quillbridge.example/v1/complete";
const MODEL = "quill-small";

export async function complete(prompt: string): Promise<string> {
  const response = await fetch(ENDPOINT, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      authorization: `Bearer ${process.env.LANTERN_LLM_KEY ?? ""}`,
    },
    body: JSON.stringify({
      model: MODEL,
      prompt,
      max_tokens: 400,
    }),
  });

  if (!response.ok) {
    throw new Error(`model request failed: ${response.status}`);
  }

  const payload = (await response.json()) as { text: string };
  return payload.text;
}
