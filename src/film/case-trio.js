// Finding 54: one dot per observed punishment. The 733 acts that cross
// the group mean are a subset of the 942 with a higher-contributing punisher.
function drawSocial(ctx, t) {
  const pairwise = caseProgress(t, 5.445442); // “seventy-four per cent”
  const acrossMean = caseProgress(t, 11.783719); // “fifty-eight per cent”
  const cols = 127, rows = 10;
  const countPair = 942, countAcross = 733, total = cols * rows;
  caseHeading(ctx, 'Who punished whom in 1,270 acts?');

  // Fill column by column, using one path per ink for the whole tally.
  function dots(from, to, ink, opacity) {
    ctx.save();
    ctx.globalAlpha *= opacity;
    ctx.fillStyle = ink;
    ctx.beginPath();
    for (let i = from; i < to; i++) {
      const x = 68 + Math.floor(i / rows) * 9.08;
      const y = 232 + (i % rows) * 11;
      ctx.moveTo(x + 3.5, y);
      ctx.arc(x, y, 3.5, 0, Math.PI * 2);
    }
    ctx.fill();
    ctx.restore();
  }

  const verified = Math.round(countAcross * acrossMean);
  const reported = Math.round(countPair * pairwise);
  dots(reported, total, M.c.cobalt, .20);
  dots(verified, reported, M.c.coral, 1);
  dots(0, verified, M.c.cobalt, 1);

  // The two spans overlap. The reported share matches the number of
  // pairwise comparisons, but the paper's original calculation is unknown.
  function key(y, bracketY, tick, label, count, progress, color) {
    if (!progress) return;
    ctx.save();
    ctx.globalAlpha *= progress;
    const right = 64 + 9.08 * count / rows;
    const end = M.lerp(64, right, progress);
    M.line(ctx, 64, bracketY, end, bracketY, color, 2);
    M.line(ctx, 64, bracketY, 64, bracketY + tick, color, 2);
    M.line(ctx, end, bracketY, end, bracketY + tick, color, 2);
    M.text(ctx, label, 64, y, 30, {weight: 620, color});
    M.text(ctx, (100 * count / total).toFixed(1) + '%', right, y, 49,
      {weight: 760, color, align: 'right'});
    ctx.restore();
  }
  key(191, 211, 9, 'Above → below average, reported', countPair, pairwise, M.c.red);
  key(414, 353, -9, 'Above → below average, recounted', countAcross, acrossMean, M.c.cobalt);
}

// Finding 67: Table 1 gives a lower bound. The code and recount supply
// two exact counts. The threshold and both bars use the same linear scale.
function drawMaterials(ctx, t) {
  const claim = caseProgress(t, 3.480771); // “over ten billion”
  const entries = caseProgress(t, 7.487075); // “The code counted”
  const unique = caseProgress(t, 13.318821); // “five point seven billion”
  const passes = 32381953858, distinct = 5656900958;
  const thresholdX = 64 + 1152 * 1e10 / passes;
  caseHeading(ctx, 'Counting four-ion combinations');
  ctx.save();
  ctx.globalAlpha *= 0.2 * claim;
  for (const y of [240, 366, 491]) {
    M.line(ctx, 64, y, 1216, y, M.c.cobalt, 2);
  }
  ctx.restore();
  M.text(ctx, 'Paper’s claim', 64, 205, 35, {weight: 600});
  caseRow(ctx, 330, 'Code entries, including repeats', '32.38 billion', 1, entries, true);
  caseRow(ctx, 455, 'Unique combinations', '5.66 billion', distinct / passes, unique);

  if (!claim) return;
  ctx.save();
  ctx.globalAlpha *= claim;
  M.text(ctx, '>10 billion', 1216, 205, 50, {align: 'right', weight: 760, color: M.c.red});
  // An open-ended arrow shows the published inequality. The ticks locate
  // the same ten-billion cutoff on the two measured counts.
  const arrowEnd = thresholdX + 66;
  M.line(ctx, thresholdX, 227, thresholdX, 253, M.c.red, 3);
  M.line(ctx, thresholdX, 240, arrowEnd, 240, M.c.red, 3);
  M.line(ctx, arrowEnd - 12, 232, arrowEnd, 240, M.c.red, 3);
  M.line(ctx, arrowEnd - 12, 248, arrowEnd, 240, M.c.red, 3);
  for (const y of [348, 473]) {
    M.line(ctx, thresholdX, y - 5, thresholdX, y + 41, M.c.red, 3);
  }
  ctx.restore();
}

// Finding 154: exponential detrending, moon versus variable transit times.
// Disc area is proportional to the evidence ratio for that model pair.
function drawAstronomy(ctx, t) {
  const table = caseProgress(t, 8.574422); // “over seven thousand to one”
  const final = caseProgress(t, 15.609751); // “twenty-seven to one”
  const published = Math.exp(17.81 / 2);
  const corrected = Math.exp(6314.00943175 - 6310.71455487);
  caseHeading(ctx, 'Evidence for a moon');

  function disc(x, label, ratio, progress, fill, dots, textColor) {
    M.text(ctx, label, x, 419, 33, {align: 'center', weight: 600});
    if (!progress) return;
    const r = 111 * Math.sqrt(progress * ratio / published);
    ctx.save();
    ctx.beginPath();
    ctx.arc(x, 270, r, 0, Math.PI * 2);
    ctx.clip();
    M.printBar(ctx, x - 111, 159, 222, 222, fill, dots);
    ctx.restore();
    ctx.save();
    ctx.globalAlpha *= progress;
    M.text(ctx, '≈' + Math.round(ratio).toLocaleString('en-US') + ':1', x, 486, 64,
      {align: 'center', weight: 780, color: textColor});
    ctx.restore();
  }
  disc(344, 'Published table', published, table, M.c.coral, M.c.red, M.c.red);
  disc(936, 'Final model fit', corrected, final, M.c.cobalt, M.c.cream, M.c.cobalt);
}
