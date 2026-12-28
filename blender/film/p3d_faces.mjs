// Painted faces for the 3D people (people3d.py): eyes, brows and mouth on a transparent 1024 px sheet, laid onto the sculpted
// head from the front (0.20 m wide, middle of the eyes at 448, mouth line at 771).  node p3d_faces.mjs OUTDIR
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright'); const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const FACES = {
  calm:  { open: 1, brow: 0, by: 0, mouth: 'line' }, blink: { open: 0, brow: 0, by: 0, mouth: 'line' }, talk: { open: 1, brow: 0, by: -8, mouth: 'open' },
  stern: { open: .80, brow: 1, by: 12, mouth: 'down' }, smile: { open: .72, brow: -.3, by: -8, mouth: 'smile' }, shock: { open: 1.28, brow: -.7, by: -26, mouth: 'o' } };
const draw = (f) => {
  const c = document.querySelector('canvas'), g = c.getContext('2d'); g.clearRect(0, 0, 1024, 1024); g.lineCap = g.lineJoin = 'round';
  const INK = '#1d1416', P = (pts, close) => { g.beginPath(); g.moveTo(...pts[0]); for (let i = 1; i < pts.length; i += 3) g.bezierCurveTo(...pts[i], ...pts[i + 1], ...pts[i + 2]); if (close) g.closePath(); };
  for (const s of [-1, 1]) {
    g.save(); g.translate(512 + s * 163, 448); g.scale(s * 1.10, 1.14);      // +x = away from the nose
    const o = f.open, up = -40 * o, lo = 25 * Math.min(1, o + .1);
    // soft shade of the socket, lid crease
    let r = g.createRadialGradient(-6, -34, 10, -6, -30, 105); r.addColorStop(0, 'rgba(176,104,84,.34)'); r.addColorStop(1, 'rgba(176,104,84,0)'); g.fillStyle = r; g.save(); g.scale(1, .62); g.beginPath(); g.arc(-6, -34, 105, 0, 7); g.fill(); g.restore();
    if (o > .1) {
      const eye = [[-78, 16], [-52, up * .75], [-20, up * 1.12], [14, up * 1.08], [50, up], [74, -20 * o], [84, -6], [60, lo * .9], [20, lo * 1.25], [-14, lo * 1.12], [-44, lo], [-64, lo * .95], [-78, 16]];
      P(eye, true); g.save(); g.clip(); g.fillStyle = '#f7f0e4'; g.fillRect(-120, -120, 240, 240);
      const ix = -4, iy = -5 * o, R = f.open > 1.1 ? 27 : 33; let q = g.createLinearGradient(0, iy - R, 0, iy + R); q.addColorStop(0, '#1c0f0c'); q.addColorStop(.55, '#472717'); q.addColorStop(1, '#8a5430');
      g.fillStyle = q; g.beginPath(); g.ellipse(ix, iy, R * .94, R * 1.06, 0, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = '#150b0a'; g.stroke(); g.fillStyle = '#0d0707'; g.beginPath(); g.arc(ix, iy, R * .46, 0, 7); g.fill();
      let sh = g.createLinearGradient(0, up, 0, up + 34); sh.addColorStop(0, 'rgba(60,36,52,.62)'); sh.addColorStop(1, 'rgba(60,36,52,0)'); g.fillStyle = sh; g.fillRect(-120, up * 1.2, 240, 50);
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ix - 11 * s, iy - 13, 8.5, 10, 0, 0, 7); g.fill(); g.globalAlpha = .6; g.beginPath(); g.arc(ix + 12 * s, iy + 14, 4.5, 0, 7); g.fill(); g.restore();
      g.fillStyle = INK; P([[-82, 20], [-54, up * .78], [-20, up * 1.16], [14, up * 1.12], [52, up * 1.04], [80, -22 * o], [100, -14], [86, -2], [70, -7 * o], [62, -10 * o], [44, up * .72], [28, up * .84], [10, up * .82], [-20, up * .84], [-48, up * .42], [-82, 20]], true); g.fill();     // upper lashes: a brush stroke
      g.strokeStyle = 'rgba(70,38,36,.75)'; g.lineWidth = 4.5; P([[-30, lo * 1.12], [0, lo * 1.28], [44, lo * 1.1], [74, 4]]); g.stroke();
      g.strokeStyle = 'rgba(120,64,52,.75)'; g.lineWidth = 5; P([[-62, up - 6], [-30, up * 1.3 - 12], [30, up * 1.3 - 12], [80, up * .8 - 4]]); g.stroke();
    } else { g.strokeStyle = INK; g.lineWidth = 11; P([[-76, 8], [-40, 24], [36, 26], [88, -2]]); g.stroke(); g.strokeStyle = 'rgba(120,64,52,.7)'; g.lineWidth = 5; P([[-62, -26], [-30, -40], [30, -40], [80, -22]]); g.stroke(); }
    // brow: thick at the nose, thinning outwards
    const b = f.brow, y0 = -106 + f.by; g.save(); g.translate(0, y0); g.scale(1, 1.18); g.translate(0, -y0); g.fillStyle = INK; P([[-94, y0 + 20 + 20 * b], [-60, y0 - 6 + 10 * b], [-10, y0 - 24 - 2 * b], [30, y0 - 26 - 6 * b], [66, y0 - 26 - 8 * b], [94, y0 - 8 - 6 * b], [112, y0 + 16 - 4 * b], [84, y0 + 4 - 4 * b], [60, y0 + 2 - 4 * b], [28, y0 + 4 - 2 * b], [-14, y0 + 8 + 4 * b], [-52, y0 + 22 + 10 * b], [-88, y0 + 42 + 18 * b], [-98, y0 + 38 + 20 * b], [-98, y0 + 28 + 20 * b], [-94, y0 + 20 + 20 * b]], true); g.fill(); g.restore();
    if (b > .5) { g.strokeStyle = 'rgba(96,48,42,.7)'; g.lineWidth = 6; P([[-128, y0 + 10], [-132, y0 + 30], [-130, y0 + 48], [-124, y0 + 62]]); g.stroke(); }
    g.restore();
  }
  for (const s of [-1, 1]) {     // nose: a soft shade down its side, the wing and the nostril
    g.save(); g.translate(512, 0); g.scale(s, 1); let r = g.createLinearGradient(20, 0, 78, 0); r.addColorStop(0, 'rgba(170,96,76,0)'); r.addColorStop(.35, 'rgba(170,96,76,.42)'); r.addColorStop(1, 'rgba(170,96,76,0)'); g.fillStyle = r; g.beginPath(); g.moveTo(26, 380); g.quadraticCurveTo(34, 520, 60, 600); g.quadraticCurveTo(86, 590, 82, 560); g.quadraticCurveTo(48, 470, 62, 380); g.fill();
    g.strokeStyle = 'rgba(92,44,38,.8)'; g.lineWidth = 6; P([[70, 590], [84, 604], [82, 628], [66, 634]]); g.stroke(); g.fillStyle = 'rgba(70,28,26,.8)'; g.beginPath(); g.ellipse(34, 640, 17, 6.5, -.2, 0, 7); g.fill(); g.restore();
  }
  g.save(); g.translate(512, 771); const L = (p, w, col = INK) => { P(p); g.lineWidth = w; g.strokeStyle = col; g.stroke(); };
  if (f.mouth === 'line') L([[-88, -3], [-46, 8], [-20, -5], [0, 1], [20, -5], [46, 8], [88, -3]], 9);
  if (f.mouth === 'down') L([[-86, 12], [-46, -2], [-20, -6], [0, -2], [20, -6], [46, -2], [86, 12]], 10);
  if (f.mouth === 'smile') { L([[-98, -16], [-50, 18], [-20, 10], [0, 12], [20, 10], [50, 18], [98, -16]], 10); L([[-108, -26], [-102, -20], [-96, -12], [-94, -4]], 6); L([[108, -26], [102, -20], [96, -12], [94, -4]], 6); }
  if (f.mouth === 'open' || f.mouth === 'o') {
    const w = f.mouth === 'o' ? 50 : 80, h = f.mouth === 'o' ? 62 : 56; const m = [[-w, -4], [-w * .55, -26], [-w * .2, -22], [0, -18], [w * .2, -22], [w * .55, -26], [w, -4], [w * .7, h], [w * .3, h + 8], [0, h + 8], [-w * .3, h + 8], [-w * .7, h], [-w, -4]];
    P(m, true); g.save(); g.clip(); g.fillStyle = '#4a1413'; g.fillRect(-120, -60, 240, 200); g.fillStyle = '#c4625a'; g.beginPath(); g.ellipse(0, h + 8, w * .62, h * .5, 0, 0, 7); g.fill(); g.fillStyle = '#f8f2e6'; g.beginPath(); g.ellipse(0, -22, w * .82, 25, 0, 0, 7); g.fill(); g.restore(); P(m, true); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
    L([[-34, h + 26], [-12, h + 34], [12, h + 34], [34, h + 26]], 6, 'rgba(120,60,52,.7)');
  }
  g.restore(); return c.toDataURL('image/png');
};
const b = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); const p = await b.newPage(); await p.setContent('<canvas width=1024 height=1024></canvas>');
for (const [n, f] of Object.entries(FACES)) fs.writeFileSync(`${out}/${n}.png`, Buffer.from((await p.evaluate(draw, f)).split(',')[1], 'base64'));
await b.close();
