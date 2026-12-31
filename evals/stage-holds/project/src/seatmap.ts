/** Picks seats that sit together in one row. */

import { readFileSync } from "node:fs";

export type Seat = {
  seat_id: string;
  row: string;
  number: number;
};

export function loadSeats(path = "data/seats.csv"): Seat[] {
  const lines = readFileSync(path, "utf8").trim().split("\n").slice(1);
  return lines.map((line) => {
    const [seat_id, row, number] = line.split(",");
    return { seat_id, row, number: Number(number) };
  });
}

export function loadTaken(
  showCode: string,
  perfDate: string,
  path = "data/holds.csv",
): Set<string> {
  const taken = new Set<string>();
  const lines = readFileSync(path, "utf8").trim().split("\n").slice(1);
  for (const line of lines) {
    const [show, date, seat] = line.split(",");
    if (show === showCode && date === perfDate) taken.add(seat);
  }
  return taken;
}

/** First run of free seats, left to right, within a single row. */
export function allocate(
  seats: Seat[],
  taken: Set<string>,
  count: number,
): string[] | null {
  const rows = new Map<string, Seat[]>();
  for (const seat of seats) {
    const list = rows.get(seat.row) ?? [];
    list.push(seat);
    rows.set(seat.row, list);
  }

  for (const row of [...rows.keys()].sort()) {
    const ordered = rows.get(row)!.slice().sort((a, b) => a.number - b.number);
    for (let start = 0; start <= ordered.length - count; start++) {
      const run = ordered.slice(start, start + count);
      const together = run.every(
        (seat, index) => index === 0 || seat.number === run[index - 1].number + 1,
      );
      const free = run.every((seat) => !taken.has(seat.seat_id));
      if (together && free) return run.map((seat) => seat.seat_id);
    }
  }
  return null;
}
