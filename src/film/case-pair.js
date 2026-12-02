// Finding 56, Figure 6. Both coordinates are differences in natural logs,
// relative to the US. The 127 complete J/P pairs come from the authors' workbook.
function drawEconomics(ctx, t, scene) {
  const {cobalt, cream, red} = M.c;
  const points = filmData.economicsPoints;
  const quarterAt = filmCue(scene, 'at least a quarter');
  const sheetAt = filmCue(scene, '15.5%', 'fifteen and a half');
  const checkAt = filmCue(scene, 'We repeated');
  const progress = (at, duration = .5) => M.ease(t, at, at + duration);
  const quarter = progress(quarterAt), sheet = progress(sheetAt), check = progress(checkAt);

  M.text(ctx, 'How much did later technology adoption explain?', 64, 79, 46, {weight: 750});
  M.line(ctx, 64, 108, 1216, 108, cobalt, 2);
  M.text(ctx, 'Share of the income gap', 64, 168, 34, {weight: 650});
  M.text(ctx, 'between countries', 64, 206, 34, {weight: 650});

  function estimate(label, value, y, ink, emphasis) {
    M.text(ctx, label, 65, y, 27, {weight: 550});
    M.text(ctx, value, 62, y + 69, 66, {weight: 760, color: ink});
    const width = ctx.measureText(value).width;
    if (emphasis > 0) M.line(ctx, 65, y + 80, 65 + emphasis * width, y + 80, ink, 4);
  }
  estimate('Reported in the paper', 'At least 25%', 262, red, quarter * (1 - sheet));
  estimate('In the authors’ spreadsheet', '15.5%', 380, cobalt, sheet);
  if (check > 0) {
    ctx.save();
    ctx.globalAlpha *= check;
    M.text(ctx, 'Our recalculation agrees.', 65, 494, 25, {weight: 550});
    ctx.restore();
  }

  const left = 697, right = 1206, top = 231, bottom = 431;
  const x = value => left + (value + 5) / 6 * (right - left);
  const y = value => bottom - (value + 2) / 2.4 * (bottom - top);
  const tickLabel = n => String(n).replace('-', '−');

  M.text(ctx, 'Income per person in ' + points.length + ' countries', 596, 167, 31, {weight: 670});
  M.text(ctx, 'Relative to the US in 2000, in log points', 597, 202, 25);
  for (const tick of [-2, -1, 0]) {
    ctx.save();
    ctx.globalAlpha *= tick === 0 ? .27 : .13;
    M.line(ctx, left, y(tick), right, y(tick), cobalt, 1.5);
    ctx.restore();
    M.text(ctx, tickLabel(tick), left - 11, y(tick) + 7, 21, {align: 'right'});
  }
  for (let tick = -5; tick <= 1; tick++) {
    M.line(ctx, x(tick), bottom, x(tick), bottom + 6, cobalt, 1.5);
    M.text(ctx, tickLabel(tick), x(tick), bottom + 30, 21, {align: 'center'});
  }
  M.line(ctx, left, top, left, bottom, cobalt, 2);
  M.line(ctx, left, bottom, right, bottom, cobalt, 2);
  M.text(ctx, 'Observed income gap', (left + right) / 2, 499, 25, {align: 'center', weight: 600});
  ctx.save();
  ctx.translate(630, (top + bottom) / 2);
  ctx.rotate(-Math.PI / 2);
  M.text(ctx, 'Gap from delays', 0, 0, 22, {align: 'center', weight: 600});
  ctx.restore();

  ctx.save();
  ctx.globalAlpha *= .66;
  ctx.fillStyle = cobalt;
  for (const [, observed, predicted] of points) {
    ctx.beginPath();
    ctx.arc(x(observed), y(predicted), 3.7, 0, 2 * Math.PI);
    ctx.fill();
  }
  ctx.restore();

  // TFP!L183:M183 and the full range of the workbook's fitted J/S series.
  // Trace the stored fit when the spreadsheet result is spoken.
  if (sheet > 0) {
    const fit = value => -0.37023331872860177 + 0.15453471981239655 * value;
    const a = -4.5610470806479535;
    const b = M.lerp(a, 0.3386932167157273, progress(sheetAt, 1.25));
    M.line(ctx, x(a), y(fit(a)), x(b), y(fit(b)), cream, 7);
    M.line(ctx, x(a), y(fit(a)), x(b), y(fit(b)), cobalt, 3.5);
  }
}
