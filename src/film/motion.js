// The reference study is 960 × 540. Scale its eight-pixel screen pitch
// to the 1280 × 720 film and keep the screen anchored to each bar.
const M = (() => {
  const cream = "#fff1dd", cobalt = "#253fa2", coral = "#f07962", red = "#b53a30";
  const screens = new WeakMap();
  const pitch = 32 / 3;

  function screen(ctx, dots) {
    let inks = screens.get(ctx);
    if (!inks) {
      inks = new Map();
      screens.set(ctx, inks);
    }
    if (!inks.has(dots)) {
      // Render a repeating pair of staggered rows, including the dots
      // split across tile edges. Painting a growing bar takes one fill.
      const tile = document.createElement("canvas");
      tile.width = 32;
      tile.height = 64;
      const brush = tile.getContext("2d");
      brush.fillStyle = dots;
      for (const [x, y] of [[0, 0], [32, 0], [16, 32], [0, 64], [32, 64]]) {
        brush.beginPath();
        brush.arc(x, y, 6.2, 0, 2 * Math.PI);
        brush.fill();
      }
      const pattern = ctx.createPattern(tile, "repeat");
      pattern.setTransform(new DOMMatrix().scale(pitch / tile.width));
      inks.set(dots, pattern);
    }
    return inks.get(dots);
  }

  return {
    c: {
      cream, cobalt, blue: cobalt, coral, red, darkRed: red,
      bg: cream, ink: cobalt, muted: cobalt, soft: coral, green: cobalt, rust: red
    },
    printBar(ctx, x, y, w, h, fill, dots) {
      if (w <= 0 || h <= 0) return;
      ctx.save();
      ctx.translate(x, y);
      ctx.fillStyle = fill;
      ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = screen(ctx, dots);
      ctx.fillRect(0, 0, w, h);
      ctx.restore();
    },
    ease(t, start, end) {
      const s = Math.max(0, Math.min(1, (t - start) / (end - start)));
      return s * s * (3 - 2 * s);
    },
    lerp(a, b, amount) {
      return a + (b - a) * amount;
    },
    line(ctx, x1, y1, x2, y2, color, width = 2) {
      ctx.beginPath();
      ctx.lineWidth = width;
      ctx.strokeStyle = color;
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();
    },
    text(ctx, value, x, y, size, {color = cobalt, weight = 500, align = "left",
                                family = "Geist"} = {}) {
      ctx.font = weight + " " + size + "px " + family + ", sans-serif";
      ctx.fillStyle = color;
      ctx.textAlign = align;
      ctx.textBaseline = "alphabetic";
      ctx.fillText(String(value), x, y);
    }
  };
})();
