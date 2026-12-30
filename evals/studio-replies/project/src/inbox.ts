import type { Pool } from "pg";
import { draftReply } from "./draftReply.js";

/** Called for every new customer message. The draft waits in the inbox until a host sends it. */
export async function onNewMessage(db: Pool, messageId: string): Promise<void> {
  const { rows } = await db.query("SELECT * FROM message_context($1)", [messageId]);
  const { message, thread, customer, bookings, studio } = rows[0];
  const draft = await draftReply(message, thread, customer, bookings, studio);
  await db.query("UPDATE messages SET draft = $1 WHERE id = $2", [draft, messageId]);
}

/** Called when a host presses send. Keeps the draft and the text that was really sent. */
export async function onSend(db: Pool, messageId: string, finalText: string): Promise<void> {
  await db.query("UPDATE messages SET sent = $1, sent_at = now() WHERE id = $2", [finalText, messageId]);
}
