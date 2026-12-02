// Reveal times are seconds from the start of each WAV, taken from the
// Piper word marks for the locked narration.

// Finding 56. Both axes measure differences in natural logs, country minus US.
// Use the workbook's complete J/P pairs and the full extent of its J/S fit.
function drawEconomics(ctx, t) {
  const {cobalt, coral, red, cream} = M.c;
  const left = 125, right = 808, top = 175, bottom = 425;
  const x = value => left + (value + 5) / 6 * (right - left);
  const y = value => bottom - (value + 2) / 2.4 * (bottom - top);
  const fit = value => -0.37023331872860177 + 0.15453471981239655 * value;
  const pointAt = caseProgress(t, 8.077642); // “Each dot”
  const across = caseProgress(t, 9.833696); // “Across the graph”
  const up = caseProgress(t, 13.280952); // “Up the graph”
  const claim = caseProgress(t, 19.020726); // “at least a quarter”
  const line = caseProgress(t, 21.019184); // “slope”
  const figure = caseProgress(t, 22.505261); // “fifteen and a half”
  const sheet = caseProgress(t, 25.009569); // “spreadsheet”

  M.text(ctx, 'Technology adoption and the income gap', 64, 73, 52, {weight: 770});
  M.text(ctx, 'Income per person in 2000, relative to the United States', 66, 113, 29);
  M.text(ctx, 'Predicted gap from adoption delays (log points)', left, 154, 25, {weight: 620});
  for (const tick of [-2, -1.6, -1.2, -0.8, -0.4, 0, 0.4]) {
    ctx.save();
    ctx.globalAlpha *= tick === 0 ? .28 : .11;
    M.line(ctx, left, y(tick), right, y(tick), cobalt, 1.5);
    ctx.restore();
    M.text(ctx, String(tick).replace('-', '−'), left - 12, y(tick) + 7, 21, {align: 'right'});
  }
  for (let tick = -5; tick <= 1; tick++) {
    M.line(ctx, x(tick), bottom, x(tick), bottom + 6, cobalt);
    M.text(ctx, String(tick).replace('-', '−'), x(tick), bottom + 29, 21, {align: 'center'});
  }
  M.line(ctx, left, top, left, bottom, cobalt, 2);
  M.line(ctx, left, bottom, right, bottom, cobalt, 2);
  M.text(ctx, 'Observed income gap (log points)', (left + right) / 2, 492, 27,
    {align: 'center', weight: 620});

  for (const [code, observed, predicted] of filmData.economicsPoints) {
    const px = x(observed), py = y(predicted);
    ctx.save();
    ctx.globalAlpha *= .68;
    ctx.fillStyle = cobalt;
    ctx.beginPath();
    ctx.arc(px, py, 3.8, 0, 2 * Math.PI);
    ctx.fill();
    ctx.restore();
    if (code === 'USA') {
      M.line(ctx, px + 4, py - 3, px + 16, py - 13, cobalt, 1.5);
      M.text(ctx, 'US', px + 20, py - 8, 22, {weight: 650});
    }
  }

  // The labeled country's guides show how to read one real observation.
  const [, observed, predicted] = filmData.economicsPoints.find(row => row[0] === 'AFG');
  const px = x(observed), py = y(predicted);
  ctx.save();
  ctx.globalAlpha *= pointAt * (1 - claim);
  ctx.setLineDash([4, 4]);
  M.line(ctx, px, py, px, py + across * (bottom - py), red, 2.5);
  M.line(ctx, px, py, px - up * (px - left), py, red, 2.5);
  ctx.setLineDash([]);
  ctx.fillStyle = red;
  ctx.beginPath();
  ctx.arc(px, py, 5, 0, 2 * Math.PI);
  ctx.fill();
  M.line(ctx, px - 1, py - 5, px - 14, py - 66, red, 1.5);
  M.text(ctx, 'Afghanistan', px - 60, py - 73, 22, {color: red, weight: 650});
  ctx.restore();

  const a = -4.5610470806479535, b = 0.3386932167157273;
  // A thin paper-colour keyline keeps the fitted line visible among the dots.
  M.line(ctx, x(a), y(fit(a)), x(b), y(fit(b)), cream, 6 + 2 * line);
  M.line(ctx, x(a), y(fit(a)), x(b), y(fit(b)), cobalt, 3.5 + 2 * line);
  if (line > 0) {
    // A one-unit run on the actual fit. The unequal pixel scales cancel
    // when the rise and run are read in the axes' log units.
    const from = -4.4, to = from + 1;
    ctx.save();
    ctx.globalAlpha *= line;
    M.line(ctx, x(from), y(fit(from)), x(to), y(fit(from)), cobalt, 2);
    M.line(ctx, x(to), y(fit(from)), x(to), y(fit(to)), cobalt, 2);
    M.line(ctx, x(from + 0.5), y(fit(from)) + 3, x(from + 0.5), y(fit(from)) + 27, cobalt, 1.5);
    M.text(ctx, '1 across, 0.155 up', x(from), y(fit(from)) + 52, 22, {weight: 650});
    ctx.restore();
  }

  M.text(ctx, 'Share of the income gap', 865, 155, 28, {weight: 700});
  for (const [label, number, baseline, emphasis, color] of [
    ['Paper’s claim', 'At least 25%', 244, claim * (1 - figure), red],
    ['Fitted line', '15.5%', 365, figure, cobalt],
  ]) {
    M.text(ctx, label, 865, baseline - 49, 24);
    M.text(ctx, number, 862, baseline, 48, {weight: 750, color});
    const width = ctx.measureText(number).width;
    M.printBar(ctx, 864, baseline + 8, width * emphasis, 8,
      color === red ? coral : cobalt, color === red ? red : cream);
  }
  ctx.save();
  ctx.globalAlpha *= sheet;
  M.text(ctx, 'Confirmed by the spreadsheet', 864, 421, 24);
  ctx.restore();
  M.text(ctx, '127 countries', 1216, 550, 23, {align: 'right'});
}

// Finding 37, Table 2: the fifth percentile of theta, with 200 draws.
// The target and the two mean estimates share the same linear scale.
function drawStatistics(ctx, t) {
  const target = caseProgress(t, 2.634014); // “five per cent”
  const table = caseProgress(t, 10.155011); // “fifteen per cent”
  const triple = caseProgress(t, 11.281179); // “three times too high”
  const formula = caseProgress(t, 15.261723); // “four point nine nine per cent”
  const targetPct = 5, reportedPct = 15, formulaPct = 4.98742751318;
  caseHeading(ctx, 'Probability below the cutoff');
  caseRow(ctx, 205, 'Known probability', '5%', targetPct / reportedPct, target);
  caseRow(ctx, 330, 'Published estimate', '15%', 1, table, true);
  caseRow(ctx, 455, 'Estimate from the paper’s formula', '4.99%', formulaPct / reportedPct, formula);

  // Divide the published bar into target-sized lengths as the ratio is spoken.
  if (triple > 0) {
    ctx.save();
    ctx.globalAlpha *= triple;
    const targetWidth = 1152 * targetPct / reportedPct;
    for (const x of [64 + targetWidth, 64 + 2 * targetWidth]) {
      M.line(ctx, x, 348, x, 384, M.c.cream, 4);
    }
    ctx.restore();
  }
}
