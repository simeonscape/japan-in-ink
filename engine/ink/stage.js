// Japan in Ink stage: painted sumi-e plates + brush characters, fast cuts, word-timed captions.
// Same API as the 3D stage: window.READY, EPISODE_DURATION, SHOTS, frame(t, quality) -> base64 JPEG.
(async () => {
const Q = new URLSearchParams(location.search); const SCALE = parseFloat(Q.get('scale') || '1');
const W = 1080, H = 1920, OW = Math.round(W * SCALE / 2) * 2, OH = Math.round(H * SCALE / 2) * 2;
await Promise.all(['100px Mincho', '100px Potta'].map(f => document.fonts.load(f).catch(() => null))); // measure text with the real fonts
const ep = await (await fetch(Q.get('ep') + '/episode.json')).json();
let words = null; try { const r = await fetch(Q.get('ep') + '/words.json'); words = r.ok ? await r.json() : null; } catch (e) { words = null; }
await document.fonts.load('100px Potta'); await document.fonts.load('100px Mincho');
const S = Sumi; const FPS = 30;
// "art": "film" + "film": "<folder in the episode>": every shot was filmed in the Blender town (blender/film/film.py: moving
// camera, walking crowds, the cast standing in the town); the stage only lays the words, titles, effects and paper over those
// frames. <folder>/frames.json = {"fps": 24, "shots": {"<shot index>": [frame numbers rendered]}}, frames <folder>/<i>/NNNN.jpg.
const FILM = ep.art === 'film' && ep.film ? await (await fetch(Q.get('ep') + '/' + ep.film + '/frames.json')).json() : null; const FILMC = {};
// "art": "higgsfield" paints the scenes with the AI plates in art/plates and the people with the cut-outs in art/sprites
// "art": "town" paints every scene with a backdrop rendered from the Blender town (art/town/<scene>.jpg, see blender/town/plates.py);
// the people stay brush-painted by figure.js
const TOWN = ep.art === 'town' && !Q.get('noart'); const ART = (ep.art === 'higgsfield' || TOWN) && !Q.get('noart'); const IMG = {}; const loadImg = (src) => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(null); im.src = src; });
let SPRITES = {}; const VIEWS = {}; if (TOWN) await Promise.all([...new Set(ep.shots.map(x => x.scene || 'field'))].map(async n => { IMG['plate:' + n] = await loadImg('../art/town/' + n + '.jpg');
  // a free view from blender/town/plates.py: named spots where people stand (foot u, v and a 1.6 m person's height, shares of the
  // plate) and a foreground layer (the parts of the town nearer than the cast), drawn over the people
  try { const r = await fetch('../art/town/' + n + '.json'); if (r.ok) { VIEWS[n] = await r.json(); IMG['fg:' + n] = await loadImg('../art/town/' + n + '_fg.png'); } } catch (e) {} }));
else if (ART) { try { for (const e of await (await fetch('../art/sprites/index.json')).json()) SPRITES[e.name] = e; } catch (e) { SPRITES = {}; }
  await Promise.all(Object.keys(SPRITES).map(async n => { IMG['spr:' + n] = await loadImg('../art/sprites/' + SPRITES[n].file); }));
  await Promise.all([...new Set(ep.shots.map(x => x.scene || 'field'))].map(async n => { IMG['plate:' + n] = await loadImg('../art/plates/' + (n === 'court' ? 'room' : n) + '.jpg'); })); }
