// Finding 56, Figure 6. Both gaps are natural-log differences from US income.
function drawEconomics(ctx, t, scene) {
  const {cobalt, cream, red} = M.c;
  const points = filmData.economicsPoints;
  const claimAt = filmCue(scene, 'at least a quarter', 'at least 25%', 'at least one quarter');
  const sheetAt = filmCue(scene, 'their own spreadsheet', 'spreadsheet gives');
  const valueAt = filmCue(scene, 'fifteen and a half per cent', '15.5%', '15.5 percent');
  const compare = M.ease(t, claimAt - .48, claimAt + .36);
  const claim = M.ease(t, claimAt, claimAt + .45);
  const trace = M.ease(t, sheetAt, sheetAt + 1.15);
  const revealAt = Math.max(valueAt, sheetAt + .68);
  const value = M.ease(t, revealAt, revealAt + .6);

  M.text(ctx, 'How much of the income gap reflects technology delays?', 64, 79, 42, {weight: 730});
  M.line(ctx, 64, 108, 1216, 108, cobalt, 2);
  M.text(ctx, 'Figure 6  ·  ' + points.length + ' countries  ·  Income per person relative to the US in 2000 (log points)',
    64, 151, 25, {weight: 530});

  // Make room for the two estimates only after the countries have appeared.
  const left = 134, right = M.lerp(1192, 702, compare);
  const top = 181, bottom = 420;
  const x = gap => left + (gap + 5) / 5.5 * (right - left);
  const y = gap => bottom - (gap + 2) / 2.25 * (bottom - top);
  const label = n => String(n).replace('-', '−');

  ctx.save();
  ctx.globalAlpha *= .18;
  M.line(ctx, left, y(0), right, y(0), cobalt);
  M.line(ctx, x(0), top, x(0), bottom, cobalt);
  ctx.restore();
  M.line(ctx, left, bottom, right, bottom, cobalt);
  M.line(ctx, left, top, left, bottom, cobalt);
  for (const tick of [-4, -2, 0]) {
    M.line(ctx, x(tick), bottom, x(tick), bottom + 5, cobalt);
    M.text(ctx, label(tick), x(tick), bottom + 30, 23, {align: 'center'});
  }
  for (const tick of [-2, -1, 0]) {
    M.line(ctx, left - 5, y(tick), left, y(tick), cobalt);
    M.text(ctx, label(tick), left - 13, y(tick) + 8, 23, {align: 'right'});
  }
  M.text(ctx, 'Observed income gap', (left + right) / 2, 489, 26, {align: 'center', weight: 620});
  ctx.save();
  ctx.translate(76, (top + bottom) / 2);
  ctx.rotate(-Math.PI / 2);
  M.text(ctx, 'Gap from adoption delays', 0, 0, 23, {align: 'center', weight: 620});
  ctx.restore();

  // Reveal in order of distance from the US benchmark. Each mark grows in
  // place, so even a partly drawn frame preserves the workbook coordinates.
  const span = Math.max(.15, claimAt - .78);
  for (const [code, observed, modelled] of points) {
    const onset = -observed / 4.3 * span;
    const mark = code === 'USA' ? 1 : M.ease(t, onset, onset + .48);
    if (!mark) continue;
    ctx.save();
    ctx.globalAlpha *= mark * (.79 - trace * .29);
    ctx.fillStyle = cobalt;
    ctx.beginPath();
    ctx.arc(x(observed), y(modelled), 4.4 * mark, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  M.text(ctx, 'US', x(0) + 10, y(0) - 11, 22, {weight: 620});

  // TFP!L183:M183 is the stored fit to the 127 complete J/P pairs. The J/S
  // fitted series extends a little beyond the observed country coordinates.
  if (trace > 0) {
    const fit = gap => -0.37023331872860177 + 0.15453471981239655 * gap;
    const start = -4.5610470806479535;
    const end = M.lerp(start, 0.3386932167157273, trace);
    M.line(ctx, x(start), y(fit(start)), x(end), y(fit(end)), cream, 8);
    M.line(ctx, x(start), y(fit(start)), x(end), y(fit(end)), cobalt, 4);
  }

  // The two values appear at their speech cues; both are final measurements.
  if (claim > 0) {
    ctx.save();
    ctx.globalAlpha *= claim;
    const x = 767 + (1 - claim) * 20;
    M.text(ctx, 'Paper’s reported share', x, 229, 29, {weight: 620});
    M.text(ctx, 'At least 25%', x - 2, 300, 64, {color: red, weight: 740});
    ctx.restore();
  }
  if (trace > 0) {
    ctx.save();
    ctx.globalAlpha *= M.ease(t, sheetAt, sheetAt + .45);
    M.line(ctx, 767, 327, 1216, 327, cobalt, 1);
    M.text(ctx, 'Share from spreadsheet fit', 767, 376, 29, {weight: 620});
    ctx.globalAlpha *= value;
    M.text(ctx, '15.5%', 765, 453, 74, {weight: 740});
    ctx.restore();
  }
}
