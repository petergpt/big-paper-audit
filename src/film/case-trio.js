// Copying the same Jiangxi estimate into both sides of the provincial ratio
// changes only the multiplier. Hold the national extrapolation on a fixed scale.
function drawSocial(ctx, t) {
  const {ink, muted, rust, green, soft} = M.c;
  const match=M.ease(t,8.0,10.05), revised=M.ease(t,9.45,12.25);
  const left=641, right=1200, tip=left+(right-left)*M.lerp(1,328/448,revised);
  ctx.save();
  M.text(ctx,'Jiangxi internet users',81,202,35,{weight:570});
  M.text(ctx,'Projected posts per year',left,202,35,{weight:570});
  M.line(ctx,85,321,365,321,ink,2);
  M.text(ctx,'14.68m',89,391,61,{color:match>0?green:ink,weight:540});
  ctx.save();ctx.globalAlpha*=1-match;
  M.text(ctx,'20.05m',89,298,61,{color:rust,weight:540});
  ctx.restore();
  ctx.save();ctx.globalAlpha*=match;
  M.text(ctx,'14.68m',89,M.lerp(391,298,match),61,{color:green,weight:540});
  ctx.restore();
  const appear=M.ease(t,2.15,3.4);
  ctx.save();ctx.globalAlpha*=appear;
  ctx.fillStyle=soft;ctx.fillRect(left,367,right-left,25);
  ctx.fillStyle=revised===0?rust:green;ctx.fillRect(left,367,tip-left,25);
  ctx.save();ctx.globalAlpha*=1-M.ease(revised,0,.36);
  M.text(ctx,'448 million',left,325,75,{color:rust,weight:620});
  ctx.restore();
  ctx.globalAlpha*=M.ease(revised,.60,1);
  M.text(ctx,'328 million',left,325,75,{color:green,weight:620});
  ctx.restore();
  ctx.restore();
}

function drawMaterials(ctx, t) {
  const { ink, muted, green, rust } = M.c;
  const repeat = M.ease(t, 5.571, 6.32);
  const merge = M.ease(t, 7.443, 9.55);
  const visits = 32381953858, distinct = 5656900958;
  const left = 79, right = 1201;
  const width = right - left;
  // In both search sets Fe supplies two ion labels. Na is available only in
  // the second set and supplies none. Charges sum to 2 + 3 - 2×2 - 1 = 0.
  const ions = 'Fe²⁺     Fe³⁺     O²⁻     F⁻';
  const ratio = '1 : 1 : 2 : 1';
  function visit(sourceY, targetY, color, labelOpacity) {
    ctx.beginPath();
    ctx.moveTo(389, sourceY);
    ctx.bezierCurveTo(457, sourceY, 451, targetY, 518, targetY);
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.save();
    ctx.globalAlpha *= labelOpacity;
    M.text(ctx, ions, 531, targetY + 13, 42, {color, weight: 570});
    M.text(ctx, ratio, right, targetY + 13, 42, {color, weight: 570, align: 'right'});
    ctx.restore();
  }

  ctx.save();
  M.text(ctx, 'Example search sets', left, 175, 32, {color: muted});
  M.text(ctx, 'Four ions', 531, 175, 32, {color: muted});
  M.text(ctx, 'Ratio', right, 175, 32, {align: 'right', color: muted});
  M.text(ctx, 'Fe · O · F', left, 246, 43, {weight: 550});
  ctx.save();
  ctx.globalAlpha *= repeat;
  M.text(ctx, 'Fe · O · F · Na', left, 326, 43, {weight: 550});
  ctx.restore();

  // Both visits slide into register at precisely the same tuple and ratio.
  const firstY = M.lerp(231, 271, merge);
  const secondY = M.lerp(311, 271, merge);
  ctx.save();
  ctx.globalAlpha *= repeat;
  visit(311, secondY, merge === 1 ? green : rust, 1 - M.ease(merge, 0.4, 0.85));
  ctx.restore();
  visit(231, firstY, merge === 1 ? green : ink, 1);

  // Both bars start at zero. The full width represents all passing visits.
  const full = M.ease(t, 1.36, 2.727);
  M.text(ctx, '32.38 billion visits', right, 386, 41, {align: 'right', color: rust, weight: 600});
  ctx.fillStyle = rust;
  ctx.fillRect(left, 398, width * full, 16);
  if (merge > 0) {
    const end = left + width * M.lerp(1, distinct / visits, merge);
    ctx.fillStyle = green;
    ctx.fillRect(left, 422, end - left, 16);
    ctx.globalAlpha *= merge;
    M.text(ctx, '5.66 billion distinct', left, 489, 43, {color: green, weight: 610});
  }
  ctx.restore();
}

