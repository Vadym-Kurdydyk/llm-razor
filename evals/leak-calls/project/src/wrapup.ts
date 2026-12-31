/** Saves the reason code the agent picks when the call ends. */

import { readFileSync } from "node:fs";

export type WrappedCall = {
  callId: string;
  transcript: string;
  llmReason: string;
  workOrder: string;
  brief: string;
  agentReason: string | null;
};

function reasonCodes(): Set<string> {
  const text = readFileSync("data/work_orders.csv", "utf8");
  const codes = text
    .trim()
    .split("\n")
    .slice(1)
    .map((line) => line.slice(0, line.indexOf(",")));
  return new Set(codes);
}

export function wrapUp(call: WrappedCall, agentReason: string): WrappedCall {
  if (!reasonCodes().has(agentReason)) {
    throw new Error(`unknown reason code: ${agentReason}`);
  }
  return {
    ...call,
    agentReason,
  };
}

export function exportRow(call: WrappedCall): string {
  if (!call.agentReason) {
    throw new Error(`call ${call.callId} has not been wrapped up`);
  }
  const brief = call.brief.replaceAll('"', '""');
  const transcript = call.transcript.replaceAll('"', '""');
  return [
    call.callId,
    `"${transcript}"`,
    call.llmReason,
    call.agentReason,
    `"${brief}"`,
  ].join(",");
}
