// Stream one lossless PNG per renderFrame call into FFmpeg's image2pipe input.
// Chromium's DevTools pipe uses NUL-delimited JSON on descriptors 3 and 4.
import { spawn } from 'node:child_process';
import { mkdtemp, rm, symlink } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { setTimeout as delay } from 'node:timers/promises';
import { pathToFileURL } from 'node:url';

async function* messages(stream) {
  let parts = [];
  for await (const chunk of stream) {
    let start = 0;
    for (let end; (end = chunk.indexOf(0, start)) !== -1; start = end + 1) {
      parts.push(chunk.subarray(start, end));
      yield JSON.parse(Buffer.concat(parts).toString('utf8'));
      parts = [];
    }
    if (start < chunk.length) parts.push(chunk.subarray(start));
  }
}

async function capture(chrome, file, count) {
  const url = pathToFileURL(file).href;
  const scratch = await mkdtemp(join(tmpdir(), 'film-'));
  let alias, browser, closed, stop;
  try {
    // Linux limits the length of the Unix socket path Chromium creates in TMPDIR.
    let chromeTmp = scratch;
    if (process.platform === 'linux' && Buffer.byteLength(scratch) > 52) {
      alias = await mkdtemp('/tmp/film-');
      chromeTmp = join(alias, 'd');
      await symlink(scratch, chromeTmp);
    }
    browser = spawn(chrome, [
      '--headless=new', '--remote-debugging-pipe', '--no-first-run', '--disable-extensions',
      '--disable-background-networking', '--disable-sync', '--force-color-profile=srgb',
      '--disable-gpu', `--user-data-dir=${join(scratch, 'profile')}`, 'about:blank',
    ], { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'], env: { ...process.env, TMPDIR: chromeTmp } });
    closed = new Promise(resolve => browser.once('close', resolve));
    let diagnostic = '';
    browser.on('error', error => { diagnostic = error.message; });
    browser.stderr.setEncoding('utf8').on('data', chunk => { diagnostic = (diagnostic + chunk).slice(-3000); });
    const input = browser.stdio[3];
    input.on('error', error => { diagnostic = error.message + '\n' + diagnostic; });
    stop = () => browser.kill();
    process.once('SIGTERM', stop);
    process.once('SIGINT', stop);
    const replies = messages(browser.stdio[4]);
    let id = 0, sessionId;
    async function call(method, params = {}) {
      const timer = setTimeout(stop, 90000);
      try {
        input.write(JSON.stringify({ id: ++id, method, params, sessionId }) + '\0');
        for (;;) {
          const { value: msg, done } = await replies.next();
          if (done) throw new Error(`Chrome stopped during ${method}. ${diagnostic}`);
          if (msg.id === id) {
            if (msg.error) throw new Error(`${method}: ${msg.error.message}`);
            return msg.result;
          }
          if (msg.method === 'Runtime.exceptionThrown') {
            const exc = msg.params.exceptionDetails;
            throw new Error(exc.exception?.description || exc.text);
          }
          if (msg.method === 'Network.requestWillBeSent') {
            const asset = msg.params.request.url;
            if (asset !== url && !/^(data:|blob:|about:blank$)/.test(asset)) {
              throw new Error(`Player requested an external asset: ${asset.slice(0, 300)}`);
            }
          }
        }
      } finally {
        clearTimeout(timer);
      }
    }
    async function evaluate(expression) {
      const { result, exceptionDetails } = await call('Runtime.evaluate', {
        expression, returnByValue: true, awaitPromise: true,
      });
      if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
      return result.value;
    }
    const target = await call('Target.createTarget', { url: 'about:blank' });
    ({ sessionId } = await call('Target.attachToTarget', { ...target, flatten: true }));
    await call('Runtime.enable');
    await call('Network.enable');
    await call('Network.emulateNetworkConditions', {
      offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
    });
    await call('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
    const nav = await call('Page.navigate', { url });
    if (nav.errorText) throw new Error(nav.errorText);
    const deadline = Date.now() + 90000;
    while (!await evaluate(`location.href === ${JSON.stringify(url)} && document.readyState === 'complete'`)) {
      if (Date.now() > deadline) throw new Error('Timed out loading the standalone player');
      await delay(25);
    }
    await evaluate(`(async () => {
      if (!window.filmReady || typeof window.filmReady.then !== 'function') throw Error('Missing filmReady Promise');
      await window.filmReady;
      await document.fonts.ready;
      if (typeof window.renderFrame !== 'function') throw Error('Missing renderFrame function');
    })()`);

    async function* frames() {
      let dimensions;
      const prefix = 'data:image/png;base64,';
      for (let frame = 0; frame < count; frame++) {
        try {
          const data = await evaluate(`(async () => (await window.renderFrame(${frame})).toDataURL('image/png'))()`);
          if (!data?.startsWith(prefix)) throw new Error('Canvas did not return a PNG');
          const png = Buffer.from(data.slice(prefix.length), 'base64');
          const size = `${png.readUInt32BE(16)}x${png.readUInt32BE(20)}`;
          dimensions ??= size;
          if (size !== dimensions) throw new Error(`Canvas dimensions changed from ${dimensions} to ${size}`);
          yield png;
        } catch (error) {
          throw new Error(`Frame ${frame}: ${error.message}`);
        }
        if ((frame + 1) % 240 === 0) console.error(`Captured ${frame + 1}/${count} frames`);
      }
    }
    await pipeline(Readable.from(frames()), process.stdout);
  } finally {
    if (browser) {
      browser.kill();
      browser.stdio[3].destroy();
      browser.stdio[4].destroy();
      const kill = setTimeout(() => browser.kill('SIGKILL'), 3000);
      await closed;
      clearTimeout(kill);
      process.removeListener('SIGTERM', stop);
      process.removeListener('SIGINT', stop);
    }
    if (alias) await rm(alias, { recursive: true, force: true });
    await rm(scratch, { recursive: true, force: true, maxRetries: 3 });
  }
}

const [chrome, file, frames] = process.argv.slice(2);
if (!chrome || !file || !Number.isSafeInteger(Number(frames)) || Number(frames) <= 0) {
  console.error('Usage: node capture.mjs CHROME HTML_PATH TOTAL_FRAMES');
  process.exitCode = 2;
} else {
  try { await capture(chrome, file, Number(frames)); }
  catch (error) { console.error(error.message); process.exitCode = 1; }
}
