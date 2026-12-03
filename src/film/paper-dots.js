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
  const severityAt = filmCue(scene, "Of those");
  const selectedAt = filmCue(scene, "180", "a hundred and eighty", "one hundred and eighty");
  const focusAt = filmCue(scene, "78", "seventy-eight");
  if (!(severityAt < selectedAt && selectedAt < focusAt))
    throw new Error("The 1,000, 180 and 78 selections need distinct, ordered caption onsets");
  // Hold on the original arrangement before travelling to the 180 cue.
  const moveAt = severityAt + (selectedAt - severityAt) * .27;
  const citationAt = selectedAt + Math.min(.45, (focusAt - selectedAt) / 3);
  return {severityAt, moveAt, selectedAt, citationAt, focusAt};
}

function makePaperDotScene(data) {
  const layout = makePaperDotLayout(data.papers);
  const {cobalt, red, coral} = M.c;
  const inks = ["#7886b4", cobalt, coral, red];
  const {moveAt, selectedAt, citationAt, focusAt} = paperDotTimes(data.scenes[1]);
  const {top, groupHeight, rows, pitch, left} = paperDotGrid;
  const centre = i => top + i * groupHeight + (rows - 1) * pitch / 2;
  const maxSourceSpan = Math.ceil(Math.max(...layout.severityCounts) / rows) * pitch;
  const total = layout.dots.length.toLocaleString("en-US");
  const highCount = layout.citationCounts[2];
  const highEnd = left + (Math.ceil(highCount / rows) - 1) * pitch;
  const travel = selectedAt - moveAt;
  const bandLabels = ["Under 1,000", "1,000–9,999", "10,000 or more", "No verified count"];

  function labels(ctx, byCitation, opacity) {
    if (opacity <= 0) return;
    ctx.save();
    ctx.globalAlpha *= opacity;
    M.text(ctx, byCitation ? "Citations per paper" : "Most serious publication error",
      64, 118, 29, {weight: 610});
    const names = byCitation ? bandLabels : paperDotGrades;
    names.forEach((label, i) => {
      M.text(ctx, label, 64, centre(i) + 10, 31, {weight: 580});
    });
    ctx.restore();
  }

  return function drawDotScene(ctx, t) {
    M.text(ctx, "The same " + total + " audited papers", 64, 72, 50, {weight: 750});
    labels(ctx, false, 1 - M.ease(t, moveAt, moveAt + .45 * travel));
    labels(ctx, true, M.ease(t, moveAt + .45 * travel, selectedAt));
    M.line(ctx, 64, 134, 1216, 134, cobalt, 2);

    const selected = M.ease(t, selectedAt, citationAt);
    const focus = M.ease(t, focusAt, focusAt + .4);
    ctx.save();
    for (const dot of layout.dots) {
      const {source, target} = dot;
      const delay = .12 * travel * (source.x - left) / maxSourceSpan;
      const progress = M.ease(t, moveAt + delay, moveAt + delay + .88 * travel);
      const x = M.lerp(source.x, target.x, progress);
      const y = M.lerp(source.y, target.y, progress);
      // First select the whole citation band, then the qualifying IDs within it.
      ctx.globalAlpha = dot.band !== 2 ? 1 - .76 * selected : dot.focus ? 1 : 1 - .70 * focus;
      ctx.fillStyle = inks[dot.severity];
      ctx.beginPath();
      ctx.arc(x, y, layout.radius, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    if (t < selectedAt) return;

    const y = centre(2);
    const baseline = y + 12;
    ctx.save();
    ctx.globalAlpha *= selected;
    // Keep the enclosure around all 180 when the highlighted subset changes.
    ctx.strokeStyle = cobalt;
    ctx.lineWidth = 2;
    ctx.strokeRect(left - 12, top + 2 * groupHeight - 11,
      highEnd - left + 24, (rows - 1) * pitch + 22);
    M.line(ctx, highEnd + 12, y, highEnd + 42, y, cobalt, 2);
    const x = highEnd + 58;
    if (t < focusAt) {
      M.text(ctx, highCount + " of " + total + " papers", x, baseline, 41, {weight: 740});
    } else {
      M.text(ctx, layout.focusCount + " of these " + highCount + " papers",
        x, baseline - 12, 41, {weight: 740, color: red});
      M.text(ctx, "had a material or critical error", x, baseline + 24, 28);
    }
    ctx.restore();
  };
}
