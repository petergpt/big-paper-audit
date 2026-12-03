// Davies et al., Table 1. SMACT v1.0's ElementCombinationsParallel.py chooses
// four (element, oxidation state) pairs from lists of 2–4 elements. Cu+, Cu2+,
// O2− and Cl− at 1:1:1:1 are neutral; Cu's Pauling value (1.90) is below
// both O's (3.44) and Cl's (3.16). Na and Zn are unused in these two further
// visits. The diagram shows examples of the visits, not their total number.
function drawMaterials(ctx, t, scene) {
  const {cream, cobalt, red} = M.c;
  const claimAt = filmCue(scene, 'over ten billion', 'over 10 billion', 'They reported');
  const repeatAt = filmCue(scene, 'Their code counted', 'But their code');
  const onceAt = filmCue(scene, 'Counting each combination once', 'We kept');
  const totalAt = filmCue(scene, 'five point seven billion', '5.7 billion', 'That left');

  M.text(ctx, 'How many possible new materials?', 64, 76, 55, {weight: 760});
  M.text(ctx, 'Element lists searched · examples', 64, 143, 28, {weight: 620});
  M.text(ctx, 'Same four ions · one of each', 717, 143, 28, {weight: 620});

  // Keep the three lists fixed. Each search delivers an identical printed
  // entry. On deduplication the two copies physically join the first.
  const middle = 250;
  const merge = M.ease(t, onceAt, onceAt + 1.36);
  const rows = [
    {y: middle - 60, extra: ', sodium', start: repeatAt},
    {y: middle + 60, extra: ', zinc', start: M.lerp(repeatAt, onceAt, .42)},
    {y: middle, extra: '', start: -.22}
  ];
  for (const {y, extra, start} of rows) {
    const shown = M.ease(t, start, start + .5);
    if (!shown) continue;
    ctx.save();
    ctx.globalAlpha *= shown;
    const x = 64 - 12 * (1 - shown);
    const names = 'Copper, oxygen, chlorine';
    M.text(ctx, names, x, y + 9, 29);
    const next = x + ctx.measureText(names).width;
    M.text(ctx, extra, next, y + 9, 29, {color: red, weight: 620});

    const draw = M.ease(t, start + .18, start + .92);
    const ticketY = M.lerp(y, middle, merge);
    const ticketX = 717 + 39 * merge;
    const lineStart = 551;
    M.line(ctx, lineStart, y, M.lerp(lineStart, ticketX, draw),
      M.lerp(y, ticketY, draw), cobalt, 2);

    // As each copy folds into the centre, its printed labels clear before
    // the slips overlap. Their coloured edges keep travelling all the way.
    const fold = extra ? merge : 0;
    const halfHeight = M.lerp(22, 1, fold);
    const ions = ['Cu⁺', 'Cu²⁺', 'O²⁻', 'Cl⁻'];
    for (const [i, ion] of ions.entries()) {
      const arrive = start + .52 + .17 * i;
      const stamp = M.ease(t, arrive, arrive + .50);
      if (!stamp) continue;
      ctx.save();
      ctx.globalAlpha *= stamp;
      const tx = ticketX + 104 * i + 13 * (1 - stamp);
      ctx.fillStyle = cobalt;
      ctx.fillRect(tx, ticketY - halfHeight, 100, 2 * halfHeight);
      ctx.globalAlpha *= 1 - M.ease(fold, .04, .38);
      M.text(ctx, ion, tx + 50, ticketY + 11, 31,
        {align: 'center', weight: 650, color: cream});
      ctx.restore();
    }
    ctx.restore();
  }

  M.line(ctx, 64, 357, 1216, 357, cobalt, 1.5);
  function total(x, label, value, color, start) {
    const shown = M.ease(t, start, start + .56);
    if (!shown) return;
    ctx.save();
    ctx.globalAlpha *= shown;
    M.text(ctx, label, x, 400, 28, {weight: 610});
    M.text(ctx, value, x - 2, 475 + 8 * (1 - shown), 76, {color, weight: 760});
    ctx.restore();
  }
  total(64, 'Paper reported', '>10 billion', red, claimAt);
  const arrow = M.ease(t, onceAt + .25, onceAt + 1.36);
  if (arrow) {
    const tip = M.lerp(513, 653, arrow);
    M.line(ctx, 513, 448, tip, 448, cobalt, 3);
    M.line(ctx, tip - 13 * arrow, 448 - 10 * arrow, tip, 448, cobalt, 3);
    M.line(ctx, tip - 13 * arrow, 448 + 10 * arrow, tip, 448, cobalt, 3);
  }
  // 5,656,900,958 distinct four-ion and reduced-ratio signatures.
  total(717, 'Distinct recipes, counted once', '5.7 billion', cobalt, Math.max(totalAt, onceAt + 1.12));
}
