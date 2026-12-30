import type { Pool } from "pg";
import { categorise } from "./categorise.js";

/** Called when a station uploads a photo. Staff often retake a photo, and every upload lands here. */
export async function onUpload(db: Pool, itemId: string, jpeg: Buffer): Promise<void> {
  const category = await categorise(jpeg);
  await db.query("UPDATE items SET category = $1 WHERE id = $2", [category, itemId]);
}

/** Called when a traveller collects an item. */
export async function onCollected(db: Pool, itemId: string, category: string): Promise<void> {
  await db.query("UPDATE items SET confirmed_category = $1, collected_at = now() WHERE id = $2", [category, itemId]);
}
