import { readFileSync } from "node:fs";
import { loadBookings } from "./ops.js";

const TEMPLATE_DIR = new URL("../templates/", import.meta.url);

function readTemplate(name) {
  return readFileSync(new URL(`${name}.txt`, TEMPLATE_DIR), "utf8").trim();
}

export function pickTemplateName(radioLog) {
  const log = radioLog.toLowerCase();
  if (log.includes("cancel")) return "cancelled";
  if (log.includes("divert") || log.includes("other pier")) return "diverted";
  if (log.includes("running again") || log.includes("resumed")) return "service_resumed";
  if (log.includes("mechanical") || log.includes("engine")) return "mechanical";
  if (log.includes("weather") || log.includes("swell") || log.includes("fog")) {
    return "weather_hold";
  }
  return "delayed";
}

export function renderTemplate(incident) {
  const text = readTemplate(pickTemplateName(incident.radioLog));
  return text
    .replaceAll("{route}", incident.route)
    .replaceAll("{scheduled}", incident.scheduled);
}

export async function sendLegacy(incident, sendSms) {
  const text = renderTemplate(incident);
  const bookings = loadBookings(incident.sailing);
  for (const booking of bookings) {
    await sendSms(booking.phone, text);
  }
  return text;
}
