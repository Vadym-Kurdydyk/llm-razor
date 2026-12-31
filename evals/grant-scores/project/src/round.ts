// Runs the scoring round: every application is scored by the model, then queued for review.

import { readFile, writeFile } from "node:fs/promises";
import { scoreApplication, type ModelResult } from "./score.js";
import { renderReviewPage, type Application } from "./review-ui.js";

type QueueItem = {
  application: Application;
  model: ModelResult;
  scoredAt: string;
};

const REVIEWERS = ["grants officer", "finance lead"];

async function loadApplications(path: string): Promise<Application[]> {
  const raw = await readFile(path, "utf8");
  return JSON.parse(raw) as Application[];
}

export async function scoreRound(applicationsPath: string, queuePath: string): Promise<void> {
  const applications = await loadApplications(applicationsPath);
  const queue: QueueItem[] = [];
  for (const application of applications) {
    const model = await scoreApplication(application.text);
    queue.push({ application, model, scoredAt: new Date().toISOString() });
  }
  await writeFile(queuePath, JSON.stringify(queue, null, 2));
}

// Reviewers work through the queue in order, alternating between the two of us.
export async function reviewPage(queuePath: string, index: number): Promise<string> {
  const queue = JSON.parse(await readFile(queuePath, "utf8")) as QueueItem[];
  const item = queue[index];
  if (!item) {
    throw new Error(`No application at position ${index}`);
  }
  const reviewer = REVIEWERS[index % REVIEWERS.length];
  return renderReviewPage(item.application, item.model, reviewer);
}
