// One square is one million tonnes. Fill a shared cell from left to right
// when the land–marine boundary falls inside it.
function drawEcology(ctx, t) {
  const {ink, muted, green, rust} = M.c;
  const land = 22.44, sea = 39, sheep = 38.9;
  const marine = M.ease(t, 5.388, 8.434);
  const edge = 31, pitch = 36, baseline = 442;
  const flockX = 110, wildX = 664;

  function tiles(left, from, to, color) {
    ctx.fillStyle = color;
    for (let i = Math.floor(from); i < Math.ceil(to); i++) {
      const start = Math.max(0, from - i);
      const end = Math.min(1, to - i);
      const x = left + i % 10 * pitch;
      const y = baseline - Math.floor(i / 10) * pitch - edge;
      ctx.fillRect(x + start * edge, y, (end - start) * edge, edge);
    }
  }

  function legend(x, label, color) {
    ctx.fillStyle = color;
    ctx.fillRect(x, 464, 21, 21);
    M.text(ctx, label, x + 32, 486, 29, {color});
  }

  ctx.save();
  M.text(ctx, 'Sheep', flockX, 188, 38, {weight: 570});
  M.text(ctx, '38.9', flockX + 395, 189, 56, {align: 'right', color: rust, weight: 620});
  M.text(ctx, 'Wild mammals', wildX, 188, 38, {weight: 570});
  const totalIn = M.ease(t, 8.434, 8.77);
  ctx.save();
  ctx.globalAlpha *= 1 - M.ease(t, 5.388, 5.72);
  M.text(ctx, '22.44', 1180, 189, 56, {align: 'right', weight: 620});
  ctx.restore();
  ctx.save();
  ctx.globalAlpha *= totalIn;
  M.text(ctx, '61.44', 1180, 189, 56, {align: 'right', color: green, weight: 620});
  ctx.restore();

  tiles(flockX, 0, sheep, rust);
  tiles(wildX, 0, land, ink);
  tiles(wildX, land, land + sea * marine, green);
  M.text(ctx, '1 square = 1 million tonnes', flockX, 486, 28, {color: muted});
  legend(wildX, 'Land 22.44', ink);
  ctx.globalAlpha *= M.ease(t, 5.388, 6.22);
  legend(wildX + 230, 'Marine 39.0', green);
  ctx.restore();
}

function drawEconomics(ctx, t) {
  const {ink, muted, soft, green, rust} = M.c;
  // Constructed three-country test, review-pwt-benchmarks.py. C has no 2005
  // benchmark. Its 1996 and new 2011 investment PPPs bracket 2003–04.
  const x = year => 110 + (year - 1996) * 34;
  const y = price => 411 - (price - 1) * 21;
  const survey = M.ease(t, 6.30, 7.30);
  const backfill = M.ease(t, 7.55, 9.48);
  const result = M.ease(t, 10.0, 10.75);

  function dot(year, price, color, radius) {
    ctx.beginPath();
    ctx.arc(x(year), y(price), radius, 0, 2 * Math.PI);
    ctx.fillStyle = color;
    ctx.fill();
  }

  ctx.save();
  M.text(ctx, 'Country C’s investment price', 82, 186, 34, {weight: 600});
  M.text(ctx, 'Country B’s measured growth', 695, 186, 34, {weight: 600});
  M.text(ctx, 'Same 2003–04 accounts', 695, 233, 31, {color: muted});

  // Highlight exactly the historical interval being revalued in B.
  ctx.fillStyle = soft;
  ctx.fillRect(x(2003), 233, x(2004) - x(2003), 194);
  M.line(ctx, x(1996), y(1), x(2004), y(1), rust, 4);
  dot(1996, 1, rust, 7);
  dot(2003, 1, rust, 5);
  dot(2004, 1, rust, 5);
  M.text(ctx, '1', x(1996), 388, 32, {color: rust, align: 'center', weight: 600});
  M.text(ctx, '1996', x(1996), 470, 27, {align: 'center', color: muted});
  M.text(ctx, '2003–04', (x(2003) + x(2004)) / 2, 470, 27, {align: 'center', color: ink});

  ctx.save();
  ctx.globalAlpha *= survey;
  dot(2011, 8.5, green, 8);
  M.text(ctx, '8.5', x(2011), y(8.5) - 20, 33, {align: 'center', color: green, weight: 600});
  M.text(ctx, '2011 survey', x(2011) + 15, 470, 27, {align: 'center', color: green});
  ctx.restore();

  // Reveal the actual interpolation backwards from the new observation.
  // Only documented prices get readouts. The right side shows discrete
  // growth estimates for the same interval under the two benchmark sets.
  if (backfill > 0) {
    ctx.save();
    const cut = M.lerp(x(2011), x(1996), backfill);
    ctx.beginPath();
    ctx.rect(cut - 1, 216, x(2011) - cut + 14, 214);
    ctx.clip();
    M.line(ctx, x(2011), y(8.5), x(1996), y(1), green, 4);
    dot(2003, 4.5, green, 5);
    dot(2004, 5, green, 5);
    ctx.restore();
    // Both survey vintages use the same 1996 observation.
    dot(1996, 1, rust, 7);
  }
  ctx.save();
  ctx.globalAlpha *= M.ease(t, 8.95, 9.5);
  M.text(ctx, '4.5', x(2003) - 12, y(4.5) - 10, 28, {color: green, align: 'right', weight: 600});
  M.text(ctx, '5', x(2004) + 10, y(5) + 31, 28, {color: green, weight: 600});
  ctx.restore();

  M.text(ctx, '0%', 695, 352, 77, {color: rust, weight: 600});
  ctx.save();
  ctx.globalAlpha *= M.ease(t, 8.481, 9.42);
  M.line(ctx, 831, 323, 890, 323, ink, 3);
  M.line(ctx, 890, 323, 879, 314, ink, 3);
  M.line(ctx, 890, 323, 879, 332, ink, 3);
  ctx.restore();
  ctx.globalAlpha *= result;
  M.text(ctx, '19.98%', 916, 352, 77, {color: green, weight: 600});
  ctx.restore();
}
