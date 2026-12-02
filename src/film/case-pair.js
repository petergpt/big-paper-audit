// Finding 37, Table 2: the fifth percentile of theta, with 200 draws.
// The target and the two mean estimates share the same linear scale.
function drawStatistics(ctx, t, scene) {
  const [, , target, table, formula] = scene.captions;
  const targetPct = 5, reportedPct = 15, formulaPct = 4.98742751318;
  caseHeading(ctx, 'The sampler nearly hit its target');
  caseRow(ctx, 205, 'Known target', '5%', targetPct / reportedPct, caseProgress(t, target));
  caseRow(ctx, 330, 'Published mean', '15%', 1, caseProgress(t, table), true);
  caseRow(ctx, 455, 'Mean from the formula', '4.99%', formulaPct / reportedPct, caseProgress(t, formula));
}

// Finding 56, Figure 6: the paper interprets the slope as a share of
// cross-country differences in log income. Each full strip represents 100%.
function drawEconomics(ctx, t, scene) {
  const [claim, , , worksheet] = scene.captions;
  const slope = 0.15453471981239655; // Results.xlsm, TFP!L183
  caseHeading(ctx, 'How much of the income gap?');
  for (const y of [240, 400]) {
    ctx.save();
    ctx.globalAlpha *= 0.15;
    ctx.fillStyle = M.c.cobalt;
    ctx.fillRect(64, y + 18, 1152, 36);
    ctx.restore();
  }
  caseRow(ctx, 240, 'Share attributed to adoption delays', '≥25%', 0.25, caseProgress(t, claim), true);
  caseRow(ctx, 400, 'Spreadsheet estimate', '15.45%', slope, caseProgress(t, worksheet));
}
