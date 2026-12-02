const caseTitles = [
  ["10.1073/pnas.2204892120", "The global biomass of wild mammals", "Greenspoon et al., 2023", drawEcology],
  ["10.1257/aer.20130954", "The Next Generation of the Penn World Table", "Feenstra, Inklaar & Timmer, 2015", drawEconomics],
  ["10.1017/s0003055417000144", "How the Chinese Government Fabricates Social Media Posts", "King, Pan & Roberts, 2017", drawSocial],
  ["10.1016/j.chempr.2016.09.010", "Computational Screening of All Stoichiometric Inorganic Materials", "Davies et al., 2016", drawMaterials],
  ["10.1126/sciadv.aav1784", "Evidence for a large exomoon orbiting Kepler-1625b", "Teachey & Kipping, 2018", drawAstronomy]
];

function makeSequence(data) {
  const {bg, ink, muted, soft, green, rust} = M.c;
  const papers = data.papers;
  const featured = new Set(caseTitles.map(c => c[0]));
  const mainCount = papers.filter(p => p.main).length;
  const seriousCount = papers.filter(p => p.serious).length;
  const anyCount = papers.filter(p => p.any).length;
  const cohort = papers.length.toLocaleString("en-US") + " papers audited with GPT-6.2 Astra";
  const cues = new Map(data.openingSync.cues.map(c => [c.text.toLowerCase(), c.seconds]));
  const stages = [
    {
      at: cues.get("ninety-seven"), count: mainCount, headline: mainCount + " papers",
      lines: ["A material or critical error", "weakened or overturned a main claim."]
    },
    {
      at: cues.get("nearly half"), count: seriousCount, headline: "Nearly half",
      lines: ["had a material or critical error"]
    },
    {
      at: cues.get("about eighty-five per cent"), count: anyCount,
      headline: "About " + Math.round(anyCount / papers.length * 20) * 5 + "%",
      lines: ["had at least one error"]
    }
  ];
  if (stages.some((s, i) => !Number.isFinite(s.at) || (i > 0 && s.at <= stages[i - 1].at))) {
    throw new Error("The three opening headlines need ordered narration cues.");
  }

  function opening(ctx, t) {
    M.text(ctx, "Big Paper Audit", 60, 114, 93, {weight: 625});
    M.text(ctx, cohort, 66, 174, 32, {color: muted, weight: 500});

    // The paused first frame carries the headline. Each successive group includes the first.
    const index = Math.max(0, stages.findLastIndex(s => s.at <= t));
    const stage = stages[index];
    const previous = stages[Math.max(0, index - 1)];
    const progress = M.ease(t, stage.at, stage.at + .82);
    const share = M.lerp(previous.count, stage.count, progress) / papers.length;
    const left = 66, top = 455, width = 1148, height = 52;
    ctx.fillStyle = soft;
    ctx.fillRect(left, top, width, height);
    ctx.fillStyle = rust;
    ctx.fillRect(left, top, width * share, height);

    const next = stages[index + 1];
    const exit = next ? 1 - M.ease(t, next.at - .20, next.at) : 1;
    const enter = index === 0 ? 1 : M.ease(t, stage.at, stage.at + .30);
    ctx.save();
    ctx.globalAlpha = enter * exit;
    M.text(ctx, stage.headline, 61, 311, 111, {color: rust, weight: 615});
    const baseline = stage.lines.length === 2 ? 369 : 392;
    stage.lines.forEach((line, i) => M.text(ctx, line, 66, baseline + i * 47, 43, {weight: 510}));
    ctx.restore();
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
    M.text(ctx, "Big Paper Audit", 60, 148, 93, {weight: 625});
    // One mark per study, with the five featured studies picked out.
    for (let i = 0; i < papers.length; i++) {
      const x = 66 + (i % 100) * 11.54;
      const y = 204 + Math.floor(i / 100) * 9.7;
      const delay = (i % 100) * .007;
      const p = M.ease(t + .18, delay, delay + .7);
      ctx.globalAlpha = .40 + .60 * p;
      ctx.fillStyle = featured.has(papers[i].id) ? rust : green;
      ctx.fillRect(x, y - 9 * (1 - p), 8, 6.3);
    }
    ctx.globalAlpha = 1;
    const cost = "About $7 per paper";
    M.text(ctx, cost, 64, 383, 59, {color: ink, weight: 560});
    const afterCost = 64 + ctx.measureText(cost).width + 17;
    M.text(ctx, "at API prices", afterCost, 383, 41, {color: muted, weight: 500});
    M.text(ctx, "github.com/petergpt/big-paper-audit", 62, 480, 51, {weight: 560});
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