function drawAstronomy(ctx, t) {
  const { ink, muted, soft, green, rust } = M.c;
  const left = 122, step = 250, axisY = 349;
  const table = Math.log10(7369), archive = Math.log10(27);
  const extend = M.ease(t, 0.35, 2.676);
  const retract = M.ease(t, 5.75, 9.20);
  const reveal = M.ease(t, 8.68, 9.52);
  const x = power => left + step * power;

  // Each arch spans a tenfold increase. Clip the last arch at log10(ratio)
  // so even the fractional decade uses the same horizontal calibration.
  function decades(power, color) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(left - 3, axisY - 62, step * power + 3, 67);
    ctx.clip();
    ctx.strokeStyle = color;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(left, axisY);
    for (let i = 0; i < 4; i++) {
      ctx.quadraticCurveTo(x(i + 0.5), axisY - 114, x(i + 1), axisY);
    }
    ctx.stroke();
    ctx.restore();
  }
  function mark(power, color) {
    const f = power % 1;
    const y = axisY - 228 * f * (1 - f);
    M.line(ctx, x(power), y, x(power), axisY + 3, color, 3);
    ctx.beginPath();
    ctx.arc(x(power), y, 8, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    return y;
  }

  ctx.save();
  M.text(ctx, 'Evidence for the moon model', 78, 182, 38, {weight: 580});
  M.text(ctx, 'vs. a planet with variable transit times', 78, 222, 30, {color: muted});
  M.line(ctx, left, axisY, x(4), axisY, muted, 2);
  ['1:1', '10:1', '100:1', '1,000:1', '10,000:1'].forEach((label, i) => {
    M.line(ctx, x(i), axisY, x(i), axisY + 13, muted, 2);
    M.text(ctx, label, x(i), 397, 32, {align: 'center', color: ink});
    if (i < 4) {
      for (let n = 2; n < 10; n++) {
        const tick = x(i + Math.log10(n));
        M.line(ctx, tick, axisY, tick, axisY + 7, muted, 1.5);
      }
    }
  });
  const printedPower = table * extend;
  decades(printedPower, retract ? soft : rust);
  const printedY = mark(printedPower, rust);
  ctx.save();
  ctx.globalAlpha *= M.ease(t, 2.30, 2.676);
  M.text(ctx, 'Published Table 1', x(table), 179, 30, {align: 'right', color: rust});
  M.text(ctx, '7,369:1', x(table), 251, 74, {align: 'right', color: rust, weight: 635});
  M.line(ctx, x(table), 260, x(table), printedY - 12, rust, 2);
  ctx.restore();

  if (retract > 0) {
    const power = M.lerp(table, archive, retract);
    decades(power, green);
    mark(power, green);
    ctx.globalAlpha *= reveal;
    // Keep the archived endpoint attached to its exact location on the ruler.
    M.line(ctx, x(archive), axisY + 6, x(archive), 428, green, 2);
    M.text(ctx, '27:1', x(archive), 489, 72, {align: 'center', color: green, weight: 635});
    M.text(ctx, 'Archived final fit', x(archive) + 98, 484, 35, {color: green});
  }
  ctx.restore();
}
