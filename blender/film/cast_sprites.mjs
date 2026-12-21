// node blender/film/cast_sprites.mjs <cast.json> <outDir>  ->  <outDir>/<name>/<pose>_NNNN.png (24 frames each, 500x750)
// plus <outDir>/hands.json: {name: {pose: [[x, y] | null] * 24}} the held-prop hand in full canvas pixels (1000x1500, feet at 500,1460).
// Draws the cast of a Short with the engine's figure code (engine/sprites.html drawTown), like blender/town/crowd_sprites.mjs.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'); const require = createRequire(ROOT + '/package.json'); const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(ROOT, 'engine/ink/stage.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const T = { TYPES: eval('(' + grab('TYPES') + ')'), POSES: eval('(' + grab('POSES') + ')') };
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), OUT = path.resolve(process.argv[3]), ONLY = process.argv[4] ? process.argv[4].split(',') : null;
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : 'text/javascript' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}); const page = await browser.newPage(); page.on('pageerror', e => console.error(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/engine/sprites.html`); await page.waitForFunction(() => window.READY);
const hp = path.join(OUT, 'hands.json'), hands = fs.existsSync(hp) ? JSON.parse(fs.readFileSync(hp, 'utf8')) : {};
for (const [name, c] of Object.entries(spec.cast)) { if (ONLY && !ONLY.includes(name)) continue; const dir = path.join(OUT, name); fs.mkdirSync(dir, { recursive: true }); hands[name] = {};
  for (const pose of c.poses) { const [kind, arm] = spec.poses[pose]; const v = { ...c, name, ...(arm ? { load: 'hand', loadOpt: { arm } } : {}) };
    if (pose !== kind) { v.faces = { ...(c.faces || {}), [kind]: (c.faces || {})[pose] || (c.faces || {})[kind] }; v.talks = (c.talks || []).includes(pose) ? [kind] : (c.talks || []); }
    const hs = [];
    for (let k = 0; k < 24; k++) { const d = await page.evaluate(a => window.drawTown(...a), [v, T, kind, k, 24]); hs.push(await page.evaluate(() => window.HAND && [Math.round(window.HAND[0] * 10) / 10, Math.round(window.HAND[1] * 10) / 10]));
      fs.writeFileSync(`${dir}/${pose}_${String(k + 1).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64')); }
    hands[name][pose] = arm ? hs : null; }
  console.log(name, c.poses.join(' ')); fs.writeFileSync(hp, JSON.stringify(hands)); }
await browser.close(); server.close();
