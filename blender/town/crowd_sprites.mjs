// node blender/town/crowd_sprites.mjs [outDir] [name,name...]  ->  <outDir>/<variant>/<pose>[_NNNN].png
// Draws the town crowd variants listed in blender/town/crowd.json with the engine's figure code (engine/sprites.html
// drawTown), then halves them to 500x750 (the town never needs more). Default outDir: blender/sprites.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execFileSync } from 'node:child_process';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'); const require = createRequire(ROOT + '/package.json'); const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(ROOT, 'engine/ink/stage.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const T = { TYPES: eval('(' + grab('TYPES') + ')'), POSES: eval('(' + grab('POSES') + ')') };
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'blender/sprites')), ONLY = process.argv[3] ? process.argv[3].split(',') : null;
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : 'text/javascript' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}); const page = await browser.newPage(); page.on('pageerror', e => console.error(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/engine/sprites.html?stick=1`); await page.waitForFunction(() => window.READY);
const { variants } = JSON.parse(fs.readFileSync(path.join(ROOT, 'blender/town/crowd.json'), 'utf8'));
for (const v of variants) { if (ONLY && !ONLY.includes(v.name)) continue; const dir = path.join(OUT, v.name); fs.mkdirSync(dir, { recursive: true });
  for (const pose of v.poses) { const cyc = pose === 'walk' || pose === 'run', n = cyc ? 24 : 1;
    for (let k = 0; k < n; k++) { const d = await page.evaluate(a => window.drawTown(...a), [v, T, pose, k, n]);
      fs.writeFileSync(cyc ? `${dir}/${pose}_${String(k + 1).padStart(4, '0')}.png` : `${dir}/${pose}.png`, Buffer.from(d.split(',')[1], 'base64')); } }
  console.log(v.name, v.poses.join(' ')); }
await browser.close(); server.close();
