// node blender/film/cast_sprites.mjs <cast.json> <outDir>  ->  <outDir>/<name>/<pose>_NNNN.png (24 frames each, 500x750)
// plus <outDir>/hands.json: {name: {pose: [[x, y] | null] * 24}} the held-prop hand in full canvas pixels (1000x1500, feet at 500,1460).
// Draws the cast of a Short with the engine's figure code (engine/sprites.html drawTown), like blender/town/crowd_sprites.mjs.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..'); const require = createRequire(ROOT + '/package.json'); const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(ROOT, 'engine/ink/stage.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const T = { TYPES: eval('(' + grab('TYPES') + ')'), POSES: eval('(' + grab('POSES') + ')') };
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), OUT = path.resolve(process.argv[3]), ONLY = process.argv[4] ? process.argv[4].split(',') : null;
// cast "teeth": "black" | "white" shows teeth in open mouths (happy, proud, angry, shock, talking). Patched in while serving, because
// editing engine/ink/figure.js itself would change the cache key of the built town (film.yml) and rebuild all of it.
const TEETH = `if (window.TEETH) { const col = window.TEETH === 'black' ? 'rgb(16,14,18)' : 'rgb(255,253,246)', talkO = o.mouth === 'o';
      if (talkO || ['happy', 'proud', 'angry', 'shock', 'scared'].includes(f)) { const w = (talkO || f === 'shock' || f === 'scared' ? 8 : 11) * s, h = (talkO || f === 'shock' ? 11 : 9) * s, y = m[1] - 3 * s;
        const lip = () => { ctx.beginPath(); ctx.moveTo(m[0] - w, y); ctx.quadraticCurveTo(m[0], y + 2 * s, m[0] + w, y); ctx.quadraticCurveTo(m[0] + w * 0.7, y + h * 1.15, m[0], y + h * 1.2); ctx.quadraticCurveTo(m[0] - w * 0.7, y + h * 1.15, m[0] - w, y); ctx.closePath(); };
        ctx.save(); lip(); ctx.fillStyle = 'rgb(176,52,48)'; ctx.fill(); ctx.clip(); ctx.fillStyle = col; ctx.fillRect(m[0] - w, y - s, 2 * w, h * 0.82 + s);
        ctx.strokeStyle = window.TEETH === 'black' ? 'rgba(120,116,128,.8)' : 'rgba(150,130,120,.7)'; ctx.lineWidth = 0.8 * s; for (let t = -2; t <= 2; t++) { ctx.beginPath(); ctx.moveTo(m[0] + t * w * 0.34, y); ctx.lineTo(m[0] + t * w * 0.34, y + h * 0.82); ctx.stroke(); } ctx.restore();
        lip(); ctx.strokeStyle = 'rgb(150,36,36)'; ctx.lineWidth = 1.8 * s; ctx.stroke(); } }
    `;
