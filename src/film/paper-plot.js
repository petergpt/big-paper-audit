// Native case charts share a title area above y=153 and a byline below y=535.
const caseTitles = [
  {
    id: '10.1073/pnas.2204892120',
    title: 'The global biomass of wild mammals',
    author: 'Greenspoon et al., 2023', journal: 'PNAS', draw: drawEcology
  },
  {
    id: '10.1257/aer.20130954',
    title: 'The Next Generation of the Penn World Table',
    author: 'Feenstra, Inklaar & Timmer, 2015', journal: 'American Economic Review', draw: drawEconomics
  },
  {
    id: '10.1017/s0003055417000144',
    title: 'How the Chinese Government Fabricates Social Media Posts for Strategic Distraction, Not Engaged Argument',
    lines: ['How the Chinese Government Fabricates Social Media Posts', 'for Strategic Distraction, Not Engaged Argument'],
    author: 'King, Pan & Roberts, 2017', journal: 'American Political Science Review', draw: drawSocial
  },
  {
    id: '10.1016/j.chempr.2016.09.010',
    title: 'Computational Screening of All Stoichiometric Inorganic Materials',
    lines: ['Computational Screening of All', 'Stoichiometric Inorganic Materials'],
    author: 'Davies et al., 2016', journal: 'Chem', draw: drawMaterials
  },
  {
    id: '10.1126/sciadv.aav1784',
    title: 'Evidence for a large exomoon orbiting Kepler-1625b',
    author: 'Teachey & Kipping, 2018', journal: 'Science Advances', draw: drawAstronomy
  }
];

function makePaperFrames(data) {
  const formatDate = new Intl.DateTimeFormat('en-GB', {
    day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'
  });
  const credits = caseTitles.map(item => {
    const paper = data.papers.find(p => p.id === item.id);
    if (!Number.isInteger(paper?.citations) || paper.citations < 0) {
      throw new Error('Missing citation count for ' + item.id);
    }
    // All five records in this edition come from the 28 November OpenAlex snapshot.
    const source = paper.citationSource || 'OpenAlex';
    const date = paper.citationDate ? formatDate.format(new Date(paper.citationDate)) : '28 Nov 2026';
    return paper.citations.toLocaleString('en-US') + ' citations  ·  ' + source + ', ' + date;
  });
  return function drawPaper(ctx, i, t, scene) {
    const item = caseTitles[i - 1];
    const lines = item.lines || [item.title];
    const left = 64, right = 1216;
    M.text(ctx, scene.name, left, 35, 24, {color: M.c.rust, weight: 700});
    const maxSize = lines.length === 1 ? 52 : 44;
    ctx.font = '750 ' + maxSize + 'px Geist, sans-serif';
    const width = Math.max(...lines.map(line => ctx.measureText(line).width));
    const size = maxSize * Math.min(1, (right - left) / width);
    lines.forEach((line, n) => {
      const y = lines.length === 1 ? 111 : 81 + n * 46;
      M.text(ctx, line, left, y, size, {color: M.c.ink, weight: 750});
    });
    M.line(ctx, left, 145, right, 145, M.c.ink, 2);
    ctx.save();
    item.draw(ctx, t, scene);
    ctx.restore();
    M.text(ctx, item.author + '  ·  ' + item.journal, left, 561, 22, {color: M.c.ink, weight: 550});
    M.text(ctx, credits[i - 1], right, 561, 22, {color: M.c.ink, weight: 650, align: 'right'});
  };
}
