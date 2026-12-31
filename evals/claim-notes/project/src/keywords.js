"use strict";

const fs = require("fs");
const path = require("path");

const RULES_PATH = path.join(__dirname, "..", "rules.json");

function loadRules() {
  return JSON.parse(fs.readFileSync(RULES_PATH, "utf8"));
}

const RULES = loadRules();

function keywordCode(portalText) {
  const text = String(portalText || "").toLowerCase();
  for (const code of RULES.order) {
    const phrases = RULES.phrases[code] || [];
    for (const phrase of phrases) {
      if (text.includes(phrase.toLowerCase())) {
        return code;
      }
    }
  }
  return "";
}

function reload() {
  const fresh = loadRules();
  RULES.order = fresh.order;
  RULES.phrases = fresh.phrases;
}

module.exports = { keywordCode, reload };
