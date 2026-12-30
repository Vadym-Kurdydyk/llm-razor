import Anthropic from "@anthropic-ai/sdk";
import type { Booking, Customer, Message, Studio } from "./types.js";
import { STYLE_GUIDE } from "./styleGuide.js";

const client = new Anthropic();

export async function draftReply(
  message: Message,
  thread: Message[],
  customer: Customer,
  bookings: Booking[],
  studio: Studio,
): Promise<string> {
  const response = await client.messages.create({
    model: "claude-opus-5-6",
    max_tokens: 2000,
    messages: [
      {
        role: "user",
        content: `${STYLE_GUIDE}

Studio: ${JSON.stringify(studio)}
Customer: ${JSON.stringify(customer)}
Their bookings: ${JSON.stringify(bookings)}
Earlier messages: ${JSON.stringify(thread)}

New message:
${message.text}

Write the reply in the language of the new message.`,
      },
    ],
  });
  const text = response.content.find((block) => block.type === "text");
  if (!text) throw new Error(`No reply text for message ${message.id}`);
  return text.text;
}
