// Equal-area marks on a shared grid, with one pair of positions per register ID.
const paperDotBands = ["Under 1,000", "1,000–9,999", "10,000+", "No verified OpenAlex count"];
const paperDotGrades = ["No error found", "Local", "Material", "Critical"];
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

function makePaperDotEnding(data) {
  const layout = makePaperDotLayout(data.papers);
  const {cobalt, red, coral} = M.c;
  const inks = ["#7886b4", cobalt, coral, red];
  const captions = data.scenes[6].captions;
  function onset(words) {
    const caption = captions.find(c => c.text.replace(/\s+/g, " ").startsWith(words));
    if (!caption) throw new Error("Missing closing narration cue: " + words);
    return caption.start;
  }
  const colourAt = onset("Its colour"), moveAt = onset("Now the same papers");
  const groupAt = onset("Of the 180 papers"), subsetAt = onset("78 had");
  const exploreAt = onset("Explore the papers");
  const {top, groupHeight, rows, pitch, left} = paperDotGrid;
  const centre = i => top + i * groupHeight + (rows - 1) * pitch / 2;
  const maxSourceSpan = Math.ceil(Math.max(...layout.severityCounts) / rows) * pitch;
  const highEnd = left + (Math.ceil(layout.citationCounts[2] / rows) - 1) * pitch;
  const number = n => n.toLocaleString("en-US");

  function labels(ctx, byCitation, opacity) {
    if (opacity <= 0) return;
    ctx.save();
    ctx.globalAlpha *= opacity;
    M.text(ctx, byCitation ? "Papers by citation count" : "Papers by worst publication error",
      64, 73, 48, {weight: 750});
    const counts = byCitation ? layout.citationCounts : layout.severityCounts;
    counts.forEach((count, i) => {
      const y = centre(i);
      M.text(ctx, number(count), 64, y + 15, 44, {weight: 750});
      if (byCitation && i === 3) {
        M.text(ctx, "No verified", 164, y - 3, 24);
        M.text(ctx, "OpenAlex count", 164, y + 24, 24);
      } else {
        M.text(ctx, (byCitation ? paperDotBands : paperDotGrades)[i], 164, y + 9, 25);
      }
    });
    ctx.restore();
  }

  function legend(ctx, opacity) {
    if (opacity <= 0) return;
    ctx.save();
    ctx.globalAlpha *= opacity;
    const entries = ["No error found", "Local · 1–4", "Material · 5–7", "Critical · 8–10"];
    [64, 309, 516, 754].forEach((x, i) => {
      ctx.fillStyle = inks[i];
      ctx.fillRect(x, 98, 16, 16);
      M.text(ctx, entries[i], x + 25, 114, 23, {weight: 540});
    });
    ctx.restore();
  }

  return function ending(ctx, t) {
    if (t >= exploreAt) {
      M.text(ctx, "Explore the papers", 64, 279, 82, {weight: 780});
      M.text(ctx, "github.com/petergpt/big-paper-audit", 68, 359, 46, {color: red, weight: 650});
      return;
    }
    labels(ctx, false, 1 - M.ease(t, moveAt, moveAt + .32));
    labels(ctx, true, M.ease(t, moveAt + .32, moveAt + .74));
    M.text(ctx, "1 dot = 1 paper", 1216, 72, 26, {align: "right", weight: 550});
    legend(ctx, M.ease(t, colourAt, colourAt + .38));
    M.line(ctx, 64, 134, 1216, 134, cobalt, 2);
    const group = M.ease(t, groupAt, groupAt + .45);
    const subset = M.ease(t, subsetAt, subsetAt + .38);
    ctx.save();
    for (const dot of layout.dots) {
      const {source, target} = dot;
      const delay = .34 * (source.x - left) / maxSourceSpan;
      const progress = M.ease(t, moveAt + delay, moveAt + delay + 2.25);
      const bend = (dot.band - dot.severity) * 5;
      const x = M.lerp(source.x, target.x, progress);
      const y = M.lerp(source.y, target.y, progress) - 4 * progress * (1 - progress) * bend;
      ctx.globalAlpha = dot.band !== 2 ? 1 - .73 * group : dot.focus ? 1 : 1 - .73 * subset;
      ctx.fillStyle = inks[dot.severity];
      ctx.beginPath();
      ctx.arc(x, y, layout.radius, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    if (subset > 0) {
      ctx.save();
      ctx.globalAlpha *= subset;
      const y = centre(2);
      M.line(ctx, highEnd + 13, y, highEnd + 57, y, red, 2);
      M.text(ctx, number(layout.focusCount) + " of " + number(layout.citationCounts[2]),
        highEnd + 71, y + 2, 39, {color: red, weight: 740});
      M.text(ctx, "Material or critical error", highEnd + 72, y + 34, 24);
      ctx.restore();
    }
  };
}
