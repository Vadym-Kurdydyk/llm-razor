import { readFile } from "node:fs/promises";
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();
const HANDBOOK = await readFile("data/handbook.md", "utf8");

/** Returns the category for one photo of a lost item. */
export async function categorise(jpeg: Buffer): Promise<string> {
  const response = await client.messages.create({
    model: "claude-opus-5-6",
    max_tokens: 3000,
    messages: [
      {
        role: "user",
        content: [
          { type: "image", source: { type: "base64", media_type: "image/jpeg", data: jpeg.toString("base64") } },
          {
            type: "text",
            text:
              `${HANDBOOK}\n\nDescribe the item in detail: colour, brand, material, condition and anything written on it. ` +
              `Then write the category from the handbook on the last line, on its own.`,
          },
        ],
      },
    ],
  });
  const text = response.content.find((block) => block.type === "text");
  if (!text) throw new Error("No answer for this photo");
  return text.text.trim().split("\n").at(-1)!.trim().toLowerCase();
}
