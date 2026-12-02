// Private helpers keep the three scene renderers independent of the other film scripts.
const {drawSocial, drawMaterials, drawAstronomy} = (() => {
  const {cream, cobalt, coral, darkRed} = M.c;
  const left = 72, right = 1208;

  function type(ctx, text, x, y, size, color = cobalt, weight = 650, align = "left") {
    M.text(ctx, text, x, y, size, {color, weight, align, family: "Geist"});
  }

  // Position each reveal within its corresponding spoken caption, including wrapped text.
  function reveal(scene, t, words, start = 0, end = 0.55) {
    const cue = scene.captions.find(c => words.test(c.text.replace(/\s+/g, " ")));
    if (!cue) throw new Error("Missing chart narration cue " + words);
    const span = cue.end - cue.start;
    return M.ease(t, cue.start + span * start, cue.start + span * end);
  }

  function layer(ctx, amount, paint) {
    if (amount <= 0) return;
    ctx.save();
    ctx.globalAlpha *= amount;
    paint();
    ctx.restore();
  }

  // docs/cases/164.md — both operands are Jiangxi internet users. The bars measure
  // estimated annual posts nationwide, using the same zero and units for both rows.
  function drawSocial(ctx, t, scene) {
    type(ctx, "Jiangxi internet users in the national projection", left, 194, 39, cobalt, 760);
    M.line(ctx, left, 212, right, 212, cobalt, 2);
    type(ctx, "Scale up to Jiangxi", left, 251, 27, darkRed);
    type(ctx, "Convert back to posts per user", 633, 251, 27);
    layer(ctx, reveal(scene, t, /how many social media/i), () =>
      type(ctx, "× 20.1m", left - 3, 320, 78, darkRed, 780));
    layer(ctx, reveal(scene, t, /two different counts/i), () =>
      type(ctx, "÷ 14.68m", 630, 320, 78, cobalt, 780));

    type(ctx, "Projected fabricated posts per year across China", left, 373, 31);
    const origin = 332, pixelsPerMillion = 1.50;
    M.line(ctx, origin, 389, origin, 513, cobalt, 2);

    function row(label, y, value, fill, dots, color, labelProgress, barProgress, valueProgress) {
      layer(ctx, labelProgress, () => type(ctx, label, left, y + 32, 26));
      const width = value * pixelsPerMillion;
      M.printBar(ctx, origin, y, width * barProgress, 44, fill, dots);
      layer(ctx, valueProgress, () =>
        type(ctx, "≈" + value + "m", origin + width + 14, y + 37, 44, color, 760));
    }

    row("Published", 396, 448, coral, darkRed, darkRed, 1,
      reveal(scene, t, /how many social media/i), reveal(scene, t, /448|forty-eight/i));
    const corrected = reveal(scene, t, /328|twenty-eight/i);
    row("Consistent count", 461, 328, cobalt, cream, cobalt,
      reveal(scene, t, /using one count consistently/i), corrected, corrected);
  }

  // docs/cases/67.md — the code counts filter passes. The distinct total uses
  // the same filters and identifies a combination by its ions and proportions.
  function drawMaterials(ctx, t, scene) {
    const entries = 32381953858, distinct = 5656900958;
    const width = right - left, keptWidth = width * distinct / entries;
    const asBillions = n => (n / 1e9).toFixed(2) + " billion";
    const claim = reveal(scene, t, /over (?:10|ten) billion/i);
    const counted = reveal(scene, t, /same four ions/i);
    const repeated = reveal(scene, t, /different sets of elements/i);
    const deduplicated = reveal(scene, t, /counting each combination once/i);

    type(ctx, "Four-ion combinations passing both filters", left, 194, 39, cobalt, 760);
    M.line(ctx, left, 212, right, 212, cobalt, 2);
    type(ctx, "Table 1 reports", left, 263, 30);
    layer(ctx, claim, () => type(ctx, "over 10 billion combinations", 323, 263, 42, darkRed, 760));

    layer(ctx, counted, () => {
      type(ctx, "Entries counted by the code", left, 322, 29);
      type(ctx, asBillions(entries), right, 322, 48, darkRed, 760, "right");
    });
    const y = 343, height = 56, split = left + keptWidth;
    M.printBar(ctx, left, y, width * counted, height, coral, darkRed);

    // Identify the repeated visits within the total, retaining a common scale.
    layer(ctx, repeated, () => {
      M.line(ctx, split, y - 3, split, y + height + 9, darkRed, 3);
      M.line(ctx, split + (right - split) / 2, y + height, split + (right - split) / 2, 420, darkRed, 2);
      type(ctx, asBillions(entries - distinct), split + (right - split) / 2, 465, 52, darkRed, 760, "center");
      type(ctx, "repeat visits across element sets", split + (right - split) / 2, 502, 28, darkRed, 620, "center");
    });
    M.printBar(ctx, left, y, keptWidth * deduplicated, height, cobalt, cream);
    layer(ctx, deduplicated, () => {
      M.line(ctx, left + keptWidth / 2, y + height, left + keptWidth / 2, 420, cobalt, 2);
      type(ctx, asBillions(distinct), left, 465, 52, cobalt, 760);
      type(ctx, "distinct combinations", left, 502, 28);
    });
  }

  // docs/cases/154.md — exponential detrending, M versus T. The logarithmic
  // scale maps evidence ratios to position with equal horizontal steps per decade.
  function drawAstronomy(ctx, t, scene) {
    const origin = 424, end = 1173, axis = 467;
    const position = ratio => origin + (end - origin) * Math.log10(ratio) / 4;
    const earlier = reveal(scene, t, /matches an earlier model fit/i);
    const reported = reveal(scene, t, /evidence for a moon/i);
    const corrected = reveal(scene, t, /final fit gives/i);

    type(ctx, "Evidence for the moon model", left, 194, 39, cobalt, 760);
    M.line(ctx, left, 212, right, 212, cobalt, 2);
    type(ctx, "Compared with the planet-only model allowing transit times to vary", left, 251, 28);

    function result(label, y, ratio, color, paperInk, screen, labelProgress, progress) {
      layer(ctx, labelProgress, () => type(ctx, label, left, y + 24, 28, color, 670));
      const x = position(ratio);
      M.printBar(ctx, origin, y, (x - origin) * progress, 29, paperInk, screen);
      layer(ctx, progress, () =>
        type(ctx, "≈" + ratio.toLocaleString("en-US") + ":1", x, y - 8, 46, color, 760, "right"));
    }

    result("Table 1 · earlier fit", 320, 7369, darkRed, coral, darkRed, earlier, reported);
    result("Final fit", 413, 27, cobalt, cobalt, cream, corrected, corrected);

    type(ctx, "Evidence ratio (log scale)", left, 501, 24);
    M.line(ctx, origin, axis, end, axis, cobalt, 2);
    for (const ratio of [1, 10, 100, 1000, 10000]) {
      const x = position(ratio);
      M.line(ctx, x, axis - 5, x, axis + 7, cobalt, 2);
      type(ctx, ratio.toLocaleString("en-US") + ":1", x, 501, 23, cobalt, 600, "center");
    }
  }

  return {drawSocial, drawMaterials, drawAstronomy};
})();
