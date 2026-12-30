import { readFile, writeFile } from "node:fs/promises";
import { sortEvents } from "./sortEvents.js";

const events = JSON.parse(await readFile("data/events.json", "utf8"));
const sorted = await sortEvents(events);
const lines = sorted.map((event) => `${event.date}  ${event.title}, ${event.place}`);
await writeFile("diary.txt", lines.join("\n") + "\n");
