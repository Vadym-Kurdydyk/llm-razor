/** Posts one prompt to the model gateway and parses the JSON reply. */

const GATEWAY = process.env.MODEL_GATEWAY ?? "http://model-gateway.internal/v1/complete";
const MODEL = "bw-call-1";

export type ModelJson = {
  reason: string;
  work_order: string;
  brief: string;
};

export async function completeJson(prompt: string): Promise<ModelJson> {
  const response = await fetch(GATEWAY, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      model: MODEL,
      max_tokens: 400,
      prompt,
    }),
  });

  if (!response.ok) {
    throw new Error(`model gateway returned ${response.status}`);
  }

  const body = (await response.json()) as { text: string };
  const parsed = JSON.parse(body.text) as ModelJson;
  if (!parsed.reason || !parsed.work_order || !parsed.brief) {
    throw new Error("model reply was missing reason, work_order or brief");
  }
  return parsed;
}
