"use strict";

const fs = require("fs");
const path = require("path");
const triage = require("./triage");
const reserve = require("./reserve");

const LOG_PATH = path.join(__dirname, "..", "var", "reserve-notes.log");

let nextNumber = 48000;

function newClaimId() {
  nextNumber += 1;
  return "PC-" + nextNumber;
}

function cleanText(portalText) {
  const text = String(portalText || "").trim();
  if (text.length < 8) {
    throw new Error("claim text is too short");
  }
  if (text.length > 600) {
    throw new Error("claim text is too long");
  }
  return text;
}

async function openClaim(portalText) {
  const text = cleanText(portalText);
  const claimId = newClaimId();
  const result = await triage.classify(text);

  fs.mkdirSync(path.dirname(LOG_PATH), { recursive: true });
  fs.appendFileSync(
    LOG_PATH,
    claimId + "\t" + result.peril_code + "\t" + result.reserve_note + "\n"
  );

  const opened = reserve.openReserve(result.peril_code);
  return {
    claim_id: claimId,
    portal_text: text,
    first_pass_code: result.peril_code,
    opening_reserve: opened.amount,
  };
}

module.exports = { openClaim };
