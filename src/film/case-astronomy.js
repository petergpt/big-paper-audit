// Exponential detrending, Teachey & Kipping (2018). The first pair of log
// evidences is from workshop slide 17. The second is from the released fits.
// Table 1's 2 ln(M/T) = 17.81 corresponds to its published lead.
function drawAstronomy(ctx, t, scene) {
  const {cobalt, red, cream, coral} = M.c;
  const cue = (...words) => filmCue(scene, ...words);
  const compareAt = cue('In one test');
  const reportedAt = cue('over 7,000 to 1', 'over 7,000 to one', 'over seven thousand to one');
  const earlierAt = cue('That was an earlier result');
  const finalAt = cue('In the final calculation');
  const leadAt = cue('The moon model still led');
  const ratioAt = cue('27 to 1', '27 to one', 'twenty-seven to one');
  const earlier = {planet: 6305.11, moon: 6314.01, y: 249};
  const final = {planet: 6310.71455, moon: 6314.00943, y: 377};
  const x = score => 276 + (score - 6304) / 11 * 562;
  function layer(opacity, draw) {
    if (opacity <= 0) return;
    ctx.save();
    ctx.globalAlpha *= opacity;
    draw();
    ctx.restore();
  }
  function disc(cx, cy, r, ink) {
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, 2 * Math.PI);
    ctx.fillStyle = ink;
    ctx.fill();
  }
  // The stylised transit silhouettes also serve as the two plot symbols.
  // The centre of each large disc is the model's position on the score axis.
  function model(cx, cy, r, moon) {
    disc(cx, cy, r, moon ? cobalt : red);
    if (moon) {
      disc(cx + r * 1.38, cy - r * .88, r * .56, cream);
      disc(cx + r * 1.38, cy - r * .88, r * .41, cobalt);
    }
  }

  M.text(ctx, 'Does the starlight favour a moon?', 64, 80, 55, {weight: 750});
  M.line(ctx, 64, 106, 1216, 106, cobalt, 2);
  const fold = M.ease(t, compareAt, compareAt + .95);
  const transit = M.ease(t, -(scene.lead || .3), compareAt + .72);
  for (const moon of [false, true]) {
    const cx = moon ? 886 : 365;
    const keyX = moon ? 374 : 78;
    const cy = M.lerp(266, 150, fold);
    const starX = M.lerp(cx, keyX, fold);
    layer(1 - fold, () => {
      const radius = M.lerp(78, 12, fold);
      layer(.45, () => disc(starX, cy, radius, coral));
      ctx.beginPath();
      ctx.arc(starX, cy, radius, 0, 2 * Math.PI);
      ctx.strokeStyle = coral;
      ctx.lineWidth = 2;
      ctx.stroke();
    });
    const planetX = starX + M.lerp(-45, 37, transit) * (1 - fold);
    model(planetX, cy + 4 * (1 - fold), M.lerp(22, 10, fold), moon);
    const label = moon ? 'Planet with a moon' : 'Planet alone';
    const size = M.lerp(39, 28, fold);
    ctx.font = '650 ' + size + 'px Geist, sans-serif';
    const labelX = M.lerp(cx - ctx.measureText(label).width / 2, keyX + 24, fold);
    M.text(ctx, label, labelX, M.lerp(402, 160, fold), size, {weight: 650});
  }

  const from = compareAt + .64;
  const scoreAt = Math.max(from + .85, reportedAt - 1.20);
  const plot = M.ease(t, from, from + .72);
  const span = M.ease(t, from + .2, scoreAt + .35);
  const first = M.ease(t, scoreAt, scoreAt + .42);
  const published = M.ease(t, reportedAt, reportedAt + .46);
  const reused = M.ease(t, earlierAt, earlierAt + .68);
  const lastAt = Math.max(finalAt + .95, leadAt - .72);
  const trace = M.ease(t, finalAt, lastAt);
  const second = M.ease(t, lastAt, lastAt + .42);
  const result = M.ease(t, ratioAt, ratioAt + .52);

  layer(plot, () => {
    M.text(ctx, 'Moon model’s lead', 910, 160, 30, {weight: 660});
    M.line(ctx, 881, 182, 881, 418, cobalt, 1);
    M.text(ctx, 'Paper’s result', 64, earlier.y + 10, 30, {weight: 640});
    M.text(ctx, 'Log evidence', 64, 451, 27, {weight: 600});
    M.text(ctx, 'Higher scores mean more support →', 837, 498, 24, {weight: 570, align: 'right'});
    M.line(ctx, x(6304), 441, x(6315), 441, cobalt, 1.5);
    for (const tick of [6305, 6310, 6315]) {
      M.line(ctx, x(tick), 436, x(tick), 446, cobalt, 1.5);
      M.text(ctx, tick.toLocaleString('en-US'), x(tick), 468, 23, {align: 'center'});
    }
  });

  const a = x(earlier.planet), b = x(earlier.moon);
  const c = x(final.planet), d = x(final.moon);
  // Unroll the gap on a common natural-log scale. Model symbols appear only
  // at observed endpoints. No score or ratio is interpolated for display.
  if (span > 0) M.line(ctx, a, earlier.y, M.lerp(a, b, span), earlier.y, cobalt, 3);
  layer(plot, () => {
    model(a, earlier.y, 10, false);
  });
  layer(first, () => {
    model(b, earlier.y, 10, true);
  });
  layer(published, () => M.text(ctx, '>7,000:1', 906, earlier.y + 17, 58, {weight: 730}));
  layer(reused, () => M.text(ctx, 'from an earlier fit', 64, earlier.y + 46, 24, {color: red, weight: 560}));

  if (trace > 0) {
    const y = M.lerp(earlier.y, final.y, trace);
    const planetX = M.lerp(a, c, trace);
    const moonX = M.lerp(b, d, trace);
    layer(.075, () => {
      ctx.fillStyle = cobalt;
      ctx.beginPath();
      ctx.moveTo(a, earlier.y); ctx.lineTo(b, earlier.y);
      ctx.lineTo(moonX, y); ctx.lineTo(planetX, y);
      ctx.closePath();
      ctx.fill();
    });
    // Leave the earlier marks intact as their two paths diverge.
    M.line(ctx, a + 7, earlier.y + 3, planetX + 7 * (1 - trace), y + 3 * (1 - trace), red, 3);
    M.line(ctx, b, earlier.y + 6, moonX, y + 6 * (1 - trace), cobalt, 3);
    M.line(ctx, planetX, y, moonX, y, cobalt, 1.5);
    layer(M.ease(t, finalAt, finalAt + .45), () =>
      M.text(ctx, 'Final fit', 64, final.y + 10, 30, {weight: 640}));
  }
  layer(second, () => {
    M.line(ctx, c, final.y, d, final.y, cobalt, 3);
    model(c, final.y, 10, false);
    model(d, final.y, 10, true);
  });
  layer(result, () => M.text(ctx, '≈27:1', 906, final.y + 17, 58, {weight: 730}));
}
