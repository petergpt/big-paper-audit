// Teachey & Kipping (2018), exponential detrending. The earlier workshop fit
// supplies the first pair of log evidences, the released final fits the second.
// Table 1 reports the earlier evidence ratio, 2 ln(M/T) = 17.81.
// Differences on this natural-log axis give the log of the evidence ratio.
function drawAstronomy(ctx, t, scene) {
  const {cobalt, red} = M.c;
  const publishedAt = filmCue(scene, 'by over 7,000 to 1.');
  const strongerAt = filmCue(scene, 'the planet without a moon got more support.');
  const finalAt = filmCue(scene, 'but by 27 to 1.');
  const earlier = {alone: 6305.11, moon: 6314.01, y: 255};
  const final = {alone: 6310.71455, moon: 6314.00943, y: 372};
  const left = 266, right = 855;
  const x = logEvidence => left + (logEvidence - 6304) / 11 * (right - left);

  M.text(ctx, 'How strong was the evidence for a moon?', 64, 79, 53, {weight: 750});
  M.line(ctx, 64, 107, 1216, 107, cobalt, 2);

  function mark(x, y, moon) {
    ctx.beginPath();
    if (moon) {
      ctx.arc(x, y, 11, 0, 2 * Math.PI);
    } else {
      ctx.moveTo(x, y - 13);
      ctx.lineTo(x + 13, y + 11);
      ctx.lineTo(x - 13, y + 11);
      ctx.closePath();
    }
    ctx.fillStyle = moon ? cobalt : red;
    ctx.fill();
  }
  mark(77, 153, false);
  M.text(ctx, 'Planet alone, crossing early or late', 104, 163, 29, {weight: 600});
  mark(713, 153, true);
  M.text(ctx, 'Planet with a moon', 740, 163, 29, {weight: 600});

  for (const tick of [6305, 6310, 6315]) {
    const tx = x(tick);
    ctx.save();
    ctx.globalAlpha *= .18;
    M.line(ctx, tx, 207, tx, 415, cobalt, 1.5);
    ctx.restore();
    M.text(ctx, tick.toLocaleString('en-US'), tx, 446, 25, {align: 'center'});
  }
  M.line(ctx, left, 415, right, 415, cobalt, 2);
  M.text(ctx, 'Log evidence · further right means more support', left, 491, 26, {weight: 570});
  M.text(ctx, 'Earlier fit', 64, earlier.y + 12, 32, {weight: 680});
  M.text(ctx, 'Final fit', 64, final.y + 12, 32, {weight: 680});

  const moreSupport = M.ease(t, strongerAt, strongerAt + .4);
  // Trace the change between fits. Only the four measured scores get marks.
  if (moreSupport > 0) {
    ctx.save();
    ctx.globalAlpha *= .62;
    for (const [model, ink] of [['alone', red], ['moon', cobalt]]) {
      const startX = x(earlier[model]);
      M.line(ctx, startX, earlier.y, M.lerp(startX, x(final[model]), moreSupport),
        M.lerp(earlier.y, final.y, moreSupport), ink, 3);
    }
    ctx.restore();
  }
  for (const fit of [earlier, final]) {
    ctx.save();
    if (fit === final) ctx.globalAlpha *= M.ease(t, strongerAt + .4, strongerAt + .53);
    mark(x(fit.alone), fit.y, false);
    mark(x(fit.moon), fit.y, true);
    ctx.restore();
  }

  M.line(ctx, 907, 206, 907, 417, cobalt, 1);
  M.text(ctx, 'Moon model leads by', 932, 214, 27, {weight: 660});
  function ratio(value, y, note, start) {
    if (t <= start) return;
    ctx.save();
    ctx.globalAlpha *= M.ease(t, start, start + .35);
    M.text(ctx, value, 930, y + 20, 51, {weight: 760});
    M.text(ctx, note, 933, y + 55, 24);
    ctx.restore();
  }
  ratio('>7,000:1', earlier.y, 'Published in Table 1', publishedAt);
  ratio('≈27:1', final.y, 'Final calculation', finalAt);
}
