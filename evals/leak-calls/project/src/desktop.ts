/** Renders the agent desktop for a call that is about to be answered. */

import type { IntakeResult } from "./intake.js";

export type CallView = {
  callId: string;
  transcript: string;
  intake: IntakeResult;
};

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

export function renderDesktop(call: CallView): string {
  const brief = escapeHtml(call.intake.brief);
  const transcript = escapeHtml(call.transcript);
  const suggested = escapeHtml(call.intake.reason);
  const callId = escapeHtml(call.callId);

  return `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Call ${callId}</title>
    <link rel="stylesheet" href="/desktop.css">
  </head>
  <body>
    <header>
      <h1>Brindle Water</h1>
      <p>Call ${callId}</p>
    </header>
    <section class="brief">
      <h2>Before you speak</h2>
      <p>${brief}</p>
    </section>
    <section class="transcript">
      <h2>Transcript</h2>
      <p>${transcript}</p>
    </section>
    <p class="suggested">Suggested reason: ${suggested}</p>
  </body>
</html>`;
}
