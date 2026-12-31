// Scores one application with the model and returns the four criterion scores and a comment.

import { readFile } from "node:fs/promises";

const ENDPOINT = process.env.SCORING_ENDPOINT ?? "https://llm.internal.example/v1/complete";
const API_KEY = process.env.SCORING_API_KEY ?? "";

export type Scores = {
  need: number;
  impact: number;
  capacity: number;
  budget: number;
};

export type ModelResult = {
  scores: Scores;
  comment: string;
};

const CRITERIA: (keyof Scores)[] = ["need", "impact", "capacity", "budget"];

function buildPrompt(rubric: string, application: string): string {
  return [
    "You score grant applications for a community fund.",
    "Read the rubric, then the application.",
    "Give each criterion a whole-number score from 1 to 5.",
    "Then write a comment of three or four sentences for the grants panel.",
    "The comment should say what is strong, what is weak, and anything the panel should ask the applicant.",
    "Reply with JSON only: {\"need\": n, \"impact\": n, \"capacity\": n, \"budget\": n, \"comment\": \"...\"}",
    "",
    "Rubric:",
    rubric,
    "",
    "Application:",
    application,
  ].join("\n");
}

function parseResult(text: string): ModelResult {
  const raw = JSON.parse(text);
  const scores = {} as Scores;
  for (const key of CRITERIA) {
    const value = Number(raw[key]);
    if (!Number.isInteger(value) || value < 1 || value > 5) {
      throw new Error(`Bad score for ${key}: ${raw[key]}`);
    }
    scores[key] = value;
  }
  if (typeof raw.comment !== "string" || raw.comment.trim().length < 20) {
    throw new Error("Missing comment");
  }
  return { scores, comment: raw.comment.trim() };
}

export async function scoreApplication(application: string): Promise<ModelResult> {
  const rubric = await readFile("rubric.md", "utf8");
  const response = await fetch(ENDPOINT, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      authorization: `Bearer ${API_KEY}`,
    },
    body: JSON.stringify({
      prompt: buildPrompt(rubric, application),
      max_tokens: 600,
      temperature: 0,
    }),
  });
  if (!response.ok) {
    throw new Error(`Scoring request failed: ${response.status}`);
  }
  const body = (await response.json()) as { text: string };
  return parseResult(body.text);
}
