// Finding 54: one dot per observed punishment. The 733 acts that cross
// the group mean are a subset of the 942 with a higher-contributing punisher.
function drawSocial(ctx, t, scene) {
  const [, claim, , , records] = scene.captions;
  const pairwise = caseProgress(t, claim), acrossMean = caseProgress(t, records);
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

  // The two spans overlap: the top bracket includes both colors after the
  // recount. Its label continues to identify all 942 pairwise comparisons.
  function key(y, bracketY, tick, label, count, progress, color) {
    if (!progress) return;
    ctx.save();
    ctx.globalAlpha *= progress;
    const right = 64 + 9.08 * count / rows;
    const end = M.lerp(64, right, progress);
    M.line(ctx, 64, bracketY, end, bracketY, color, 2);
    M.line(ctx, 64, bracketY, 64, bracketY + tick, color, 2);
    M.line(ctx, end, bracketY, end, bracketY + tick, color, 2);
    M.text(ctx, label, 64, y, 33, {weight: 620, color});
    M.text(ctx, (100 * count / total).toFixed(1) + '%', right, y, 49,
      {weight: 760, color, align: 'right'});
    ctx.restore();
  }
  key(191, 211, 9, 'Gave more than the recipient', countPair, pairwise, M.c.red);
  key(414, 353, -9, 'Above average → below average', countAcross, acrossMean, M.c.cobalt);
}

// Finding 67: the same filters, before and after deduplicating by ions
// and stoichiometry. Both lengths use the count of passing entries as the scale.
function drawMaterials(ctx, t, scene) {
  const [, entries, , , , unique] = scene.captions;
  const passes = 32381953858, distinct = 5656900958;
  caseHeading(ctx, 'The four-ion count included repeats');
  caseRow(ctx, 240, 'Passing entries', '32.38 billion', 1, caseProgress(t, entries), true);
  caseRow(ctx, 400, 'Distinct combinations', '5.66 billion', distinct / passes, caseProgress(t, unique));
}

// Finding 154: exponential detrending, moon versus variable transit times.
// Disc area is proportional to the evidence ratio for that model pair.
function drawAstronomy(ctx, t, scene) {
  const [, table, , final] = scene.captions;
  const published = Math.exp(17.81 / 2);
  const corrected = Math.exp(6314.00943175 - 6310.71455487);
  caseHeading(ctx, 'Weaker evidence for a moon');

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
  disc(344, 'Published table', published, caseProgress(t, table), M.c.coral, M.c.red, M.c.red);
  disc(936, 'Final model fit', corrected, caseProgress(t, final), M.c.cobalt, M.c.cream, M.c.cobalt);
}
