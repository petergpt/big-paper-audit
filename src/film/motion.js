// Coordinates are in the same 1280 × 720 space for the browser player and the MP4.
const M = {
  c: {
    bg: "#F8F6F0", ink: "#1F2A29", muted: "#52615E",
    soft: "#D8DDD4", green: "#006858", rust: "#A6432E"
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
  text(ctx, value, x, y, size, {color = "#1F2A29", weight = 500, align = "left",
                              family = "Geist"} = {}) {
    ctx.font = weight + " " + size + "px " + family + ", sans-serif";
    ctx.fillStyle = color;
    ctx.textAlign = align;
    ctx.textBaseline = "alphabetic";
    ctx.fillText(String(value), x, y);
  }
};
