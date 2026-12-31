/** Receives a finished transcript, opens the desktop, and wraps the call up. */

import express from "express";
import { intake } from "./intake.js";
import { renderDesktop } from "./desktop.js";
import { dispatch, type OpenCall } from "./dispatch.js";
import { wrapUp, type WrappedCall } from "./wrapup.js";

const app = express();
app.use(express.json());
app.use(express.urlencoded({ extended: false }));

const calls = new Map<string, WrappedCall & { address: string }>();
let nextJob = 4800;

app.post("/calls", async (req, res) => {
  const callId = String(req.body.callId ?? "");
  const transcript = String(req.body.transcript ?? "");
  const address = String(req.body.address ?? "");
  const opened = await intake(transcript);
  calls.set(callId, {
    callId,
    transcript,
    address,
    llmReason: opened.reason,
    workOrder: opened.work_order,
    brief: opened.brief,
    agentReason: null,
  });
  res.type("html").send(
    renderDesktop({
      callId,
      transcript,
      intake: opened,
    }),
  );
});

app.post("/calls/:callId/wrap-up", (req, res) => {
  const call = calls.get(req.params.callId);
  if (!call) {
    res.status(404).send("unknown call");
    return;
  }
  const wrapped = wrapUp(call, String(req.body.agentReason ?? ""));
  calls.set(call.callId, { ...call, ...wrapped });
  const open: OpenCall = {
    callId: call.callId,
    address: call.address,
    workOrder: call.workOrder,
    agentReason: wrapped.agentReason,
  };
  const job = dispatch(open, nextJob);
  nextJob += 1;
  res.json(job);
});

app.listen(Number(process.env.PORT ?? 3000));