const ease = k => 1 - Math.pow(1 - Math.min(1, Math.max(0, k)), 3), lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const hash = (str) => { let h = 2166136261; for (const ch of String(str)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };
const hex = (c, d) => { c = c || d; if (Array.isArray(c)) return c; const n = parseInt(c.replace('#', ''), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };

// ---------- word timing (same rules as the 3D stage) ----------
const tokenize = s => String(s || '').replace(/[“”]/g, '"').split(/\s+/).filter(Boolean);
if (!words) { words = []; let t = 0.05; for (const w of tokenize(ep.voiceover)) { const d = 0.11 + 0.034 * w.replace(/[^a-z0-9]/gi, '').length; words.push({ word: w, start: t, end: t + d }); t += d + (/[.!?]["”]?$/.test(w) ? 0.22 : /[,;:]$/.test(w) ? 0.08 : 0.01); } }
const DURATION = ep.duration || (words.length ? words[words.length - 1].end + 0.8 : 10); window.EPISODE_DURATION = DURATION;
let wi = 0; let shots = ep.shots.map((s, wn) => { const n = Math.max(1, tokenize(s.words).length); const start = words[Math.min(wi, words.length - 1)]?.start ?? 0; wi += n; return { ...s, start, wn }; });
shots.forEach((s, i) => { s.end = i + 1 < shots.length ? shots[i + 1].start : DURATION; }); shots[0].start = 0;
// pacing: no shot holds longer than ~1.2 s; long ones are split into new framings of the same moment
const MAX = ep.max_shot_seconds || 1.6, NEXT = { wide: 'medium', medium: 'close', close: 'medium', insert: 'medium', title: 'medium' };
for (let i = 0; i < shots.length; i++) { const s = shots[i], d = s.end - s.start; if (d <= MAX * 1.3) continue; const parts = Math.ceil(d / MAX), len = d / parts, out = [];
  for (let k = 0; k < parts; k++) { const c = { ...s, start: s.start + k * len, end: s.start + (k + 1) * len, part: k, fxStart: s.start };
    if (k > 0) { let sh = s.shot || 'medium'; for (let j = 0; j < k; j++) sh = NEXT[sh] || 'medium'; c.shot = sh; c.sfx = []; c.fx = []; if (sh === 'close' && !c.focus) c.focus = (s.cast || [])[k % Math.max(1, (s.cast || []).length)]?.id; } out.push(c); }
  shots.splice(i, 1, ...out); i += parts - 1; }
shots.forEach((s, i) => { s.i = i; s.wipe = i > 0 && !s.part && (shots[i - 1].scene || 'field') !== (s.scene || 'field'); });
window.SHOTS = shots.map(s => ({ n: s.n, start: s.start, end: s.end, scene: s.scene || 'field', wipe: s.wipe, sfx: s.part ? [] : (s.sfx || []), effects: s.part ? [] : (s.fx || []) }));

// ---------- canvases ----------
const out = document.getElementById('c'); out.width = OW; out.height = OH; const octx = out.getContext('2d');
const main = document.createElement('canvas'); main.width = W; main.height = H; const ctx = main.getContext('2d');
const PW = Math.round(W * 1.3), PH = Math.round(H * 1.3), GY = PH * 0.72;
const mk = (w = PW, h = PH) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const layer = mk(), lctx = layer.getContext('2d');

// ---------- scenes (painted once per name) ----------
const P = (x) => x * PW;
const B = (g, pts, close = true) => { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); if (close) g.closePath(); };
const ring = (cx, cy, rx, ry, a0 = 0, a1 = 6.283, n = 28) => Array.from({ length: n }, (_, k) => { const a = a0 + (a1 - a0) * k / (n - 1); return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]; });
const ST = (g, pts, w, o = {}) => S.stroke(g, pts, { width: w, ink: o.ink ?? 0.92, dry: o.dry ?? 0.35, bristles: o.b ?? Math.max(6, Math.min(22, Math.round(w * 1.3))), taper: o.taper || [0.12, 0.3] });
// farmhouse (minka): plastered walls, posts, lattice window, deep thatched hip roof with a smoke gable
function roofHouse(g, x, y, w, hgt, thatch) {
  const L = x - w / 2, R = x + w / 2, T = y - hgt;
  S.wash(g, [[L, y], [L, T], [R, T], [R, y]], { alpha: 0.16, blur: 1, layers: 1, mid: 0.95, color: [150, 120, 80] });
  [L, x - w * 0.18, x + w * 0.18, R].forEach((px, i) => ST(g, [[px, y + 2], [px, T + 6]], i === 0 || i === 3 ? 9 : 6));
  ST(g, [[L - 6, T + 10], [R + 6, T + 10]], 7); ST(g, [[L - 10, y], [R + 10, y]], 8, { dry: 0.6 });
  const wx = x + w * 0.24, wy = T + hgt * 0.3, ww = w * 0.16, wh = hgt * 0.32; S.wash(g, [[wx, wy], [wx + ww, wy], [wx + ww, wy + wh], [wx, wy + wh]], { alpha: 0.5, blur: 1, layers: 1, mid: 0.9 });
  for (let k = 1; k < 4; k++) { ST(g, [[wx + ww * k / 4, wy], [wx + ww * k / 4, wy + wh]], 2.5, { b: 3 }); } ST(g, [[wx, wy + wh / 2], [wx + ww, wy + wh / 2]], 2.5, { b: 3 });
  ST(g, [[x - w * 0.12, y], [x - w * 0.12, T + hgt * 0.35], [x + w * 0.06, T + hgt * 0.35], [x + w * 0.06, y]], 4, { b: 5 }); // doorway
  const oh = w * 0.16, rh = thatch ? hgt * 1.05 : hgt * 0.6, top = T - rh;
  const roofP = [[L - oh, T + 16], [x - w * 0.22, top + rh * 0.18], [x - w * 0.12, top], [x + w * 0.12, top], [x + w * 0.22, top + rh * 0.18], [R + oh, T + 16]];
  S.wash(g, [...roofP, [x, T + 4]], { alpha: thatch ? 0.95 : 1.3, blur: 2, layers: 2, mid: 0.85, color: thatch ? [96, 78, 50] : [34, 32, 30], fadeTo: T + 40 });
  if (thatch) { for (let k = 0; k < 26; k++) { const t = k / 25, xx = lerp(L - oh + 20, R + oh - 20, t), yy0 = lerp(top + rh * 0.12, top + rh * 0.06, Math.abs(t - 0.5) * 2); ST(g, [[xx + S.R(-4, 4), yy0 + S.R(0, 30)], [xx + (t - 0.5) * 30, T + 12]], 3, { ink: 0.5, dry: 0.6, b: 4 }); }
    ST(g, [[L - oh, T + 16], [R + oh, T + 16]], 12, { dry: 0.5 }); S.wash(g, [[x - w * 0.1, top + 4], [x, top - 46], [x + w * 0.1, top + 4]], { alpha: 1.2, blur: 1, layers: 1, mid: 0.9, color: [40, 34, 28] });
    ST(g, [[x - w * 0.14, top + 6], [x, top - 50], [x + w * 0.14, top + 6]], 8); }
  ST(g, roofP, 9, { dry: 0.4, taper: [0.05, 0.1] });
}
// castle keep: curved stone base, white plastered tiers, black upturned roofs with triangular gables, fish ornaments
function castle(g, x, y, s) {
  const bw = 330 * s, bh = 230 * s, bt = y - bh;
  const base = [[x - bw, y], ...Array.from({ length: 10 }, (_, k) => { const t = k / 9; return [x - bw + Math.pow(t, 3) * 50 * s + t * 60 * s, y - t * bh]; }), ...Array.from({ length: 10 }, (_, k) => { const t = 1 - k / 9; return [x + bw - Math.pow(t, 3) * 50 * s - t * 60 * s, y - t * bh]; }), [x + bw, y]];
  S.wash(g, base, { alpha: 0.32, blur: 1, layers: 1, mid: 0.9, color: [70, 66, 60] }); ST(g, [[x - bw * 0.72, bt], [x + bw * 0.72, bt]], 6 * s);
  for (let r = 0; r < 6; r++) for (let c = 0; c < 9; c++) { const yy = y - (r + 0.5) * bh / 6, xx = x - bw * 0.85 + c * bw * 0.21 + (r % 2) * bw * 0.1 + r * 6 * s; ST(g, [[xx, yy], [xx + bw * 0.13, yy + S.R(-3, 3)]], 2.5 * s, { ink: 0.45, b: 3, dry: 0.6 }); }
  ST(g, base.slice(0, 11), 8 * s); ST(g, base.slice(11), 8 * s);
  let yb = bt; [[250, 150], [190, 130], [140, 120], [95, 110]].forEach(([hw, hh], i) => {
    hw *= s; hh *= s; const wt = yb - hh * 0.62;
    S.wash(g, [[x - hw * 0.72, yb], [x - hw * 0.72, wt], [x + hw * 0.72, wt], [x + hw * 0.72, yb]], { alpha: 0.12, blur: 1, layers: 1, mid: 0.95, color: [120, 110, 90] });
    for (let k = -2; k <= 2; k++) S.wash(g, [[x + k * hw * 0.26 - 9 * s, wt + hh * 0.2], [x + k * hw * 0.26 + 9 * s, wt + hh * 0.2], [x + k * hw * 0.26 + 9 * s, wt + hh * 0.42], [x + k * hw * 0.26 - 9 * s, wt + hh * 0.42]], { alpha: 1.3, blur: 0, layers: 1, mid: 0.95 });
    ST(g, [[x - hw * 0.72, yb], [x - hw * 0.72, wt]], 5 * s); ST(g, [[x + hw * 0.72, yb], [x + hw * 0.72, wt]], 5 * s);
    const eave = [[x - hw * 1.18, wt + hh * 0.02], [x - hw * 1.02, wt - hh * 0.1], [x - hw * 0.6, wt - hh * 0.36], [x + hw * 0.6, wt - hh * 0.36], [x + hw * 1.02, wt - hh * 0.1], [x + hw * 1.18, wt + hh * 0.02]];
    S.wash(g, [...eave, [x + hw * 0.8, wt + hh * 0.06], [x - hw * 0.8, wt + hh * 0.06]], { alpha: 1.6, blur: 1, layers: 2, mid: 0.95, color: [26, 26, 28] });
    ST(g, eave, 7 * s, { taper: [0.02, 0.05] });
    if (i % 2 === 0) { const gx = x + (i ? -hw * 0.25 : hw * 0.3); S.wash(g, [[gx - hw * 0.28, wt - hh * 0.3], [gx, wt - hh * 0.62], [gx + hw * 0.28, wt - hh * 0.3]], { alpha: 1.5, blur: 1, layers: 1, mid: 0.95, color: [26, 26, 28] }); S.wash(g, [[gx - hw * 0.17, wt - hh * 0.33], [gx, wt - hh * 0.52], [gx + hw * 0.17, wt - hh * 0.33]], { alpha: 0.2, blur: 0, layers: 1, color: [230, 224, 210] }); }
    yb = wt - hh * 0.36; });
  [-1, 1].forEach(d => ST(g, [[x + d * 50 * s, yb], [x + d * 66 * s, yb - 30 * s], [x + d * 56 * s, yb - 46 * s]], 9 * s, { b: 8 }));
}
// war banners (nobori): L-shaped pole, hanging cloth with a white crest
function nobori(g, x, y, h, col, crest) {
  ST(g, [[x, y], [x, y - h]], 7, { b: 7 }); ST(g, [[x - 4, y - h + 6], [x + 92, y - h + 6]], 6, { b: 6 });
  const wv = S.R(-8, 8); const cloth = [[x + 4, y - h + 8], [x + 92, y - h + 8], [x + 92 + wv, y - h * 0.55], [x + 88 - wv, y - h * 0.2], [x + 4, y - h * 0.2]];
  S.wash(g, cloth, { alpha: 1.5, blur: 1, layers: 2, mid: 0.95, color: col });
  const cx = x + 48, cy = y - h + 80; g.fillStyle = 'rgba(240,234,220,.95)'; g.beginPath(); g.arc(cx, cy, 26, 0, 6.283); g.fill();
  if (crest === 0) { [0, 2.09, 4.19].forEach(a => { g.fillStyle = 'rgba(30,28,26,.95)'; g.beginPath(); g.arc(cx + Math.cos(a) * 11, cy + Math.sin(a) * 11, 7, 0, 6.283); g.fill(); }); }
  else if (crest === 1) ST(g, ring(cx, cy, 14, 14, 0, 6.283, 20), 5, { b: 5 }); else { ST(g, [[cx - 14, cy], [cx + 14, cy]], 5, { b: 5 }); ST(g, [[cx, cy - 14], [cx, cy + 14]], 5, { b: 5 }); }
  for (let k = 0; k < 4; k++) ST(g, [[x + 4, y - h + 40 + k * h * 0.15], [x + 10, y - h + 40 + k * h * 0.15]], 4, { b: 4 });
}
// seated Great Buddha: mandorla, lotus throne, crossed legs, robe folds, hands in lap, curls, long ears, calm closed eyes
function greatBuddha(g, bx, by, s, built = 1) {
  const bronze = [58, 54, 48];
  S.wash(g, [...ring(bx, by - 420 * s, 330 * s, 440 * s, Math.PI * 0.95, Math.PI * 2.05, 30), [bx, by - 900 * s]], { alpha: 0.18, blur: 6, layers: 2, mid: 0.6, color: [140, 120, 80] });
  ST(g, ring(bx, by - 420 * s, 330 * s, 440 * s, Math.PI * 0.95, Math.PI * 2.05, 30), 6 * s, { ink: 0.35, dry: 0.6 });
  // lotus throne
  S.wash(g, ring(bx, by - 10 * s, 330 * s, 60 * s, 0, 6.283, 30), { alpha: 0.6, blur: 2, layers: 2, mid: 0.6, color: bronze });
  for (let k = -4; k <= 4; k++) ST(g, [...ring(bx + k * 72 * s, by - 40 * s, 40 * s, 46 * s, Math.PI * 0.95, Math.PI * 2.05, 10)], 5 * s, { ink: 0.7, b: 6 });
  // legs and body
  S.wash(g, [[bx - 300 * s, by - 60 * s], [bx - 290 * s, by - 150 * s], [bx - 170 * s, by - 190 * s], [bx + 170 * s, by - 190 * s], [bx + 290 * s, by - 150 * s], [bx + 300 * s, by - 60 * s]], { alpha: 1.0, blur: 2, layers: 2, mid: 0.8, color: bronze });
  S.wash(g, [[bx - 220 * s, by - 160 * s], [bx - 225 * s, by - 380 * s], [bx - 190 * s, by - 470 * s], [bx - 80 * s, by - 520 * s], [bx + 80 * s, by - 520 * s], [bx + 190 * s, by - 470 * s], [bx + 225 * s, by - 380 * s], [bx + 220 * s, by - 160 * s]], { alpha: 0.95, blur: 2, layers: 2, mid: 0.8, color: bronze });
  for (let k = 0; k < 5; k++) ST(g, [[bx - 160 * s + k * 18 * s, by - 470 * s + k * 8 * s], [bx - 60 * s + k * 30 * s, by - 300 * s], [bx + 120 * s - k * 6 * s, by - 170 * s]], 4 * s, { ink: 0.5, dry: 0.6, b: 5 });
  ST(g, [[bx - 290 * s, by - 150 * s], [bx, by - 120 * s], [bx + 290 * s, by - 150 * s]], 7 * s, { ink: 0.8 });
  S.wash(g, ring(bx, by - 205 * s, 95 * s, 38 * s), { alpha: 1.1, blur: 1, layers: 1, mid: 0.9, color: [40, 38, 34] }); // hands in lap
  ST(g, [[bx - 225 * s, by - 380 * s], [bx - 210 * s, by - 250 * s], [bx - 95 * s, by - 205 * s]], 8 * s); ST(g, [[bx + 225 * s, by - 380 * s], [bx + 210 * s, by - 250 * s], [bx + 95 * s, by - 205 * s]], 8 * s);
  ST(g, [[bx - 190 * s, by - 470 * s], [bx - 225 * s, by - 380 * s], [bx - 220 * s, by - 160 * s]], 9 * s); ST(g, [[bx + 190 * s, by - 470 * s], [bx + 225 * s, by - 380 * s], [bx + 220 * s, by - 160 * s]], 9 * s);
  // head
  const hy = by - 640 * s; S.wash(g, ring(bx, hy, 105 * s, 128 * s), { alpha: 0.9, blur: 1.5, layers: 2, mid: 0.7, color: [70, 64, 56] });
  S.wash(g, [[bx - 38 * s, hy + 110 * s], [bx + 38 * s, hy + 110 * s], [bx + 50 * s, hy + 150 * s], [bx - 50 * s, hy + 150 * s]], { alpha: 0.9, blur: 1, layers: 1, mid: 0.9, color: bronze });
  for (let r = 0; r < 4; r++) for (let c = -4; c <= 4; c++) { const px = bx + c * 22 * s + (r % 2) * 11 * s, py = hy - 100 * s + r * 20 * s - Math.abs(c) * 2 * s; if (Math.hypot((px - bx) / 105, (py - hy) / 128) < s * 1.0) { g.fillStyle = 'rgba(28,26,24,.85)'; g.beginPath(); g.arc(px, py, 7 * s, 0, 6.283); g.fill(); } }
  S.wash(g, ring(bx, hy - 140 * s, 52 * s, 36 * s), { alpha: 1.2, blur: 1, layers: 1, mid: 0.9, color: [40, 36, 32] });
  [-1, 1].forEach(d => { ST(g, [[bx + d * 100 * s, hy - 20 * s], [bx + d * 122 * s, hy + 40 * s], [bx + d * 108 * s, hy + 110 * s]], 10 * s); ST(g, [[bx + d * 62 * s, hy - 2 * s], [bx + d * 40 * s, hy + 8 * s], [bx + d * 16 * s, hy - 2 * s]], 6 * s, { b: 6, dry: 0.2 }); });
  ST(g, [[bx, hy + 6 * s], [bx - 6 * s, hy + 44 * s], [bx + 8 * s, hy + 50 * s]], 5 * s, { b: 5 }); ST(g, [[bx - 20 * s, hy + 74 * s], [bx, hy + 80 * s], [bx + 20 * s, hy + 74 * s]], 5 * s, { b: 5 });
  g.fillStyle = 'rgba(30,28,26,.9)'; g.beginPath(); g.arc(bx, hy - 36 * s, 6 * s, 0, 6.283); g.fill();
  ST(g, ring(bx, hy, 105 * s, 128 * s, -1.2, 4.6, 30), 9 * s, { dry: 0.45 });
  if (built < 1) { for (let i = -3; i <= 3; i++) ST(g, [[bx + i * 110 * s, by + 20], [bx + i * 104 * s, by - 820 * s + Math.abs(i) * 80 * s]], 6, { ink: 0.5, dry: 0.6, b: 6 });
    for (let j = 1; j <= 8; j++) ST(g, [[bx - 360 * s, by - j * 100 * s], [bx + 360 * s, by - j * 100 * s + S.R(-6, 6)]], 5, { ink: 0.45, dry: 0.65, b: 6 }); }
}
function groundLine(g, w, y, n = 50) { S.stroke(g, [[-20, y], [w * 0.3, y - 6], [w * 0.7, y + 6], [w + 20, y - 2]], { width: 22, ink: 0.8, dry: 0.7, bristles: 30, taper: [0.05, 0.1] });
  for (let k = 0; k < n; k++) { const x = S.R(0, w), yy = y + S.R(-6, 30); S.stroke(g, [[x, yy], [x + S.R(-14, 14), yy - S.R(16, 44)]], { width: 4, ink: 0.7, dry: 0.4, bristles: 5, taper: [0.1, 0.9] }); } }
function torii(g, x, y, s) { const red = [178, 46, 32];
  [[-150, 0], [150, 0]].forEach(([dx]) => S.wash(g, [[x + dx * s - 16 * s, y], [x + dx * s - 13 * s, y - 420 * s], [x + dx * s + 13 * s, y - 420 * s], [x + dx * s + 16 * s, y]], { alpha: 1.4, color: red, blur: 1, layers: 2, mid: 0.9 }));
  S.wash(g, [[x - 220 * s, y - 430 * s], [x - 230 * s, y - 470 * s], [x + 230 * s, y - 470 * s], [x + 220 * s, y - 430 * s]], { alpha: 1.5, color: [30, 26, 24], blur: 1, layers: 2, mid: 0.9 });
  S.wash(g, [[x - 190 * s, y - 360 * s], [x - 190 * s, y - 385 * s], [x + 190 * s, y - 385 * s], [x + 190 * s, y - 360 * s]], { alpha: 1.4, color: red, blur: 1, layers: 2, mid: 0.9 }); }
function buddhaScaffold(g, bx, by, s, built = 1) { greatBuddha(g, bx, by, s * 0.82, built); }
const SCENES = {
  valley(g) { S.sun(g, P(0.28), PH * 0.22, 120); S.mountains(g, PW, { y: PH * 0.42, amp: 300, freq: 0.0028, phase: 3, alpha: 0.28, blur: 9, fade: PH * 0.56, sharp: 1.6 }); S.mist(g, PW, PH * 0.46, 140, 0.85);
    S.mountains(g, PW, { y: PH * 0.56, amp: 160, freq: 0.0036, phase: 11, alpha: 0.7, blur: 3, fade: PH * 0.66, sharp: 1.3 }); S.mist(g, PW, PH * 0.62, 120, 0.9);
    for (let i = 0; i < 7; i++) { const x = PW * 0.25 + i * 110 + S.R(-20, 20), y = PH * 0.66 + S.R(-10, 10); S.wash(g, [[x - 50, y], [x - 20, y - 34], [x + 20, y - 34], [x + 50, y]], { alpha: 0.8, blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, [[x - 56, y + 2], [x, y - 8], [x + 56, y + 2]], { width: 6, ink: 0.9, bristles: 8, dry: 0.3 }); }
    S.bamboo(g, 90, PH * 0.95, 1400, 1, 0.02); S.bamboo(g, PW - 110, PH * 0.95, 1300, 0.9, -0.02, { ink: 0.55 }); groundLine(g, PW, GY + 140, 20); },
  field(g) { S.mountains(g, PW, { y: PH * 0.42, amp: 220, freq: 0.003, phase: 5, alpha: 0.24, blur: 9, fade: PH * 0.56, sharp: 1.6 }); S.mist(g, PW, PH * 0.5, 160, 0.9);
    for (let k = 0; k < 9; k++) { const y = PH * 0.58 + k * k * 4.2; S.stroke(g, [[-20, y], [PW + 20, y + S.R(-4, 4)]], { width: 3 + k * 0.6, ink: 0.35, dry: 0.7, bristles: 8 }); }
    for (let k = 0; k < 60; k++) { const x = S.R(0, PW), y = PH * 0.6 + S.R(0, PH * 0.11); S.stroke(g, [[x, y], [x + S.R(-6, 6), y - S.R(10, 26)]], { width: 3, ink: 0.55, bristles: 4, taper: [0.1, 0.9] }); }
    groundLine(g, PW, GY); S.bamboo(g, PW * 0.92, GY + 20, 1200, 0.8, -0.02, { ink: 0.45 }); },
  village(g) { S.mountains(g, PW, { y: PH * 0.4, amp: 220, freq: 0.003, phase: 8, alpha: 0.22, blur: 9, fade: PH * 0.55, sharp: 1.6 }); S.mist(g, PW, PH * 0.5, 160, 0.9);
    roofHouse(g, P(0.18), GY - 30, 300, 200, true); roofHouse(g, P(0.82), GY - 40, 320, 210, true); roofHouse(g, P(0.5), GY - 190, 220, 140, true); crowd(g, PW / 2, GY - 150, 0.36, 9, 2600); S.mist(g, PW, GY - 140, 60, 0.5); groundLine(g, PW, GY); },
  castle(g) { S.sun(g, P(0.72), PH * 0.2, 110); S.mountains(g, PW, { y: PH * 0.5, amp: 180, freq: 0.003, phase: 2, alpha: 0.22, blur: 9, fade: PH * 0.6, sharp: 1.6 });
    castle(g, P(0.5), PH * 0.58, 1.1); S.mist(g, PW, PH * 0.6, 120, 0.95); groundLine(g, PW, GY); S.bamboo(g, 70, GY + 30, 1300, 0.9, 0.02, { ink: 0.5 }); },
  temple(g) { S.sun(g, P(0.26), PH * 0.2, 110); S.mountains(g, PW, { y: PH * 0.42, amp: 240, freq: 0.0028, phase: 3, alpha: 0.24, blur: 9, fade: PH * 0.56, sharp: 1.6 }); S.mist(g, PW, PH * 0.46, 120, 0.85);
    buddhaScaffold(g, P(0.6), PH * 0.62, 1.15, ep.temple_built ?? 0.5); S.mist(g, PW, PH * 0.63, 90, 0.9); groundLine(g, PW, GY); },
  court(g) { // interior: shoji screens + tatami
    S.wash(g, [[0, 0], [PW, 0], [PW, GY], [0, GY]], { alpha: 0.12, blur: 2, layers: 1, mid: 0.9, color: [120, 96, 60] });
    for (let k = 0; k < 8; k++) S.stroke(g, [[(k + 0.5) * PW / 8, PH * 0.25], [(k + 0.5) * PW / 8, GY]], { width: k % 2 ? 6 : 14, ink: 0.85, bristles: 10, dry: 0.35 });
    for (let j = 0; j <= 6; j++) S.stroke(g, [[0, PH * 0.25 + j * (GY - PH * 0.25) / 6], [PW, PH * 0.25 + j * (GY - PH * 0.25) / 6]], { width: 4, ink: 0.55, bristles: 6, dry: 0.4 });
    S.stroke(g, [[-20, PH * 0.25], [PW + 20, PH * 0.25]], { width: 26, ink: 0.95, bristles: 26, dry: 0.4 });
    // hanging scroll with an ink circle
    const sx = P(0.5); S.wash(g, [[sx - 90, PH * 0.3], [sx + 90, PH * 0.3], [sx + 90, PH * 0.52], [sx - 90, PH * 0.52]], { alpha: 0.2, blur: 1, layers: 1, mid: 0.9, color: [160, 130, 80] });
    S.stroke(g, Array.from({ length: 30 }, (_, k) => { const a = 2 + (k / 29) * 5.6; return [sx + Math.cos(a) * 50, PH * 0.41 + Math.sin(a) * 50]; }), { width: 14, ink: 0.95, bristles: 14, dry: 0.5 });
    S.wash(g, [[0, GY], [PW, GY], [PW, PH], [0, PH]], { alpha: 0.35, color: [150, 128, 70], blur: 1, layers: 1, mid: 0.6 });
    for (let k = -6; k <= 6; k++) S.stroke(g, [[PW / 2 + k * 60, GY], [PW / 2 + k * 260, PH]], { width: 4, ink: 0.4, bristles: 5, dry: 0.5 });
    S.stroke(g, [[-20, GY], [PW + 20, GY]], { width: 12, ink: 0.9, bristles: 14, dry: 0.4 }); },
  road(g) { S.mountains(g, PW, { y: PH * 0.42, amp: 260, freq: 0.0025, phase: 13, alpha: 0.26, blur: 9, fade: PH * 0.56, sharp: 1.6 }); S.mist(g, PW, PH * 0.5, 150, 0.9);
    S.wash(g, [[P(0.47), PH * 0.56], [P(0.53), PH * 0.56], [P(0.9), PH], [P(0.1), PH]], { alpha: 0.18, color: [120, 100, 70], blur: 3, layers: 1, mid: 0.8 });
    torii(g, P(0.5), PH * 0.62, 0.9); S.mist(g, PW, PH * 0.6, 60, 0.4); S.bamboo(g, 80, GY + 40, 1500, 1, 0.02); S.bamboo(g, PW - 80, GY + 40, 1400, 0.9, -0.02, { ink: 0.6 }); groundLine(g, PW, GY, 30); },
  sea(g) { S.sun(g, P(0.68), PH * 0.24, 120); for (let k = 0; k < 3; k++) S.wash(g, [[P(0.1 + k * 0.3), PH * 0.56], [P(0.16 + k * 0.3), PH * 0.5], [P(0.24 + k * 0.3), PH * 0.56]], { alpha: 0.3, blur: 5, layers: 2 });
    S.mist(g, PW, PH * 0.56, 60, 0.6);
    for (let r = 0; r < 14; r++) { const y = PH * 0.58 + r * r * 3.4; for (let k = 0; k < 6 + r; k++) { const x = S.R(-40, PW), l = S.R(40, 120) + r * 8; S.stroke(g, [[x, y], [x + l * 0.5, y - 8 - r], [x + l, y]], { width: 3 + r * 0.5, ink: 0.4 + r * 0.03, bristles: 6, dry: 0.5 }); } }
    groundLine(g, PW, GY + 60, 0); },
  night(g) { const gr = g.createLinearGradient(0, 0, 0, PH); gr.addColorStop(0, 'rgba(18,18,22,0.92)'); gr.addColorStop(0.6, 'rgba(40,40,46,0.6)'); gr.addColorStop(1, 'rgba(60,58,56,0.3)'); g.fillStyle = gr; g.fillRect(0, 0, PW, PH);
    g.save(); g.filter = 'blur(6px)'; g.fillStyle = 'rgba(240,234,220,0.95)'; g.beginPath(); g.arc(P(0.7), PH * 0.2, 90, 0, 6.283); g.fill(); g.restore();
    S.mountains(g, PW, { y: PH * 0.5, amp: 200, freq: 0.003, phase: 21, alpha: 0.85, blur: 3, fade: PH * 0.75, sharp: 1.4 }); groundLine(g, PW, GY); },
  snow(g) { S.mountains(g, PW, { y: PH * 0.46, amp: 300, freq: 0.0026, phase: 6, alpha: 0.14, blur: 6, fade: PH * 0.5, sharp: 2 });
    S.mountains(g, PW, { y: PH * 0.58, amp: 140, freq: 0.0034, phase: 15, alpha: 0.32, blur: 4, fade: PH * 0.62, sharp: 1.5 });
    const tx = P(0.82); S.stroke(g, [[tx, GY + 20], [tx - 20, GY - 300], [tx + 30, GY - 600]], { width: 26, ink: 0.9, dry: 0.6, bristles: 26, taper: [0.02, 0.7] });
    for (let k = 0; k < 6; k++) { const y = GY - 200 - k * 70; S.stroke(g, [[tx - 10, y], [tx - 120 - S.R(0, 80), y - S.R(30, 90)]], { width: 9, ink: 0.85, dry: 0.6, bristles: 10, taper: [0.05, 0.9] }); }
    groundLine(g, PW, GY, 10); },
  battlefield(g) { S.mountains(g, PW, { y: PH * 0.44, amp: 240, freq: 0.0026, phase: 9, alpha: 0.24, blur: 9, fade: PH * 0.58, sharp: 1.6 }); S.mist(g, PW, PH * 0.5, 150, 0.9);
    for (let k = 0; k < 9; k++) nobori(g, P(0.06 + k * 0.105) + S.R(-20, 20), GY - 60 + S.R(-20, 20), S.R(420, 560), k % 3 ? [32, 30, 30] : [176, 44, 32], k % 3);
    S.mist(g, PW, GY - 120, 110, 0.65); groundLine(g, PW, GY); },
  market(g) { S.mountains(g, PW, { y: PH * 0.38, amp: 200, freq: 0.003, phase: 17, alpha: 0.2, blur: 9, fade: PH * 0.5, sharp: 1.6 }); S.mist(g, PW, PH * 0.48, 150, 0.9); crowd(g, PW / 2, GY - 150, 0.55, 24, 2400);
    [[0.2, 0.72], [0.8, 0.74], [0.5, 0.6]].forEach(([fx], i) => { roofHouse(g, P(fx), GY - (i === 2 ? 170 : 20), i === 2 ? 240 : 340, i === 2 ? 150 : 230, false);
      const x = P(fx), y = GY - (i === 2 ? 170 : 20) - (i === 2 ? 150 : 230); for (let k = -1; k <= 1; k += 2) { const lx = x + k * 120; S.stroke(g, [[lx, y + 10], [lx, y + 50]], { width: 3, ink: 0.9, bristles: 3 }); S.wash(g, Array.from({ length: 16 }, (_, j) => { const a = j / 16 * 6.283; return [lx + Math.cos(a) * 26, y + 90 + Math.sin(a) * 38]; }), { alpha: 1.3, color: [190, 56, 36], blur: 1, layers: 1, mid: 0.9 }); } });
    groundLine(g, PW, GY); },
};
// where each plate's ground line is painted (people and props stand on it); valley and sea paint theirs lower
const GROUND = { valley: GY + 140, sea: GY + 60 }; const groundY = (scene) => (ART && IMG['plate:' + scene]) ? GY : (GROUND[scene] ?? GY);
const standY = (scene) => Q.get('oldground') ? GY : groundY(scene); // ?oldground=1 reproduces the pre-2026-12-05 bug (people floated in valley and sea) so the tester can be checked against it window.GROUND_OF = (scene) => groundY(scene);
const SCENE_FALLBACK = { shrine: 'road', room: 'court', bamboo: 'road' };
const plates = {}; function plate(name) { const im = ART && IMG['plate:' + name];
  if (im && TOWN) return im;
  if (im) { if (plates[name]) return plates[name]; const c = mk(), g = c.getContext('2d'); g.drawImage(im, 0, 0, PW, PH); plates[name] = c; return c; }
  if (!SCENES[name]) name = SCENE_FALLBACK[name] || 'field'; if (plates[name]) return plates[name]; const c = mk(), g = c.getContext('2d'); S.setSeed(hash(name + (ep.title || '')) % 100000 + 1); S.paper(g, PW, PH); SCENES[name](g); plates[name] = c; return c; }

// ---------- cast ----------
const TYPES = {
  farmer: { hat: 'kasa', robe: '#2c4670', obi: '#b4302a' }, samurai: { hat: 'topknot', robe: '#3a3a3a', obi: '#b4302a', daisho: true },
  lord: { hat: 'eboshi', robe: '#7a2420', obi: '#2a2a2a', long: true, fan: true, daisho: true }, monk: { hat: 'monk', robe: '#4a4a4a', obi: '#b4302a', long: true },
  merchant: { hat: 'topknot', robe: '#6e5232', obi: '#2a2a2a' }, woman: { hat: 'bun', robe: '#8a3a52', obi: '#e0b44a', long: true },
  soldier: { hat: 'jingasa', robe: '#2e2e2e', obi: '#b4302a', spear: true }, ninja: { hat: 'hood', robe: '#1c1c1c', obi: '#1c1c1c' },
  child: { hat: 'topknot', robe: '#4f7a68', obi: '#b4302a', scale: 0.7 }, scribe: { hat: 'monk', robe: '#242424', obi: '#b4302a', long: true, brush: true },
  foreigner: { hat: 'none', robe: '#2a3a5a', obi: '#d8c070' },
};
const CAST = {}; for (const [id, c] of Object.entries(ep.cast || {})) { const base = TYPES[c.type] || TYPES.farmer; CAST[id] = { ...base, ...c, robe: hex(c.robe, base.robe), obi: hex(c.obi, base.obi) }; }
const POSES = { // facing right: arms [L upper, L lower, R upper, R lower], legs; degrees, 90 = straight down
  stand: { arms: [115, 95, 65, 85], legs: [100, 92, 80, 88] }, point: { arms: [120, 100, -5, -10] }, shock: { arms: [-145, -112, -35, -68], legs: [110, 100, 70, 80] },
  think: { arms: [115, 95, 40, -130] }, laugh: { arms: [160, 120, 20, 60] }, give: { arms: [130, 105, -15, -5] }, hold: { arms: [150, 115, -40, -60] },
  shrug: { arms: [160, -150, 20, -30] }, angry: { arms: [115, 95, -60, -100] }, cheer: { arms: [-140, -108, -40, -72] }, bow: { arms: [100, 90, 80, 90], lean: 38 },
  wave: { arms: [115, 95, -50, -95] }, scared: { arms: [150, -160, 30, -20], legs: [110, 100, 70, 80] }, sneak: { arms: [160, 130, 30, 10], lean: 20 },
  walk: { arms: [100, 90, 80, 90], cycle: 1 }, kneel: { arms: [115, 95, 65, 85], lean: 10 }, run: { arms: [130, 60, 40, -30], cycle: 2, lean: 16 },
};
const FACES = { neutral: {}, worried: { brow: 'worried', mouth: 'o' }, sly: { brow: 'sly', mouth: 'smirk' }, shock: { brow: 'worried', mouth: 'o' }, happy: { mouth: 'smile' },
  angry: { brow: 'angry', mouth: 'grit' }, proud: { brow: 'sly', mouth: 'smile' }, bored: { mouth: 'flat' }, sad: { brow: 'worried', mouth: 'flat' } };
const mirror = a => 180 - a;
// Characters are painted once per (pose, face, boil drawing, walk phase) into a small sprite and reused:
// rasterising thousands of bristle stamps every frame was 90% of the render time.
let PEOPLE = []; const SPR = new Map(), SW = 760, SH = 1000, SFX = SW / 2, SFY = SH - 60;
// which cut-out to use for a cast type, pose and held object; 'k' converts sheet pixels to world pixels,
// 'dir' is the way the drawing faces (0 = to the viewer, never flipped)
const SPRITE_FOR = (type, c, close) => {
  const p = c.pose || 'stand', h = c.holds;
  if (type === 'farmer') { if (close && ['worried', 'sad', 'shock', 'scared'].includes(c.face)) return 'farmer_face_worried'; if (close && c.face === 'angry') return 'farmer_face_angry'; if (close && ['happy', 'proud', 'sly'].includes(c.face)) return 'farmer_face_laugh';
    if (['shock', 'scared', 'angry', 'wave'].includes(p)) return 'farmer_shock'; if (['cheer', 'laugh'].includes(p)) return 'farmer_cheer'; if (h === 'yoke' || h === 'bucket') return 'farmer_carry'; return 'farmer'; }
  if (type === 'samurai') { if (h === 'torch') return 'samurai_torch'; if (p === 'walk') return 'samurai_walk'; if (p === 'run' || p === 'sneak') return 'samurai_run';
    if (['point', 'give', 'wave', 'angry'].includes(p)) return 'samurai_point'; if (p === 'bow') return 'samurai_bow'; if (p === 'kneel' || p === 'think') return 'samurai_kneel'; return 'samurai'; }
  return type; };
const SPRITE_FIT = { samurai_walk: [1.6, 1], samurai_run: [1.6, -1], samurai_point: [1.6, 1], farmer_shock: [1.6, 0], samurai_bow: [1.6, 1], samurai_torch: [1.6, 0],
  farmer_carry: [1.5, 0], samurai_kneel: [1.3, 0], farmer_cheer: [1.5, 0], farmer_face_worried: [0, 0], farmer_face_angry: [0, 0], farmer_face_laugh: [0, 0] };
function drawSpritePerson(c, t, shot, def) {
  const type = def.type || c.type || ep.cast?.[c.id]?.type || 'farmer', close = shot.shot === 'close' && (shot.focus === c.id);
  let name = SPRITE_FOR(type, c, close); if (!IMG['spr:' + name]) name = type; const im = IMG['spr:' + name]; if (!im) return null;
  const pose = POSES[c.pose] || POSES.stand, lt = t - shot.start, seed = hash(c.id) % 7, sc = (c.scale || def.scale || 1) * 1.15;
  let x = P(c.x ?? 0.5); if (pose.cycle) x += (c.facing === 'left' ? -1 : 1) * lt * (pose.cycle > 1 ? 260 : 110);
  const [k0, dir] = SPRITE_FIT[name] || [0.98, 0], fy = standY(shot.scene) + 5 + (c.y || 0) * PH;
  let w, h; if (k0 === 0) { h = 440 * sc; w = h * im.width / im.height; } else { h = im.height * k0 * sc; w = im.width * k0 * sc; }
  const flip = dir !== 0 && ((c.facing === 'left') !== (dir < 0));
  const bob = pose.cycle ? Math.abs(Math.sin(t * (pose.cycle > 1 ? 14 : 8))) * 10 : Math.sin(t * 2.2 + seed) * 2, sway = pose.cycle ? Math.sin(t * (pose.cycle > 1 ? 14 : 8)) * 0.025 : Math.sin(t * 1.6 + seed) * 0.008;
  PEOPLE.push({ img: im, x, y: fy - bob, w, h, flip, sway, shadow: k0 !== 0 });
  const headY = k0 === 0 ? fy - h * 0.62 : fy - h * (name === 'samurai_torch' ? 0.6 : name === 'samurai_kneel' ? 0.8 : 0.86), top = fy - h;
  const held = name === 'samurai_torch' ? [x - w * 0.36 * (flip ? -1 : 1), fy - h * 0.7] : null;
  ENT.push({ kind: 'person', holds: held ? 'torch' : null, hand: held, sc, id: c.id, type, x, footY: fy, top, headY, w: Math.min(w, 260 * sc), pose: c.pose || 'stand', facing: c.facing || 'right', moving: !!pose.cycle, sprite: name });
  return { x, y: headY, hand: held };
}
const spotOf = (shot, name) => name && VIEWS[shot.scene]?.spots?.[name] || null;
function drawPerson(g, c, t, shot, ph) {
  const def = CAST[c.id] || { ...TYPES[c.type || 'farmer'], robe: hex(null, (TYPES[c.type || 'farmer']).robe), obi: hex(null, '#b4302a') };
  if (ART && !TOWN) { const r = drawSpritePerson(c, t, shot, { ...def, type: ep.cast?.[c.id]?.type || c.type }); if (r) return r; }
  const pose = POSES[c.pose] || POSES.stand; let arms = [...(pose.arms || POSES.stand.arms)], legs = [...(pose.legs || POSES.stand.legs)];
  const lt = t - shot.start, seed = hash(c.id) % 7; let x = P(c.x ?? 0.5); let cyc = 0;
  const sp = spotOf(shot, c.at || c.id), kS = sp ? sp.h * PH / 540 * (c.zoom || 1) : 1; if (sp) x = sp.u * PW + (c.dx || 0) * PW;
  if (pose.cycle) { const sp = pose.cycle * 7; cyc = Math.floor(((t * sp) / (2 * Math.PI)) * 8) % 8; const a = Math.sin(cyc / 8 * 2 * Math.PI) * (pose.cycle > 1 ? 32 : 20);
    legs = [90 + a, 95 + a * 0.4, 90 - a, 95 - a * 0.4]; if (pose.cycle > 1) { arms[0] += a; arms[2] -= a; } x += (c.facing === 'left' ? -1 : 1) * lt * (pose.cycle > 1 ? 260 : 110) * kS * (c.pace ?? 1); }
  // idle life comes only from a slow, smooth breathing bob and sway at blit time. The old version re-drew the figure on twos
  // with a different seed and arm angle (+5, -4 degrees) each time, which read as twitching hands; ?boil=1 brings it back
  if (Q.get('boil')) { const wob = ph === 1 ? 5 : ph === 2 ? -4 : 0; arms[2] += wob; arms[0] -= wob * 0.6; } else ph = 0;
  if (c.facing === 'left') { arms = [mirror(arms[2]), mirror(arms[3]), mirror(arms[0]), mirror(arms[1])]; legs = [mirror(legs[2]), mirror(legs[3]), mirror(legs[0]), mirror(legs[1])]; }
  const face = FACES[c.face] || {}; const sc = (c.scale || def.scale || 1) * 1.15 * kS;
  // sprites are painted at the resolution the camera will show them (close shots zoom in up to ~3x), so they stay sharp
  const RS = shot.shot === 'close' || shot.shot === 'insert' ? 3 : shot.shot === 'medium' ? 2 : 1.25;
  const key = [c.id, c.pose, c.face, c.facing, c.holds, sc, ph, cyc, RS, kS].join('|'); const KS = Math.max(1, kS);
  let spr = SPR.get(key);
  if (!spr) { spr = document.createElement('canvas'); spr.width = Math.round(SW * RS * KS); spr.height = Math.round(SH * RS * KS); spr.k = KS; const sg = spr.getContext('2d');
    const o = { robe: def.robe, obi: def.obi, hat: def.hat, long: def.long, daisho: def.daisho, spear: def.spear, brush: def.brush, fan: c.fan ?? (def.fan && c.pose !== 'give' && c.pose !== 'hold'),
      kneel: c.pose === 'kneel', cycle: pose.cycle && !Q.get('oldfig') ? { kind: pose.cycle > 1 ? 'run' : 'walk', phase: cyc / 8 } : null, arms, legs, look: c.facing === 'left' ? 'left' : 'right', lean: (pose.lean || 0) * (c.facing === 'left' ? -1 : 1), ...face, dry: 0.3 };
    if (c.holds) o.holdItem = (gg, hand, s) => propInHand(gg, c.holds, c.facing === 'left' ? hand.L : hand.R, s, c.facing === 'left' ? -1 : 1);
    S.setSeed(hash(c.id) % 1000 + ph * 7919); const res = (Q.get('oldfig') ? S.person : S.person2)(sg, SFX * RS * KS, SFY * RS * KS, sc * RS, { ...o, face: c.face });
    const hh = res && res.hand && (c.facing === 'left' ? res.hand.L : res.hand.R); spr.hold = hh ? [hh[0] / RS - SFX * KS, hh[1] / RS - SFY * KS] : null;
    sg.getImageData(0, 0, 1, 1); // force the raster now, once
    SPR.set(key, spr); if (SPR.size > 40) SPR.delete(SPR.keys().next().value); }
  const bob = pose.cycle ? Math.abs(Math.sin(t * 7 + seed)) * 4 : (Math.sin(t * 2.4 + seed) + 1) * 2.5 * kS, sway = pose.cycle ? Math.sin(t * 3 + seed) * 0.018 : Math.sin(t * 1.1 + seed) * 0.006, fy = sp ? sp.v * PH + (c.dy || 0) * PH : standY(shot.scene) + 5 + (c.y || 0) * PH;
  PEOPLE.push({ spr, x, y: fy - bob, sway }); // blitted later at camera resolution
  ENT.push({ kind: 'person', spot: !!sp, holds: c.holds || null, hand: c.holds && spr.hold ? [x + spr.hold[0], fy + spr.hold[1]] : null, sc, id: c.id, type: def.type || c.type, x, footY: fy, top: fy - 470 * sc, headY: fy - 360 * sc, w: 230 * sc, pose: c.pose || 'stand', facing: c.facing || 'right', moving: !!pose.cycle });
  return { x, y: fy - 360 * sc, hand: c.holds && spr.hold ? [x + spr.hold[0], fy + spr.hold[1]] : null, foot: fy, sc };
}
function propInHand(g, type, e, s, dir) {
  if (type === 'sword') { const a = dir > 0 ? -18 : 198; const r = a * Math.PI / 180, t = [e[0] + Math.cos(r) * 190 * s, e[1] + Math.sin(r) * 190 * s]; S.stroke(g, [[e[0] - Math.cos(r) * 40 * s, e[1] - Math.sin(r) * 40 * s], e], { width: 13 * s, ink: 1, bristles: 10 }); S.stroke(g, [e, t], { width: 8 * s, ink: 0.75, bristles: 10, taper: [0.02, 0.6] }); }
  else if (type === 'scroll') { S.wash(g, [[e[0] - 10 * s, e[1] - 90 * s], [e[0] + 70 * s * dir, e[1] - 90 * s], [e[0] + 70 * s * dir, e[1] + 70 * s], [e[0] - 10 * s, e[1] + 70 * s]], { alpha: 0.25, color: [170, 140, 90], blur: 1, layers: 1, mid: 0.9 }); for (let k = 0; k < 4; k++) S.stroke(g, [[e[0] + (8 + k * 15) * s * dir, e[1] - 75 * s], [e[0] + (8 + k * 15) * s * dir, e[1] + 50 * s]], { width: 4 * s, ink: 0.8, bristles: 4, dry: 0.5 }); }
  else if (type === 'coin') { g.fillStyle = 'rgba(214,170,60,.95)'; g.beginPath(); g.ellipse(e[0] + 10 * s * dir, e[1] - 20 * s, 18 * s, 28 * s, 0, 0, 6.283); g.fill(); S.stroke(g, Array.from({ length: 14 }, (_, k) => [e[0] + 10 * s * dir + Math.cos(k * 0.5) * 18 * s, e[1] - 20 * s + Math.sin(k * 0.5) * 28 * s]), { width: 4 * s, ink: 0.9, bristles: 4 }); }
  else if (type === 'cup') { S.wash(g, [[e[0] - 22 * s, e[1] - 34 * s], [e[0] + 22 * s, e[1] - 34 * s], [e[0] + 14 * s, e[1]], [e[0] - 14 * s, e[1]]], { alpha: 1.2, color: [60, 70, 60], blur: 1, layers: 1, mid: 0.9 }); }
  else if (type === 'gun') { S.stroke(g, [[e[0] - 50 * s * dir, e[1] + 20 * s], [e[0] + 200 * s * dir, e[1] - 40 * s]], { width: 10 * s, ink: 1, bristles: 8 }); }
  else if (type === 'letter') { S.wash(g, [[e[0], e[1] - 30 * s], [e[0] + 60 * s * dir, e[1] - 30 * s], [e[0] + 60 * s * dir, e[1] + 10 * s], [e[0], e[1] + 10 * s]], { alpha: 0.3, color: [200, 190, 160], blur: 1, layers: 1 }); }
  else if (type === 'bucket') { pail(g, e[0] + 10 * s * dir, e[1] + 110 * s, 0.75 * s); S.stroke(g, [e, [e[0] + 10 * s * dir, e[1] + 30 * s]], { width: 4 * s, ink: 1, bristles: 3 }); }
  else if (type === 'yoke') { const l = 230 * s; S.stroke(g, [[e[0] - l, e[1] - 6 * s], [e[0], e[1]], [e[0] + l, e[1] - 6 * s]], { width: 9 * s, ink: 0.95, bristles: 8 });
    for (const k of [-1, 1]) { const px = e[0] + k * (l - 14 * s); S.stroke(g, [[px, e[1] - 4 * s], [px - 24 * s, e[1] + 90 * s]], { width: 3 * s, ink: 0.9, bristles: 3 }); S.stroke(g, [[px, e[1] - 4 * s], [px + 24 * s, e[1] + 90 * s]], { width: 3 * s, ink: 0.9, bristles: 3 }); pail(g, px, e[1] + 170 * s, 0.7 * s); } }
  else if (type === 'cane') { const b = [e[0] + 60 * s * dir, e[1] + 230 * s]; S.stroke(g, [[e[0] - 22 * s * dir, e[1] - 26 * s], [e[0] - 4 * s * dir, e[1] - 34 * s], [e[0] + 6 * s * dir, e[1] - 10 * s], b], { width: 15 * s, ink: 1, bristles: 9, taper: [0.1, 0.95] }); S.stroke(g, [[e[0] - 2 * s * dir, e[1] + 30 * s], [e[0] + 2 * s * dir, e[1] + 36 * s]], { width: 12 * s, ink: 1, bristles: 4 }); }
  else if (type === 'torch') { const t = [e[0] + 40 * s * dir, e[1] - 150 * s]; S.stroke(g, [[e[0] - 16 * s * dir, e[1] + 40 * s], t], { width: 11 * s, ink: 1, bristles: 8, taper: [0.2, 0.1] }); // a pine torch: a stick with a flame on top
    for (let k = 0; k < 3; k++) { const fx = t[0] + (k - 1) * 12 * s, h = (90 - Math.abs(k - 1) * 30) * s; S.wash(g, [[fx - 20 * s, t[1] + 6 * s], [fx + 4 * s * dir, t[1] - h], [fx + 20 * s, t[1] + 6 * s]], { alpha: 1.3, color: k === 1 ? [232, 160, 52] : [205, 70, 36], blur: 0, layers: 1, mid: 0.8 }); } }
  else if (type === 'umbrella') { const top = [e[0] + 10 * s * dir, e[1] - 255 * s]; S.stroke(g, [[e[0] - 3 * s * dir, e[1] + 26 * s], top], { width: 5 * s, ink: 1, bristles: 5 }); wagasa(g, top[0], top[1], 0.82 * s, -0.12 * dir, true); }   // a real bangasa is about 1.1 m across: a bit narrower than the person is tall
  else if (type === 'lantern') { S.stroke(g, [e, [e[0], e[1] + 40 * s]], { width: 3 * s, ink: 1, bristles: 3 }); S.wash(g, Array.from({ length: 14 }, (_, j) => { const a = j / 14 * 6.283; return [e[0] + Math.cos(a) * 24 * s, e[1] + 76 * s + Math.sin(a) * 34 * s]; }), { alpha: 1.3, color: [200, 60, 36], blur: 1, layers: 1, mid: 0.9 }); }
}
// ---------- prop helpers ----------
function cormorant(g, x, y, s, d, t, ring, fish) { // ukai cormorant: black diving bird, long hooked beak, throat ring; base at (x, y), d = facing
  const bob = Math.sin(t * 2.4) * 8 * s, X = v => x + v * s * d, hy = y - 300 * s + bob;
  S.stroke(g, [[X(-30), y - 70 * s], [X(-34), y]], { width: 6 * s, ink: 1, bristles: 4 }); S.stroke(g, [[X(12), y - 70 * s], [X(16), y]], { width: 6 * s, ink: 1, bristles: 4 });
  S.stroke(g, [[X(-50), y], [X(-10), y]], { width: 5 * s, ink: 1, bristles: 3 }); S.stroke(g, [[X(-4), y], [X(36), y]], { width: 5 * s, ink: 1, bristles: 3 });
  S.wash(g, Array.from({ length: 18 }, (_, k) => { const a = k / 18 * 6.283; return [X(-10 + Math.cos(a) * 62 - Math.sin(a) * 10), y - 130 * s + Math.sin(a) * 64 * s]; }), { alpha: 1.6, color: [22, 24, 26], blur: 1, layers: 2, mid: 0.9 });
  S.wash(g, [[X(-40), y - 100 * s], [X(-120), y - 30 * s], [X(-96), y - 18 * s], [X(-20), y - 80 * s]], { alpha: 1.4, color: [22, 24, 26], blur: 1, layers: 1, mid: 0.9 });
  S.stroke(g, [[X(-50), y - 170 * s], [X(-10), y - 150 * s], [X(30), y - 110 * s]], { width: 6 * s, ink: 0.5, bristles: 6, dry: 0.6 });
  S.stroke(g, [[X(30), y - 160 * s], [X(48), y - 210 * s], [X(36), y - 252 * s], [X(44), hy + 10 * s]], { width: 30 * s, ink: 1, bristles: 12, taper: [0.15, 0.2] });
  g.fillStyle = 'rgb(20,22,24)'; g.beginPath(); g.ellipse(X(52), hy, 30 * s, 24 * s, 0, 0, 6.283); g.fill();
  g.fillStyle = 'rgba(214,190,80,.95)'; g.beginPath(); g.arc(X(62), hy - 6 * s, 5 * s, 0, 6.283); g.fill();
  S.stroke(g, [[X(70), hy + 4 * s], [X(140), hy + 6 * s], [X(150), hy + 16 * s]], { width: 8 * s, ink: 1, bristles: 5, taper: [0.1, 0.7] });
  if (ring) S.stroke(g, Array.from({ length: 12 }, (_, k) => { const a = k / 11 * 6.283; return [X(42 + Math.cos(a) * 22), y - 222 * s + Math.sin(a) * 8 * s]; }), { width: 7 * s, ink: 1, bristles: 4, color: [190, 50, 34] });
  if (fish) { S.wash(g, Array.from({ length: 12 }, (_, k) => { const a = k / 12 * 6.283; return [X(150 + Math.cos(a) * 40), hy + 18 * s + Math.sin(a) * 12 * s]; }), { alpha: 0.9, color: [150, 160, 160], blur: 0.5, layers: 1, mid: 0.9 });
    S.wash(g, [[X(188), hy + 18 * s], [X(212), hy + 2 * s], [X(212), hy + 34 * s]], { alpha: 0.9, color: [130, 140, 140], blur: 0.5, layers: 1 }); }
}
const MARK = (ep.umbrella_mark || '越').slice(0, 2);
function wagasa(g, x, y, s, tilt = 0, mark = true) { // open oiled-paper umbrella (bangasa), canopy apex at (x, y), with the shop's mark
  g.save(); g.translate(x, y); g.rotate(tilt); const R = 210 * s, H = 92 * s;
  const rim = Array.from({ length: 25 }, (_, k) => { const a = Math.PI - k / 24 * Math.PI; return [Math.cos(a) * R, H + Math.sin(a) * 18 * s]; });
  const dome = [[0, 0], ...Array.from({ length: 13 }, (_, k) => { const u = k / 12; return [R * u, H * Math.pow(u, 0.8)]; })];
  const shape = [...dome.slice().reverse().map(([a, b]) => [-a, b]), ...dome.slice(1), ...rim.slice().reverse()];
  S.wash(g, shape, { alpha: 1.25, color: [206, 160, 88], blur: 1, layers: 2, mid: 0.85 });
  S.wash(g, shape.filter(([a]) => a > R * 0.1), { alpha: 0.35, color: [150, 100, 50], blur: 2, layers: 1, mid: 0.7 });
  for (let k = -6; k <= 6; k++) { const u = k / 6; S.stroke(g, [[0, 2 * s], [R * u * 0.55, H * Math.pow(Math.abs(u) * 0.55, 0.8) + 2 * s], [R * u, H + 6 * s]], { width: 2.6 * s, ink: 0.7, bristles: 3, dry: 0.3 }); }
  S.stroke(g, rim, { width: 6 * s, ink: 1, bristles: 6 }); S.stroke(g, [...dome.slice().reverse().map(([a, b]) => [-a, b]), ...dome.slice(1)], { width: 5 * s, ink: 1, bristles: 6 });
  g.fillStyle = 'rgb(30,24,20)'; g.beginPath(); g.ellipse(0, 0, 16 * s, 9 * s, 0, 0, 6.283); g.fill();
  if (mark) { const mx = -R * 0.05, my = H * 0.6, mr = 58 * s; g.strokeStyle = 'rgba(18,14,12,.95)'; g.lineWidth = 9 * s; g.beginPath(); g.ellipse(mx, my, mr, mr * 0.62, 0, 0, 6.283); g.stroke();
    g.fillStyle = 'rgba(18,14,12,.96)'; g.font = `${Math.round(74 * s)}px Mincho`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.save(); g.translate(mx, my); g.scale(1, 0.72); g.fillText(MARK, 0, 4 * s); g.restore(); }
  g.restore(); }
function pail(g, x, y, s) { // wooden pail with bamboo hoops and a rope handle, base at (x, y)
  S.wash(g, [[x - 52 * s, y - 120 * s], [x + 52 * s, y - 120 * s], [x + 44 * s, y], [x - 44 * s, y]], { alpha: 0.95, color: [122, 86, 52], blur: 1, layers: 2, mid: 0.85 });
  for (let k = 1; k < 5; k++) S.stroke(g, [[x - 50 * s + k * 20 * s, y - 116 * s], [x - 43 * s + k * 17 * s, y - 4 * s]], { width: 2.5 * s, ink: 0.55, bristles: 3, dry: 0.5 });
  for (const yy of [y - 98 * s, y - 22 * s]) S.stroke(g, [[x - 52 * s, yy], [x, yy + 5 * s], [x + 52 * s, yy]], { width: 8 * s, ink: 0.95, bristles: 8 });
  S.stroke(g, Array.from({ length: 10 }, (_, k) => { const a = Math.PI + k / 9 * Math.PI; return [x + Math.cos(a) * 50 * s, y - 120 * s + Math.sin(a) * 60 * s]; }), { width: 4 * s, ink: 0.9, bristles: 4 });
  S.stroke(g, Array.from({ length: 12 }, (_, k) => { const a = k / 11 * 6.283; return [x + Math.cos(a) * 52 * s, y - 120 * s + Math.sin(a) * 10 * s]; }), { width: 5 * s, ink: 0.95, bristles: 5 }); }
function barrel(g, x, y, s) { // sake taru: straw-wrapped barrel with rope and a red label
  S.wash(g, [[x - 85 * s, y - 190 * s], [x + 85 * s, y - 190 * s], [x + 92 * s, y - 95 * s], [x + 85 * s, y], [x - 85 * s, y], [x - 92 * s, y - 95 * s]], { alpha: 0.75, color: [190, 160, 104], blur: 1, layers: 2, mid: 0.85 });
  for (let k = 0; k < 7; k++) S.stroke(g, [[x - 80 * s + k * 27 * s, y - 186 * s], [x - 84 * s + k * 28 * s, y - 4 * s]], { width: 2.5 * s, ink: 0.45, bristles: 3, dry: 0.6 });
  for (const yy of [y - 160 * s, y - 30 * s]) S.stroke(g, [[x - 88 * s, yy], [x, yy + 8 * s], [x + 88 * s, yy]], { width: 7 * s, ink: 0.95, bristles: 7 });
  S.wash(g, [[x - 34 * s, y - 140 * s], [x + 34 * s, y - 140 * s], [x + 34 * s, y - 60 * s], [x - 34 * s, y - 60 * s]], { alpha: 1.4, color: [190, 48, 34], blur: 0.6, layers: 1, mid: 0.9 });
  S.stroke(g, [[x, y - 128 * s], [x, y - 72 * s]], { width: 7 * s, ink: 0.95, bristles: 5, dry: 0.4 });
  S.stroke(g, Array.from({ length: 14 }, (_, k) => { const a = k / 13 * 6.283; return [x + Math.cos(a) * 85 * s, y - 190 * s + Math.sin(a) * 16 * s]; }), { width: 5 * s, ink: 0.9, bristles: 5 }); }
function crowd(g, x, y, s, n, width) { // a busy street of small ink figures, back rows lighter
  for (let r = 0; r < 3; r++) for (let k = 0; k < n; k++) { const px = x - width / 2 * s + (k + (r % 2) * 0.5) / n * width * s + S.R(-18, 18), sc = s * (0.42 - r * 0.07) * S.R(0.9, 1.1), py = y - r * 34 * s, ink = 0.75 - r * 0.2;
    g.save(); g.globalAlpha = ink; const col = [[60, 70, 110], [120, 60, 50], [90, 90, 70], [150, 110, 60], [70, 90, 80]][(k + r) % 5];
    S.wash(g, [[px - 28 * sc, py - 230 * sc], [px + 28 * sc, py - 230 * sc], [px + 44 * sc, py - 40 * sc], [px - 44 * sc, py - 40 * sc]], { alpha: 1, color: col, blur: 0.5, layers: 1, mid: 0.9 });
    g.fillStyle = 'rgb(24,22,20)'; g.beginPath(); g.arc(px, py - 270 * sc, 34 * sc, 0, 6.283); g.fill();
    if ((k + r) % 3 === 0) { g.beginPath(); g.moveTo(px - 70 * sc, py - 268 * sc); g.lineTo(px, py - 330 * sc); g.lineTo(px + 70 * sc, py - 268 * sc); g.closePath(); g.fillStyle = 'rgb(150,124,80)'; g.fill(); }
    g.fillRect(px - 16 * sc, py - 40 * sc, 9 * sc, 40 * sc); g.fillRect(px + 7 * sc, py - 40 * sc, 9 * sc, 40 * sc); g.restore(); } }
// clean filled shape with a closed ink outline (matches the painted cut-outs)
function inkShape(g, pts, fill, lw, close = true) { g.save(); g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); if (close) g.closePath();
  if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw; g.strokeStyle = 'rgba(24,22,20,0.92)'; g.stroke(); } g.restore(); }
// a straw man dressed in armour: straw body on a stake, lacquered cuirass with lacing, shoulder guards, helmet with a crescent
function strawSoldier(g, x, y, s, t, seed) {
  const X = v => x + v * s, Y = v => y - v * s, sway = Math.sin(t * 1.3 + seed) * 3 * s, LW = 2.6 * s;
  const W_ = (pts, col, alpha = 1.1) => S.wash(g, pts, { alpha, color: col, blur: 1, layers: 2, mid: 0.88 });
  const line = (pts, col, w) => { g.save(); g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (const q of pts.slice(1)) g.lineTo(q[0], q[1]); g.stroke(); g.restore(); };
  g.save(); g.translate(x, y); g.rotate(Math.sin(t * 1.3 + seed) * 0.01); g.translate(-x, -y); S.setSeed(seed * 97 + 3);
  inkShape(g, [[X(-5), Y(0)], [X(5), Y(0)], [X(4), Y(240)], [X(-4), Y(240)]], 'rgb(110,84,56)', LW); // stake
  // straw skirt: loose, uneven strands
  for (let k = 0; k < 30; k++) { const xx = X(-62 + k * 4.3 + S.R(-2, 2)), len = 120 + S.R(0, 50); line([[xx, Y(232)], [xx + S.R(-6, 6) * s, Y(170)], [xx + S.R(-12, 12) * s + sway, Y(232 - len)]], k % 4 ? 'rgba(186,154,92,0.85)' : 'rgba(132,104,58,0.85)', S.R(2.2, 3.6) * s); }
  // straw arms on the cross-bar
  for (const d of [-1, 1]) { W_([[X(d * 70), Y(420)], [X(d * 146), Y(414)], [X(d * 146), Y(398)], [X(d * 70), Y(402)]], [196, 164, 100]);
    for (let k = 0; k < 6; k++) line([[X(d * 140), Y(406)], [X(d * (152 + k * 3)), Y(384 + k * 6)]], 'rgba(150,120,66,0.8)', 2 * s); }
  // cuirass (do): lacquered dark plates with thin silk lacing, tassets below
  const body = [[X(-70), Y(420)], [X(70), Y(420)], [X(62), Y(252)], [X(-62), Y(252)]]; W_(body, [44, 46, 58], 1.35); inkShape(g, body, null, LW);
  for (let r = 1; r < 6; r++) line([[X(-66 + r * 1.5), Y(420 - r * 28)], [X(66 - r * 1.5), Y(420 - r * 28)]], 'rgba(20,20,24,0.6)', 1.6 * s);
  for (let r = 0; r < 6; r++) for (let k = -4; k <= 4; k++) line([[X(k * 14), Y(416 - r * 28)], [X(k * 14), Y(402 - r * 28)]], r % 3 === 1 ? 'rgba(170,70,52,0.85)' : 'rgba(120,130,160,0.7)', 2 * s);
  for (let k = -2; k <= 2; k++) { const tp = [[X(k * 28 - 14), Y(252)], [X(k * 28 + 14), Y(252)], [X(k * 31 + 15), Y(182)], [X(k * 31 - 15), Y(182)]]; W_(tp, [52, 54, 64], 1.2); inkShape(g, tp, null, 2 * s);
    line([[X(k * 29 - 12), Y(222)], [X(k * 29 + 12), Y(222)]], 'rgba(170,70,52,0.8)', 2 * s); }
  for (const d of [-1, 1]) { const sd = [[X(d * 68), Y(428)], [X(d * 126), Y(420)], [X(d * 134), Y(336)], [X(d * 80), Y(342)]]; W_(sd, [50, 52, 62], 1.25); inkShape(g, sd, null, LW);
    for (let r = 1; r < 4; r++) line([[X(d * (72 + r)), Y(428 - r * 22)], [X(d * (128 + r * 2)), Y(420 - r * 22)]], 'rgba(170,70,52,0.75)', 1.8 * s); }
  // straw face: bound straw, no features
  const fc = Array.from({ length: 20 }, (_, k) => { const a = k / 20 * 6.283; return [X(Math.cos(a) * 32), Y(468 + Math.sin(a) * 40)]; }); W_(fc, [208, 178, 112], 1.0); inkShape(g, fc, null, LW);
  for (let k = -3; k <= 3; k++) line([[X(k * 8), Y(502)], [X(k * 9), Y(434)]], 'rgba(150,118,62,0.7)', 1.8 * s);
  line([[X(-31), Y(448)], [X(31), Y(448)]], 'rgba(110,70,44,0.85)', 3 * s);
  // helmet: bowl, flared neck guard, small gilt crest
  const ng = [[X(-88), Y(474)], [X(-54), Y(510)], [X(54), Y(510)], [X(88), Y(474)], [X(66), Y(484)], [X(-66), Y(484)]]; W_(ng, [40, 42, 52], 1.4); inkShape(g, ng, null, LW);
  const bowl = Array.from({ length: 16 }, (_, k) => { const a = Math.PI + k / 15 * Math.PI; return [X(Math.cos(a) * 50), Y(508 - Math.sin(a) * 46)]; }); W_(bowl, [46, 48, 58], 1.4); inkShape(g, bowl, null, LW);
  for (let k = -3; k <= 3; k++) line([[X(k * 12), Y(510)], [X(k * 6), Y(550)]], 'rgba(20,20,24,0.5)', 1.4 * s);
  inkShape(g, [[X(-7), Y(552)], [X(-40), Y(592)], [X(-30), Y(594)], [X(0), Y(562)], [X(30), Y(594)], [X(40), Y(592)], [X(7), Y(552)]], 'rgba(196,160,74,0.95)', 2 * s);
  g.restore(); }
function boulder(g, x, y, s, seed) { S.setSeed(seed); const n = 11, pts = Array.from({ length: n }, (_, k) => { const a = k / n * 6.283, r = (1 + S.R(-0.16, 0.12)) * 90 * s; return [x + Math.cos(a) * r * 1.15, y - 86 * s + Math.sin(a) * r * 0.92]; });
  inkShape(g, pts, 'rgb(128,124,116)', 5 * s); inkShape(g, pts.slice(5, 10).map(([px, py]) => [px * 0.7 + x * 0.3, py * 0.7 + (y - 86 * s) * 0.3 + 14 * s]), 'rgba(92,88,82,0.7)', 0);
  g.strokeStyle = 'rgba(30,28,26,0.7)'; g.lineWidth = 3 * s; g.beginPath(); g.moveTo(x - 30 * s, y - 130 * s); g.lineTo(x - 6 * s, y - 96 * s); g.lineTo(x + 22 * s, y - 104 * s); g.stroke(); }
// ---------- props ----------
function drawProp(g, p, t, shot) {
  const psp = spotOf(shot, p.at), x = psp ? psp.u * PW + (p.dx || 0) * PW : P(p.x ?? 0.5), y = psp ? psp.v * PH + (p.dy || 0) * PH : standY(shot.scene) + 5 + (p.y || 0) * PH, s = (p.size || 1) * (psp ? psp.h * PH / 540 : 1), lt = t - (shot.fxStart ?? shot.start); S.setSeed(hash(p.type + (p.x ?? 0)) % 9999 + 1);
  if (p.type === 'cart' || p.type === 'cart_swords') { S.wash(g, [[x - 170 * s, y - 120 * s], [x + 170 * s, y - 120 * s], [x + 150 * s, y - 60 * s], [x - 150 * s, y - 60 * s]], { alpha: 0.7, color: [92, 64, 40], blur: 1.5, layers: 1, mid: 0.8 });
    S.stroke(g, [[x - 172 * s, y - 120 * s], [x + 172 * s, y - 120 * s]], { width: 9 * s, ink: 0.95, bristles: 12, dry: 0.3 }); S.stroke(g, [[x - 150 * s, y - 60 * s], [x + 150 * s, y - 60 * s]], { width: 8 * s, ink: 0.95, bristles: 12 }); S.stroke(g, [[x + 165 * s, y - 100 * s], [x + 320 * s, y - 62 * s]], { width: 9 * s, ink: 0.95, bristles: 10 });
    if (p.type === 'cart_swords') { const n = Math.round(lerp(p.from ?? 14, p.to ?? 14, ease(lt / 1.2))); for (let i = 0; i < n; i++) { const x0 = x + S.R(-140, 140) * s, a = (S.rnd() < 0.5 ? S.R(-2.85, -2.4) : S.R(-0.75, -0.3)), l = S.R(150, 220) * s, y0 = y - 122 * s - S.R(0, 24) * s; S.stroke(g, [[x0, y0], [x0 + Math.cos(a) * l, y0 + Math.sin(a) * l]], { width: 7 * s, ink: 0.9, bristles: 8, taper: [0.03, 0.6] }); } }
    const wr = 62 * s, wx = x - 80 * s, wy = y - 40 * s, rot = (p.moving ? lt * 4 : 0); S.stroke(g, Array.from({ length: 30 }, (_, i) => { const a = -1.5 + (i / 29) * 6.5; return [wx + Math.cos(a) * wr, wy + Math.sin(a) * wr]; }), { width: 12 * s, ink: 0.95, dry: 0.4, bristles: 14 });
    for (let k = 0; k < 4; k++) { const a = k * 0.785 + rot; S.stroke(g, [[wx - Math.cos(a) * wr, wy - Math.sin(a) * wr], [wx + Math.cos(a) * wr, wy + Math.sin(a) * wr]], { width: 5 * s, ink: 0.9, bristles: 5 }); } }
  else if (p.type === 'swords_pile' || p.type === 'weapons_pile') { const n = Math.round(lerp(p.from ?? 30, p.to ?? 30, ease(lt / 1.2))); for (let i = 0; i < n; i++) { const x0 = x + S.R(-260, 260) * s * (1 - i / n * 0.6), y0 = y - (i / n) * 220 * s, a = S.R(-0.4, 0.4) + (S.rnd() < 0.5 ? Math.PI : 0), l = S.R(180, 260) * s; S.stroke(g, [[x0, y0], [x0 + Math.cos(a) * l, y0 + Math.sin(a) * l]], { width: 8 * s, ink: S.R(0.7, 1), bristles: 8, taper: [0.03, 0.6] }); } }
  else if (p.type === 'notice' || (p.type === 'sign' && !p.text)) { S.stroke(g, [[x - 120 * s, y], [x - 120 * s, y - 420 * s]], { width: 12 * s, ink: 0.9, bristles: 10 }); S.stroke(g, [[x + 120 * s, y], [x + 120 * s, y - 420 * s]], { width: 12 * s, ink: 0.9, bristles: 10 });
    S.wash(g, [[x - 150 * s, y - 420 * s], [x + 150 * s, y - 420 * s], [x + 150 * s, y - 230 * s], [x - 150 * s, y - 230 * s]], { alpha: 0.35, color: [170, 140, 90], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, [[x - 180 * s, y - 430 * s], [x, y - 470 * s], [x + 180 * s, y - 430 * s]], { width: 14 * s, ink: 1, bristles: 14 });
    for (let k = 0; k < 8; k++) S.stroke(g, [[x + (110 - k * 30) * s, y - 400 * s], [x + (110 - k * 30) * s, y - 250 * s - S.R(0, 40) * s]], { width: 6 * s, ink: 0.85, bristles: 5, dry: 0.5 }); }
  else if (p.type === 'umbrella') { const up = p.moving ? Math.min(1, ease(lt / 0.5)) : 1; S.stroke(g, [[x + 8 * s, y], [x, y - 460 * s]], { width: 7 * s, ink: 1, bristles: 5 }); wagasa(g, x, y - 470 * s - (1 - up) * 80 * s, 1.5 * s * (0.7 + 0.3 * up), (p.tilt || 0), true); }
  else if (p.type === 'umbrellas') { const n = p.n || 6; // closed oiled-paper umbrellas standing in a tub, ready to hand out
    const COL = [[196, 146, 74], [150, 64, 44], [208, 164, 92], [70, 78, 104], [182, 126, 62], [150, 64, 44], [204, 158, 88]];
    for (let k = 0; k < n; k++) { const u = (k - (n - 1) / 2) / Math.max(1, (n - 1) / 2), a = u * 0.13 + (k % 2 ? 0.02 : -0.02), bx = x + u * 40 * s, by = y - 100 * s, L = (440 + (k % 3) * 22) * s, tx = bx + Math.sin(a) * L, ty = by - Math.cos(a) * L;
      const px = Math.cos(a), py = Math.sin(a), at = (f, w) => [bx + (tx - bx) * f + px * w, by + (ty - by) * f + py * w];
      S.stroke(g, [[bx, by + 10 * s], at(0.3, 0)], { width: 6 * s, ink: 1, bristles: 4 });   // bamboo handle
      const W = [[0.3, 4], [0.4, 11], [0.55, 14], [0.75, 13], [0.9, 8], [0.98, 3]];   // the folded canopy: a slim spindle
      const body = [...W.map(([f, w]) => at(f, -w * s)), ...W.slice().reverse().map(([f, w]) => at(f, w * s))];
      inkShape(g, body, `rgb(${COL[k % COL.length].join(',')})`, 3 * s);
      for (const w of [-5, 4]) S.stroke(g, [at(0.36, w * 0.5 * s), at(0.6, w * s), at(0.93, w * 0.4 * s)], { width: 1.8 * s, ink: 0.55, bristles: 2 });   // paper folds
      S.stroke(g, [at(0.66, -14 * s), at(0.66, 14 * s)], { width: 4 * s, ink: 0.9, bristles: 3 });   // tie
      g.fillStyle = 'rgb(28,22,18)'; g.beginPath(); g.ellipse(...at(1.0, 0), 5 * s, 9 * s, a, 0, 6.283); g.fill(); }
    pail(g, x, y, 1.25 * s); }
  else if (p.type === 'sign' && p.text) { const ch = [...p.text].slice(0, 8), h = 120 * s * ch.length + 90 * s; S.stroke(g, [[x, y - h - 60 * s], [x, y - h]], { width: 5 * s, ink: 1, bristles: 4 });
    inkShape(g, [[x - 95 * s, y - h], [x + 95 * s, y - h], [x + 95 * s, y - 40 * s], [x - 95 * s, y - 40 * s]], 'rgba(58,40,28,.97)', 7 * s);
    g.fillStyle = 'rgba(244,236,214,.97)'; g.font = `${Math.round(104 * s)}px Mincho`; g.textAlign = 'center'; g.textBaseline = 'middle'; ch.forEach((c, k) => g.fillText(c, x, y - h + 100 * s + k * 120 * s)); }
  else if (p.type === 'coins') { for (let i = 0; i < 18; i++) { const cx = x + S.R(-110, 110) * s, cy = y - 20 * s - (i % 6) * 16 * s; g.fillStyle = 'rgba(214,170,60,.95)'; g.beginPath(); g.ellipse(cx, cy, 30 * s, 16 * s, 0, 0, 6.283); g.fill(); S.stroke(g, Array.from({ length: 14 }, (_, k) => [cx + Math.cos(k * 0.5) * 30 * s, cy + Math.sin(k * 0.5) * 16 * s]), { width: 3 * s, ink: 0.8, bristles: 3 }); } }
  else if (p.type === 'rice') { for (let i = 0; i < 6; i++) { const cx = x + ((i % 3) - 1) * 110 * s + (i > 2 ? 55 * s : 0), cy = y - 50 * s - (i > 2 ? 90 * s : 0); S.wash(g, Array.from({ length: 16 }, (_, k) => { const a = k / 16 * 6.283; return [cx + Math.cos(a) * 60 * s, cy + Math.sin(a) * 48 * s]; }), { alpha: 0.6, color: [170, 140, 80], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, Array.from({ length: 20 }, (_, k) => { const a = k / 19 * 6.283; return [cx + Math.cos(a) * 60 * s, cy + Math.sin(a) * 48 * s]; }), { width: 5 * s, ink: 0.85, bristles: 6, dry: 0.5 }); } }
  else if (p.type === 'fire') { for (let k = 0; k < 9; k++) { const fx = x + (k - 4) * 26 * s, h = (140 + Math.sin(t * 13 + k * 2) * 40) * s; S.wash(g, [[fx - 30 * s, y], [fx + Math.sin(t * 9 + k) * 20 * s, y - h], [fx + 30 * s, y]], { alpha: 1.2, color: k % 2 ? [205, 70, 36] : [226, 150, 50], blur: 0, layers: 1, mid: 0.8 }); } }
  else if (p.type === 'buddha') { buddhaScaffold(g, x, y, s * 0.6, p.built ?? 1); }
  else if (p.type === 'castle') { castle(g, x, y, s * 0.6); }
  else if (p.type === 'boat') { S.wash(g, [[x - 220 * s, y - 60 * s], [x + 240 * s, y - 70 * s], [x + 170 * s, y], [x - 170 * s, y]], { alpha: 1.1, color: [70, 50, 34], blur: 1, layers: 2, mid: 0.9 }); S.stroke(g, [[x, y - 60 * s], [x, y - 420 * s]], { width: 9 * s, ink: 1, bristles: 8 }); S.wash(g, [[x + 10 * s, y - 400 * s], [x + 170 * s, y - 380 * s], [x + 160 * s, y - 130 * s], [x + 10 * s, y - 120 * s]], { alpha: 0.4, color: [200, 190, 160], blur: 1, layers: 1, mid: 0.9 }); }
  else if (p.type === 'teahouse_table' || p.type === 'table') { S.wash(g, [[x - 160 * s, y - 120 * s], [x + 160 * s, y - 120 * s], [x + 160 * s, y - 96 * s], [x - 160 * s, y - 96 * s]], { alpha: 1.2, color: [60, 40, 28], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, [[x - 140 * s, y - 100 * s], [x - 140 * s, y]], { width: 9 * s, ink: 0.9, bristles: 8 }); S.stroke(g, [[x + 140 * s, y - 100 * s], [x + 140 * s, y]], { width: 9 * s, ink: 0.9, bristles: 8 }); }
  else if (p.type === 'bucket' || p.type === 'buckets') { const n = p.type === 'buckets' ? 3 : 1; for (let k = 0; k < n; k++) pail(g, x + (k - (n - 1) / 2) * 150 * s, y, s * (k === 1 ? 1.08 : 1)); }
  else if (p.type === 'barrel' || p.type === 'barrels') { const n = p.type === 'barrels' ? 3 : 1; for (let k = 0; k < n; k++) { const bx = x + (k - (n - 1) / 2) * 190 * s - (n === 3 && k === 1 ? 0 : 0), by = y - (n === 3 && k === 1 ? 0 : 0); barrel(g, bx, by, s); } if (n === 3) barrel(g, x, y - 200 * s, s * 0.95); }
  else if (p.type === 'crowd') { crowd(g, x, y, s, p.n || 14, p.width || 900); }
  else if (p.type === 'scroll') { const w = 460 * s, h = 300 * s, top = y - 520 * s, u = Math.min(1, ease(lt / 0.5)); // unrolls in the first half second
    if (TOWN) inkShape(g, [[x - w / 2 * u, top], [x + w / 2 * u, top], [x + w / 2 * u, top + h], [x - w / 2 * u, top + h]], 'rgba(238,228,200,.97)', 2 * s);   // over a rendered town the paper must hide the street behind it
    S.wash(g, [[x - w / 2 * u, top], [x + w / 2 * u, top], [x + w / 2 * u, top + h], [x - w / 2 * u, top + h]], { alpha: 0.55, color: [226, 210, 170], blur: 1, layers: 1, mid: 0.95 });
    for (const k of [-1, 1]) S.stroke(g, [[x + k * w / 2 * u, top - 16 * s], [x + k * w / 2 * u, top + h + 16 * s]], { width: 20 * s, ink: 0.95, bristles: 12 });
    for (let k = 0; k < 9; k++) { const cx = x + (w / 2 - 50 * s - k * 45 * s) * u; if (Math.abs(cx - x) > w / 2 * u - 30 * s) continue; S.stroke(g, [[cx, top + 30 * s], [cx + 2, top + h - 40 * s - S.R(0, 90) * s]], { width: 9 * s, ink: 0.85, bristles: 6, dry: 0.55 }); }
    if (u > 0.9) S.seal(g, x - w / 2 + 40 * s, top + h - 90 * s, 54 * s, ep.seal || '墨', 'Mincho'); }
  else if (p.type === 'banner') { nobori(g, x, y, 520 * s, hex(p.color, '#b02c20'), 0); }
  else if (p.type === 'cormorant' || p.type === 'cormorants') { const n = p.type === 'cormorants' ? 3 : 1; for (let k = 0; k < n; k++) cormorant(g, x + (k - (n - 1) / 2) * 190 * s, y - (k % 2) * 30 * s, s * (k === 1 ? 1.06 : 0.95), p.facing === 'left' ? -1 : 1, t + k * 1.7, p.ring !== false, !!p.fish && k === (n === 3 ? 1 : 0)); }
  else if (p.type === 'dummy' || p.type === 'dummies') { const n = p.type === 'dummies' ? 3 : 1; for (let k = 0; k < n; k++) strawSoldier(g, x + (k - (n - 1) / 2) * 210 * s, y - (k === 1 ? 0 : 6 * s), s * (k === 1 ? 1.0 : 0.94) * 0.95, t, k + 1); }
  else if (p.type === 'rocks') { const n = p.n || 5; for (let k = 0; k < n; k++) { const bx = x + (k - (n - 1) / 2) * 170 * s + ((k * 37) % 50 - 25) * s, delay = k * 0.12, u = p.moving ? Math.min(1, Math.max(0, (lt - delay) / 0.55)) : 1, fall = (1 - u * u) * 950 * s;
      boulder(g, bx, y - fall - (k % 2) * 20 * s, s * (0.8 + (k % 3) * 0.18), k * 13 + 5);
      if (p.moving && u >= 1 && lt - delay < 0.9) { const d = (lt - delay - 0.55) / 0.35; S.wash(g, Array.from({ length: 14 }, (_, j) => { const a = j / 14 * 6.283; return [bx + Math.cos(a) * (90 + d * 80) * s, y - 20 * s + Math.sin(a) * (24 + d * 20) * s]; }), { alpha: 0.35 * (1 - d), color: [150, 140, 120], blur: 4, layers: 1, mid: 0.7 }); } } }
  const PW_ = PROP_BOX[p.type] || [200, 200]; ENT.push({ kind: 'prop', spot: !!psp, id: p.id || p.type, type: p.type, x, footY: y, top: y - PW_[1] * s, w: PW_[0] * s, grounded: !NOT_GROUNDED.has(p.type) && !p.y });
  return { x, y: y - 160 * s };
}
// approximate footprint [width, height] of each prop at size 1, for the post-render tester (engine/qa.mjs)
const PROP_BOX = { umbrella: [640, 620], umbrellas: [360, 560], dummy: [300, 640], dummies: [760, 640], rocks: [900, 220], cart: [480, 300], cart_swords: [480, 380], swords_pile: [560, 260], weapons_pile: [560, 260], notice: [360, 470], sign: [360, 470], coins: [280, 120], rice: [400, 240], fire: [260, 180], buddha: [700, 900], castle: [700, 800], boat: [480, 420], table: [320, 120], teahouse_table: [320, 120], bucket: [130, 150], buckets: [430, 160], barrel: [170, 200], barrels: [560, 400], crowd: [900, 160], scroll: [480, 560], banner: [90, 520], cormorant: [160, 320], cormorants: [560, 330] };
const NOT_GROUNDED = new Set(['scroll', 'crowd', 'buddha', 'castle', 'rocks']);
let ENT = [];

// ---------- camera ----------
const SIZES = { wide: 1.12, medium: 1.9, close: 3.1, insert: 2.8, title: 1.0 }, ART_SIZES = { wide: 1.12, medium: 1.7, close: 2.3, insert: 2.4, title: 1.0 };
function camera(shot, t, anchors) {
  if (VIEWS[shot.scene]) return viewCamera(shot, t, anchors);
  const z0 = (ART ? ART_SIZES : SIZES)[shot.shot] || 1.9; const k = ease((t - shot.start) / Math.max(0.3, shot.end - shot.start));
  const G0 = standY(shot.scene); let fx = PW / 2, fy = G0 - 300, footScreen = shot.shot === 'wide' ? 1280 : 1360; let zFit = 99;
  const a = anchors[shot.focus] || (shot.shot === 'close' ? Object.values(anchors).find(v => v.person) : null);
  // a person holding the story's object (torch, sword...) is framed so the object stays in the picture
  if (a && shot.shot !== 'wide') { fx = a.hand ? a.x + (a.hand[0] - a.x) * 0.55 : a.x; if (shot.shot === 'close' && a.person) { fy = a.hand ? Math.min(a.headY, a.headY + (a.hand[1] - 120 - a.headY) * 0.45) : a.headY; footScreen = 820; } else if (shot.shot === 'insert') { fy = a.y; footScreen = 900; } }
  else if (shot.cast?.length) { const xs = shot.cast.map(c => anchors[c.id]?.x ?? P(c.x ?? 0.5)).concat((shot.props || []).map(p => P(p.x ?? 0.5))); fx = (Math.min(...xs) + Math.max(...xs)) / 2; zFit = W * 0.92 / (Math.max(...xs) - Math.min(...xs) + 330); }
  const dir = (shot.i % 2 ? 1 : -1); const drift = shot.move || (['push', 'pan', 'push', 'pull'][shot.i % 4]);
  let z = Math.max(1.0, Math.min(z0, shot.shot === 'medium' || !shot.shot ? zFit : 99)) * (drift === 'push' ? lerp(1, 1.14, k) : drift === 'pull' ? lerp(1.14, 1, k) : 1.06); const pan = drift === 'pan' ? lerp(-60, 60, k) * dir : lerp(-14, 14, k) * dir;
  const since = t - shot.start; if (!shot.part || shot.part % 2 === 0) z *= 1 + 0.045 * Math.pow(Math.max(0, 1 - since / 0.22), 2); // snap punch-in on every cut
  let cx, cy; if (shot.shot === 'close' || shot.shot === 'insert') { cx = fx + pan / z; cy = fy - (footScreen - H / 2) / z; } else { cx = fx + pan / z; cy = (G0 + 5) - (footScreen - H / 2) / z; }
  if (shot.shake || (shot.fx || []).includes('shake')) { const sk = Math.max(0, 1 - since / 0.4) * 7; cx += Math.sin(t * 90) * sk; cy += Math.cos(t * 77) * sk; }
  const hw = W / 2 / z, hh = H / 2 / z; cx = clamp(cx, hw, PW - hw); cy = clamp(cy, hh, PH - hh); return { cx, cy, z };
}
// a rendered town view is already composed: the camera keeps that framing and only moves through it (Rick-style: never still),
// pushing in for a medium shot and onto the focus person's face for a close one
function viewCamera(shot, t, anchors) {
  const k = ease((t - shot.start) / Math.max(0.3, shot.end - shot.start)), since = t - shot.start, dir = shot.i % 2 ? 1 : -1;
  const drift = shot.move || ['push', 'pan', 'pull', 'push', 'rise'][shot.i % 5];
  const people = Object.values(anchors).filter(a => a.person), f = anchors[shot.focus] || (shot.shot === 'close' || shot.shot === 'insert' ? people[0] || Object.values(anchors)[0] : null);
  const Z0 = W / PW; let z = (shot.zoom || ({ wide: 1.08, medium: 1.7, close: 1.0, insert: 1.6 })[shot.shot] || 1.0) * Z0, cx = PW / 2, cy = PH / 2;
  if (f && (shot.shot === 'close' || shot.shot === 'insert')) { const hgt = f.person ? 470 * (f.sc || 1.15) : 300; z = shot.zoom ? shot.zoom * Z0 : clamp(H * (shot.shot === 'close' ? 0.62 : 0.5) / hgt, Z0, 2.6); if (!f.person && !shot.zoom) z = 2.6; cx = f.x; cy = f.person ? f.foot - hgt * 0.62 : f.y; }
  else if (shot.shot === 'wide' && people.length) { const ys = people.map(a => a.foot - 235 * (a.sc || 1.15)); cy = ys.reduce((p, q) => p + q, 0) / ys.length; }
  else if (shot.shot === 'medium' && people.length) { const xs = people.map(a => a.x), ys = people.map(a => a.foot); cx = (Math.min(...xs) + Math.max(...xs)) / 2; cy = Math.max(...ys) - 470 * (people[0].sc || 1.15) * 0.5;
    // a medium shot is about the people: zoom until the tallest fills ~45% of the screen, but keep them all in and the plate sharp
    const tall = Math.max(...people.map(a => 470 * (a.sc || 1.15))); if (!shot.zoom) z = clamp(Math.min(H * 0.45 / tall, W * 0.85 / (Math.max(...xs) - Math.min(...xs) + 300)), 1.7 * Z0, 2.3); }
  if (shot.center) { cx = shot.center[0] * PW; cy = shot.center[1] * PH; }
  z *= drift === 'push' ? lerp(1, 1.12, k) : drift === 'pull' ? lerp(1.12, 1, k) : 1.05;
  if (drift === 'pan') cx += lerp(-50, 50, k) * dir / z; if (drift === 'rise') cy += lerp(60, -60, k) / z; else cy += lerp(-10, 10, k) / z;
  if (!shot.part || shot.part % 2 === 0) z *= 1 + 0.04 * Math.pow(Math.max(0, 1 - since / 0.22), 2);
  if (shot.shake || (shot.fx || []).includes('shake')) { const sk = Math.max(0, 1 - since / 0.4) * 7; cx += Math.sin(t * 90) * sk; cy += Math.cos(t * 77) * sk; }
  const hw = W / 2 / z, hh = H / 2 / z; return { cx: clamp(cx, hw, PW - hw), cy: clamp(cy, hh, PH - hh), z };
}
// ---------- captions (cached per chunk) ----------
const chunks = []; for (let i = 0; i < words.length;) { const a = words[i], b = words[i + 1]; const cl = w => w.word.replace(/^["“(]|["”),]$/g, '').replace(/[.!?;:]$/, m => m === '?' || m === '!' ? m : '');
  if (b && (cl(a) + cl(b)).length <= 10 && !/[.!?,;:]["”]?$/.test(a.word)) { chunks.push({ text: (cl(a) + ' ' + cl(b)), start: a.start, end: b.end }); i += 2; } else { chunks.push({ text: cl(a), start: a.start, end: a.end }); i += 1; } }
const capCache = new Map();
function captionCanvas(text) { if (capCache.has(text)) return capCache.get(text); const c = mk(W, 320), g = c.getContext('2d'); let size = 112; g.font = `${size}px Potta`; g.letterSpacing = '3px'; const w = g.measureText(text).width; if (w > 860) size = Math.floor(size * 860 / w);
  const hot = /\d|!$/.test(text); // numbers and exclamations in seal red, like the banner's sun
  S.setSeed(hash(text) % 9999 + 1); S.inkText(g, text, W / 2, 210, size, 'Potta', { dry: 420, halo: 1, spacing: 3, color: hot ? 'rgba(178,38,28,0.97)' : 'rgba(18,16,14,0.97)' }); capCache.set(text, c); if (capCache.size > 60) capCache.delete(capCache.keys().next().value); return c; }
function drawCaption(t) { let c = null; for (const ch of chunks) { if (ch.start <= t) c = ch; else break; } if (!c || t > c.end + 0.6) return;
  const cc = captionCanvas(c.text), since = t - c.start, pop = since < 0.1 ? 1.18 - since * 1.8 : 1; ctx.save(); ctx.translate(W / 2, 1520); ctx.scale(pop, pop); ctx.drawImage(cc, -W / 2, -210); ctx.restore(); }
// place stamp in the first seconds: vertical KYOTO 1588 + seal, painted on letter by letter
const stampCache = {}; function drawStamp(t) { const txt = [...(ep.place || '').toUpperCase(), ' ', ...String(ep.year || '')]; const k = Math.min(1, t / 0.9), n = Math.floor(txt.length * k);
  if (t > 3.2 || !ep.place) return; const a = t > 2.8 ? 1 - (t - 2.8) / 0.4 : 1; ctx.save(); ctx.globalAlpha = a;
  for (let i = 0; i < n; i++) { const key = txt[i] + i; if (!stampCache[key]) { const c = mk(90, 90), g = c.getContext('2d'); S.setSeed(i + 3); S.inkText(g, txt[i], 45, 66, 52, 'Mincho', { dry: 30, halo: 0.9 }); stampCache[key] = c; } ctx.drawImage(stampCache[key], 960, 110 + i * 54); }
  if (k >= 1) { if (!stampCache.seal) { const c = mk(90, 90), g = c.getContext('2d'); S.setSeed(5); S.seal(g, 12, 12, 66, ep.seal || '墨', 'Mincho'); stampCache.seal = c; } ctx.drawImage(stampCache.seal, 960, 110 + txt.length * 54 + 10); } ctx.restore(); }

// ---------- per-shot fx (screen space) ----------
function fx(shot, t) { const since = t - (shot.fxStart ?? shot.start); const list = shot.part ? [] : (shot.fx || []);
  for (const f of list) {
    if (f === 'splash' && since < 0.5) { S.setSeed(shot.i + 11); ctx.save(); ctx.globalAlpha = 1 - since / 0.5; S.splatter(ctx, W * (0.2 + (shot.i % 3) * 0.3), H * 0.32, 0.7, 14); ctx.restore(); }
    if (f === 'flash' && since < 0.25 && !(FILM && shot.start < 0.1)) {   // (never over the very first picture: it is the one people decide on)
      ctx.fillStyle = `rgba(250,246,236,${0.55 * (1 - since / 0.25)})`; ctx.fillRect(0, 0, W, H); }
    if (f === 'red' && since < 0.6) { ctx.save(); ctx.globalAlpha = 0.16 * (1 - since / 0.6); S.setSeed(7); S.wash(ctx, [[0, 0], [W, 0], [W, H], [0, H]], { alpha: 1, color: [180, 40, 30], blur: 0, layers: 1, mid: 0.5 }); ctx.restore(); }
    if (f === 'speed') { S.setSeed(Math.floor(t * 15)); ctx.save(); ctx.globalAlpha = 0.5; for (let k = 0; k < 12; k++) { const y = S.R(0, H); S.stroke(ctx, [[S.R(-200, 300), y], [S.R(600, 1300), y + S.R(-10, 10)]], { width: S.R(3, 8), ink: 0.6, dry: 0.7, bristles: 6 }); } ctx.restore(); }
    if (f === 'snow' || shot.scene === 'snow') { S.setSeed(3); for (let k = 0; k < 70; k++) { const x0 = S.R(0, W), sp = S.R(60, 160), y = (S.R(0, H) + t * sp) % H; ctx.fillStyle = 'rgba(250,248,244,.9)'; ctx.beginPath(); ctx.arc(x0 + Math.sin(t + k) * 12, y, S.R(3, 7), 0, 6.283); ctx.fill(); } }
    if (f === 'rain') { S.setSeed(4); ctx.strokeStyle = 'rgba(40,40,40,.35)'; ctx.lineWidth = 2; for (let k = 0; k < 90; k++) { const x0 = S.R(0, W), y = (S.R(0, H) + t * 1400) % H; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x0 - 10, y + 50); ctx.stroke(); } }
  } }

// ---------- atmosphere: living backgrounds, foreground depth, particles, motion graphics ----------
const AMB = { valley: 'petals', road: 'leaves', field: 'petals', village: 'leaves', temple: 'motes', court: 'shafts', castle: 'embers', battlefield: 'embers', night: 'fireflies', sea: 'spray', market: 'embers', snow: 'none' };
const SKY = { valley: 1, road: 1, field: 1, village: 1, sea: 1, castle: 1, temple: 1, snow: 0.6, night: 0, battlefield: 0.5, market: 0.5, court: 0 };
const FG_KIND = { valley: 'plum', road: 'bamboo', field: 'bamboo', village: 'plum', temple: 'pine', castle: 'pine', snow: 'pine', night: 'plum', market: 'lanterns' };
const PRT = Array.from({ length: 40 }, (_, k) => { S.setSeed(900 + k); return { x: S.R(0, 1), y: S.R(0, 1), v: S.R(0.6, 1.4), s: S.R(0.6, 1.4), p: S.R(0, 6.283) }; });
const wrap = (v, m) => ((v % m) + m) % m;
// world-space sky life (drawn over the plate, under the cast): drifting ink clouds + a flock of birds
let cloudC = null; function cloudCanvas() { if (cloudC) return cloudC; const c = mk(900, 260), g = c.getContext('2d'); S.setSeed(77);
  for (let k = 0; k < 9; k++) { const x = S.R(120, 780), y = S.R(90, 170), rx = S.R(90, 200), ry = S.R(30, 60); S.wash(g, Array.from({ length: 20 }, (_, j) => { const a = j / 20 * 6.283; return [x + Math.cos(a) * rx, y + Math.sin(a) * ry * (a < 3.14 ? 0.5 : 1)]; }), { alpha: 0.16, color: [70, 66, 60], blur: 6, layers: 1, mid: 0.6 }); }
  cloudC = c; return c; }
function skyLife(scene, t) { const k = SKY[scene] ?? 0.5; if (!k) return;
  const c = cloudCanvas(); for (let i = 0; i < 2; i++) { const x = wrap(i * PW * 0.6 + t * 22 * (i ? 1 : 0.6), PW + 900) - 900; ctx.globalAlpha = 0.8 * k; ctx.drawImage(c, x, PH * (0.08 + i * 0.1)); } ctx.globalAlpha = 1;
  if (scene === 'night' || scene === 'court') return;
  ctx.strokeStyle = 'rgba(22,20,18,.82)'; ctx.lineCap = 'round';
  const fl = Math.floor(t / 9), ft = t % 9; const dir = fl % 2 ? -1 : 1; // a flock crosses every 9 s
  for (let b = 0; b < 6; b++) { S.setSeed(400 + b + fl * 13); const bx = (dir > 0 ? -200 : PW + 200) + dir * ft * 210 + S.R(-90, 90) - b * 46 * dir, by = PH * 0.2 + S.R(-60, 60) + b * 14 + Math.sin(ft * 1.3 + b) * 12, s = S.R(0.8, 1.3), fl2 = Math.sin(t * 11 + b * 1.7) * 14 * s;
    ctx.lineWidth = 4.5 * s; ctx.beginPath(); ctx.moveTo(bx - 24 * s, by - fl2); ctx.quadraticCurveTo(bx - 10 * s, by - 6 * s, bx, by); ctx.quadraticCurveTo(bx + 10 * s, by - 6 * s, bx + 24 * s, by - fl2); ctx.stroke(); } }
// screen-space particles with parallax
function ambient(scene, t, cam) { const kind = AMB[scene] || 'motes'; if (kind === 'none') return;
  const px = -(cam.cx - PW / 2) * 0.35 * cam.z, py = -(cam.cy - PH / 2) * 0.2 * cam.z; ctx.save();
  if (kind === 'shafts') { for (let k = 0; k < 3; k++) { const x = W * (0.12 + 0.36 * k) + Math.sin(t * 0.4 + k) * 50 + px * 0.3, a = 0.13 + 0.05 * Math.sin(t * 0.9 + k * 2);
      const g = ctx.createLinearGradient(x, 0, x + 260, H); g.addColorStop(0, `rgba(255,250,236,${a})`); g.addColorStop(1, 'rgba(255,250,236,0)'); ctx.fillStyle = g;
      ctx.beginPath(); ctx.moveTo(x, -10); ctx.lineTo(x + 150, -10); ctx.lineTo(x + 560, H); ctx.lineTo(x + 330, H); ctx.closePath(); ctx.fill(); } }
  PRT.forEach((p, k) => {
    if (kind === 'petals' || kind === 'leaves') { if (k >= 12) return; const big = k % 5 === 0 ? 2.1 : 1, x = wrap(p.x * (W + 200) + px * big + t * 55 * p.v + Math.sin(t * 1.4 + p.p) * 34, W + 200) - 100, y = wrap(p.y * (H + 200) + t * 95 * p.v * big + py * big, H + 200) - 100, sz = 9 * p.s * big, rot = t * 2.2 * p.v + p.p;
      ctx.fillStyle = kind === 'petals' ? `rgba(222,128,138,${big > 1 ? 0.75 : 0.88})` : `rgba(38,34,30,${big > 1 ? 0.55 : 0.7})`; ctx.beginPath(); ctx.ellipse(x, y, kind === 'petals' ? sz : sz * 1.7, sz * (0.35 + 0.25 * Math.abs(Math.sin(rot))), rot, 0, 6.283); ctx.fill(); }
    else if (kind === 'embers') { if (k >= 14) return; const x = wrap(p.x * W + px + Math.sin(t * 2.2 + p.p) * 28, W), y = wrap(p.y * H * 1.2 - t * 150 * p.v + py, H * 1.2), fk = 0.55 + 0.45 * Math.sin(t * 13 + p.p * 5), r = 3.4 * p.s;
      ctx.fillStyle = `rgba(255,150,60,${0.16 * fk})`; ctx.beginPath(); ctx.arc(x, y, r * 4.5, 0, 6.283); ctx.fill();
      ctx.strokeStyle = `rgba(214,84,30,${0.45 * fk})`; ctx.lineWidth = r * 0.8; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(t * 2.2 + p.p) * 10, y + r * 7); ctx.stroke();
      ctx.fillStyle = `rgba(232,96,30,${0.95 * fk})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
    else if (kind === 'fireflies') { if (k >= 14) return; const x = wrap(p.x * W + Math.sin(t * 0.7 * p.v + p.p) * 70 + px, W), y = H * (0.3 + 0.45 * p.y) + Math.cos(t * 0.9 + p.p) * 50 + py, pu = Math.max(0, Math.sin(t * 2.1 * p.v + p.p));
      ctx.fillStyle = `rgba(255,228,120,${0.35 * pu})`; ctx.beginPath(); ctx.arc(x, y, 16, 0, 6.283); ctx.fill(); ctx.fillStyle = `rgba(255,244,190,${0.95 * pu})`; ctx.beginPath(); ctx.arc(x, y, 4, 0, 6.283); ctx.fill(); }
    else if (kind === 'spray') { if (k >= 30) return; const x = wrap(p.x * W + px + t * 30 * p.v, W), y = H * 0.62 + wrap(p.y * 600 - t * 80 * p.v, 600) + py, a = 0.8 * Math.sin(Math.PI * wrap(p.y * 600 - t * 80 * p.v, 600) / 600);
      ctx.fillStyle = `rgba(252,250,245,${a})`; ctx.beginPath(); ctx.arc(x, y, 3.5 * p.s, 0, 6.283); ctx.fill(); }
    else { if (k >= 14) return; const x = wrap(p.x * W + px * 0.6 + Math.sin(t * 0.5 + p.p) * 40 + t * 8, W), y = wrap(p.y * H + py * 0.6 - t * 14 * p.v, H);
      ctx.fillStyle = 'rgba(70,58,46,.32)'; ctx.beginPath(); ctx.arc(x, y, 2.6 * p.s, 0, 6.283); ctx.fill(); } });
  ctx.restore(); }
// foreground decor: an overhanging branch or lanterns in one top corner, swaying, with parallax
const fgCache = {}; function fgCanvas(kind) { if (fgCache[kind]) return fgCache[kind]; const c = mk(520, 400), g = c.getContext('2d'); S.setSeed(hash(kind) % 999 + 1);
  if (kind === 'lanterns') { g.strokeStyle = 'rgba(30,26,22,.9)'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 30); g.quadraticCurveTo(260, 90, 520, 40); g.stroke();
    [[110, 62], [330, 70]].forEach(([x, y], i) => { const h = 150 - i * 20, w = 92 - i * 10; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 30); g.stroke();
      S.wash(g, Array.from({ length: 24 }, (_, j) => { const a = j / 24 * 6.283; return [x + Math.cos(a) * w / 2, y + 30 + h / 2 + Math.sin(a) * h / 2]; }), { alpha: 1.6, color: [196, 52, 36], blur: 1, layers: 2, mid: 0.85 });
      for (let r = 1; r < 5; r++) ST(g, [[x - w / 2 + 4, y + 30 + h * r / 5], [x, y + 34 + h * r / 5], [x + w / 2 - 4, y + 30 + h * r / 5]], 2.5, { ink: 0.5, b: 3 });
      g.fillStyle = '#1c1a17'; g.fillRect(x - w / 4, y + 26, w / 2, 12); g.fillRect(x - w / 4, y + 26 + h, w / 2, 12); }); }
  else { const main = [[-10, 30], [140, 70], [270, 60], [400, 120], [510, 110]]; ST(g, main, 30, { dry: 0.45, b: 24 }); ST(g, [[270, 62], [330, 10], [400, -10]], 14, { b: 12 }); ST(g, [[150, 72], [200, 160], [250, 200]], 12, { b: 10 });
    const pts = [[90, 50], [180, 80], [240, 170], [290, 55], [350, 20], [380, 105], [460, 120], [500, 100], [220, 120], [330, 90]];
    if (kind === 'plum') pts.forEach(([x, y], i) => { const r = S.R(12, 18); for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283 + i; S.wash(g, Array.from({ length: 12 }, (_, j) => { const b = j / 12 * 6.283; return [x + Math.cos(a) * r * 0.9 + Math.cos(b) * r * 0.62, y + Math.sin(a) * r * 0.9 + Math.sin(b) * r * 0.62]; }), { alpha: 1.1, color: [206, 70, 74], blur: 0.6, layers: 1, mid: 0.8 }); }
      g.fillStyle = '#2a1a14'; for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283; g.beginPath(); g.arc(x + Math.cos(a) * 5, y + Math.sin(a) * 5, 1.8, 0, 6.283); g.fill(); } });
    if (kind === 'pine') pts.slice(0, 7).forEach(([x, y]) => { S.wash(g, Array.from({ length: 16 }, (_, j) => { const b = j / 16 * 6.283; return [x + Math.cos(b) * 70, y + 14 + Math.sin(b) * 26]; }), { alpha: 0.35, color: [40, 52, 40], blur: 4, layers: 1, mid: 0.6 });
      for (let k = 0; k < 16; k++) { const a = Math.PI * (0.05 + 0.9 * k / 15); ST(g, [[x, y], [x - Math.cos(a) * 66, y + Math.sin(a) * 24 + 6]], 3, { ink: 0.85, b: 3, dry: 0.2 }); } });
    if (kind === 'bamboo') pts.forEach(([x, y], i) => { for (let k = 0; k < 3; k++) { const a = 0.6 + k * 0.35 + (i % 2) * 0.2, l = S.R(110, 160); S.stroke(g, [[x, y], [x + Math.cos(a) * l * 0.5, y + Math.sin(a) * l * 0.5 + 6], [x + Math.cos(a) * l, y + Math.sin(a) * l]], { width: 20, ink: 0.88, dry: 0.3, bristles: 14, taper: [0.05, 0.9] }); } }); }
  fgCache[kind] = c; return c; }
let mistC = null; function mistCanvas() { if (mistC) return mistC; const c = mk(W * 2, 420), g = c.getContext('2d'); S.setSeed(31); S.mist(g, W * 2, 220, 190, 0.85); mistC = c; return c; }
function foreground(shot, t, cam) { const scene = shot.scene || 'field', kind = (ART && IMG['plate:' + scene]) ? null : FG_KIND[scene]; // the painted plates bring their own trees
  if (scene !== 'court' && shot.shot !== 'close') { const m = mistCanvas(), ox = -wrap(t * 26 + (cam.cx - PW / 2) * 0.5, W); ctx.globalAlpha = 0.4; ctx.drawImage(m, ox, H - 470); ctx.globalAlpha = 1; }
  if (!kind || shot.shot === 'insert') return; const c = fgCanvas(kind), left = hash(scene + ep.title) % 2 === 0, ox = -(cam.cx - PW / 2) * 0.25, sway = Math.sin(t * 1.2 + (left ? 0 : 1)) * 0.022, sc = 1 + Math.min(0.35, (cam.z - 1) * 0.12);
  ctx.save(); ctx.translate(left ? -30 + ox : W + 30 + ox, -20); ctx.rotate(left ? sway : -sway); ctx.scale(left ? sc : -sc, sc); ctx.drawImage(c, 0, 0); ctx.restore(); }
// paper grain + scroll vignette
let vigC = null, grainC = []; function finish(t) { if (!vigC) { vigC = mk(W, H); const g = vigC.getContext('2d'), rg = g.createRadialGradient(W / 2, H * 0.46, H * 0.28, W / 2, H / 2, H * 0.72); rg.addColorStop(0, 'rgba(60,44,30,0)'); rg.addColorStop(1, 'rgba(60,44,30,0.24)'); g.fillStyle = rg; g.fillRect(0, 0, W, H);
    for (let k = 0; k < 3; k++) { const c = mk(W / 2, H / 2), gg = c.getContext('2d'), img = gg.createImageData(W / 2, H / 2), d = img.data; S.setSeed(50 + k); for (let i = 0; i < d.length; i += 4) { const v = S.rnd() < 0.5 ? 0 : 255; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = S.rnd() * 13; } gg.putImageData(img, 0, 0); grainC.push(c); } }
  ctx.drawImage(vigC, 0, 0); ctx.drawImage(grainC[Math.floor(t * FPS / 2) % 3], 0, 0, W, H); }
// scene changes: a big brush stroke sweeps across the frame
let wipeC = null; function wipeCanvas() { if (wipeC) return wipeC; const c = mk(1500, 900), g = c.getContext('2d'); S.setSeed(12); S.stroke(g, [[60, 520], [500, 430], [1000, 470], [1440, 380]], { width: 720, ink: 0.95, dry: 0.55, bristles: 60, taper: [0.08, 0.5] }); wipeC = c; return c; }
function wipe(shot, t) { if (!shot.wipe) return; const k = (t - shot.start) / 0.34; if (k < 0 || k > 1) return; const c = wipeCanvas(), e = k * k * (3 - 2 * k);
  ctx.save(); ctx.translate(lerp(-1700, W + 300, e), H / 2); ctx.rotate(-0.22); ctx.drawImage(c, 0, -450); ctx.restore(); }
// numbers and callouts slam in as a red brush stamp
const CALLOUTS = []; shots.forEach(s => { if (!s.part && s.callout) CALLOUTS.push({ t: s.start + 0.05, text: String(s.callout) }); });
const HOOK = null; /* the painted opening title was removed at Sonny's request (2026-12-02); hook_text is ignored */ const HOOK_END = HOOK ? Math.max(...shots.filter(s => (s.fxStart ?? s.start) === HOOK.start).map(s => s.end)) : 0;
words.forEach(w => { if (/\d/.test(w.word) && !CALLOUTS.some(c => Math.abs(c.t - w.start) < 1.3) && !(HOOK && w.start < HOOK_END)) CALLOUTS.push({ t: w.start, text: w.word.replace(/[^\w,]/g, '').replace(/,$/, '') }); });
CALLOUTS.sort((a, b) => a.t - b.t);
window.CALLOUTS = CALLOUTS.map(c => c.t); window.HOOK_T = HOOK ? HOOK.start : null;
const coCache = {}; function drawCallout(t) { let c = null; for (const x of CALLOUTS) if (x.t <= t && t < x.t + 1.15) c = x; if (!c) return; const since = t - c.t;
  if (!coCache[c.text]) { const cv = mk(W, 440), g = cv.getContext('2d'); S.setSeed(hash(c.text) % 999 + 1); let size = /^[\d,]+$/.test(c.text) ? 230 : Math.min(150, Math.floor(900 / (0.56 * c.text.length))); g.font = `${size}px Mincho`; const w = g.measureText(c.text).width; if (w > 900) size = Math.floor(size * 900 / w);
    S.splatter(g, W / 2 - 300, 250, 0.9, 18, [180, 40, 30]); S.splatter(g, W / 2 + 320, 170, 0.6, 12, [180, 40, 30]);
    S.stroke(g, [[W / 2 - 330, 360], [W / 2, 345], [W / 2 + 340, 352]], { width: 26, ink: 0.9, dry: 0.5, bristles: 16, color: [180, 40, 30], taper: [0.05, 0.7] });
    S.inkText(g, c.text, W / 2, 320, size, 'Mincho', { dry: 300, halo: 0.95, color: 'rgba(178,38,28,0.97)' }); coCache[c.text] = cv; }
  const sc = since < 0.14 ? 1.7 - 0.7 * ease(since / 0.14) : 1, a = since > 0.9 ? 1 - (since - 0.9) / 0.25 : 1;
  ctx.save(); ctx.globalAlpha = Math.max(0, a); ctx.translate(W / 2, 400); ctx.scale(sc, sc); ctx.rotate(-0.04); ctx.drawImage(coCache[c.text], -W / 2, -260); ctx.restore(); }
// hook title: the hook's key words painted big over a red sun in the opening shot (*word* = red)
let hookC = null; function hookCanvas() { if (hookC) return hookC; const c = mk(W, 640), g = c.getContext('2d'); S.setSeed(hash(HOOK.hook_text) % 999 + 1);
  S.sun(g, W / 2, 300, 230); S.splatter(g, W / 2 + 250, 150, 0.8, 16, [180, 40, 30]); S.splatter(g, W / 2 - 280, 430, 0.7, 12, [20, 18, 16]);
  const toks = String(HOOK.hook_text).split(/\s+/).map(w => ({ red: /^\*.*\*[!?.,]*$/.test(w), w: w.replace(/\*/g, '') })); const lines = [[]]; let len = 0;
  for (const tk of toks) { if (len && len + tk.w.length > 15) { lines.push([]); len = 0; } lines[lines.length - 1].push(tk); len += tk.w.length + 1; }
  let size = lines.length > 2 ? 128 : 156; g.font = `${size}px Potta`; const widest = Math.max(...lines.map(l => g.measureText(l.map(t => t.w).join(' ')).width)); if (widest > 980) size = Math.floor(size * 980 / widest);
  g.font = `${size}px Potta`; const sp = g.measureText(' ').width, y0 = 300 - (lines.length - 1) * size * 0.55 + size * 0.36;
  lines.forEach((l, i) => { const lw = g.measureText(l.map(t => t.w).join(' ')).width; let x = W / 2 - lw / 2;
    for (const tk of l) { S.inkText(g, tk.w, x, y0 + i * size * 1.1, size, 'Potta', { align: 'left', dry: 260, halo: 1, color: tk.red ? 'rgba(178,38,28,0.98)' : 'rgba(18,16,14,0.97)' }); x += g.measureText(tk.w).width + sp; } });
  hookC = c; return c; }
function drawHook(t) { if (!HOOK || t < HOOK.start || t > HOOK_END + 0.2) return; const since = t - HOOK.start, u = 0.45 + 0.55 * ease(since / 0.25), c = hookCanvas();
  const a = t > HOOK_END - 0.15 ? Math.max(0, 1 - (t - HOOK_END + 0.15) / 0.35) : 1, sc = (since < 0.18 ? 1.25 - 0.25 * ease(since / 0.18) : 1) * (1 + 0.03 * Math.sin(t * 2.4));
  ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, 470); ctx.scale(sc, sc); ctx.beginPath(); ctx.rect(-W / 2, -320, W * u, 640); ctx.clip(); ctx.drawImage(c, -W / 2, -320); ctx.restore(); }
// reveal focus lines (manga-style, in ink) and flying ink droplets
function focusLines(since, seed) { if (since > 0.45) return; ctx.save(); ctx.globalAlpha = 0.6 * (1 - since / 0.45); ctx.fillStyle = 'rgb(20,18,16)'; S.setSeed(seed);
  for (let k = 0; k < 40; k++) { const a = S.R(0, 6.283), da = S.R(0.006, 0.016), r0 = S.R(560, 760) + since * 260, r1 = 1300; ctx.beginPath(); ctx.moveTo(W / 2 + Math.cos(a - da) * r1, H / 2 + Math.sin(a - da) * r1); ctx.lineTo(W / 2 + Math.cos(a + da) * r1, H / 2 + Math.sin(a + da) * r1); ctx.lineTo(W / 2 + Math.cos(a) * r0, H / 2 + Math.sin(a) * r0); ctx.fill(); } ctx.restore(); }
function droplets(shot, since) { if (since > 0.75) return; const ox = W * (0.2 + (shot.i % 3) * 0.3), oy = H * 0.32; S.setSeed(shot.i + 31); ctx.fillStyle = 'rgb(18,16,14)';
  for (let k = 0; k < 26; k++) { const a = S.R(0, 6.283), v = S.R(500, 1500), x = ox + Math.cos(a) * v * since, y = oy + Math.sin(a) * v * since + 1800 * since * since, r = S.R(3, 11) * (1 - since / 0.75); ctx.beginPath(); ctx.ellipse(x, y, r * 1.6, r, a, 0, 6.283); ctx.fill(); } }

// ---------- frame ----------
let lastKey = null;
function filmSrc(shot, t) { const id = shot.wn ?? shot.i, t0 = shot.fxStart ?? shot.start; const fr = FILM.shots[String(id)] || [1]; const want = 1 + Math.floor((t - t0) * (FILM.fps || 24) + 1e-6);
  let f = fr[0]; for (const v of fr) { if (v <= want) f = v; else break; } return Q.get('ep') + '/' + ep.film + '/' + id + '/' + String(f).padStart(4, '0') + '.jpg'; }
async function filmLoad(t) { const idx = shots.findIndex(s => t >= s.start && t < s.end); const shot = shots[idx === -1 ? shots.length - 1 : idx]; const src = filmSrc(shot, t);
  const mix = filmMix(idx, t); if (!FILMC[src] || (mix && !FILMC[mix[0]])) { const keep = {}; for (const k of [src, mix && mix[0]]) if (k) keep[k] = FILMC[k] || await loadImg(k); for (const k of Object.keys(FILMC)) delete FILMC[k]; Object.assign(FILMC, keep); } return FILMC[src]; }
// stickman films melt from one take into the next over four frames ("cut": true on a shot's film block: a hard cut)
function filmMix(idx, t) { if (ep.figures !== 'stick' || idx < 1) return null; const s = shots[idx], p = shots[idx - 1]; if ((s.wn ?? s.i) === (p.wn ?? p.i) || (s.film && s.film.cut)) return null; const a = 1 - (t - (s.fxStart ?? s.start)) * 24 / 4; return a > .05 && a <= 1 ? [filmSrc(p, p.end - 1e-3), a] : null; }
const frameSync = (t, q = 0.92) => {
  const idx = shots.findIndex(s => t >= s.start && t < s.end); const shot = shots[idx === -1 ? shots.length - 1 : idx];
  const ph = Math.floor(t * FPS / 2) % 3; const key = shot.i + ':' + Math.floor(t * FPS / 2); // characters re-inked on twos = living line
  const pl = FILM ? null : plate(shot.scene || 'field'); const anchors = {};
  const PR = window.PROF || (window.PROF = { layer: 0, comp: 0, enc: 0, n: 0 }); let tA = performance.now();
  if (FILM) { const cap = (() => { let c = null; for (const ch of chunks) { if (ch.start <= t) c = ch; else break; } return c && t <= c.end + 0.6 ? c.text : null; })();
    window.LAST = { t, shot: { i: shot.i, n: shot.wn, part: shot.part || 0, scene: shot.scene || 'film', shot: shot.shot || 'medium', focus: null, start: shot.start, end: shot.end, words: shot.words || '' }, cam: { cx: PW / 2, cy: PH / 2, z: 1 }, W, H, PW, PH, ground: 0, ents: [], film: true,
      caption: cap ? { text: cap, cx: W / 2, cy: 1520, w: 900, h: 150 } : null, callout: CALLOUTS.some(x => x.t <= t && t < x.t + 1.15) ? { cx: W / 2, cy: 400, w: 900, h: 300 } : null };
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#f1ebde'; ctx.fillRect(0, 0, W, H); const im = FILMC[filmSrc(shot, t)];
    if (im) { ctx.imageSmoothingQuality = 'high'; ctx.drawImage(im, 0, 0, W, H); const mx = filmMix(idx, t); if (mx && FILMC[mx[0]]) { ctx.save(); ctx.globalAlpha = Math.min(1, mx[1] * .8); ctx.drawImage(FILMC[mx[0]], 0, 0, W, H); ctx.restore(); } }
    fx(shot, t); finish(t); drawStamp(HOOK ? t - HOOK_END : t); drawHook(t); drawCallout(t); drawCaption(t);
    octx.drawImage(main, 0, 0, OW, OH); return out.toDataURL('image/jpeg', q).split(',')[1]; }
  if (key !== lastKey) { lctx.clearRect(0, 0, PW, PH); ENT = []; PEOPLE = [];
    for (const p of shot.props || []) { const a = drawProp(lctx, p, t, shot); anchors[p.id || p.type] = { x: a.x, y: a.y }; }
    for (const c of shot.cast || []) { const a = drawPerson(lctx, c, t, shot, ph); anchors[c.id] = { x: a.x, y: a.foot != null && VIEWS[shot.scene] ? a.foot - 150 * a.sc / 1.15 : groundY(shot.scene) - 150, headY: a.y + 40, person: true, hand: a.hand, foot: a.foot, sc: a.sc }; }
    lastKey = key; layer.anchors = anchors; layer.ents = ENT; layer.people = PEOPLE; }
  let tB = performance.now(); PR.layer += tB - tA;
  const cam = camera(shot, t, layer.anchors || anchors);
  // what the post-render tester (engine/qa.mjs) inspects: the shot, the camera and every person and prop in world coordinates
  const cap = (() => { let c = null; for (const ch of chunks) { if (ch.start <= t) c = ch; else break; } return c && t <= c.end + 0.6 ? c.text : null; })();
  window.LAST = { t, shot: { i: shot.i, n: shot.wn, part: shot.part || 0, scene: shot.scene || 'field', shot: shot.shot || 'medium', focus: shot.focus || null, start: shot.start, end: shot.end, words: shot.words || '' }, cam, W, H, PW, PH, ground: groundY(shot.scene), ents: layer.ents || [], caption: cap ? { text: cap, cx: W / 2, cy: 1520, w: 900, h: 150 } : null, callout: CALLOUTS.some(x => x.t <= t && t < x.t + 1.15) ? { cx: W / 2, cy: 400, w: 900, h: 300 } : null };
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#f1ebde'; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(cam.z, cam.z); ctx.translate(-cam.cx, -cam.cy); let q1 = performance.now(); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(pl, 0, 0, PW, PH); skyLife(shot.scene || 'field', t); let q2 = performance.now(); ctx.drawImage(layer, 0, 0); for (const pp of layer.people || []) { ctx.save(); ctx.translate(pp.x, pp.y); ctx.rotate(pp.sway);
    if (pp.img) { if (pp.shadow) { ctx.save(); ctx.fillStyle = 'rgba(70,60,48,0.16)'; ctx.filter = 'blur(6px)'; ctx.beginPath(); ctx.ellipse(0, -4, pp.w * 0.42, 16, 0, 0, 6.283); ctx.fill(); ctx.restore(); }
      if (pp.flip) ctx.scale(-1, 1); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(pp.img, -pp.w / 2, -pp.h, pp.w, pp.h); }
    else { const k = pp.spr.k || 1; ctx.drawImage(pp.spr, -SFX * k, -SFY * k, SW * k, SH * k); } ctx.restore(); }
    const fg = TOWN && IMG['fg:' + (shot.scene || 'field')]; if (fg) ctx.drawImage(fg, 0, 0, PW, PH); ctx.restore(); ambient(shot.scene || 'field', t, cam); foreground(shot, t, cam); let q3 = performance.now();
  fx(shot, t); finish(t); let q4 = performance.now(); drawStamp(HOOK ? t - HOOK_END : t); drawHook(t); drawCallout(t); drawCaption(t); let q5 = performance.now(); PR.pl = (PR.pl || 0) + q2 - q1; PR.ly = (PR.ly || 0) + q3 - q2; PR.fx = (PR.fx || 0) + q4 - q3; PR.cap = (PR.cap || 0) + q5 - q4;
  octx.drawImage(main, 0, 0, OW, OH); let tC = performance.now(); PR.comp += tC - tB; const d = out.toDataURL('image/jpeg', q).split(',')[1]; PR.enc += performance.now() - tC; PR.n++; return d;
};
window.frame = FILM ? async (t, q) => { await filmLoad(t); return frameSync(t, q); } : frameSync;
if (!FILM) for (const s of new Set(shots.map(s => s.scene || 'field'))) plate(s); // paint every plate up front
window.READY = true;
})();
