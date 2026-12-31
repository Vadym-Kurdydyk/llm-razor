/** Builds the confirmation the patron receives after a hold is booked. */

import { readFileSync } from "node:fs";

type Show = { show_code: string; title: string };

function showTitle(showCode: string): string {
  const lines = readFileSync("data/shows.csv", "utf8").trim().split("\n").slice(1);
  for (const line of lines) {
    const [code, title] = line.split(",");
    if (code === showCode) return title;
  }
  return showCode;
}

export function confirmation(hold: {
  show_code: string;
  perf_date: string;
  seat_ids: string[];
  patron_name: string;
}): { subject: string; body: string } {
  const title = showTitle(hold.show_code);
  const seats = hold.seat_ids.join(", ");
  const subject = `Your seats for ${title}`;
  const body = [
    `Hello ${hold.patron_name},`,
    "",
    `We are holding ${seats} for ${title} on ${hold.perf_date}.`,
    "Please collect and pay for the tickets by the day before the performance.",
    "The box office opens at noon.",
    "",
    "Lantern Playhouse",
  ].join("\n");
  return { subject, body };
}
