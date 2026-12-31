// Builds the pack the grants panel reads before the decision meeting.

import type { Scores } from "./score.js";
import type { ReviewSubmission } from "./review-ui.js";

// Weights from the current rubric.
const WEIGHTS: Record<keyof Scores, number> = {
  need: 0.35,
  impact: 0.3,
  capacity: 0.2,
  budget: 0.15,
};

const SHORTLIST_CUTOFF = 3.0;

export type PanelEntry = {
  applicationId: string;
  organisation: string;
  weightedTotal: number;
  shortlisted: boolean;
  scores: Scores;
  comment: string;
};

export function weightedTotal(scores: Scores): number {
  let total = 0;
  for (const key of Object.keys(WEIGHTS) as (keyof Scores)[]) {
    total += scores[key] * WEIGHTS[key];
  }
  return Math.round(total * 100) / 100;
}

// The panel pack uses the reviewer scores and the reviewer comment.
export function buildPanelPack(
  reviews: (ReviewSubmission & { organisation: string })[],
): PanelEntry[] {
  return reviews
    .map((review) => {
      const total = weightedTotal(review.scores);
      return {
        applicationId: review.applicationId,
        organisation: review.organisation,
        weightedTotal: total,
        shortlisted: total >= SHORTLIST_CUTOFF,
        scores: review.scores,
        comment: review.comment,
      };
    })
    .sort((a, b) => b.weightedTotal - a.weightedTotal);
}

export function renderPanelPack(entries: PanelEntry[]): string {
  const lines = ["# Panel pack", ""];
  for (const entry of entries) {
    lines.push(`## ${entry.organisation} (${entry.weightedTotal.toFixed(2)})`);
    lines.push(entry.shortlisted ? "Shortlisted" : "Not shortlisted");
    lines.push(
      `Need ${entry.scores.need}, impact ${entry.scores.impact}, capacity ${entry.scores.capacity}, budget ${entry.scores.budget}`,
    );
    lines.push("");
    lines.push(entry.comment);
    lines.push("");
  }
  return lines.join("\n");
}
