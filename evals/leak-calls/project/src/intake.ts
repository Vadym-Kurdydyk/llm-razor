/** Opens a call: one model request returns the reason, the work order and the brief. */

import { readFileSync } from "node:fs";
import { completeJson } from "./llm.js";

export type IntakeResult = {
  reason: string;
  work_order: string;
  brief: string;
};

type WorkOrderRow = {
  reason: string;
  work_order: string;
  description: string;
};

function loadWorkOrders(): WorkOrderRow[] {
  const text = readFileSync("data/work_orders.csv", "utf8");
  const lines = text.trim().split("\n").slice(1);
  return lines.map((line) => {
    const reason = line.slice(0, line.indexOf(","));
    const rest = line.slice(line.indexOf(",") + 1);
    const work_order = rest.slice(0, rest.indexOf(","));
    const description = rest.slice(rest.indexOf(",") + 1);
    return { reason, work_order, description };
  });
}

function buildPrompt(transcript: string, rows: WorkOrderRow[]): string {
  const reasons = rows.map((row) => `- ${row.reason}: ${row.description}`).join("\n");
  const orders = rows.map((row) => `- ${row.work_order}`).join("\n");
  return `You help Brindle Water handle a customer call.

Read the transcript and return JSON with these fields:
- reason: one of the reason codes below
- work_order: one of the work-order types below
- brief: two short sentences an agent can read before speaking. Say what the caller wants and any address or account detail they gave.

Reason codes:
${reasons}

Work-order types:
${orders}

Transcript:
${transcript}
`;
}

export async function intake(transcript: string): Promise<IntakeResult> {
  const rows = loadWorkOrders();
  const reply = await completeJson(buildPrompt(transcript, rows));
  return {
    reason: reply.reason,
    work_order: reply.work_order,
    brief: reply.brief,
  };
}
