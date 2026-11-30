// Japan in Ink stage: painted sumi-e plates + brush characters, fast cuts, word-timed captions.
// Same API as the 3D stage: window.READY, EPISODE_DURATION, SHOTS, frame(t, quality) -> base64 JPEG.
(async () => {
const Q = new URLSearchParams(location.search); const SCALE = parseFloat(Q.get('scale') || '1');
const W = 1080, H = 1920, OW = Math.round(W * SCALE / 2) * 2, OH = Math.round(H * SCALE / 2) * 2;
const ep = await (await fetch(Q.get('ep') + '/episode.json')).json();
let words = null; try { const r = await fetch(Q.get('ep') + '/words.json'); words = r.ok ? await r.json() : null; } catch (e) { words = null; }
await document.fonts.load('100px Potta'); await document.fonts.load('100px Mincho');
const S = Sumi; const FPS = 30;
const ease = k => 1 - Math.pow(1 - Math.min(1, Math.max(0, k)), 3), lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const hash = (str) => { let h = 2166136261; for (const ch of String(str)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };
const hex = (c, d) => { c = c || d; if (Array.isArray(c)) return c; const n = parseInt(c.replace('#', ''), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };

// ---------- word timing (same rules as the 3D stage) ----------
const tokenize = s => String(s || '').replace(/[“”]/g, '"').split(/\s+/).filter(Boolean);
if (!words) { words = []; let t = 0.05; for (const w of tokenize(ep.voiceover)) { const d = 0.11 + 0.034 * w.replace(/[^a-z0-9]/gi, '').length; words.push({ word: w, start: t, end: t + d }); t += d + (/[.!?]["”]?$/.test(w) ? 0.22 : /[,;:]$/.test(w) ? 0.08 : 0.01); } }
const DURATION = ep.duration || (words.length ? words[words.length - 1].end + 0.8 : 10); window.EPISODE_DURATION = DURATION;
let wi = 0; let shots = ep.shots.map(s => { const n = Math.max(1, tokenize(s.words).length); const start = words[Math.min(wi, words.length - 1)]?.start ?? 0; wi += n; return { ...s, start }; });
shots.forEach((s, i) => { s.end = i + 1 < shots.length ? shots[i + 1].start : DURATION; }); shots[0].start = 0;
// pacing: no shot holds longer than ~1.2 s; long ones are split into new framings of the same moment
const MAX = ep.max_shot_seconds || 1.6, NEXT = { wide: 'medium', medium: 'close', close: 'medium', insert: 'medium', title: 'medium' };
for (let i = 0; i < shots.length; i++) { const s = shots[i], d = s.end - s.start; if (d <= MAX * 1.3) continue; const parts = Math.ceil(d / MAX), len = d / parts, out = [];
  for (let k = 0; k < parts; k++) { const c = { ...s, start: s.start + k * len, end: s.start + (k + 1) * len, part: k, fxStart: s.start };
    if (k > 0) { let sh = s.shot || 'medium'; for (let j = 0; j < k; j++) sh = NEXT[sh] || 'medium'; c.shot = sh; c.sfx = []; c.fx = []; if (sh === 'close' && !c.focus) c.focus = (s.cast || [])[k % Math.max(1, (s.cast || []).length)]?.id; } out.push(c); }
  shots.splice(i, 1, ...out); i += parts - 1; }
shots.forEach((s, i) => { s.i = i; });
window.SHOTS = shots.map(s => ({ n: s.n, start: s.start, end: s.end, sfx: s.part ? [] : (s.sfx || []), effects: s.part ? [] : (s.fx || []) }));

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
    roofHouse(g, P(0.18), GY - 30, 300, 200, true); roofHouse(g, P(0.82), GY - 40, 320, 210, true); roofHouse(g, P(0.5), GY - 190, 220, 140, true); S.mist(g, PW, GY - 140, 60, 0.5); groundLine(g, PW, GY); },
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
  market(g) { S.mountains(g, PW, { y: PH * 0.38, amp: 200, freq: 0.003, phase: 17, alpha: 0.2, blur: 9, fade: PH * 0.5, sharp: 1.6 }); S.mist(g, PW, PH * 0.48, 150, 0.9);
    [[0.2, 0.72], [0.8, 0.74], [0.5, 0.6]].forEach(([fx], i) => { roofHouse(g, P(fx), GY - (i === 2 ? 170 : 20), i === 2 ? 240 : 340, i === 2 ? 150 : 230, false);
      const x = P(fx), y = GY - (i === 2 ? 170 : 20) - (i === 2 ? 150 : 230); for (let k = -1; k <= 1; k += 2) { const lx = x + k * 120; S.stroke(g, [[lx, y + 10], [lx, y + 50]], { width: 3, ink: 0.9, bristles: 3 }); S.wash(g, Array.from({ length: 16 }, (_, j) => { const a = j / 16 * 6.283; return [lx + Math.cos(a) * 26, y + 90 + Math.sin(a) * 38]; }), { alpha: 1.3, color: [190, 56, 36], blur: 1, layers: 1, mid: 0.9 }); } });
    groundLine(g, PW, GY); },
};
const plates = {}; function plate(name) { if (!SCENES[name]) name = 'field'; if (plates[name]) return plates[name]; const c = mk(), g = c.getContext('2d'); S.setSeed(hash(name + (ep.title || '')) % 100000 + 1); S.paper(g, PW, PH); SCENES[name](g); plates[name] = c; return c; }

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
  stand: { arms: [115, 95, 65, 85], legs: [100, 92, 80, 88] }, point: { arms: [120, 100, -5, -10] }, shock: { arms: [-130, -100, -50, -80], legs: [110, 100, 70, 80] },
  think: { arms: [115, 95, 40, -130] }, laugh: { arms: [160, 120, 20, 60] }, give: { arms: [130, 105, -15, -5] }, hold: { arms: [150, 115, -40, -60] },
  shrug: { arms: [160, -150, 20, -30] }, angry: { arms: [115, 95, -60, -100] }, cheer: { arms: [-120, -100, -60, -80] }, bow: { arms: [100, 90, 80, 90], lean: 38 },
  wave: { arms: [115, 95, -50, -95] }, scared: { arms: [150, -160, 30, -20], legs: [110, 100, 70, 80] }, sneak: { arms: [160, 130, 30, 10], lean: 20 },
  walk: { arms: [100, 90, 80, 90], cycle: 1 }, run: { arms: [130, 60, 40, -30], cycle: 2, lean: 16 },
};
const FACES = { neutral: {}, worried: { brow: 'worried', mouth: 'o' }, sly: { brow: 'sly', mouth: 'smirk' }, shock: { brow: 'worried', mouth: 'o' }, happy: { mouth: 'smile' },
  angry: { brow: 'angry', mouth: 'grit' }, proud: { brow: 'sly', mouth: 'smile' }, bored: { mouth: 'flat' }, sad: { brow: 'worried', mouth: 'flat' } };
const mirror = a => 180 - a;
// Characters are painted once per (pose, face, boil drawing, walk phase) into a small sprite and reused:
// rasterising thousands of bristle stamps every frame was 90% of the render time.
const SPR = new Map(), SW = 760, SH = 1000, SFX = SW / 2, SFY = SH - 60;
function drawPerson(g, c, t, shot, ph) {
  const def = CAST[c.id] || { ...TYPES[c.type || 'farmer'], robe: hex(null, (TYPES[c.type || 'farmer']).robe), obi: hex(null, '#b4302a') };
  const pose = POSES[c.pose] || POSES.stand; let arms = [...(pose.arms || POSES.stand.arms)], legs = [...(pose.legs || POSES.stand.legs)];
  const lt = t - shot.start, seed = hash(c.id) % 7; let x = P(c.x ?? 0.5); let cyc = 0;
  if (pose.cycle) { const sp = pose.cycle * 7; cyc = Math.floor(((t * sp) / (2 * Math.PI)) * 8) % 8; const a = Math.sin(cyc / 8 * 2 * Math.PI) * (pose.cycle > 1 ? 32 : 20);
    legs = [90 + a, 95 + a * 0.4, 90 - a, 95 - a * 0.4]; if (pose.cycle > 1) { arms[0] += a; arms[2] -= a; } x += (c.facing === 'left' ? -1 : 1) * lt * (pose.cycle > 1 ? 260 : 110); }
  // idle life: alternate between two arm settings with the boil drawing, plus a body bob and sway at blit time
  const wob = ph === 1 ? 5 : ph === 2 ? -4 : 0; arms[2] += wob; arms[0] -= wob * 0.6;
  if (c.facing === 'left') { arms = [mirror(arms[2]), mirror(arms[3]), mirror(arms[0]), mirror(arms[1])]; legs = [mirror(legs[2]), mirror(legs[3]), mirror(legs[0]), mirror(legs[1])]; }
  const face = FACES[c.face] || {}; const sc = (c.scale || def.scale || 1) * 1.15;
  const key = [c.id, c.pose, c.face, c.facing, c.holds, sc, ph, cyc].join('|');
  let spr = SPR.get(key);
  if (!spr) { spr = document.createElement('canvas'); spr.width = SW; spr.height = SH; const sg = spr.getContext('2d');
    const o = { robe: def.robe, obi: def.obi, hat: def.hat, long: def.long, daisho: def.daisho, spear: def.spear, brush: def.brush, fan: c.fan ?? (def.fan && c.pose !== 'give' && c.pose !== 'hold'),
      arms, legs, look: c.facing === 'left' ? 'left' : 'right', lean: (pose.lean || 0) * (c.facing === 'left' ? -1 : 1), ...face, dry: 0.3 };
    if (c.holds) o.holdItem = (gg, hand, s) => propInHand(gg, c.holds, c.facing === 'left' ? hand.L : hand.R, s, c.facing === 'left' ? -1 : 1);
    S.setSeed(hash(c.id) % 1000 + ph * 7919); S.person(sg, SFX, SFY, sc, o);
    sg.getImageData(0, 0, 1, 1); // force the raster now, once
    SPR.set(key, spr); if (SPR.size > 90) SPR.delete(SPR.keys().next().value); }
  const bob = Math.sin(t * 7 + seed) * 4, sway = Math.sin(t * 3 + seed) * 0.018, fy = GY + 5 + (c.y || 0) * PH;
  g.save(); g.translate(x, fy - Math.abs(bob)); g.rotate(sway); g.drawImage(spr, -SFX, -SFY); g.restore();
  return { x, y: fy - 360 * sc };
}
function propInHand(g, type, e, s, dir) {
  if (type === 'sword') { const a = dir > 0 ? -18 : 198; const r = a * Math.PI / 180, t = [e[0] + Math.cos(r) * 190 * s, e[1] + Math.sin(r) * 190 * s]; S.stroke(g, [[e[0] - Math.cos(r) * 40 * s, e[1] - Math.sin(r) * 40 * s], e], { width: 13 * s, ink: 1, bristles: 10 }); S.stroke(g, [e, t], { width: 8 * s, ink: 0.75, bristles: 10, taper: [0.02, 0.6] }); }
  else if (type === 'scroll') { S.wash(g, [[e[0] - 10 * s, e[1] - 90 * s], [e[0] + 70 * s * dir, e[1] - 90 * s], [e[0] + 70 * s * dir, e[1] + 70 * s], [e[0] - 10 * s, e[1] + 70 * s]], { alpha: 0.25, color: [170, 140, 90], blur: 1, layers: 1, mid: 0.9 }); for (let k = 0; k < 4; k++) S.stroke(g, [[e[0] + (8 + k * 15) * s * dir, e[1] - 75 * s], [e[0] + (8 + k * 15) * s * dir, e[1] + 50 * s]], { width: 4 * s, ink: 0.8, bristles: 4, dry: 0.5 }); }
  else if (type === 'coin') { g.fillStyle = 'rgba(214,170,60,.95)'; g.beginPath(); g.ellipse(e[0] + 10 * s * dir, e[1] - 20 * s, 18 * s, 28 * s, 0, 0, 6.283); g.fill(); S.stroke(g, Array.from({ length: 14 }, (_, k) => [e[0] + 10 * s * dir + Math.cos(k * 0.5) * 18 * s, e[1] - 20 * s + Math.sin(k * 0.5) * 28 * s]), { width: 4 * s, ink: 0.9, bristles: 4 }); }
  else if (type === 'cup') { S.wash(g, [[e[0] - 22 * s, e[1] - 34 * s], [e[0] + 22 * s, e[1] - 34 * s], [e[0] + 14 * s, e[1]], [e[0] - 14 * s, e[1]]], { alpha: 1.2, color: [60, 70, 60], blur: 1, layers: 1, mid: 0.9 }); }
  else if (type === 'gun') { S.stroke(g, [[e[0] - 50 * s * dir, e[1] + 20 * s], [e[0] + 200 * s * dir, e[1] - 40 * s]], { width: 10 * s, ink: 1, bristles: 8 }); }
  else if (type === 'letter') { S.wash(g, [[e[0], e[1] - 30 * s], [e[0] + 60 * s * dir, e[1] - 30 * s], [e[0] + 60 * s * dir, e[1] + 10 * s], [e[0], e[1] + 10 * s]], { alpha: 0.3, color: [200, 190, 160], blur: 1, layers: 1 }); }
  else if (type === 'lantern') { S.stroke(g, [e, [e[0], e[1] + 40 * s]], { width: 3 * s, ink: 1, bristles: 3 }); S.wash(g, Array.from({ length: 14 }, (_, j) => { const a = j / 14 * 6.283; return [e[0] + Math.cos(a) * 24 * s, e[1] + 76 * s + Math.sin(a) * 34 * s]; }), { alpha: 1.3, color: [200, 60, 36], blur: 1, layers: 1, mid: 0.9 }); }
}
// ---------- props ----------
function drawProp(g, p, t, shot) {
  const x = P(p.x ?? 0.5), y = GY + 5 + (p.y || 0) * PH, s = p.size || 1, lt = t - (shot.fxStart ?? shot.start); S.setSeed(hash(p.type + (p.x ?? 0)) % 9999 + 1);
  if (p.type === 'cart' || p.type === 'cart_swords') { S.wash(g, [[x - 170 * s, y - 120 * s], [x + 170 * s, y - 120 * s], [x + 150 * s, y - 60 * s], [x - 150 * s, y - 60 * s]], { alpha: 0.7, color: [92, 64, 40], blur: 1.5, layers: 1, mid: 0.8 });
    S.stroke(g, [[x - 172 * s, y - 120 * s], [x + 172 * s, y - 120 * s]], { width: 9 * s, ink: 0.95, bristles: 12, dry: 0.3 }); S.stroke(g, [[x - 150 * s, y - 60 * s], [x + 150 * s, y - 60 * s]], { width: 8 * s, ink: 0.95, bristles: 12 }); S.stroke(g, [[x + 165 * s, y - 100 * s], [x + 320 * s, y - 62 * s]], { width: 9 * s, ink: 0.95, bristles: 10 });
    if (p.type === 'cart_swords') { const n = Math.round(lerp(p.from ?? 14, p.to ?? 14, ease(lt / 1.2))); for (let i = 0; i < n; i++) { const x0 = x + S.R(-140, 140) * s, a = (S.rnd() < 0.5 ? S.R(-2.85, -2.4) : S.R(-0.75, -0.3)), l = S.R(150, 220) * s, y0 = y - 122 * s - S.R(0, 24) * s; S.stroke(g, [[x0, y0], [x0 + Math.cos(a) * l, y0 + Math.sin(a) * l]], { width: 7 * s, ink: 0.9, bristles: 8, taper: [0.03, 0.6] }); } }
    const wr = 62 * s, wx = x - 80 * s, wy = y - 40 * s, rot = (p.moving ? lt * 4 : 0); S.stroke(g, Array.from({ length: 30 }, (_, i) => { const a = -1.5 + (i / 29) * 6.5; return [wx + Math.cos(a) * wr, wy + Math.sin(a) * wr]; }), { width: 12 * s, ink: 0.95, dry: 0.4, bristles: 14 });
    for (let k = 0; k < 4; k++) { const a = k * 0.785 + rot; S.stroke(g, [[wx - Math.cos(a) * wr, wy - Math.sin(a) * wr], [wx + Math.cos(a) * wr, wy + Math.sin(a) * wr]], { width: 5 * s, ink: 0.9, bristles: 5 }); } }
  else if (p.type === 'swords_pile' || p.type === 'weapons_pile') { const n = Math.round(lerp(p.from ?? 30, p.to ?? 30, ease(lt / 1.2))); for (let i = 0; i < n; i++) { const x0 = x + S.R(-260, 260) * s * (1 - i / n * 0.6), y0 = y - (i / n) * 220 * s, a = S.R(-0.4, 0.4) + (S.rnd() < 0.5 ? Math.PI : 0), l = S.R(180, 260) * s; S.stroke(g, [[x0, y0], [x0 + Math.cos(a) * l, y0 + Math.sin(a) * l]], { width: 8 * s, ink: S.R(0.7, 1), bristles: 8, taper: [0.03, 0.6] }); } }
  else if (p.type === 'notice' || p.type === 'sign') { S.stroke(g, [[x - 120 * s, y], [x - 120 * s, y - 420 * s]], { width: 12 * s, ink: 0.9, bristles: 10 }); S.stroke(g, [[x + 120 * s, y], [x + 120 * s, y - 420 * s]], { width: 12 * s, ink: 0.9, bristles: 10 });
    S.wash(g, [[x - 150 * s, y - 420 * s], [x + 150 * s, y - 420 * s], [x + 150 * s, y - 230 * s], [x - 150 * s, y - 230 * s]], { alpha: 0.35, color: [170, 140, 90], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, [[x - 180 * s, y - 430 * s], [x, y - 470 * s], [x + 180 * s, y - 430 * s]], { width: 14 * s, ink: 1, bristles: 14 });
    for (let k = 0; k < 8; k++) S.stroke(g, [[x + (110 - k * 30) * s, y - 400 * s], [x + (110 - k * 30) * s, y - 250 * s - S.R(0, 40) * s]], { width: 6 * s, ink: 0.85, bristles: 5, dry: 0.5 }); }
  else if (p.type === 'coins') { for (let i = 0; i < 18; i++) { const cx = x + S.R(-110, 110) * s, cy = y - 20 * s - (i % 6) * 16 * s; g.fillStyle = 'rgba(214,170,60,.95)'; g.beginPath(); g.ellipse(cx, cy, 30 * s, 16 * s, 0, 0, 6.283); g.fill(); S.stroke(g, Array.from({ length: 14 }, (_, k) => [cx + Math.cos(k * 0.5) * 30 * s, cy + Math.sin(k * 0.5) * 16 * s]), { width: 3 * s, ink: 0.8, bristles: 3 }); } }
  else if (p.type === 'rice') { for (let i = 0; i < 6; i++) { const cx = x + ((i % 3) - 1) * 110 * s + (i > 2 ? 55 * s : 0), cy = y - 50 * s - (i > 2 ? 90 * s : 0); S.wash(g, Array.from({ length: 16 }, (_, k) => { const a = k / 16 * 6.283; return [cx + Math.cos(a) * 60 * s, cy + Math.sin(a) * 48 * s]; }), { alpha: 0.6, color: [170, 140, 80], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, Array.from({ length: 20 }, (_, k) => { const a = k / 19 * 6.283; return [cx + Math.cos(a) * 60 * s, cy + Math.sin(a) * 48 * s]; }), { width: 5 * s, ink: 0.85, bristles: 6, dry: 0.5 }); } }
  else if (p.type === 'fire') { for (let k = 0; k < 9; k++) { const fx = x + (k - 4) * 26 * s, h = (140 + Math.sin(t * 13 + k * 2) * 40) * s; S.wash(g, [[fx - 30 * s, y], [fx + Math.sin(t * 9 + k) * 20 * s, y - h], [fx + 30 * s, y]], { alpha: 1.2, color: k % 2 ? [205, 70, 36] : [226, 150, 50], blur: 0, layers: 1, mid: 0.8 }); } }
  else if (p.type === 'buddha') { buddhaScaffold(g, x, y, s * 0.6, p.built ?? 1); }
  else if (p.type === 'castle') { castle(g, x, y, s * 0.6); }
  else if (p.type === 'boat') { S.wash(g, [[x - 220 * s, y - 60 * s], [x + 240 * s, y - 70 * s], [x + 170 * s, y], [x - 170 * s, y]], { alpha: 1.1, color: [70, 50, 34], blur: 1, layers: 2, mid: 0.9 }); S.stroke(g, [[x, y - 60 * s], [x, y - 420 * s]], { width: 9 * s, ink: 1, bristles: 8 }); S.wash(g, [[x + 10 * s, y - 400 * s], [x + 170 * s, y - 380 * s], [x + 160 * s, y - 130 * s], [x + 10 * s, y - 120 * s]], { alpha: 0.4, color: [200, 190, 160], blur: 1, layers: 1, mid: 0.9 }); }
  else if (p.type === 'teahouse_table' || p.type === 'table') { S.wash(g, [[x - 160 * s, y - 120 * s], [x + 160 * s, y - 120 * s], [x + 160 * s, y - 96 * s], [x - 160 * s, y - 96 * s]], { alpha: 1.2, color: [60, 40, 28], blur: 1, layers: 1, mid: 0.9 }); S.stroke(g, [[x - 140 * s, y - 100 * s], [x - 140 * s, y]], { width: 9 * s, ink: 0.9, bristles: 8 }); S.stroke(g, [[x + 140 * s, y - 100 * s], [x + 140 * s, y]], { width: 9 * s, ink: 0.9, bristles: 8 }); }
  else if (p.type === 'banner') { nobori(g, x, y, 520 * s, hex(p.color, '#b02c20'), 0); }
  return { x, y: y - 160 * s };
}

// ---------- camera ----------
const SIZES = { wide: 1.12, medium: 1.9, close: 3.1, insert: 2.8, title: 1.0 };
function camera(shot, t, anchors) {
  const z0 = SIZES[shot.shot] || 1.9; const k = ease((t - shot.start) / Math.max(0.3, shot.end - shot.start));
  let fx = PW / 2, fy = GY - 300, footScreen = shot.shot === 'wide' ? 1280 : 1360; let zFit = 99;
  const a = anchors[shot.focus] || (shot.shot === 'close' ? Object.values(anchors).find(v => v.person) : null);
  if (a && shot.shot !== 'wide') { fx = a.x; if (shot.shot === 'close' && a.person) { fy = a.headY; footScreen = 820; } else if (shot.shot === 'insert') { fy = a.y; footScreen = 900; } }
  else if (shot.cast?.length) { const xs = shot.cast.map(c => anchors[c.id]?.x ?? P(c.x ?? 0.5)).concat((shot.props || []).map(p => P(p.x ?? 0.5))); fx = (Math.min(...xs) + Math.max(...xs)) / 2; zFit = W * 0.92 / (Math.max(...xs) - Math.min(...xs) + 330); }
  const dir = (shot.i % 2 ? 1 : -1); const drift = shot.move || (['push', 'pan', 'push', 'pull'][shot.i % 4]);
  let z = Math.max(1.0, Math.min(z0, shot.shot === 'medium' || !shot.shot ? zFit : 99)) * (drift === 'push' ? lerp(1, 1.14, k) : drift === 'pull' ? lerp(1.14, 1, k) : 1.06); const pan = drift === 'pan' ? lerp(-60, 60, k) * dir : lerp(-14, 14, k) * dir;
  const since = t - shot.start; if (!shot.part || shot.part % 2 === 0) z *= 1 + 0.1 * Math.pow(Math.max(0, 1 - since / 0.22), 2); // snap punch-in on every cut
  let cx, cy; if (shot.shot === 'close' || shot.shot === 'insert') { cx = fx + pan / z; cy = fy - (footScreen - H / 2) / z; } else { cx = fx + pan / z; cy = (GY + 5) - (footScreen - H / 2) / z; }
  if (shot.shake || (shot.fx || []).includes('shake')) { const sk = Math.max(0, 1 - since / 0.5) * 18; cx += Math.sin(t * 90) * sk; cy += Math.cos(t * 77) * sk; }
  const hw = W / 2 / z, hh = H / 2 / z; cx = clamp(cx, hw, PW - hw); cy = clamp(cy, hh, PH - hh); return { cx, cy, z };
}
// ---------- captions (cached per chunk) ----------
const chunks = []; for (let i = 0; i < words.length;) { const a = words[i], b = words[i + 1]; const cl = w => w.word.replace(/^["“(]|["”),]$/g, '').replace(/[.!?;:]$/, m => m === '?' || m === '!' ? m : '');
  if (b && (cl(a) + cl(b)).length <= 10 && !/[.!?,;:]["”]?$/.test(a.word)) { chunks.push({ text: (cl(a) + ' ' + cl(b)).toUpperCase(), start: a.start, end: b.end }); i += 2; } else { chunks.push({ text: cl(a).toUpperCase(), start: a.start, end: a.end }); i += 1; } }
const capCache = new Map();
function captionCanvas(text) { if (capCache.has(text)) return capCache.get(text); const c = mk(W, 320), g = c.getContext('2d'); let size = 150; g.font = `${size}px Potta`; g.letterSpacing = '2px'; const w = g.measureText(text).width; if (w > 900) size = Math.floor(size * 900 / w);
  S.setSeed(hash(text) % 9999 + 1); S.inkText(g, text, W / 2, 210, size, 'Potta', { dry: 500, halo: 0.9, spacing: 2 }); capCache.set(text, c); if (capCache.size > 60) capCache.delete(capCache.keys().next().value); return c; }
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
    if (f === 'splash' && since < 0.5) { S.setSeed(shot.i + 11); ctx.save(); ctx.globalAlpha = 1 - since / 0.5; S.splatter(ctx, W * (0.2 + (shot.i % 3) * 0.3), H * 0.32, 1.1, 26); ctx.restore(); }
    if (f === 'flash' && since < 0.25) { ctx.fillStyle = `rgba(250,246,236,${1 - since / 0.25})`; ctx.fillRect(0, 0, W, H); }
    if (f === 'red' && since < 0.6) { ctx.save(); ctx.globalAlpha = 0.35 * (1 - since / 0.6); S.setSeed(7); S.wash(ctx, [[0, 0], [W, 0], [W, H], [0, H]], { alpha: 1, color: [180, 40, 30], blur: 0, layers: 1, mid: 0.5 }); ctx.restore(); }
    if (f === 'speed') { S.setSeed(Math.floor(t * 15)); ctx.save(); ctx.globalAlpha = 0.5; for (let k = 0; k < 12; k++) { const y = S.R(0, H); S.stroke(ctx, [[S.R(-200, 300), y], [S.R(600, 1300), y + S.R(-10, 10)]], { width: S.R(3, 8), ink: 0.6, dry: 0.7, bristles: 6 }); } ctx.restore(); }
    if (f === 'snow' || shot.scene === 'snow') { S.setSeed(3); for (let k = 0; k < 70; k++) { const x0 = S.R(0, W), sp = S.R(60, 160), y = (S.R(0, H) + t * sp) % H; ctx.fillStyle = 'rgba(250,248,244,.9)'; ctx.beginPath(); ctx.arc(x0 + Math.sin(t + k) * 12, y, S.R(3, 7), 0, 6.283); ctx.fill(); } }
    if (f === 'rain') { S.setSeed(4); ctx.strokeStyle = 'rgba(40,40,40,.35)'; ctx.lineWidth = 2; for (let k = 0; k < 90; k++) { const x0 = S.R(0, W), y = (S.R(0, H) + t * 1400) % H; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x0 - 10, y + 50); ctx.stroke(); } }
  } }

// ---------- frame ----------
let lastKey = null;
window.frame = (t, q = 0.92) => {
  const idx = shots.findIndex(s => t >= s.start && t < s.end); const shot = shots[idx === -1 ? shots.length - 1 : idx];
  const ph = Math.floor(t * FPS / 2) % 3; const key = shot.i + ':' + Math.floor(t * FPS / 2); // characters re-inked on twos = living line
  const pl = plate(shot.scene || 'field'); const anchors = {};
  const PR = window.PROF || (window.PROF = { layer: 0, comp: 0, enc: 0, n: 0 }); let tA = performance.now();
  if (key !== lastKey) { lctx.clearRect(0, 0, PW, PH);
    for (const p of shot.props || []) { const a = drawProp(lctx, p, t, shot); anchors[p.id || p.type] = { x: a.x, y: a.y }; }
    for (const c of shot.cast || []) { const a = drawPerson(lctx, c, t, shot, ph); anchors[c.id] = { x: a.x, y: GY - 150, headY: a.y + 40, person: true }; }
    lastKey = key; layer.anchors = anchors; }
  let tB = performance.now(); PR.layer += tB - tA;
  const cam = camera(shot, t, layer.anchors || anchors);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#f1ebde'; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(cam.z, cam.z); ctx.translate(-cam.cx, -cam.cy); let q1 = performance.now(); ctx.drawImage(pl, 0, 0); let q2 = performance.now(); ctx.drawImage(layer, 0, 0); ctx.restore(); let q3 = performance.now();
  fx(shot, t); let q4 = performance.now(); drawStamp(t); drawCaption(t); let q5 = performance.now(); PR.pl = (PR.pl || 0) + q2 - q1; PR.ly = (PR.ly || 0) + q3 - q2; PR.fx = (PR.fx || 0) + q4 - q3; PR.cap = (PR.cap || 0) + q5 - q4;
  octx.drawImage(main, 0, 0, OW, OH); let tC = performance.now(); PR.comp += tC - tB; const d = out.toDataURL('image/jpeg', q).split(',')[1]; PR.enc += performance.now() - tC; PR.n++; return d;
};
for (const s of new Set(shots.map(s => s.scene || 'field'))) plate(s); // paint every plate up front
window.READY = true;
})();
