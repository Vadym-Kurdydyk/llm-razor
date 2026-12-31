// Renders the page a reviewer uses to score one application.

import type { ModelResult, Scores } from "./score.js";

export type Application = {
  id: string;
  organisation: string;
  title: string;
  amountRequested: number;
  text: string;
};

export type ReviewSubmission = {
  applicationId: string;
  reviewer: string;
  scores: Scores;
  comment: string;
};

const CRITERIA: (keyof Scores)[] = ["need", "impact", "capacity", "budget"];

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function scoreOptions(selected: number): string {
  return [1, 2, 3, 4, 5]
    .map((n) => `<option value="${n}"${n === selected ? " selected" : ""}>${n}</option>`)
    .join("");
}

// The model scores and comment are shown above the form, and the form
// opens with the model scores selected and the model comment in the box.
export function renderReviewPage(
  application: Application,
  model: ModelResult,
  reviewer: string,
): string {
  const modelRows = CRITERIA.map(
    (key) => `<tr><th>${key}</th><td>${model.scores[key]}</td></tr>`,
  ).join("");

  const fields = CRITERIA.map(
    (key) =>
      `<label>${key} <select name="reviewer_score_${key}">${scoreOptions(model.scores[key])}</select></label>`,
  ).join("\n");

  return `<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>${escapeHtml(application.title)}</title></head>
<body>
  <h1>${escapeHtml(application.organisation)}: ${escapeHtml(application.title)}</h1>
  <p>Requested: £${application.amountRequested}</p>
  <article>${escapeHtml(application.text)}</article>

  <section id="model-output">
    <h2>Suggested scores</h2>
    <table>${modelRows}</table>
    <p>${escapeHtml(model.comment)}</p>
  </section>

  <form method="post" action="/review/${application.id}">
    <input type="hidden" name="reviewer" value="${escapeHtml(reviewer)}">
    ${fields}
    <label>Comment for the panel
      <textarea name="reviewer_comment" rows="6">${escapeHtml(model.comment)}</textarea>
    </label>
    <button type="submit">Save review</button>
  </form>
</body>
</html>`;
}

export function parseReview(applicationId: string, form: Record<string, string>): ReviewSubmission {
  const scores = {} as Scores;
  for (const key of CRITERIA) {
    const value = Number(form[`reviewer_score_${key}`]);
    if (!Number.isInteger(value) || value < 1 || value > 5) {
      throw new Error(`Bad reviewer score for ${key}`);
    }
    scores[key] = value;
  }
  const comment = (form.reviewer_comment ?? "").trim();
  if (comment.length < 20) {
    throw new Error("Comment is too short");
  }
  return { applicationId, reviewer: form.reviewer, scores, comment };
}
