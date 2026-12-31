"use strict";

const fs = require("fs");
const path = require("path");

const TABLE_PATH = path.join(__dirname, "..", "data", "reserves.csv");

function loadTable() {
  const lines = fs.readFileSync(TABLE_PATH, "utf8").trim().split(/\r?\n/);
  const table = {};
  for (const line of lines.slice(1)) {
    const comma = line.indexOf(",");
    const code = line.slice(0, comma).trim();
    const amount = Number(line.slice(comma + 1).trim());
    table[code] = amount;
  }
  return table;
}

const TABLE = loadTable();

function openReserve(perilCode) {
  if (!Object.prototype.hasOwnProperty.call(TABLE, perilCode)) {
    throw new Error("no opening reserve for " + perilCode);
  }
  return {
    peril_code: perilCode,
    amount: TABLE[perilCode],
  };
}

function codes() {
  return Object.keys(TABLE);
}

module.exports = { openReserve, codes };
