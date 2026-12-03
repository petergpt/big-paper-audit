// All visual cues and scene time are relative to the start of the scene WAV.
function filmCue(scene, ...prefixes) {
  for (const prefix of prefixes) {
    const cue = scene.captions.find(c => c.text.replace(/\s+/g, " ").trim().startsWith(prefix));
    if (cue) return cue.start;
  }
  throw new Error("Missing " + scene.name + " caption: " + prefixes.join(" / "));
}

function makeSequence(data) {
  const {cream, cobalt, coral, red} = M.c;
  const drawPaper = makePaperFrames(data);
  const drawDots = makePaperDotScene(data);
  const total = data.papers.length;
  const format = n => n.toLocaleString("en-US");
  const openingScene = data.scenes[0];
  const rows = [
    ["any", "At least a minor error", cobalt, cream, filmCue(openingScene, "855 had")],
    ["serious", "Material or critical error", coral, red, null],
    ["main", "Error undermined a main conclusion", red, cream, filmCue(openingScene, "In 97,")]
  ].map(([key, label, fill, dots, start]) => ({
    count: data.papers.filter(p => p[key]).length, label, fill, dots, start,
    end: openingScene.captions.find(c => c.start === start)?.end
  }));

  function opening(ctx, t) {
    const x = 64, width = 1152;
    M.text(ctx, "Big Paper Audit", x, 93, 67, {weight: 760});
    M.text(ctx, format(total) + " papers audited", x + width, 90, 36, {align: "right", weight: 620});
    // Three nested groups on the same scale. All lengths and values are present before speech.
    const axisY = 167;
    M.line(ctx, x, axisY, x + width, axisY, cobalt, 1.5);
    for (const fraction of [0, .5, 1]) {
      const tick = x + width * fraction;
      M.line(ctx, tick, axisY - 5, tick, axisY + 5, cobalt, 1.5);
      M.text(ctx, format(total * fraction), tick, axisY - 12, 23, {
        align: fraction === 0 ? "left" : fraction === 1 ? "right" : "center"
      });
    }

    rows.forEach(({count, label, fill, dots, start, end}, i) => {
      const y = 200 + i * 128;
      const length = width * count / total;
      const ink = i === 0 ? cobalt : red;
      M.printBar(ctx, x, y, length, 25, fill, dots);
      M.text(ctx, format(count), x, y + 85, 55, {color: ink, weight: 780});
      const countWidth = ctx.measureText(format(count)).width;
      M.text(ctx, label, x + 145, y + 82, 37, {weight: 540});
      if (start === null || t < start || t >= end) return;
      ctx.save();
      ctx.globalAlpha *= M.ease(t, start, start + .14) * (1 - M.ease(t, end - .14, end));
      M.line(ctx, x, y + 96, x + countWidth, y + 96, ink, 5);
      const tip = x + length;
      ctx.fillStyle = ink;
      ctx.beginPath();
      ctx.moveTo(tip - 8, y - 15);
      ctx.lineTo(tip + 8, y - 15);
      ctx.lineTo(tip, y - 4);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    });
  }

  function draw(ctx, i, t, scene) {
    ctx.fillStyle = cream;
    ctx.fillRect(0, 0, 1280, 720);
    if (i === 0) opening(ctx, t);
    else if (i === 1) drawDots(ctx, t, scene);
    else if (i >= 2 && i < 2 + caseTitles.length) drawPaper(ctx, i, t, scene);
    else M.text(ctx, "github.com/petergpt/big-paper-audit", 640, 318, 57,
      {align: "center", weight: 670});

    const caption = scene.captions.find(c => c.start <= t && t < c.end);
    ctx.fillStyle = cobalt;
    ctx.fillRect(0, 590, 1280, 130);
    if (!caption) return;
    const lines = caption.text.split("\n");
    lines.forEach((line, k) => M.text(ctx, line, 640, 659 + (k - (lines.length - 1) / 2) * 51, 46,
      {family: "SourceSans", weight: 600, align: "center", color: cream}));
  }

  return {draw};
}
