// Regenerate the GitHub README artwork with Node.js, playwright-core and Chrome.
// CHROME_BIN=/path/to/chrome node src/illustrated_readme/render_cover.cjs
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright-core');

const root = path.resolve(__dirname, '../..');
const paper = pathToFileURL(path.join(root, 'paper/index.html')).href;

async function render() {
  const browser = await chromium.launch(
    process.env.CHROME_BIN ? { executablePath: process.env.CHROME_BIN } : { channel: 'chrome' }
  );
  try {
    const page = await browser.newPage({ deviceScaleFactor: 2, javaScriptEnabled: false, offline: true });
    for (const [width, filename] of [[960, 'paper-cover.png'], [390, 'paper-cover-mobile.png']]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(paper);
      const clip = await page.evaluate(async () => {
        await document.fonts.ready;
        // Crop the live layout between the masthead and the linked methods note.
        const cover = document.querySelector('.cover');
        const title = cover.querySelector('.cover-title').getBoundingClientRect();
        const chart = cover.querySelector('.cover-chart').getBoundingClientRect();
        const gutter = parseFloat(getComputedStyle(cover).rowGap);
        const y = Math.floor(Math.min(title.top, chart.top) - gutter);
        const bottom = Math.ceil(Math.max(title.bottom, chart.bottom) + gutter);
        return { x: 0, y, width: innerWidth, height: bottom - y };
      });
      await page.screenshot({ path: path.join(root, 'media/readme', filename), clip });
    }
  } finally {
    await browser.close();
  }
}

render().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
