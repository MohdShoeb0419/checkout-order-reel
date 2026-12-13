// Renders code/index.html frame by frame with Playwright Chromium.
//   node tools/render.mjs stills <outdir> <t1> <t2> ...   JPEG stills at the given seconds
//   node tools/render.mjs film <out.mp4>                    14 s, 30 fps, 1440x2560, H.264 crf 16 (no audio)
//   node tools/render.mjs cover <out.png> <t>               one PNG frame
// Set CHROME_PATH to use a specific Chromium / headless-shell binary.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FPS = 30, LOOP = 14;
const [mode, out, ...rest] = process.argv.slice(2);
if (!['stills', 'film', 'cover'].includes(mode) || !out) { console.error('usage: render.mjs stills|film|cover <out> [...]'); process.exit(1); }
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 4 / 3 });
page.on('pageerror', e => console.error('PAGE ERROR', e.message));
await page.addInitScript(() => { window.__FILM = true; });
await page.goto('file://' + path.join(root, 'code', 'index.html'));
await page.waitForFunction('window.READY === true');
if (mode === 'stills') {
  for (const t of rest) { await page.evaluate(`render(${t})`); await page.screenshot({ path: path.join(out, `t_${(+t).toFixed(2)}.jpg`), type: 'jpeg', quality: 90 }); }
} else if (mode === 'cover') {
  await page.evaluate(`render(${rest[0] ?? 7.8})`); await page.screenshot({ path: out, type: 'png' });
} else {
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const total = LOOP * FPS;
  for (let f = 0; f < total; f++) {
    await page.evaluate(`render(${f / FPS})`);
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 60 === 0) console.log(`frame ${f}/${total}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await browser.close();
