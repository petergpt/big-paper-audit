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

  const [, modelsAt, anyAt, materialAt, mainAt] = cues.map(c => c.seconds);
  const total = data.papers.length;
  const format = n => n.toLocaleString("en-US");
  const rows = [
    ["any", "Any error", anyAt, cobalt, cream],
    ["serious", "Material or critical error", materialAt, coral, red],
    ["main", "Error undermined a main conclusion", mainAt, red, cream]
  ].map(([key, label, start, fill, dots]) => ({
    count: data.papers.filter(p => p[key]).length, label, start, fill, dots
  }));

  function opening(ctx, t) {
    M.text(ctx, "Big Paper Audit", 1216, 71, 42, {weight: 760, align: "right"});

    // Keep the roster visible during the audio lead for the video thumbnail.
    // Bring the study's stacked heading up to make room for its shared count axis.
    const compact = M.ease(t, anyAt - .60, anyAt);
    M.text(ctx, "We audited", 64, M.lerp(238, 76, compact), M.lerp(72, 52, compact), {weight: 700});
    M.text(ctx, format(total) + " papers", 59, M.lerp(378, 170, compact), M.lerp(132, 103, compact), {weight: 800});
    if (t >= modelsAt && t < anyAt) {
      ctx.save();
      ctx.globalAlpha *= M.ease(t, modelsAt, modelsAt + .16) * (1 - compact);
      M.text(ctx, "GPT-6.2 Astra and Sol  ·  Estimated cost $7,000", 66, 466, 42,
        {color: red, weight: 650});
      ctx.restore();
    }

    if (t < anyAt) return;
    const x = 64, width = 1152, axisY = 232;
    ctx.save();
    ctx.globalAlpha *= M.ease(t, anyAt, anyAt + .22);
    M.line(ctx, x, axisY, x + width, axisY, cobalt, 2);
    for (let i = 0; i <= 4; i++) {
      const tickX = x + width * i / 4;
      M.line(ctx, tickX, axisY - 5, tickX, axisY + 6, cobalt, 2);
      const align = i === 0 ? "left" : i === 4 ? "right" : "center";
      M.text(ctx, format(total * i / 4), tickX, axisY - 13, 23, {align});
    }
    ctx.restore();

    rows.forEach(({count, label, start, fill, dots}, i) => {
      const progress = M.ease(t, start, start + .52);
      if (!progress) return;
      const y = 258 + i * 108;
      M.printBar(ctx, x, y, width * count / total * progress, 25, fill, dots);
      ctx.save();
      ctx.globalAlpha *= M.ease(t, start, start + .30);
      M.text(ctx, format(count), x - 1, y + 79, 52, {color: i === 0 ? cobalt : red, weight: 780});
      const countWidth = ctx.measureText(format(count)).width;
      M.text(ctx, label, x + countWidth + 23, y + 76, 33, {weight: 540});
      ctx.restore();
    });
  }

  function ending(ctx) {
    M.text(ctx, "Big Paper Audit", 64, 104, 52, {weight: 740});
    M.text(ctx, "Explore the evidence.", 56, 338, 99, {weight: 800});
    M.text(ctx, "github.com/petergpt/big-paper-audit", 65, 417, 40, {color: red, weight: 650});
  }

  function draw(ctx, i, t, scene) {
    ctx.fillStyle = cream;
    ctx.fillRect(0, 0, 1280, 720);
    if (i === 0) opening(ctx, t);
    else if (i <= 5) drawPaper(ctx, i, t, scene);
    else ending(ctx);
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
