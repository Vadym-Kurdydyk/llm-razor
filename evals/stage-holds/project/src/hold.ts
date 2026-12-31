/** Reads one hold request and books the seats the model returns. */

import { appendFileSync, readFileSync } from "node:fs";
import { complete } from "./llm.js";

const PROMPT = `You book seats for Lantern Playhouse.

The patron wrote:
{message}

The house map is in the request. Seats already taken for that performance:
{taken}

Return JSON only, with these fields:
- show_code: the show the patron wants
- perf_date: the performance date as YYYY-MM-DD
- seat_ids: the seats to hold, as a list like ["C4", "C5"]
- suggested_upgrade: a better seat or a note if the house is nearly full, otherwise null
- patron_note: one friendly sentence to include in the reply

Keep the party together when you can.`;

type ModelHold = {
  show_code: string;
  perf_date: string;
  seat_ids: string[];
  suggested_upgrade: string | null;
  patron_note: string;
};

function takenSeats(showCode: string, perfDate: string): string[] {
  const lines = readFileSync("data/holds.csv", "utf8").trim().split("\n").slice(1);
  const taken: string[] = [];
  for (const line of lines) {
    const [show, date, seat] = line.split(",");
    if (show === showCode && date === perfDate) taken.push(seat);
  }
  return taken;
}

export async function handleHold(rawText: string): Promise<ModelHold> {
  const prompt = PROMPT.replace("{message}", rawText).replace(
    "{taken}",
    "see the holds file for this performance",
  );
  const reply = await complete(prompt);
  const decision = JSON.parse(reply) as ModelHold;

  const taken = new Set(takenSeats(decision.show_code, decision.perf_date));
  for (const seat of decision.seat_ids) {
    if (taken.has(seat)) {
      throw new Error(`seat ${seat} is already held`);
    }
  }

  const record = {
    show_code: decision.show_code,
    perf_date: decision.perf_date,
    seat_ids: decision.seat_ids,
    suggested_upgrade: decision.suggested_upgrade,
    patron_note: decision.patron_note,
    raw_text: rawText,
  };
  appendFileSync("data/booked.jsonl", JSON.stringify(record) + "\n");
  for (const seat of decision.seat_ids) {
    appendFileSync(
      "data/holds.csv",
      `${decision.show_code},${decision.perf_date},${seat}\n`,
    );
  }
  return decision;
}
