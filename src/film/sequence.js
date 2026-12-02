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
  const anyShare = papers.filter(p => p.any).length / papers.length;
  const seriousShare = papers.filter(p => p.serious).length / papers.length;
  const cohort = papers.length.toLocaleString("en-US") + " papers audited";
  // Round the spoken headline to five percentage points. Draw the exact share.
  const anyLabel = "About " + Math.round(anyShare * 20) * 5 + "%";
  const cues = new Map(data.openingSync.cues.map(c => [c.text.toLowerCase(), c.seconds]));
  const anyAt = cues.get("about eighty-five per cent");
  const seriousAt = cues.get("nearly half");
  if (!Number.isFinite(anyAt) || !Number.isFinite(seriousAt) || seriousAt <= anyAt) {
    throw new Error("The two opening headlines need ordered narration cues.");
  }

  function opening(ctx, t) {
    M.text(ctx, "Big Paper Audit", 60, 114, 93, {weight: 625});
    M.text(ctx, cohort, 66, 174, 32, {color: muted, weight: 500});

    // The whole track always represents the same cohort, and keeps the same origin.
    const left = 66, top = 455, width = 1148, height = 52;
    ctx.fillStyle = soft;
    ctx.fillRect(left, top, width, height);
    const reveal = M.ease(t, anyAt, anyAt + .78);
    const narrow = M.ease(t, seriousAt, seriousAt + .82);
    const share = M.lerp(anyShare * reveal, seriousShare, narrow);
    if (share > 0) {
      ctx.fillStyle = rust;
      ctx.fillRect(left, top, width * share, height);
    }
    if (t < anyAt) return;

    const serious = t >= seriousAt;
    const at = serious ? seriousAt : anyAt;
    const enter = M.ease(t, at - .04, at + .30);
    // Fade down before changing the wording so the two headlines never overlap.
    const exit = serious ? 1 : 1 - M.ease(t, seriousAt - .20, seriousAt);
    ctx.save();
    ctx.globalAlpha = enter * exit;
    M.text(ctx, serious ? "Nearly half" : anyLabel, 61, 332, 111, {color: rust, weight: 615});
    M.text(ctx, serious ? "had a material or critical error" : "had at least one error",
           66, 397, 44, {weight: 510});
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
    M.text(ctx, "Big Paper Audit", 60, 192, 93, {weight: 625});
    // One mark per study, with the five featured studies picked out.
    for (let i = 0; i < papers.length; i++) {
      const x = 66 + (i % 100) * 11.54;
      const y = 239 + Math.floor(i / 100) * 10.3;
      const delay = (i % 100) * .007;
      const p = M.ease(t + .18, delay, delay + .7);
      ctx.globalAlpha = .40 + .60 * p;
      ctx.fillStyle = featured.has(papers[i].id) ? rust : green;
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
