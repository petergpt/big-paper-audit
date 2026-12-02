// A cell keeps its register identity as the opening moves from papers into claims.
const caseTitles = [
  ["10.1073/pnas.2204892120", "The global biomass of wild mammals", "Greenspoon et al., 2023", drawEcology],
  ["10.1257/aer.20130954", "The Next Generation of the Penn World Table", "Feenstra, Inklaar & Timmer, 2015", drawEconomics],
  ["10.1017/s0003055417000144", "How the Chinese Government Fabricates Social Media Posts", "King, Pan & Roberts, 2017", drawSocial],
  ["10.1016/j.chempr.2016.09.010", "Computational Screening of All Stoichiometric Inorganic Materials", "Davies et al., 2016", drawMaterials],
  ["10.1126/sciadv.aav1784", "Evidence for a large exomoon orbiting Kepler-1625b", "Teachey & Kipping, 2018", drawAstronomy]
];

function makeSequence(data) {
  const {bg, ink, muted, soft, green, rust} = M.c;
  const featured = new Set(caseTitles.map(c => c[0]));
  const papers = data.papers.map((p, i) => {
    const group = Math.floor(i / 100), cell = i % 100;
    return {...p, featured: featured.has(p.id),
      x: 552 + (group % 5) * 134 + (cell % 10) * 12.1,
      y: 218 + Math.floor(group / 5) * 161 + Math.floor(cell / 10) * 14.4};
  });
  const byCue = new Map(data.openingSync.cues.map(c => [c.text.toLowerCase(), c.seconds]));
  const averageCue = data.openingSync.word_marks.find(w => w.text === "fourteen").seconds;
  const sum = fn => papers.reduce((n, p) => n + Number(fn(p)), 0);
  const counts = {
    all: papers.length, main: sum(p => p.main), any: sum(p => p.any),
    serious: sum(p => p.serious), average: Math.round(sum(p => p.checked) / papers.length),
    claims: sum(p => p.discrepancies), owners: sum(p => p.discrepancies > 0),
    selected: sum(p => p.featured), errors: sum(p => p.publicationErrors)
  };
  const steps = [
    {at: -2, key: "all", label: ["papers audited"]},
    {at: byCue.get("ninety-seven"), key: "main", label: ["papers where an error", "weakened or overturned", "a main claim"]},
    {at: byCue.get("eight hundred and fifty-five"), key: "any", label: ["papers with an error"], note: counts.errors.toLocaleString("en-US") + " errors in total"},
    {at: byCue.get("four hundred and forty-six"), key: "serious", label: ["papers with a material", "or critical error"]},
    {at: averageCue, key: "average", label: ["claims checked per paper,", "on average"]},
    {at: byCue.get("one thousand five hundred and thirty-one"), key: "claims", label: ["claims failed a check"]},
    {at: byCue.get("six hundred and eighty-one"), key: "owners", label: ["papers accounted for", "those claims"]},
    {at: byCue.get("let me show you five examples."), key: "selected", label: ["papers up close"]}
  ];
  if (steps.some(s => !Number.isFinite(s.at)) || counts.selected !== caseTitles.length) {
    throw new Error("The opening narration or the featured paper roster has changed.");
  }
  function color(p, key) {
    if (key === "all") return green;
    if (key === "average") return "#E9EAE2";
    if (key === "claims") return p.discrepancies ? "#EDD7C9" : "#E1E3DB";
    if (key === "owners") return p.discrepancies ? rust : "#E1E3DB";
    if (key === "selected") return p.featured ? green : "#E0E3DA";
    return p[key] ? rust : "#D4D8CE";
  }
  function cell(ctx, p, key, x, y) {
    ctx.fillStyle = color(p, key);
    ctx.fillRect(x, y, 9.4, 11.4);
    if (key === "selected" && p.featured) {
      ctx.lineWidth = 2.7;
      ctx.strokeStyle = green;
      ctx.strokeRect(x - 4, y - 4, 17.4, 19.4);
    }
    if (key === "average" || key === "claims" || key === "owners") {
      const isAverage = key === "average";
      const n = isAverage ? p.checked : p.discrepancies;
      const cols = isAverage ? Math.max(4, Math.ceil(Math.sqrt(n))) : 3;
      const spacing = Math.min(2.85, 8 / cols);
      const side = isAverage ? spacing * 0.76 : 2.12;
      ctx.fillStyle = isAverage ? muted : key === "owners" ? "#F9EDE0" : "#6F2B1A";
      for (let i = 0; i < n; i++) {
        ctx.fillRect(x + 1 + i % cols * spacing, y + 1.45 + Math.floor(i / cols) * spacing, side, side);
      }
    }
  }
  function legend(key) {
    if (key === "average") return "One dot per checked claim";
    if (key === "claims" || key === "owners") return "One dot per failed claim check";
    return "One square per paper";
  }
  function metric(ctx, step, alpha, dy) {
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    const key = step.key;
    const hot = ["main", "any", "serious", "claims", "owners"].includes(key);
    const hue = hot ? rust : green;
    M.text(ctx, counts[key].toLocaleString("en-US"), 58, 322 + dy, 126, {color: hue, weight: 620});
    step.label.forEach((line, i) => M.text(ctx, line, 65, 372 + dy + i * 40, 33, {weight: 510}));
    if (step.note) M.text(ctx, step.note, 65, 423 + dy, 27, {color: muted});
    ctx.restore();
  }
  function opening(ctx, t) {
    M.text(ctx, "Big Paper Audit", 60, 114, 93, {weight: 625});
    const idx = Math.max(0, steps.findLastIndex(s => s.at <= t));
    const current = steps[idx], old = steps[Math.max(0, idx - 1)];
    const progress = idx === 0 ? 1 : M.ease(t, current.at, current.at + .44);
    metric(ctx, old, 1 - progress, -8 * progress);
    metric(ctx, current, progress, 8 * (1 - progress));
    M.text(ctx, legend(current.key), 552, 185, 26, {color: muted});
    for (const p of papers) {
      const wave = (p.x - 552) / 660 * .24;
      const amount = idx === 0 ? 1 : M.ease(t, current.at + wave, current.at + wave + .37);
      const settling = M.ease(t + .18, wave - .17, wave + .62);
      const y = p.y + (1 - settling) * 14;
      ctx.globalAlpha = .35 + .65 * settling;
      if (amount < 1) cell(ctx, p, old.key, p.x, y);
      if (amount > 0) {
        ctx.globalAlpha *= amount;
        cell(ctx, p, current.key, p.x, y);
      }
    }
    ctx.globalAlpha = 1;
  }
  function example(ctx, i, t, scene) {
    const [,title, byline, draw] = caseTitles[i - 1];
    // The short quiet interval belongs to each paper. Its field arrives first.
    const enter = M.ease(t, -scene.lead, .08);
    const leave = 1 - .30 * M.ease(t, scene.duration + .50, scene.duration + 1.04);
    ctx.save();
    ctx.globalAlpha = .48 + .52 * enter;
    M.text(ctx, scene.name, 62, 85, 68, {weight: 610});
    ctx.globalAlpha = enter * leave;
    ctx.translate(0, 9 * (1 - enter));
    draw(ctx, t);
    ctx.restore();
    M.text(ctx, title + "   ·   " + byline, 1216, 561, 23, {align: "right", color: muted, weight: 470});
  }
  function outro(ctx, t) {
    M.text(ctx, "Big Paper Audit", 60, 192, 93, {weight: 625});
    // Regroup the same thousand papers into a single index along the end card.
    for (let i = 0; i < papers.length; i++) {
      const x = 66 + (i % 100) * 11.54;
      const y = 239 + Math.floor(i / 100) * 10.3;
      const delay = (i % 100) * .007;
      const p = M.ease(t + .18, delay, delay + .7);
      ctx.globalAlpha = .40 + .60 * p;
      ctx.fillStyle = papers[i].featured ? rust : green;
      ctx.fillRect(x, y - 9 * (1 - p), 8, 6.3);
    }
    ctx.globalAlpha = 1;
    M.text(ctx, "github.com/petergpt/big-paper-audit", 62, 463, 51, {weight: 560});
  }
  function draw(ctx, i, t, scene) {
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1280, 720);
    if (i === 0) opening(ctx, t);
    else if (i <= caseTitles.length) example(ctx, i, t, scene);
    else outro(ctx, t);
    const cap = scene.captions.find(cue => cue.start <= t && t < cue.end);
    if (!cap) return;
    const lines = cap.text.split("\n");
    lines.forEach((s, k) => {
      const y = 659 + (k - (lines.length - 1) / 2) * 51;
      M.text(ctx, s, 640, y, 46, {family: "SourceSans", weight: 600, align: "center", color: ink});
    });
  }
  return {draw};
}
