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
  const {ink, muted, rust, green} = M.c;
  const visits = 32381953858;
  const distinct = 5656900958;
  const left = 80, width = 1120, y = 303;
  const distinctWidth = width * distinct / visits;
  const repeat = M.ease(t, 5.57, 6.36);
  const countedOnce = M.ease(t, 7.44, 9.32);
  const billions = n => (n / 1e9).toFixed(2) + " billion";

  M.text(ctx, "Search entries passing both filters", left, 180, 35, {weight: 550});
  M.text(ctx, billions(visits), left, 266, 76, {color: rust, weight: 615});
  ctx.fillStyle = rust;
  ctx.fillRect(left, y, width, 46);

  ctx.save();
  ctx.globalAlpha *= repeat;
  ctx.fillStyle = "#d7d9cf";
  ctx.fillRect(left + distinctWidth, y, width - distinctWidth, 46);
  M.text(ctx, billions(visits - distinct) + " repeat visits", left + distinctWidth + 22, 396, 33, {color: muted});
  ctx.restore();

  ctx.save();
  ctx.globalAlpha *= countedOnce;
  ctx.fillStyle = green;
  ctx.fillRect(left, y, distinctWidth, 46);
  M.line(ctx, left + distinctWidth / 2, y + 46, left + distinctWidth / 2, 429, green, 2);
  M.text(ctx, billions(distinct) + " distinct combinations", left, 482, 47, {color: green, weight: 595});
  ctx.restore();
}

function drawAstronomy(ctx, t) {
  const {ink, muted, soft, rust, green} = M.c;
  const left = 119, right = 1161, axis = 349;
  const x = ratio => left + (right - left) * Math.log10(ratio) / 4;
  const published = x(7369), final = x(27);
  const change = M.ease(t, 5.75, 9.2);

  M.text(ctx, "Evidence for the moon model", 76, 180, 38, {weight: 570});
  M.text(ctx, "Relative to the planet-only model", 78, 223, 29, {color: muted});
  M.line(ctx, left, axis, right, axis, soft, 3);
  [1, 10, 100, 1000, 10000].forEach(ratio => {
    const tick = x(ratio);
    M.line(ctx, tick, axis - 7, tick, axis + 10, muted, 2);
    M.text(ctx, ratio.toLocaleString("en-US") + ":1", tick, 391, 28, {align: "center", color: ink});
  });

  function point(at, colour) {
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.arc(at, axis, 10, 0, Math.PI * 2);
    ctx.fill();
  }
  point(published, rust);
  M.line(ctx, published, axis - 13, published, 266, rust, 2);
  M.text(ctx, "Published Table 1", published, 173, 29, {align: "right", color: rust});
  M.text(ctx, "7,369:1", published, 248, 74, {align: "right", color: rust, weight: 620});

  if (change > 0) {
    const cursor = M.lerp(published, final, change);
    M.line(ctx, cursor, axis, published, axis, green, 4);
    point(published, rust);
    point(cursor, green);
    ctx.save();
    ctx.globalAlpha *= M.ease(t, 8.68, 9.52);
    M.text(ctx, "27:1", final, 487, 70, {align: "center", color: green, weight: 615});
    M.text(ctx, "Archived final fit", final + 96, 482, 32, {color: green});
    ctx.restore();
  }
}
