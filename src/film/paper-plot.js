// The player also uses these full credits for the accessible chapter list.
const caseTitles = [
  {
    id: '10.1257/aer.100.5.2031',
    title: 'An Exploration of Technology Diffusion',
    author: 'Comin & Hobijn, 2010', journal: 'American Economic Review', draw: drawEconomics
  },
  {
    id: '10.1080/01621459.1990.10476213',
    title: 'Sampling-Based Approaches to Calculating Marginal Densities',
    author: 'Gelfand & Smith, 1990', journal: 'Journal of the American Statistical Association',
    draw: drawStatistics
  },
  {
    id: '10.1038/415137a',
    title: 'Altruistic punishment in humans',
    author: 'Fehr & Gächter, 2002', journal: 'Nature', draw: drawSocial
  },
  {
    id: '10.1016/j.chempr.2016.09.010',
    title: 'Computational Screening of All Stoichiometric Inorganic Materials',
    author: 'Davies et al., 2016', journal: 'Chem', draw: drawMaterials
  },
  {
    id: '10.1126/sciadv.aav1784',
    title: 'Evidence for a large exomoon orbiting Kepler-1625b',
    author: 'Teachey & Kipping, 2018', journal: 'Science Advances', draw: drawAstronomy
  }
];

// Time and reveal onset are measured in seconds from the start of the scene's WAV.
function caseProgress(t, start) {
  return M.ease(t, start, start + 0.35);
}

function caseHeading(ctx, text) {
  M.text(ctx, text, 64, 111, 64, {weight: 780});
}

// Each comparison has one zero and one scale. Print the estimate above the
// ink so even the smallest marks can carry a readable value.
function caseRow(ctx, y, label, measure, fraction, progress, reported = false) {
  const {cobalt, cream, coral, red} = M.c;
  M.text(ctx, label, 64, y, 35, {weight: 600});
  if (progress <= 0) return;
  ctx.save();
  ctx.globalAlpha *= progress;
  M.text(ctx, measure, 1216, y, 50, {
    align: 'right', weight: 760, color: reported ? red : cobalt
  });
  ctx.restore();
  M.printBar(ctx, 64, y + 18, 1152 * fraction * progress, 36,
    reported ? coral : cobalt, reported ? red : cream);
}

function makePaperFrames(data) {
  const credits = caseTitles.map(item => {
    const paper = data.papers.find(p => p.id === item.id);
    if (!Number.isInteger(paper?.citations) || paper.citations < 0) {
      throw new Error('Missing citation count for ' + item.id);
    }
    return item.author + '  ·  ' + paper.citations.toLocaleString('en-US') + ' citations';
  });
  return function drawPaper(ctx, i, t, scene) {
    caseTitles[i - 1].draw(ctx, t, scene);
    M.text(ctx, scene.name + '  ·  ' + credits[i - 1], 64, 551, 25, {weight: 530});
  };
}
