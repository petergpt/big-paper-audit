// Equal-area marks on a shared grid, with one pair of positions per register ID.
const paperDotBands = ["Under 1,000", "1,000–9,999", "10,000+", "No verified OpenAlex count"];
const paperDotGrades = ["No error found", "Local error", "Material error", "Critical error"];
const paperDotGrid = {left: 372, top: 162, groupHeight: 104, rows: 8, pitch: 10.75};

function makePaperDotLayout(papers) {
  const dots = papers.map(({id, maxPublicationGrade: grade, citationBand}) => {
    const band = paperDotBands.indexOf(citationBand);
    if (!id || !Number.isInteger(grade) || grade < 0 || grade > 10 || band < 0)
      throw new Error("Invalid paper-dot data for " + id);
    const severity = grade === 0 ? 0 : grade <= 4 ? 1 : grade <= 7 ? 2 : 3;
    return {id, band, severity, focus: band === 2 && severity >= 2};
  });
  if (new Set(dots.map(dot => dot.id)).size !== dots.length)
    throw new Error("Paper-dot layout requires distinct paper IDs");

  // Pack each severity/citation intersection in the same ID order at both ends.
  // Neighbouring papers headed for the same band then travel as a stream.
  const {left, top, groupHeight, rows, pitch} = paperDotGrid;
  function pack(group, position, within) {
    const counts = [0, 0, 0, 0];
    const ordered = dots.slice().sort((a, b) =>
      a[within] - b[within] || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
    for (const dot of ordered) {
      const lane = dot[group], rank = counts[lane]++;
      dot[position] = {x: left + pitch * Math.floor(rank / rows),
                       y: top + groupHeight * lane + pitch * (rank % rows)};
    }
    return counts;
  }
  const severityCounts = pack("severity", "source", "band");
  const citationCounts = pack("band", "target", "severity");
  return {dots, severityCounts, citationCounts, focusCount: dots.filter(d => d.focus).length, radius: 4.1};
}

function paperDotTimes(scene) {
  return {
    moveAt: filmCue(scene, "Even among papers cited 10,000 times or more,"),
    focusAt: filmCue(scene, "we found material or critical errors.")
  };
}

function makePaperDotScene(data) {
  const layout = makePaperDotLayout(data.papers);
  const {cobalt, red, coral} = M.c;
  const inks = ["#7886b4", cobalt, coral, red];
  const scene = data.scenes[1];
  const {moveAt, focusAt} = paperDotTimes(scene);
  const {top, groupHeight, rows, pitch, left} = paperDotGrid;
  const centre = i => top + i * groupHeight + (rows - 1) * pitch / 2;
  const maxSourceSpan = Math.ceil(Math.max(...layout.severityCounts) / rows) * pitch;
  const highEnd = left + (Math.ceil(layout.citationCounts[2] / rows) - 1) * pitch;
  // Finish the regrouping by the next spoken idea, even with a faster voice.
  const focusFade = Math.min(.65, (focusAt - moveAt) / 5);
  const travelTime = Math.min(3.1, focusAt - moveAt - focusFade);
  const bandLabels = ["Under 1,000", "1,000–9,999", "10,000 or more", "No verified count"];

  function labels(ctx, byCitation, opacity) {
    if (opacity <= 0) return;
    ctx.save();
    ctx.globalAlpha *= opacity;
    M.text(ctx, byCitation ? "Papers by citation count" : "Each paper’s most serious error",
      64, 72, 50, {weight: 750});
    const names = byCitation ? bandLabels : paperDotGrades;
    names.forEach((label, i) => {
      M.text(ctx, label, 64, centre(i) + 10, 31, {weight: 580});
    });
    if (byCitation) {
      // Carry the same four colours over after the row labels change.
      [433, 657, 817, 1014].forEach((x, i) => {
        ctx.fillStyle = inks[i];
        ctx.beginPath();
        ctx.arc(x, 109, 6, 0, 2 * Math.PI);
        ctx.fill();
        M.text(ctx, paperDotGrades[i], x + 15, 117, 24);
      });
    }
    ctx.restore();
  }

  return function drawDotScene(ctx, t) {
    labels(ctx, false, 1 - M.ease(t, moveAt, moveAt + .35));
    labels(ctx, true, M.ease(t, moveAt + .35, moveAt + .78));
    M.text(ctx, "One dot per paper", 64, 117, 26, {weight: 550});
    M.line(ctx, 64, 134, 1216, 134, cobalt, 2);
    const focus = M.ease(t, focusAt - focusFade, focusAt);
    ctx.save();
    for (const dot of layout.dots) {
      const {source, target} = dot;
      const delay = .12 * travelTime * (source.x - left) / maxSourceSpan;
      const progress = M.ease(t, moveAt + delay, moveAt + delay + .88 * travelTime);
      const x = M.lerp(source.x, target.x, progress);
      const y = M.lerp(source.y, target.y, progress);
      ctx.globalAlpha = dot.focus ? 1 : 1 - (dot.band === 2 ? .56 : .75) * focus;
      ctx.fillStyle = inks[dot.severity];
      ctx.beginPath();
      ctx.arc(x, y, layout.radius, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    if (focus > 0) {
      ctx.save();
      ctx.globalAlpha *= focus;
      const y = centre(2);
      M.line(ctx, highEnd + 13, y, highEnd + 50, y, red, 2);
      M.text(ctx, layout.focusCount + " of " + layout.citationCounts[2] + " papers",
        highEnd + 65, y - 1, 40, {color: red, weight: 740});
      M.text(ctx, "had a material or critical error", highEnd + 66, y + 32, 25);
      ctx.restore();
    }
  };
}
