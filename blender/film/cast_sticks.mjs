// node blender/film/cast_sticks.mjs <cast.json> <outDir>   (cast_sprites.mjs calls it when the cast has "clips")
// Draws every stickman clip of a Short: <outDir>/<who>/<clip id>_NNNN.webp, twelve drawings a second, plus hands.json
// {who: {clip: {n, size: [w, h, feetY], hand: [[x, y], ...]}}} (where the right hand is, for the 3D things people hold).
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module';
const HERE = path.dirname(new URL(import.meta.url).pathname), { chromium } = createRequire(path.resolve(HERE, '../../package.json'))('playwright');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), OUT = path.resolve(process.argv[3]), only = process.argv[4] ? process.argv[4].split(',') : null, hands = {};
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
const jobs = spec.clips.filter(c => !only || only.some(o => c.id.startsWith(`s${o}_`))), t0 = Date.now();
const hf = path.join(OUT, 'hands.json'); if (only && fs.existsSync(hf)) Object.assign(hands, JSON.parse(fs.readFileSync(hf, 'utf8')));
for (const c of jobs) { fs.mkdirSync(path.join(OUT, c.who), { recursive: true }); hands[c.who] ||= {}; }
await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, async () => { const page = await browser.newPage(); page.on('pageerror', e => console.error('ERROR', e.message)); await page.setContent('<canvas id=c></canvas>'); await page.addScriptTag({ path: path.join(HERE, 'stick.js') });
  for (let c; (c = jobs.shift());) { const n = Math.max(1, Math.ceil(c.dur * 12)), S = c.scale || 1, W = Math.round(1700 * S), H = Math.round(1500 * S), fy = Math.round(1460 * S), hand = [];
    for (let k = 0; k < n; k++) { const [d, h] = await page.evaluate(([who, c, k, n, S, W, H, fy]) => { const cv = document.getElementById('c'); if (cv.width !== W) { cv.width = W; cv.height = H; } const g = cv.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.translate(W / 2, fy);
        const t = n > 1 ? k / (n - 1) : 0, sec = k / 12, act = typeof c.act === 'string' || !Array.isArray(c.act) ? [[0, c.act]] : c.act; let p = Stick.at(act, t, sec, { dur: c.dur, seed: c.seed || who.type.length });
        if (c.gait) { const i = act.filter(a => a[0] <= t).pop()[1], x = typeof i === 'string' ? { pose: i } : i; p = { ...Stick.gait(c.gait, sec * (c.pace || { walk: 1.15, run: 1.9, crawl: 1.0 }[c.gait]), x), blink: p.blink }; }
        if (c.talk) { const q = Math.abs(Math.sin(sec * 11.3)) * .7 + Math.abs(Math.sin(sec * 17.1 + 1)) * .4; p.talk = Math.max(.01, Math.min(1, q)); p.tilt += Math.sin(sec * 5.2) * 2.4; }
        if (c.mirror) p.mirror = 1; if (c.grip) p.kindR = 'fist';  const o = Stick.draw(g, who, p, S); return [cv.toDataURL('image/webp', .94), [W / 2 + o.handR[0] * S * (who.type === 'child' ? .74 : 1), fy + o.handR[1] * S * (who.type === 'child' ? .74 : 1)]]; }, [spec.cast[c.who], c, k, n, S, W, H, fy]);
      fs.writeFileSync(path.join(OUT, c.who, `${c.id}_${String(k + 1).padStart(4, '0')}.webp`), Buffer.from(d.split(',')[1], 'base64')); hand.push(h.map(v => Math.round(v * 10) / 10)); }
    hands[c.who][c.id] = { n, size: [W, H, fy], hand }; } }));
fs.writeFileSync(hf, JSON.stringify(hands)); await browser.close(); console.log(`drew the clips in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
