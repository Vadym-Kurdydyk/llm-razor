import { loadBookings, loadIncidents } from "./ops.js";
import { writeNotice } from "./notify.js";

async function sendSms(phone, text) {
  process.stdout.write(`${phone}\t${text}\n`);
}

const followUps = [];

function scheduleFollowUp(incidentId, delayMin) {
  followUps.push({
    incidentId,
    delayMin,
    afterMin: Math.max(10, delayMin - 10),
  });
}

export function pendingFollowUps() {
  return followUps.slice();
}

export async function dispatchIncident(incident) {
  const written = await writeNotice(incident.radioLog);
  const bookings = loadBookings(incident.sailing);

  for (const booking of bookings) {
    await sendSms(booking.phone, written.notice_text);
  }

  if (written.delay_min >= 30) {
    scheduleFollowUp(incident.id, written.delay_min);
  }

  return written.notice_text;
}

export async function dispatchCurrentIncidents() {
  const incidents = loadIncidents().filter((incident) => incident.era === "llm");
  for (const incident of incidents) {
    await dispatchIncident(incident);
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  await dispatchCurrentIncidents();
}
