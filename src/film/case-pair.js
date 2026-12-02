// Both charts use the local, measured caption intervals from the narration.
// A cue-relative window also follows the voice when a recording is retimed.
const [drawEcology, drawEconomics] = (() => {
  const {cream, cobalt, coral, red} = M.c;

  function during(t, cue, from = 0, to = 1) {
    return M.ease(t, M.lerp(cue.start, cue.end, from), M.lerp(cue.start, cue.end, to));
  }

  function fade(ctx, alpha, draw) {
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    draw();
    ctx.restore();
  }

  // docs/cases/500.md. Point estimates from the paper's original tables,
  // all in millions of tonnes. The third row stacks land and marine mass.
  function ecology(ctx, t, scene) {
    const [intro, , landCue, marineCue, totalCue] = scene.captions;
    const sheep = 38.9, land = 22.44, sea = 39.0;
    const x = 360, scale = 11.5, h = 44;
    const sheepIn = during(t, intro);
    const landIn = during(t, landCue, 0, .67);
    const stackIn = during(t, marineCue, 0, .22);
    const seaIn = during(t, marineCue, .22, 1);
    const totalIn = during(t, totalCue, 0, .18);

    M.text(ctx, 'Do sheep outweigh all wild mammals?', 72, 195, 40, {weight: 740});
    M.text(ctx, 'Estimated biomass in millions of tonnes', 72, 235, 26);
    M.line(ctx, x, 257, x, 475, cobalt, 2);

    function row(y, name, value, label, base, screen, progress) {
      M.text(ctx, name, 72, y + 33, 28, {weight: 625});
      M.printBar(ctx, x, y, value * scale * progress, h, base, screen);
      fade(ctx, Math.max(0, (progress - .75) * 4), () => {
        M.text(ctx, label, x + value * scale + 16, y + 39, 49,
          {color: base === coral ? red : cobalt, weight: 760});
      });
    }

    row(266, 'Sheep', sheep, '38.9', coral, red, sheepIn);
    fade(ctx, during(t, landCue, 0, .15), () => {
      row(345, 'Wild land mammals', land, '22.44', cobalt, cream, landIn);
    });
    fade(ctx, during(t, marineCue, 0, .12), () => {
      const y = 424, split = x + land * scale;
      M.text(ctx, 'All wild mammals', 72, y + 33, 28, {weight: 625});
      M.printBar(ctx, x, y, land * scale * stackIn, h, cobalt, cream);
      M.printBar(ctx, split, y, sea * scale * seaIn, h, cobalt, cream);
      if (seaIn > 0) M.line(ctx, split, y, split, y + h, cream, 3);
      fade(ctx, stackIn, () => M.text(ctx, '22.44 on land', x, 503, 25, {weight: 570}));
      fade(ctx, seaIn, () => M.text(ctx, '+ 39.0 at sea', split + 10, 503, 25, {weight: 570}));
      fade(ctx, totalIn, () => M.text(ctx, (land + sea).toFixed(2),
        x + (land + sea) * scale + 16, y + 39, 49, {weight: 760}));
    });
  }

  // docs/cases/22.md. Two benchmark sets, the same 2003–04 interval.
  // Positions on the ruler encode percentage growth in the constructed test.
  function economics(ctx, t, scene) {
    const [, claim, revision, , otherCountry, result] = scene.captions;
    const x = 90, width = 1080, y = 438;
    const revisedGrowth = 19.98;
    const afterX = x + width * revisedGrowth / 20;
    const revised = during(t, revision, .10, .20);
    const change = during(t, result, .08, .75);

    M.text(ctx, 'Country B’s measured growth in 2003–04', 72, 195, 40, {weight: 740});
    M.text(ctx, 'Constructed example', 1208, 193, 25, {align: 'right', weight: 560});
    M.text(ctx, 'B’s own accounts and benchmarks stay fixed.', 72, 236, 28);

    fade(ctx, during(t, claim, 0, .16) * (1 - during(t, revision, 0, .10)), () => {
      M.text(ctx, 'The paper predicts unchanged growth.', 72, 288, 32, {color: red, weight: 660});
    });
    fade(ctx, revised, () => {
      M.text(ctx, 'C’s 2011 survey revises the earlier reference prices used for B.',
        72, 288, 31, {weight: 660});
    });

    M.line(ctx, x, y, x + width, y, cobalt, 2);
    for (const tick of [0, 5, 10, 15, 20]) {
      const tickX = x + width * tick / 20;
      M.line(ctx, tickX, y, tickX, y + 12, cobalt, 2);
      M.text(ctx, tick + '%', tickX, y + 48, 25, {align: 'center'});
    }

    M.text(ctx, 'Before survey', x, 345, 28, {color: red, weight: 640});
    M.text(ctx, '0%', x - 3, 409, 65, {color: red, weight: 780});
    // The center of the red marker is exactly zero. Only the revision has length.
    M.printBar(ctx, x - 9, y - 17, 18, 34, coral, red);
    fade(ctx, during(t, otherCountry, 0, .3), () => {
      M.text(ctx, 'With C’s 2011 survey', afterX, 345, 28, {align: 'right', weight: 640});
    });
    if (change > 0) {
      M.printBar(ctx, x, y - 12, (afterX - x) * change, 24, cobalt, cream);
      M.line(ctx, x, y - 18, x, y + 18, red, 3);
    }
    fade(ctx, during(t, result, .60, .85), () => {
      M.text(ctx, '19.98%', afterX + 2, 409, 65, {align: 'right', weight: 780});
    });
  }

  return [ecology, economics];
})();
