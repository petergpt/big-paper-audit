// Reveal times are seconds from the start of each WAV, taken from the
// Piper word marks for the locked narration.

// Finding 56, Figure 6: the slope represents a share of the gap in log
// income across countries. Each full strip represents 100%.
function drawEconomics(ctx, t) {
  const claim = caseProgress(t, 4.413605); // “at least a quarter”
  const worksheet = caseProgress(t, 10.596009); // “fifteen per cent”
  const slope = 0.15453471981239655; // Results.xlsm, TFP!L183
  caseHeading(ctx, 'How much of the income gap?');
  for (const y of [240, 400]) {
    ctx.save();
    ctx.globalAlpha *= 0.15;
    ctx.fillStyle = M.c.cobalt;
    ctx.fillRect(64, y + 18, 1152, 36);
    ctx.restore();
  }
  caseRow(ctx, 240, 'Share attributed to adoption delays', '≥25%', 0.25, claim, true);
  caseRow(ctx, 400, 'Spreadsheet estimate', '15.45%', slope, worksheet);
}

// Finding 37, Table 2: the fifth percentile of theta, with 200 draws.
// The target and the two mean estimates share the same linear scale.
function drawStatistics(ctx, t) {
  const target = caseProgress(t, 6.320227); // “five per cent”
  const table = caseProgress(t, 9.178685); // “fifteen per cent”
  const formula = caseProgress(t, 11.83161); // “four point nine nine per cent”
  const targetPct = 5, reportedPct = 15, formulaPct = 4.98742751318;
  caseHeading(ctx, 'How accurate was the sampler?');
  caseRow(ctx, 205, 'Known probability', '5%', targetPct / reportedPct, target);
  caseRow(ctx, 330, 'Published estimate', '15%', 1, table, true);
  caseRow(ctx, 455, 'Estimate from the formula', '4.99%', formulaPct / reportedPct, formula);
}
