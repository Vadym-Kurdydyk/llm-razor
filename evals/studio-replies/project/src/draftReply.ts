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
    max_tokens: 700,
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
  const block = response.content[0];
  return block.type === "text" ? block.text : "";
}
