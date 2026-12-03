// Accessible chapters use the same paper identities and credits as the film.
const caseTitles = [
  {
    id: '10.1257/aer.100.5.2031',
    title: 'An Exploration of Technology Diffusion',
    author: 'Comin & Hobijn, 2010', journal: 'American Economic Review', draw: drawEconomics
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

function makePaperFrames(data) {
  const dates = new Intl.DateTimeFormat('en-GB', {
    day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'
  });
  const credits = caseTitles.map(item => {
    const paper = data.papers.find(p => p.id === item.id);
    if (!Number.isInteger(paper?.citations) || paper.citations < 0)
      throw new Error('Missing citation count for ' + item.id);
    return item.author + '   ·   ' + paper.citations.toLocaleString('en-US') +
      ' citations in ' + paper.citationSource + ' on ' + dates.format(new Date(paper.citationDate));
  });
  return function drawPaper(ctx, i, t, scene) {
    const index = i - 2;
    caseTitles[index].draw(ctx, t, scene);
    M.line(ctx, 64, 515, 1216, 515, M.c.cobalt, 1);
    M.text(ctx, credits[index], 64, 554, 25, {weight: 530});
  };
}
