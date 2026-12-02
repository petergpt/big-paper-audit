// Classic-script scene painters. All cue times are seconds from voice start.
function drawSocial(ctx, t) {
  const { ink, muted, rust, green, soft } = M.c;
  const ratioX = 240;
  const barX = 470;
  const barWidth = 740;
  const match = M.ease(t, 8.0, 9.35);
  const shrink = M.ease(t, 9.35, 12.45);
  const result = M.ease(t, 11.71, 12.55);

  function fraction(numerator, centerY, color) {
    const style = { color, align: "center", weight: 600 };
    M.text(ctx, numerator, ratioX, centerY - 9, 42, style);
    M.line(ctx, ratioX - 89, centerY, ratioX + 89, centerY, color, 2);
    M.text(ctx, "14.68m", ratioX, centerY + 42, 42, style);
  }

  ctx.save();
  M.text(ctx, "Jiangxi internet users", ratioX, 164, 30, { align: "center", color: ink });
  M.text(ctx, "Projected posts per year in China", barX, 164, 30, { color: ink });

  // The provincial factor multiplies the common district rate and national user base.
  fraction("20.1m", 248, rust);
  M.text(ctx, "448 million", barX, 259, 78, { color: rust, weight: 650 });
  ctx.fillStyle = rust;
  ctx.fillRect(barX, 277, barWidth, 20);
  M.text(ctx, "Published projection", barX, 335, 27, { color: muted });

  ctx.save();
  ctx.globalAlpha *= match;
  fraction("14.68m", 415, green);
  const width = barWidth * M.lerp(1, 328 / 448, shrink);
  ctx.fillStyle = soft;
  ctx.fillRect(barX, 444, barWidth, 20);
  ctx.fillStyle = green;
  ctx.fillRect(barX, 444, width, 20);
  M.text(ctx, "Same provincial count at both steps", barX, 500, 27, { color: muted });
  ctx.globalAlpha *= result;
  M.text(ctx, "328 million", barX, 426, 78, { color: green, weight: 650 });
  ctx.restore();
  ctx.restore();
}

function drawMaterials(ctx, t) {
  const {ink, muted, soft, green, rust, bg} = M.c;
  const start = 65, width = 1145;
  const visits = 32381953858, distinct = 5656900958;
  const uniqueWidth = width * distinct / visits;
  const split = M.ease(t, 5.57, 7.24);
  const separate = M.ease(t, 7.44, 9.55);
  const y = 268, h = 43;
  ctx.save();
  M.text(ctx, "Four-ion combinations", start, 164, 32, {weight: 590});
  M.text(ctx, '32.38 billion', start, 242, 72, {color: rust, weight: 640});
  M.text(ctx, 'visits passing both filters', 1212, 240, 27, {color: muted, align: 'right'});

  // One shared scale. Repeated visits recede as the distinct segment separates.
  ctx.fillStyle = rust;
  ctx.fillRect(start, y, width, h);
  ctx.save();
  ctx.globalAlpha *= split;
  ctx.fillStyle = soft;
  ctx.fillRect(start + uniqueWidth, y, width - uniqueWidth, h);
  ctx.fillStyle = bg;
  ctx.fillRect(start + uniqueWidth - 1, y - 2, 3, h + 4);
  M.text(ctx, 'Repeat visits', start + uniqueWidth + 19, y + h + 39, 27, {color: muted});
  ctx.restore();
  ctx.save();
  ctx.globalAlpha *= separate;
  const resultY = y + 124 * separate;
  ctx.fillStyle = '#B6C8BD';
  ctx.fillRect(start, y, uniqueWidth, h);
  M.line(ctx, start + uniqueWidth, y + h, start + uniqueWidth, resultY, soft, 2);
  ctx.fillStyle = green;
  ctx.fillRect(start, resultY, uniqueWidth, h);
  M.text(ctx, '5.66 billion', start + uniqueWidth + 26, resultY + 43, 68,
         {color: green, weight: 640});
  M.text(ctx, 'Each set of four ions in the same ratio counts once.', start, 498, 31, {color: ink});
  ctx.restore();
  ctx.restore();
}

function drawAstronomy(ctx, t) {
  const { ink, muted, soft, green, rust } = M.c;
  const left = 126;
  const decade = 254;
  const axisY = 352;
  const x = ratio => left + decade * Math.log10(ratio);
  const published = x(7369);
  const final = x(27);
  const slide = M.ease(t, 5.75, 9.20);
  const reveal = M.ease(t, 8.68, 9.52);
  const cursor = M.lerp(published, final, slide);

  ctx.save();
  M.text(ctx, "Evidence for the moon model over the timing-only model", 68, 164, 31, { color: ink });
  M.line(ctx, left, axisY, x(10000), axisY, soft, 4);
  const decades = ["1:1", "10:1", "100:1", "1,000:1", "10,000:1"];
  decades.forEach((label, i) => {
    const tick = left + i * decade;
    M.line(ctx, tick, axisY, tick, axisY + 15, muted, 2);
    M.text(ctx, label, tick, 404, 29, { color: muted, align: "center" });
  });
  M.text(ctx, "Equal support", 68, 452, 27, { color: ink });
  M.text(ctx, "Table 1", published, 226, 28, { color: muted, align: "right" });
  M.text(ctx, "7,369:1", published, 307, 80, { color: rust, weight: 650, align: "right" });
  M.line(ctx, published, 318, published, axisY, rust, 2);
  if (slide > 0) M.line(ctx, cursor, axisY, published, axisY, green, 6);

  function point(position, color, radius) {
    ctx.beginPath();
    ctx.arc(position, axisY, radius, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }
  point(published, rust, 9);
  if (slide > 0) point(cursor, green, 10);
  ctx.globalAlpha *= reveal;
  M.text(ctx, "Final run", final, 226, 28, { color: muted, align: "center" });
  M.text(ctx, "27:1", final, 307, 80, { color: green, weight: 650, align: "center" });
  M.line(ctx, final, 318, final, axisY - 10, green, 2);
  ctx.restore();
}
