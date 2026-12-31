import { readCsv } from "./csv.js";

const DATA = new URL("../data/", import.meta.url);

function dataPath(name) {
  return new URL(name, DATA);
}

export function loadIncidents() {
  return readCsv(dataPath("incidents.csv")).map((row) => ({
    id: row.incident_id,
    era: row.era,
    sailing: row.sailing,
    route: row.route,
    scheduled: row.scheduled,
    status: row.status,
    delayMinutes: row.delay_minutes === "" ? null : Number(row.delay_minutes),
    modelDelayMin: row.model_delay_min === "" ? null : Number(row.model_delay_min),
    radioLog: row.radio_log,
    recordedAt: row.recorded_at,
  }));
}

export function loadBookings(sailing) {
  return readCsv(dataPath("bookings.csv"))
    .filter((row) => row.sailing === sailing)
    .map((row) => ({
      ref: row.booking_ref,
      sailing: row.sailing,
      passengerName: row.passenger_name,
      phone: row.phone,
      stepFree: row.step_free === "yes",
      animal: row.animal,
      onward: row.onward,
    }));
}

export function loadNotices() {
  return readCsv(dataPath("notices.csv")).map((row) => ({
    id: row.notice_id,
    incidentId: row.incident_id,
    bookingRef: row.booking_ref,
    passengerName: row.passenger_name,
    era: row.era,
    noticeText: row.notice_text,
    staffRewrite: row.staff_rewrite,
    complaintCode: row.complaint_code,
  }));
}
