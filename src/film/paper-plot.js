// Accessible chapters use the same paper identities and credits as the film.
const caseTitles = [
  {
    id: '10.1257/aer.100.5.2031',
    title: 'An Exploration of Technology Diffusion',
    author: 'Comin & Hobijn (2010)', journal: 'American Economic Review', draw: drawEconomics
  },
  {
    id: '10.1016/j.chempr.2016.09.010',
    title: 'Computational Screening of All Stoichiometric Inorganic Materials',
    author: 'Davies et al. (2016)', journal: 'Chem', draw: drawMaterials
  },
  {
    id: '10.1126/sciadv.aav1784',
    title: 'Evidence for a large exomoon orbiting Kepler-1625b',
    author: 'Teachey & Kipping (2018)', journal: 'Science Advances', draw: drawAstronomy
  }
];

function makePaperFrames(data) {
  const credits = caseTitles.map(item => {
    const paper = data.papers.find(p => p.id === item.id);
    if (!Number.isInteger(paper?.citations) || paper.citations < 0)
      throw new Error('Missing citation count for ' + item.id);
    return item.author + ' · ' + paper.citations.toLocaleString('en-US') + ' citations';
  });
  return function drawPaper(ctx, i, t, scene) {
    const index = i - 2;
    caseTitles[index].draw(ctx, t, scene);
    M.line(ctx, 64, 515, 1216, 515, M.c.cobalt, 1);
    M.text(ctx, scene.name + ' · ' + credits[index], 64, 554, 27, {weight: 550});
  };
}

// Preserve each paper's position as the three nested selections get smaller.
function makeAuditOpening(data) {
  const {cobalt, coral, red} = M.c;
  const scene = data.scenes[0];
  const rows = [
    {key: 'any', ink: cobalt, label: ['had at least', 'a minor error'],
      start: filmCue(scene, 'Eight hundred and fifty-five', '855')},
    {key: 'serious', ink: coral, label: ['had a material', 'or critical error'],
      start: filmCue(scene, 'Four hundred and forty-six', '446')},
    {key: 'main', ink: red, label: ['had a main conclusion', 'undermined by an error'],
      start: filmCue(scene, 'In ninety-seven', 'In 97')}
  ];
  const depth = p => p.main ? 3 : p.serious ? 2 : p.any ? 1 : 0;
  const papers = data.papers.slice().sort((a, b) => depth(b) - depth(a));
  const field = new Path2D();
  for (const row of rows) {
    row.marks = new Path2D();
    row.count = 0;
  }
  const columns = 40, columnHeight = Math.ceil(papers.length / columns);
  const pitch = 14.6, radius = 4.9;
  papers.forEach((paper, i) => {
    const x = 70 + Math.floor(i / columnHeight) * pitch;
    const y = 158 + (i % columnHeight) * pitch;
    const circle = path => {
      path.moveTo(x + radius, y);
      path.arc(x, y, radius, 0, 2 * Math.PI);
    };
    circle(field);
    for (const row of rows) {
      if (paper[row.key]) {
        circle(row.marks);
        row.count++;
      }
    }
  });
  const total = papers.length.toLocaleString('en-US');
  return function drawAudit(ctx, t) {
    M.text(ctx, 'Big Paper Audit', 66, 92, 68, {weight: 760, color: coral});
    M.text(ctx, 'Big Paper Audit', 64, 91, 68, {weight: 760});
    M.line(ctx, 64, 116, 1216, 116, cobalt, 2);
    M.text(ctx, total + ' audited papers', 689, 180, 44, {weight: 720});

    // The paper remains visible after its ink drops out of the active selection.
    ctx.fillStyle = '#d5ced1';
    ctx.fill(field);
    const selected = rows.findLastIndex(row => t >= row.start);
    const amount = selected < 0 ? 0 : M.ease(t, rows[selected].start, rows[selected].start + .55);
    function print(marks, ink, alpha) {
      if (alpha <= 0) return;
      ctx.save();
      ctx.globalAlpha *= alpha;
      ctx.fillStyle = ink;
      ctx.fill(marks);
      ctx.restore();
    }
    const previous = selected > 0 ? rows[selected - 1] : {marks: field, ink: cobalt};
    print(previous.marks, previous.ink, 1 - amount);
    if (selected >= 0) {
      if (amount < 1) print(rows[selected].marks, previous.ink, 1);
      print(rows[selected].marks, rows[selected].ink, amount);
    }

    rows.forEach((row, i) => {
      if (i > selected) return;
      const y = 265 + i * 107;
      // The connector follows each newly revealed subset to its parent count.
      const x = 696 + 14 * i;
      M.line(ctx, x - 13, y - 61, x - 13, y - 15, cobalt, 1.5);
      M.line(ctx, x - 13, y - 15, x - 2, y - 15, cobalt, 1.5);
      const count = row.count.toLocaleString('en-US');
      M.text(ctx, count, x + 4, y + 3, 53, {weight: 750, color: i === 0 ? cobalt : red});
      const labelX = x + 4 + ctx.measureText(count).width + 22;
      row.label.forEach((line, k) => M.text(ctx, line, labelX, y - 19 + 36 * k, 33,
        {weight: 570}));
    });
  };
}
