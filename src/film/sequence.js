// Cues use the scene WAV clock, including when the player wraps or splits captions.
const filmCueIndexes = new WeakMap();
function filmWords(text) {
  return text.normalize("NFKC").toLowerCase()
    .replace(/(\d),(?=\d{3}\b)/g, "$1")
    .replace(/[’']/g, "")
    .replace(/%/g, " percent ")
    .match(/[\p{L}\p{M}\d]+(?:\.\d+)?/gu) || [];
}

function filmCue(scene, ...alternatives) {
  let index = filmCueIndexes.get(scene);
  if (!index) {
    const words = (scene.chartCues ?? scene.captions).flatMap(caption =>
      filmWords(caption.text).map(word => ({word, start: caption.start})));
    index = {words, starts: new Map()};
    filmCueIndexes.set(scene, index);
  }
  for (const phrase of alternatives) {
    if (!index.starts.has(phrase)) {
      const tokens = filmWords(phrase);
      const first = tokens.length ? index.words.findIndex((_, i) =>
        tokens.every((token, j) => index.words[i + j]?.word === token)) : -1;
      index.starts.set(phrase, index.words[first]?.start);
    }
    const start = index.starts.get(phrase);
    if (start !== undefined) return start;
  }
  throw new Error("Missing " + scene.name + " caption phrase: " + alternatives.join(" / "));
}

function makeSequence(data) {
  const {cream, cobalt} = M.c;
  const opening = makeAuditOpening(data);
  const drawPaper = makePaperFrames(data);
  const drawDots = makePaperDotScene(data);

  function draw(ctx, i, t, scene) {
    ctx.fillStyle = cream;
    ctx.fillRect(0, 0, 1280, 720);
    if (i === 0) opening(ctx, t);
    else if (i === 1) drawDots(ctx, t, scene);
    else if (i >= 2 && i < 2 + caseTitles.length) drawPaper(ctx, i, t, scene);
    else M.text(ctx, "github.com/petergpt/big-paper-audit", 640, 318, 57,
      {align: "center", weight: 670});

    const caption = scene.captions.find(c => c.start <= t && t < c.end);
    ctx.fillStyle = cobalt;
    ctx.fillRect(0, 590, 1280, 130);
    if (!caption) return;
    const lines = caption.text.split("\n");
    lines.forEach((line, k) => M.text(ctx, line, 640, 659 + (k - (lines.length - 1) / 2) * 51, 46,
      {family: "SourceSans", weight: 600, align: "center", color: cream}));
  }

  return {draw};
}
