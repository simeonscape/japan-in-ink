// node blender/film/cast_sticks.mjs <cast.json> <outDir>   (cast_sprites.mjs calls it when the cast has "clips")
// Draws every stickman clip of a Short: <outDir>/<who>/<clip id>_NNNN.webp, 24 drawings a second, posed by motion.js, plus hands.json
// {who: {clip: {n, size: [w, h, feetY], hand: [[x, y], ...]}}} (where the right hand is, for the 3D things people hold).
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createRequire } from 'node:module';
const HERE = path.dirname(new URL(import.meta.url).pathname), { chromium } = createRequire(path.resolve(HERE, '../../package.json'))('playwright');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), OUT = path.resolve(process.argv[3]), only = process.argv[4] ? process.argv[4].split(',') : null, hands = {};
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
const jobs = spec.clips.filter(c => !only || only.some(o => c.id.startsWith(`s${o}_`))), t0 = Date.now();
const hf = path.join(OUT, 'hands.json'); if (only && fs.existsSync(hf)) Object.assign(hands, JSON.parse(fs.readFileSync(hf, 'utf8')));
for (const c of jobs) { fs.mkdirSync(path.join(OUT, c.who), { recursive: true }); hands[c.who] ||= {}; }
await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, async () => { const page = await browser.newPage(); page.on('pageerror', e => console.error('ERROR', e.message)); await page.setContent('<canvas id=c></canvas>'); for (const f of ['stick.js', 'motion.js']) await page.addScriptTag({ path: path.join(HERE, f) });
  for (let c; (c = jobs.shift());) { const S = (c.scale || 1) * +(process.env.STICK_PX || 1), W = Math.round(1700 * S), H = Math.round(1500 * S), fy = Math.round(1460 * S), hand = [], dir = [];
    const { n, marks } = await page.evaluate(([who, c]) => { const r = Stick.play(c, who); window.CLIP = r.frames; return { n: r.frames.length, marks: r.marks }; }, [spec.cast[c.who], c]), kid = spec.cast[c.who].type === 'child' ? .74 : 1;
    for (let k = 0; k < n; k++) { const [d, h, fx] = await page.evaluate(([who, k, S, W, H, fy, kid, dry]) => { const cv = document.getElementById('c'); if (cv.width !== W) { cv.width = W; cv.height = H; } const g = cv.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.translate(W / 2, fy);
        const p = CLIP[k], x = p.flipX;
        // whoever lies, kneels or falls rests ON the ground: see how far the drawing would sink under it, and lift it by that much (not in water, where it should sink)
        let up = 0; if (dry) { const m = window.M ||= Object.assign(document.createElement('canvas'), { width: 300, height: 360 }), q = m.getContext('2d', { willReadFrequently: true }), z = .15; q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, 300, 360); q.translate(150, 240); q.scale(x, 1); Stick.draw(q, who, p, z);
          const a = q.getImageData(0, 240, 300, 120).data; let low = 0; for (let y = 119; y > 0 && !low; y--) for (let i = 0; i < 300; i++) if (a[(y * 300 + i) * 4 + 3] > 120) { low = y; break; } up = Math.max(0, low / z - 22); }
        g.translate(0, -up * S); g.scale(x, 1); const o = Stick.draw(g, who, p, S); return [cv.toDataURL('image/webp', .92), [W / 2 + x * o.handR[0] * S * kid, fy + o.handR[1] * S * kid - up * S], x]; }, [spec.cast[c.who], k, S, W, H, fy, kid, !c.wet]);
      fs.writeFileSync(path.join(OUT, c.who, `${c.id}_${String(k + 1).padStart(4, '0')}.webp`), Buffer.from(d.split(',')[1], 'base64')); dir.push(fx); hand.push(h.map(v => Math.round(v * 10) / 10)); }
    hands[c.who][c.id] = { n, size: [W, H, fy], hand, dir, marks }; } }));
fs.writeFileSync(hf, JSON.stringify(hands)); await browser.close(); console.log(`drew the clips in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
