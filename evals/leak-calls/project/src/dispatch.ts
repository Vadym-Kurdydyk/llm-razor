/** Creates the field job from the work-order type stored when the call was opened. */

export type OpenCall = {
  callId: string;
  address: string;
  workOrder: string;
  agentReason: string | null;
};

export type FieldJob = {
  jobId: string;
  callId: string;
  address: string;
  workOrder: string;
  crew: string;
};

const CREWS: Record<string, string> = {
  emergency_repair: "mains",
  leak_repair: "mains",
  supply_restore: "mains",
  pressure_check: "mains",
  water_quality_sample: "quality",
  meter_exchange: "meters",
  meter_read: "meters",
  billing_review: "billing",
  billing_query: "billing",
  account_open: "billing",
  account_close: "billing",
  sewer_clear: "wastewater",
  sewer_emergency: "wastewater",
  manhole_repair: "wastewater",
  hydrant_repair: "mains",
  stop_tap_repair: "mains",
  lead_survey: "quality",
  appointment_change: "scheduling",
  frozen_pipe: "mains",
  noisy_pipe: "mains",
};

export function dispatch(call: OpenCall, nextJob: number): FieldJob {
  const crew = CREWS[call.workOrder];
  if (!crew) {
    throw new Error(`no crew for work order ${call.workOrder}`);
  }
  return {
    jobId: `BW-${nextJob}`,
    callId: call.callId,
    address: call.address,
    workOrder: call.workOrder,
    crew,
  };
}
