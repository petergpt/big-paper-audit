// Davies et al. (2016), Table 1, four-ion row. The v1.0 SMACT example
// examples/Counting/ElementCombinationsParallel.py searches lists of 2–4 of
// the first 103 elements. It selects four distinct (element, state) pairs
// from each list, even when the selection leaves a listed element unused.
//
// To reproduce this witness with smact/data/{oxidation_states,element_data}.txt:
// select Cu(+1), Cu(+2), O(-2), Cl(-1), with coefficients (1,1,1,1).
// Their charges sum to zero. Both Cu cations have Pauling value 1.90,
// below both O (3.44) and Cl (3.16). The tuple therefore passes on each
// of the three lists shown below. Na and Zn are unused extra elements.
// These lists illustrate three visits out of all the visits to this tuple.
function drawMaterials(ctx, t, scene) {
  const {cobalt, cream, red} = M.c;
  const claimAt = filmCue(scene, 'They reported');
  const repeatAt = filmCue(scene, 'But their code');
  const countOnceAt = filmCue(scene, 'We kept');
  const totalAt = filmCue(scene, 'That left');
  const repeat = M.ease(t, repeatAt, repeatAt + .9);
  const once = M.ease(t, countOnceAt, countOnceAt + 1.0);

  M.text(ctx, 'How many four-ion recipes passed?', 64, 76, 55, {weight: 760});
  M.text(ctx, 'Element lists searched · examples', 64, 142, 28, {weight: 640});
  M.text(ctx, 'Passing recipe · one of each ion', 713, 142, 28, {weight: 640});

  const middle = 253;
  const lists = [
    {extra: '', y: middle, opacity: 1},
    {extra: ' + sodium', y: middle - 56, opacity: repeat},
    {extra: ' + zinc', y: middle + 56, opacity: repeat}
  ];
  for (const {extra, y, opacity} of lists) {
    if (!opacity) continue;
    ctx.save();
    ctx.globalAlpha *= opacity;
    const names = 'Copper, oxygen, chlorine';
    M.text(ctx, names, 64, y + 10, 30);
    const width = ctx.measureText(names).width;
    M.text(ctx, extra, 64 + width, y + 10, 30, {color: red});
    const destination = M.lerp(y, middle, once);
    M.line(ctx, 568, y, 682, destination, cobalt, 1.8);
    if (y !== middle) ctx.globalAlpha *= 1 - M.ease(once, 0, .32);
    const ions = ['Cu⁺', 'Cu²⁺', 'O²⁻', 'Cl⁻'];
    ions.forEach((ion, i) => {
      const x = 713 + 103 * i;
      ctx.fillStyle = cobalt;
      ctx.fillRect(x, destination - 20, 91, 40);
      M.text(ctx, ion, x + 45.5, destination + 10, 28,
        {align: 'center', color: cream, weight: 650});
    });
    ctx.restore();
  }

  M.line(ctx, 64, 359, 1216, 359, cobalt, 2);
  // The publication gives a lower bound. The recount gives an exact
  // integer value, rounded to two decimal places in billions for display.
  const unique = 5656900958;
  const results = [
    {x: 64, label: 'Reported by the paper', value: '>10 billion', color: red, start: claimAt},
    {x: 713, label: 'Each recipe counted once', value: (unique / 1e9).toFixed(2) + ' billion',
     color: cobalt, start: totalAt}
  ];
  for (const {x, label, value, color, start} of results) {
    const reveal = M.ease(t, start, start + .4);
    if (!reveal) continue;
    ctx.save();
    ctx.globalAlpha *= reveal;
    M.text(ctx, label, x, 402, 28, {weight: 610});
    M.text(ctx, value, x - 2, 467, 66, {color, weight: 760});
    ctx.restore();
  }
}
