"use strict";

const reserve = require("./reserve");

const PERILS = reserve.codes();

function closeClaim(claim, adjusterCode) {
  if (!claim || !claim.claim_id) {
    throw new Error("claim is missing");
  }
  if (!PERILS.includes(adjusterCode)) {
    throw new Error("unknown adjuster code: " + adjusterCode);
  }

  const corrected = reserve.openReserve(adjusterCode);
  return {
    claim_id: claim.claim_id,
    portal_text: claim.portal_text,
    first_pass_code: claim.first_pass_code,
    adjuster_code: adjusterCode,
    opening_reserve: claim.opening_reserve,
    corrected_reserve: corrected.amount,
    reserve_changed: corrected.amount !== claim.opening_reserve,
  };
}

module.exports = { closeClaim };