const withTeeth = js => { const at = '// cheek blush'; if (js.split(at).length !== 2) throw new Error('figure.js changed: no single "' + at + '" to add teeth before'); return js.replace(at, () => TEETH + at); };
// cast "items": {pose: "brush" | "brush_in" (its tip at the mouth, with paint_h) | "bowl"
// | "silk" / "silk_blue" / "silk_gold" (with give_h: the plain coat thrown open on a bright patterned lining)} paints a small thing in the hand of a *_h pose (instead of a 3D umbrella)
const drawItem = kind => { const c = document.getElementById('c'), g = c.getContext('2d'), [x, y] = window.HAND; g.save(); g.translate(x, y); g.lineCap = 'round'; g.lineJoin = 'round';
  const body = (path, fill) => { path(); g.fillStyle = fill; g.fill(); g.strokeStyle = 'rgb(26,20,20)'; g.lineWidth = 5; g.stroke(); };
  if (kind.startsWith('brush')) { g.rotate(kind === 'brush_in' ? Math.PI + 0.25 : x > 780 ? -1.45 : -0.5); body(() => { g.beginPath(); g.roundRect(-60, -7, 150, 14, 6); }, 'rgb(190,140,80)'); body(() => { g.beginPath(); g.moveTo(88, -13); g.quadraticCurveTo(125, -17, 150, 0); g.quadraticCurveTo(125, 17, 88, 13); g.closePath(); }, 'rgb(20,16,20)'); }
  if (kind === 'bowl') { body(() => { g.beginPath(); g.moveTo(-28, -34); g.quadraticCurveTo(-24, 30, 30, 32); g.quadraticCurveTo(84, 30, 88, -34); g.closePath(); }, 'rgb(158,44,36)'); body(() => { g.beginPath(); g.ellipse(30, -34, 58, 13, 0, 0, 6.283); }, 'rgb(20,16,20)'); }
  g.restore();
  if (kind.startsWith('silk')) { const [cloth, wave] = { silk: ['rgb(196,34,40)', 'rgb(246,200,92)'], silk_blue: ['rgb(28,82,160)', 'rgb(232,226,206)'], silk_gold: ['rgb(226,160,34)', 'rgb(150,36,44)'] }[kind];
    const panel = (pts) => { const p = new Path2D(pts); g.save(); g.lineJoin = 'round'; g.fillStyle = cloth; g.fill(p); g.clip(p); g.strokeStyle = wave; g.lineWidth = 5;  // seigaiha waves
        for (let r = 0, yy = 640; yy < 1260; r++, yy += 30) for (let xx = 300 + (r % 2) * 34; xx < 1000; xx += 68) for (const q of [34, 20, 7]) { g.beginPath(); g.arc(xx, yy, q, Math.PI, 2 * Math.PI); g.stroke(); }
        g.strokeStyle = 'rgba(40,10,10,.25)'; g.lineWidth = 12; for (const f of [0.35, 0.68]) { g.beginPath(); g.moveTo(620 + 200 * f, 700); g.lineTo(600 + 330 * f, 1180); g.stroke(); }
        g.restore(); g.strokeStyle = 'rgb(26,20,20)'; g.lineWidth = 8; g.lineJoin = 'round'; g.stroke(p); };
    panel(`M 612 690 Q 740 735 ${x - 20} ${y + 105} Q ${x + 12} 930 ${x - 25} 1120 Q 780 1200 622 1176 Q 604 930 612 690 Z`); }
  return half(c); };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : 'text/javascript' });
  if (p.endsWith('figure.js')) return r.end(withTeeth(fs.readFileSync(p, 'utf8'))); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}); const page = await browser.newPage(); page.on('pageerror', e => console.error(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/engine/sprites.html`); await page.waitForFunction(() => window.READY);
const hp = path.join(OUT, 'hands.json'), hands = fs.existsSync(hp) ? JSON.parse(fs.readFileSync(hp, 'utf8')) : {};
for (const [name, c] of Object.entries(spec.cast)) { if (ONLY && !ONLY.includes(name)) continue; const dir = path.join(OUT, name); fs.mkdirSync(dir, { recursive: true }); hands[name] = {};
  for (const pose of c.poses) { const [kind, arm] = spec.poses[pose], item = arm && (c.items || {})[pose]; await page.evaluate(t => { window.TEETH = t; }, c.teeth || null); const v = { ...c, name, ...(arm ? { load: 'hand', loadOpt: { arm } } : {}) };
    if (pose !== kind) { v.faces = { ...(c.faces || {}), [kind]: (c.faces || {})[pose] || (c.faces || {})[kind] }; v.talks = (c.talks || []).includes(pose) ? [kind] : (c.talks || []); }
    const hs = [];
    for (let k = 0; k < 24; k++) { let d = await page.evaluate(a => window.drawTown(...a), [v, T, kind, k, 24]); hs.push(await page.evaluate(() => window.HAND && [Math.round(window.HAND[0] * 10) / 10, Math.round(window.HAND[1] * 10) / 10])); if (item) d = await page.evaluate(drawItem, item);
      fs.writeFileSync(`${dir}/${pose}_${String(k + 1).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64')); }
    hands[name][pose] = arm ? hs : null; }
  console.log(name, c.poses.join(' ')); fs.writeFileSync(hp, JSON.stringify(hands)); }
await browser.close(); server.close();
