function makeSequence(data) {
  const {cream, cobalt, coral, red} = M.c;
  const drawPaper = makePaperFrames(data);
  const names = ["roster", "models", "any", "material", "main"];
  const cues = data.openingSync.cues;
  if (cues.length !== names.length || cues.some((cue, i) =>
    cue.text !== names[i] || !Number.isFinite(cue.seconds) ||
    (i > 0 && cue.seconds <= cues[i - 1].seconds))) {
    throw new Error("Expected opening cues in order: roster, models, any, material, main");
  }

  const [, , anyAt, materialAt, mainAt] = cues.map(c => c.seconds);
  const total = data.papers.length;
  const format = n => n.toLocaleString("en-US");
  const rows = [
    ["any", "Any error", anyAt, cobalt, cream],
    ["serious", "Material or critical error", materialAt, coral, red],
    ["main", "Error undermined a main conclusion", mainAt, red, cream]
  ].map(([key, label, start, fill, dots]) => ({
    count: data.papers.filter(p => p[key]).length, label, start, fill, dots
  }));

  // Caption starts are rounded to milliseconds, while result markers use
  // sample-accurate narration times. Match just inside the spoken phrase.
  for (const row of rows) {
    const cue = data.scenes[0].captions.find(c =>
      c.start <= row.start + .001 && row.start < c.end);
    if (!cue) throw new Error("Missing result caption for " + row.label);
    row.end = cue.end;
  }

  function opening(ctx, t) {
    const x = 64, width = 1152, axisY = 205;
    M.text(ctx, "Big Paper Audit", x, 75, 58, {weight: 760});
    M.text(ctx, format(total) + " papers audited", x, 141, 48, {weight: 640});
    M.text(ctx, "GPT-6.2 Astra and Sol  ·  Estimated cost $7,000", x + width, 140, 24,
      {color: red, align: "right", weight: 550});

    M.line(ctx, x, axisY, x + width, axisY, cobalt, 2);
    for (let i = 0; i <= 4; i++) {
      const tickX = x + width * i / 4;
      M.line(ctx, tickX, axisY - 5, tickX, axisY + 6, cobalt, 2);
      const align = i === 0 ? "left" : i === 4 ? "right" : "center";
      M.text(ctx, format(total * i / 4), tickX, axisY - 13, 23, {align});
    }

    rows.forEach(({count, label, start, end, fill, dots}, i) => {
      const y = 238 + i * 116;
      const length = width * count / total;
      const ink = i === 0 ? cobalt : red;
      M.printBar(ctx, x, y, length, 24, fill, dots);
      M.text(ctx, format(count), x, y + 80, 52, {color: ink, weight: 780});
      const countWidth = ctx.measureText(format(count)).width;
      M.text(ctx, label, x + 135, y + 78, 34, {weight: 540});

      const focus = M.ease(t, start, start + .16) * (1 - M.ease(t, end - .18, end));
      if (focus <= 0) return;
      ctx.save();
      ctx.globalAlpha *= focus;
      // The pointer sits in the margin above the exact end of the bar.
      const tip = x + length;
      ctx.fillStyle = ink;
      ctx.beginPath();
      ctx.moveTo(tip - 8, y - 15);
      ctx.lineTo(tip + 8, y - 15);
      ctx.lineTo(tip, y - 4);
      ctx.closePath();
      ctx.fill();
      M.line(ctx, x, y + 88, x + countWidth, y + 88, ink, 4);
      ctx.restore();
    });
  }

  const ending = makePaperDotEnding(data);

  function draw(ctx, i, t, scene) {
    ctx.fillStyle = cream;
    ctx.fillRect(0, 0, 1280, 720);
    if (i === 0) opening(ctx, t);
    else if (i <= 5) drawPaper(ctx, i, t, scene);
    else ending(ctx, t);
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
