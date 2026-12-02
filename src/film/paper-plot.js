// Each point keeps the same paper, row and position throughout the film.
function makePaperPlot(papers, examples) {
  const fields = [
    ["Computing", "Computing"],
    ["Earth science", "Earth science"],
    ["Ecology", "Ecology"],
    ["Economics", "Economics"],
    ["Materials and engineering", "Materials & engineering"],
    ["Medicine and health", "Medicine & health"],
    ["Physics and astronomy", "Physics & astronomy"],
    ["Social science", "Social science"],
    ["Statistics and mathematical methods", "Statistics & maths"]
  ];
  const rows = new Map(fields.map(([name]) => [name, []]));
  for (const paper of papers) {
    if (!rows.has(paper.field)) throw new Error("Unknown paper field: " + paper.field);
    rows.get(paper.field).push(paper);
  }

  const category = paper => paper.main ? 3 : paper.serious ? 2 : paper.any ? 1 : 0;
  const exampleIds = new Set(examples.map(item => item.id));
  const marks = [];
  fields.forEach(([field], rowIndex) => {
    const row = rows.get(field);
    row.sort((a, b) => category(b) - category(a) || a.id.localeCompare(b.id));
    row.forEach((paper, index) => marks.push({
      paper,
      x: 820 + Math.floor(index / 3) * 10.4,
      y: 96 + rowIndex * 50.5 + (index % 3 - 1) * 9
    }));
  });

  function colour(paper, mode) {
    if (mode === "all") return "#006858";
    const active = mode === "examples" ? exampleIds.has(paper.id) : paper[mode];
    return active ? "#a6432e" : "#d7d9cf";
  }

  function draw(ctx, previous, current, progress) {
    const key = current === "examples" ? "Five featured papers in colour" : "Each dot is one paper";
    M.text(ctx, key, 1209, 49, 23, {align: "right", color: M.c.muted});
    fields.forEach(([, label], i) => {
      M.text(ctx, label, 797, 104 + i * 50.5, 22, {align: "right", weight: 505});
    });
    for (const {paper, x, y} of marks) {
      const oldColour = colour(paper, previous);
      const newColour = colour(paper, current);
      ctx.beginPath();
      ctx.arc(x, y, 3.8, 0, Math.PI * 2);
      ctx.fillStyle = progress >= 1 ? newColour : oldColour;
      ctx.fill();
      if (progress > 0 && progress < 1 && oldColour !== newColour) {
        ctx.save();
        ctx.globalAlpha *= progress;
        ctx.fillStyle = newColour;
        ctx.fill();
        ctx.restore();
      }
    }
  }
  return {draw};
}
