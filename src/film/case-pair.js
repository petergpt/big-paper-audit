// Voice-relative cues from the v14 case recut. Geometry is in logical pixels.
function drawEcology(ctx, t) {
  const { ink, muted, soft, green, rust, bg } = M.c;
  const left = 68;
  const scale = 18.6; // Pixels per million tonnes in both rows.
  const landEnd = left + 22.44 * scale;
  const sheepEnd = left + 38.9 * scale;
  const marine = M.ease(t, 5.39, 8.44);
  const wildEnd = landEnd + 39.0 * scale * marine;

  ctx.save();
  M.text(ctx, 'Million tonnes', left, 161, 28, { color: muted });
  M.text(ctx, 'Sheep', left, 244, 36, { weight: 600 });
  M.text(ctx, '38.9', sheepEnd, 244, 76, { align: 'right', color: rust, weight: 650 });

  // Carry the fixed sheep endpoint down to the wild row to expose the crossover.
  M.line(ctx, sheepEnd, 281, sheepEnd, 414, soft, 2);
  ctx.fillStyle = rust;
  ctx.fillRect(left, 256, sheepEnd - left, 28);

  M.text(ctx, 'Wild mammals', left, 377, 36, { weight: 600 });
  ctx.fillStyle = ink;
  ctx.fillRect(left, 393, landEnd - left, 31);
  ctx.fillStyle = green;
  ctx.fillRect(landEnd, 393, wildEnd - landEnd, 31);
  if (wildEnd - landEnd > 3) {
    ctx.fillStyle = bg;
    ctx.fillRect(landEnd - 1, 393, 2, 31);
  }

  M.text(ctx, 'Land  22.44', left, 473, 32, { color: ink });
  ctx.save();
  ctx.globalAlpha *= marine;
  M.text(ctx, 'Marine  39.0', landEnd + 12, 473, 32, { color: green });
  ctx.restore();

  ctx.globalAlpha *= M.ease(t, 8.03, 8.87);
  M.text(ctx, '61.44', left + 61.44 * scale, 377, 76, { align: 'right', color: green, weight: 650 });
  ctx.restore();
}

function drawEconomics(ctx, t) {
  const { ink, muted, soft, green, rust } = M.c;
  const x0 = 310, x1 = 986, bottom = 411, amplitude = 161;
  const top = bottom - amplitude * 19.98 / 20;
  const reveal = M.ease(t, 7.55, 10.55);

  ctx.save();
  M.text(ctx, 'Country B’s growth, 2003–04', 64, 171, 33, {weight: 600});
  M.text(ctx, 'Three-country test', 1216, 171, 27, {align: 'right', color: muted});
  for (const rate of [0, 10, 20]) {
    const y = bottom - amplitude * rate / 20;
    M.line(ctx, 151, y, 1198, y, soft, 1.5);
    M.text(ctx, rate + '%', 131, y + 8, 25, {align: 'right', color: muted});
  }

  // The endpoints are two estimates of the same historical interval.
  // A moving clip reveals their connecting line without inventing a third estimate.
  ctx.save();
  ctx.beginPath();
  ctx.rect(x0 - 2, 190, (x1 - x0 + 4) * reveal, 263);
  ctx.clip();
  M.line(ctx, x0, bottom, x1, top, green, 5);
  ctx.restore();

  function point(x, y, color) {
    ctx.beginPath();
    ctx.arc(x, y, 10, 0, 2 * Math.PI);
    ctx.fillStyle = color;
    ctx.fill();
  }
  point(x0, bottom, rust);
  M.text(ctx, '0%', x0, bottom - 28, 76, {color: rust, weight: 650, align: 'center'});
  M.text(ctx, 'Original survey', x0, 477, 31, {color: ink, align: 'center'});
  ctx.globalAlpha *= M.ease(t, 6.3, 7.3);
  M.text(ctx, 'New survey in country C', x1, 477, 31, {color: ink, align: 'center'});
  ctx.globalAlpha *= M.ease(t, 10.0, 10.75);
  point(x1, top, green);
  M.text(ctx, '19.98%', x1, top - 17, 64, {color: green, weight: 650, align: 'center'});
  ctx.restore();
}
