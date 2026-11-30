// Sumi-e painter for canvas 2D. Runs in the browser. window.Sumi = {...}
(function () {
  let seed = 1;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const setSeed = s => { seed = s; };
  const R = (a, b) => a + (b - a) * rnd();
  // smooth 1D value noise
  const perm = []; for (let i = 0; i < 512; i++) perm.push(Math.random());
  function n1(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return perm[i & 511] * (1 - u) + perm[(i + 1) & 511] * u; }
  function fbm(x, o = 5) { let v = 0, a = 0.5, fq = 1; for (let i = 0; i < o; i++) { v += a * n1(x * fq + i * 37.1); a *= 0.5; fq *= 2; } return v; }
  const INK = [20, 18, 16];
  const ink = (a, c = INK) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

  function paper(ctx, W, H, base = [241, 235, 222]) {
    ctx.fillStyle = `rgb(${base})`; ctx.fillRect(0, 0, W, H);
    const img = ctx.getImageData(0, 0, W, H), d = img.data;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4, g = (Math.random() - 0.5) * 9, fib = (fbm(x * 0.013 + y * 0.021, 3) - 0.5) * 6;
      const vx = (x / W - 0.5), vy = (y / H - 0.5), vig = (vx * vx + vy * vy) * 38;
      for (let c = 0; c < 3; c++) d[i + c] = Math.max(0, d[i + c] + g + fib - vig - (c === 2 ? 3 : 0));
    }
    ctx.putImageData(img, 0, 0);
    // a few long paper fibres
    for (let k = 0; k < 140; k++) { const x = R(0, W), y = R(0, H), a = R(0, Math.PI), l = R(20, 90); ctx.strokeStyle = `rgba(120,100,70,${R(0.03, 0.07)})`; ctx.lineWidth = R(0.6, 1.4); ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + Math.cos(a) * l / 2 + R(-8, 8), y + Math.sin(a) * l / 2 + R(-8, 8), x + Math.cos(a) * l, y + Math.sin(a) * l); ctx.stroke(); }
  }
  // Catmull-Rom resample of control points into ~1px steps
  function resample(pts, step = 1.2) {
    const out = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
      const len = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]), n = Math.max(2, Math.ceil(len / step));
      for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t;
        const f = (a, b, c, d) => 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
        out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]); }
    }
    out.push(pts[pts.length - 1]); return out;
  }
  // Bristle brush stroke. o: width, ink (0-1 darkness), dry (0-1, ink runs out -> broken bristles), taper [start,end], press(t) custom
  function stroke(ctx, pts, o = {}) {
    const P = resample(pts), N = o.bristles || 28, W0 = o.width || 12, dark = o.ink ?? 0.92, dry = o.dry ?? 0.25, col = o.color || INK;
    const tin = o.taper?.[0] ?? 0.18, tout = o.taper?.[1] ?? 0.35;
    const br = Array.from({ length: N }, (_, i) => ({ off: (i / (N - 1)) * 2 - 1 + R(-0.04, 0.04), load: R(0.6, 1), ph: R(0, 1000), sz: R(0.7, 1.25) }));
    const L = P.length; const paths = br.map(() => new Path2D()); let rsum = 0, rn = 0;
    for (let j = 0; j < L; j++) {
      const t = j / (L - 1), p = P[j], q = P[Math.min(L - 1, j + 1)], pp = P[Math.max(0, j - 1)];
      let nx = -(q[1] - pp[1]), ny = q[0] - pp[0]; const nl = Math.hypot(nx, ny) || 1; nx /= nl; ny /= nl;
      let press = o.press ? o.press(t) : Math.min(1, t / tin, (1 - t) / tout); press = Math.max(0.05, Math.pow(Math.max(0, press), 0.6));
      const w = W0 * press * (1 + (fbm(j * 0.01 + 3) - 0.5) * 0.35);
      for (let bi = 0; bi < N; bi++) { const b = br[bi];
        const depletion = t * dry * 1.6 * (1.2 - b.load);
        if (n1(b.ph + j * 0.045) < depletion + dry * 0.25 * (1 - press)) continue;
        const x = p[0] + nx * b.off * w * 0.5, y = p[1] + ny * b.off * w * 0.5, r = Math.max(0.5, (w / N) * 1.5 * b.sz);
        paths[bi].moveTo(x + r, y); paths[bi].arc(x, y, r, 0, 6.283); rsum += r; rn++;
      }
    }
    // one fill per bristle (was one per stamp): overlapping stamps used to stack alpha, so convert to the same visible density
    const k = Math.max(1, Math.min(6, (2 * (rsum / Math.max(1, rn))) / 1.2));
    for (let bi = 0; bi < N; bi++) { const b = br[bi], a = Math.min(1, dark * b.load * (0.55 + 0.45 * (1 - Math.abs(b.off))) * 0.55);
      ctx.fillStyle = ink(1 - Math.pow(1 - a, k), col); ctx.fill(paths[bi]); }
  }
  // ink wash fill: polygon with vertical gradient, soft bled edges via layered blur
  function wash(ctx, poly, o = {}) {
    const top = Math.min(...poly.map(p => p[1])), bot = o.fadeTo ?? Math.max(...poly.map(p => p[1]));
    for (let k = 0; k < (o.layers || 3); k++) {
      ctx.save(); const bl = (o.blur ?? 6) * (k + 1) * 0.7; if (bl > 0.3) ctx.filter = `blur(${bl}px)`;
      const g = ctx.createLinearGradient(0, top, 0, bot); const a = (o.alpha ?? 0.5) / (k + 1.4);
      g.addColorStop(0, ink(a, o.color)); g.addColorStop(o.mid ?? 0.35, ink(a * 0.55, o.color)); g.addColorStop(1, ink(0, o.color));
      ctx.fillStyle = g; ctx.beginPath(); poly.forEach((p, i) => i ? ctx.lineTo(p[0] + R(-2, 2), p[1] + R(-2, 2)) : ctx.moveTo(p[0], p[1])); ctx.closePath(); ctx.fill(); ctx.restore();
    }
  }
  // mountain range: ridge from noise, wash body, dry-brush ridge line, texture strokes (cun)
  function mountains(ctx, W, o) {
    const pts = []; const base = o.y, amp = o.amp, f = o.freq, ph = o.phase || 0;
    for (let x = -40; x <= W + 40; x += 8) { const n = fbm(x * f + ph, 5); const peak = Math.pow(n, o.sharp || 1.8); pts.push([x, base - peak * amp * 2.2]); }
    wash(ctx, [...pts, [W + 40, o.fade], [-40, o.fade]], { alpha: o.alpha, blur: o.blur, fadeTo: o.fade, mid: 0.25, layers: 3 });
    if (o.ridge) { const step = 3; for (let s = 0; s < pts.length - 1; s += 18) { const seg = pts.slice(s, s + 22).filter((_, i) => i % step === 0); if (seg.length > 2) stroke(ctx, seg, { width: o.ridge, ink: o.alpha * 1.4, dry: 0.55, bristles: 18, taper: [0.2, 0.3] }); } }
    if (o.cun) for (let k = 0; k < o.cun; k++) { const i = Math.floor(R(2, pts.length - 3)), p = pts[i]; const dy = R(20, o.amp * 0.6), dir = pts[i + 1][1] > pts[i - 1][1] ? 1 : -1;
      stroke(ctx, [[p[0], p[1] + R(4, 20)], [p[0] + dir * dy * 0.25, p[1] + dy * 0.5], [p[0] + dir * dy * 0.35, p[1] + dy]], { width: R(3, 7), ink: o.alpha * 1.2, dry: 0.7, bristles: 10 }); }
    return pts;
  }
  function mist(ctx, W, y, h, a = 0.9, col = [241, 235, 222]) {
    ctx.save(); ctx.filter = 'blur(30px)';
    for (let k = 0; k < 6; k++) { ctx.fillStyle = `rgba(${col},${a / 2})`; ctx.beginPath(); ctx.ellipse(R(0, W), y + R(-h / 3, h / 3), R(250, 520), h * R(0.3, 0.6), 0, 0, 6.283); ctx.fill(); }
    const g = ctx.createLinearGradient(0, y - h, 0, y + h); g.addColorStop(0, `rgba(${col},0)`); g.addColorStop(0.5, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`);
    ctx.fillStyle = g; ctx.fillRect(-50, y - h, W + 100, h * 2); ctx.restore();
  }
  // watercolour red sun with blooming edge
  function sun(ctx, x, y, r, col = [196, 52, 38]) {
    ctx.save();
    for (let k = 0; k < 14; k++) { ctx.filter = `blur(${R(1, 4)}px)`; ctx.fillStyle = `rgba(${col},${0.09})`; ctx.beginPath(); ctx.arc(x + R(-4, 4), y + R(-4, 4), r * R(0.96, 1.03), 0, 6.283); ctx.fill(); }
    ctx.filter = 'none'; const g = ctx.createRadialGradient(x - r * 0.2, y - r * 0.2, r * 0.1, x, y, r); g.addColorStop(0, `rgba(${col},0.55)`); g.addColorStop(0.85, `rgba(${col},0.75)`); g.addColorStop(1, `rgba(${col},0.95)`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 0.97, 0, 6.283); ctx.fill();
    ctx.restore();
  }
  function splatter(ctx, x, y, s = 1, n = 22, col = INK) {
    for (let k = 0; k < n; k++) { const a = R(0, 6.283), d = Math.pow(rnd(), 2) * 120 * s, r = Math.max(0.8, (1 - d / (120 * s)) * R(2, 10) * s);
      ctx.fillStyle = ink(R(0.6, 0.95), col); ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * d, y + Math.sin(a) * d, r, r * R(0.7, 1), a, 0, 6.283); ctx.fill(); }
    ctx.fillStyle = ink(0.9, col); ctx.beginPath(); ctx.arc(x, y, 9 * s, 0, 6.283); ctx.fill();
  }
  // pine: trunk, branches, needle pads
  function pine(ctx, x, y, s, flip = 1) {
    const T = [[x, y], [x + 30 * s * flip, y - 140 * s], [x - 10 * s * flip, y - 280 * s], [x + 60 * s * flip, y - 400 * s], [x + 150 * s * flip, y - 470 * s]];
    stroke(ctx, T, { width: 38 * s, ink: 0.85, dry: 0.5, bristles: 34, taper: [0.02, 0.6] });
    // bark marks
    for (let k = 0; k < 12; k++) { const i = R(0.1, 0.8), p = resample(T)[Math.floor(i * resample(T).length)]; stroke(ctx, [[p[0] - 10 * s, p[1]], [p[0] + 2 * s, p[1] - 6 * s], [p[0] + 10 * s, p[1] - 2 * s]], { width: 5 * s, ink: 0.9, dry: 0.4, bristles: 8 }); }
    const pads = [[x + 150 * s * flip, y - 480 * s, 1.2], [x + 290 * s * flip, y - 430 * s, 1], [x - 60 * s * flip, y - 300 * s, 0.9], [x + 170 * s * flip, y - 300 * s, 0.85], [x + 40 * s * flip, y - 520 * s, 0.8]];
    pads.forEach(([px, py, ps], i) => {
      if (i) stroke(ctx, [[T[i % 4 + 1][0], T[i % 4 + 1][1]], [(px + T[i % 4 + 1][0]) / 2, (py + T[i % 4 + 1][1]) / 2 + 12 * s], [px, py]], { width: 12 * s, ink: 0.85, dry: 0.5, bristles: 14 });
      wash(ctx, Array.from({ length: 16 }, (_, k) => { const a = (k / 16) * 6.283; return [px + Math.cos(a) * 120 * s * ps, py + Math.sin(a) * 34 * s * ps - (Math.sin(a) < 0 ? 18 * s : 0)]; }), { alpha: 0.55, blur: 3, layers: 2, fadeTo: py + 40 * s, mid: 0.6 });
      for (let k = 0; k < 9 * ps; k++) { const cx = px + (k / (9 * ps) - 0.5) * 200 * s * ps + R(-8, 8) * s, cy = py - 6 * s + R(-10, 6) * s;
        for (let f = 0; f < 9; f++) { const a = -Math.PI / 2 + (f - 4) * 0.2 + R(-0.05, 0.05), l = R(30, 42) * s;
          stroke(ctx, [[cx, cy + 14 * s], [cx + Math.cos(a) * l, cy + 14 * s + Math.sin(a) * l]], { width: 3.2 * s, ink: R(0.8, 1), dry: 0.15, bristles: 4, taper: [0.05, 0.95] }); } }
    });
  }
  // bamboo: segmented stalk with node marks + tapered leaf strokes
  function bamboo(ctx, x, y, h, s = 1, lean = 0, o = {}) {
    const segs = Math.round(h / (110 * s)); let cx = x, cy = y; const tone = o.ink ?? 0.85; const nodes = [];
    for (let k = 0; k < segs; k++) { const nx = cx + lean * 110 * s, ny = cy - 110 * s * R(0.9, 1.1);
      stroke(ctx, [[cx, cy - 4 * s], [(cx + nx) / 2, (cy + ny) / 2], [nx, ny + 6 * s]], { width: (22 - k * 0.8) * s, ink: tone * 0.8, dry: 0.45, bristles: 22, press: t => 0.85 + 0.15 * Math.sin(t * Math.PI) });
      stroke(ctx, [[nx - 14 * s, ny + 4 * s], [nx, ny - 2 * s], [nx + 14 * s, ny + 4 * s]], { width: 6 * s, ink: tone, dry: 0.1, bristles: 6 });
      nodes.push([nx, ny]); cx = nx; cy = ny; }
    nodes.slice(Math.floor(segs * 0.35)).forEach(([nx, ny], i) => { if (rnd() < 0.35) return; const side = rnd() < 0.5 ? -1 : 1;
      const tx = nx + side * R(40, 90) * s, ty = ny - R(10, 50) * s; stroke(ctx, [[nx, ny], [tx, ty]], { width: 4 * s, ink: tone, bristles: 4 });
      const n = Math.floor(R(3, 5)); for (let f = 0; f < n; f++) { const a = (side > 0 ? 0.25 : Math.PI - 0.25) + (f - n / 2) * 0.45 * side + R(-0.15, 0.15) + 0.35, l = R(90, 140) * s;
        const ex = tx + Math.cos(a) * l, ey = ty + Math.sin(a) * l; stroke(ctx, [[tx, ty], [(tx + ex) / 2 + R(-6, 6) * s, (ty + ey) / 2 - 6 * s], [ex, ey]], { width: R(16, 22) * s, ink: tone * R(0.8, 1.05), dry: 0.2, bristles: 18, taper: [0.08, 0.92] }); } });
  }
  // brush figure: stick person with ink-brush limbs and optional coloured robe wash
  function person(ctx, x, y, s, o = {}) {
    const lean = (o.lean || 0) * s, H = 300 * s;
    const hip = [x, y - 140 * s], neck = [x + lean, y - H + 40 * s], head = [neck[0] + lean * 0.3, neck[1] - 46 * s];
    const P = (a, l, from) => [from[0] + Math.cos(a * Math.PI / 180) * l * s, from[1] + Math.sin(a * Math.PI / 180) * l * s];
    const sh = [neck[0], neck[1] + 22 * s]; const [la1, la2, ra1, ra2] = o.arms || [120, 100, 60, 80]; const [ll1, ll2, rl1, rl2] = o.legs || [105, 95, 75, 85];
    const lm = P(la1, 66, sh), le = P(la2, 64, lm), rm = P(ra1, 66, sh), re = P(ra2, 64, rm), lk = P(ll1, 72, hip), lf = P(ll2, 72, lk), rk = P(rl1, 72, hip), rf = P(rl2, 72, rk);
    if (o.robe) { // kimono as wet colour wash with ink outline
      const hem = o.long ? 125 : 70; const poly = [[sh[0] - 34 * s, sh[1] - 4 * s], [sh[0] + 34 * s, sh[1] - 4 * s], [hip[0] + (o.long ? 70 : 62) * s, hip[1] + hem * s], [hip[0] - (o.long ? 70 : 62) * s, hip[1] + hem * s]];
      wash(ctx, poly, { alpha: 1.6, color: o.robe, blur: 1.5, layers: 3, fadeTo: hip[1] + 160 * s, mid: 0.85 });
      for (let k = 0; k < 3; k++) { const fx = sh[0] + (k - 1) * 22 * s; stroke(ctx, [[fx, sh[1] + 40 * s], [fx + (k - 1) * 12 * s, hip[1] + 60 * s]], { width: 3.5 * s, ink: 0.45, dry: 0.6, bristles: 6 }); }
      stroke(ctx, [poly[0], [poly[0][0] - 14 * s, (poly[0][1] + poly[3][1]) / 2], poly[3]], { width: 9 * s, ink: 0.9, dry: 0.5, bristles: 12 });
      stroke(ctx, [poly[1], [poly[1][0] + 14 * s, (poly[1][1] + poly[2][1]) / 2], poly[2]], { width: 9 * s, ink: 0.9, dry: 0.5, bristles: 12 });
      stroke(ctx, [[sh[0] - 22 * s, sh[1]], [sh[0], sh[1] + 50 * s], [sh[0] + 18 * s, sh[1] + 4 * s]], { width: 6 * s, ink: 0.9, dry: 0.3, bristles: 8 }); // collar
      if (o.obi) wash(ctx, [[hip[0] - 46 * s, hip[1] - 22 * s], [hip[0] + 46 * s, hip[1] - 22 * s], [hip[0] + 48 * s, hip[1] - 2 * s], [hip[0] - 48 * s, hip[1] - 2 * s]], { alpha: 0.95, color: o.obi, blur: 1, layers: 1, fadeTo: hip[1] + 40 * s, mid: 0.9 });
    }
    const S = (pts, w) => stroke(ctx, pts, { width: w * s, ink: 0.95, dry: o.dry ?? 0.3, bristles: 16, taper: [0.15, 0.25] });
    if (!o.robe) S([neck, [(neck[0] + hip[0]) / 2 + 3 * s, (neck[1] + hip[1]) / 2], hip], 20); else S([neck, sh], 18);
    S([sh, lm, le], 15); S([sh, rm, re], 15); if (o.robe) { const h2 = [hip[0], hip[1] + (o.long ? 118 : 66) * s]; const ll = o.long ? 12 : 40, l2 = o.long ? 10 : 36; const LK = P(ll1, ll, [h2[0] - 20 * s, h2[1]]), RK = P(rl1, ll, [h2[0] + 20 * s, h2[1]]); S([[h2[0] - 20 * s, h2[1]], LK, P(ll2, l2, LK)], 16); S([[h2[0] + 20 * s, h2[1]], RK, P(rl2, l2, RK)], 16); } else { S([hip, lk, lf], 17); S([hip, rk, rf], 17); }
    // head: an ink circle in one stroke
    const hr = 42 * s, hp = Array.from({ length: 26 }, (_, k) => { const a = -1.9 + (k / 25) * 6.6; return [head[0] + Math.cos(a) * hr, head[1] + Math.sin(a) * hr]; });
    ctx.fillStyle = 'rgba(244,238,226,1)'; ctx.beginPath(); ctx.arc(head[0], head[1], hr, 0, 6.283); ctx.fill();
    stroke(ctx, hp, { width: 11 * s, ink: 0.95, dry: 0.35, bristles: 14, taper: [0.05, 0.4] });
    const ex = (o.look === 'left' ? -12 : o.look === 'right' ? 12 : 0) * s;
    [[-14, 0], [14, 0]].forEach(([dx]) => stroke(ctx, [[head[0] + dx * s + ex, head[1] - 6 * s], [head[0] + dx * s + ex, head[1] + 7 * s]], { width: 7 * s, ink: 1, dry: 0, bristles: 6, taper: [0.3, 0.3] }));
    if (o.brow === 'worried') { stroke(ctx, [[head[0] - 24 * s + ex, head[1] - 20 * s], [head[0] - 8 * s + ex, head[1] - 14 * s]], { width: 5 * s, ink: 1, bristles: 5 }); stroke(ctx, [[head[0] + 24 * s + ex, head[1] - 20 * s], [head[0] + 8 * s + ex, head[1] - 14 * s]], { width: 5 * s, ink: 1, bristles: 5 }); }
    if (o.brow === 'sly') { stroke(ctx, [[head[0] - 24 * s + ex, head[1] - 14 * s], [head[0] - 6 * s + ex, head[1] - 18 * s]], { width: 5 * s, ink: 1, bristles: 5 }); stroke(ctx, [[head[0] + 26 * s + ex, head[1] - 24 * s], [head[0] + 8 * s + ex, head[1] - 16 * s]], { width: 5 * s, ink: 1, bristles: 5 }); }
    if (o.brow === 'angry') { stroke(ctx, [[head[0] - 26 * s + ex, head[1] - 22 * s], [head[0] - 6 * s + ex, head[1] - 12 * s]], { width: 6 * s, ink: 1, bristles: 5 }); stroke(ctx, [[head[0] + 26 * s + ex, head[1] - 22 * s], [head[0] + 6 * s + ex, head[1] - 12 * s]], { width: 6 * s, ink: 1, bristles: 5 }); }
    if (o.mouth === 'smile') stroke(ctx, [[head[0] - 14 * s + ex, head[1] + 14 * s], [head[0] + ex, head[1] + 24 * s], [head[0] + 14 * s + ex, head[1] + 14 * s]], { width: 5 * s, ink: 1, bristles: 5 });
    if (o.mouth === 'flat') stroke(ctx, [[head[0] - 10 * s + ex, head[1] + 19 * s], [head[0] + 10 * s + ex, head[1] + 19 * s]], { width: 4.5 * s, ink: 1, bristles: 5 });
    if (o.mouth === 'grit') { stroke(ctx, [[head[0] - 14 * s + ex, head[1] + 18 * s], [head[0] + 14 * s + ex, head[1] + 18 * s]], { width: 9 * s, ink: 1, bristles: 6 }); }
    if (o.mouth === 'smirk') stroke(ctx, [[head[0] - 10 * s + ex, head[1] + 18 * s], [head[0] + 4 * s + ex, head[1] + 22 * s], [head[0] + 16 * s + ex, head[1] + 14 * s]], { width: 4.5 * s, ink: 1, bristles: 5 });
    if (o.mouth === 'o') stroke(ctx, Array.from({ length: 9 }, (_, k) => [head[0] + ex + Math.cos(k * 0.8) * 6 * s, head[1] + 20 * s + Math.sin(k * 0.8) * 7 * s]), { width: 4 * s, ink: 1, bristles: 5 });
    if (o.hat === 'kasa') { const hp2 = [[head[0] - 92 * s, head[1] - 10 * s], [head[0], head[1] - 82 * s], [head[0] + 92 * s, head[1] - 10 * s]];
      wash(ctx, [...hp2, [head[0], head[1] - 2 * s]], { alpha: 0.5, color: [150, 118, 60], blur: 2, layers: 2, mid: 0.8 });
      stroke(ctx, hp2, { width: 10 * s, ink: 0.95, dry: 0.4, bristles: 14, taper: [0.1, 0.2] }); stroke(ctx, [hp2[0], [head[0], head[1] - 4 * s], hp2[2]], { width: 6 * s, ink: 0.9, dry: 0.5, bristles: 10 });
      for (let k = -3; k <= 3; k++) stroke(ctx, [[head[0], head[1] - 78 * s], [head[0] + k * 26 * s, head[1] - 10 * s]], { width: 2.5 * s, ink: 0.5, dry: 0.5, bristles: 4 }); }
    if (o.hat === 'topknot') { stroke(ctx, [[head[0] - 30 * s, head[1] - 30 * s], [head[0], head[1] - 44 * s], [head[0] + 30 * s, head[1] - 30 * s]], { width: 14 * s, ink: 1, dry: 0.2, bristles: 12 });
      stroke(ctx, [[head[0] - 6 * s, head[1] - 42 * s], [head[0] + 10 * s, head[1] - 70 * s], [head[0] + 44 * s, head[1] - 66 * s]], { width: 13 * s, ink: 1, dry: 0.2, bristles: 10, taper: [0.1, 0.5] }); }
    if (o.hat === 'bun') { ctx.fillStyle = ink(0.95); ctx.beginPath(); ctx.ellipse(head[0] - 6 * s, head[1] - 40 * s, 40 * s, 20 * s, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(head[0] - 4 * s, head[1] - 66 * s, 22 * s, 0, 6.283); ctx.fill(); stroke(ctx, [[head[0] - 34 * s, head[1] - 78 * s], [head[0] + 30 * s, head[1] - 56 * s]], { width: 4 * s, ink: 0.9, bristles: 4 }); }
    if (o.hat === 'jingasa') { const hp2 = [[head[0] - 78 * s, head[1] - 22 * s], [head[0], head[1] - 60 * s], [head[0] + 78 * s, head[1] - 22 * s]]; wash(ctx, [...hp2, [head[0], head[1] - 16 * s]], { alpha: 1.4, color: [28, 26, 24], blur: 1, layers: 2, mid: 0.9 }); stroke(ctx, hp2, { width: 8 * s, ink: 1, bristles: 10, dry: 0.3 }); }
    if (o.hat === 'hood') { ctx.fillStyle = ink(0.96); ctx.beginPath(); ctx.arc(head[0], head[1], hr * 1.08, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(244,238,226,1)'; ctx.fillRect(head[0] - 26 * s + ex, head[1] - 12 * s, 52 * s, 20 * s); [[-12, 0], [12, 0]].forEach(([dx]) => { ctx.fillStyle = ink(1); ctx.fillRect(head[0] + dx * s + ex - 3 * s, head[1] - 8 * s, 6 * s, 12 * s); }); }
    if (o.hat === 'monk') { ctx.save(); ctx.globalAlpha = 0.25; ctx.fillStyle = ink(1); ctx.beginPath(); ctx.arc(head[0], head[1] - 8 * s, hr * 0.95, Math.PI * 1.05, Math.PI * 1.95); ctx.fill(); ctx.restore(); }
    const hand = { L: le, R: re };
    if (o.swordIn) { const e = hand[o.swordIn], a = (o.swordAng ?? -20) * Math.PI / 180; const t = [e[0] + Math.cos(a) * 190 * s, e[1] + Math.sin(a) * 190 * s];
      stroke(ctx, [[e[0] - Math.cos(a) * 40 * s, e[1] - Math.sin(a) * 40 * s], e], { width: 13 * s, ink: 1, dry: 0.1, bristles: 10, taper: [0.05, 0.05] });
      stroke(ctx, [e, [(e[0] + t[0]) / 2, (e[1] + t[1]) / 2 - 6 * s], t], { width: 8 * s, ink: 0.75, dry: 0.15, bristles: 10, taper: [0.02, 0.6] });
      stroke(ctx, [[e[0] - Math.sin(a) * 18 * s, e[1] + Math.cos(a) * 18 * s], [e[0] + Math.sin(a) * 18 * s, e[1] - Math.cos(a) * 18 * s]], { width: 7 * s, ink: 1, bristles: 6 }); }
    if (o.spear) { const e = hand.R; stroke(ctx, [[e[0] + 30 * s, e[1] + 140 * s], [e[0] - 40 * s, e[1] - 260 * s]], { width: 7 * s, ink: 0.9, bristles: 7, dry: 0.3 }); stroke(ctx, [[e[0] - 40 * s, e[1] - 260 * s], [e[0] - 50 * s, e[1] - 320 * s]], { width: 11 * s, ink: 1, bristles: 8, taper: [0.1, 0.9] }); }
    if (o.holdItem) o.holdItem(ctx, hand, s);
    if (o.daisho) { stroke(ctx, [[hip[0] - 80 * s, hip[1] - 24 * s], [hip[0] + 70 * s, hip[1] + 16 * s]], { width: 8 * s, ink: 1, bristles: 8, dry: 0.2 }); stroke(ctx, [[hip[0] - 64 * s, hip[1] - 6 * s], [hip[0] + 50 * s, hip[1] + 26 * s]], { width: 7 * s, ink: 1, bristles: 8, dry: 0.2 }); }
    if (o.fan) { const e = hand.R; for (let k = 0; k < 9; k++) { const a = -2.6 + k * 0.17; stroke(ctx, [e, [e[0] + Math.cos(a) * 60 * s, e[1] + Math.sin(a) * 60 * s]], { width: 3 * s, ink: 0.9, bristles: 4 }); }
      wash(ctx, Array.from({ length: 10 }, (_, k) => { const a = -2.6 + k * 0.15; return [e[0] + Math.cos(a) * 60 * s, e[1] + Math.sin(a) * 60 * s]; }).concat([e]), { alpha: 0.85, color: [190, 50, 36], blur: 1, layers: 1, mid: 0.9 }); }
    if (o.brush) { const e = hand.R; stroke(ctx, [e, [e[0] + 18 * s, e[1] - 50 * s]], { width: 6 * s, ink: 0.9, bristles: 5 }); ctx.fillStyle = 'rgba(190,50,36,.95)'; ctx.beginPath(); ctx.ellipse(e[0] + 22 * s, e[1] - 60 * s, 5 * s, 11 * s, 0.35, 0, 6.283); ctx.fill(); }
    return { head, hand, hip };
  }
  function seal(ctx, x, y, sz, txt, font) {
    ctx.save(); ctx.fillStyle = 'rgba(184,44,32,.9)'; ctx.fillRect(x, y, sz, sz);
    ctx.globalCompositeOperation = 'destination-out'; ctx.font = `${sz * 0.56}px ${font}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#000'; ctx.fillText(txt, x + sz / 2, y + sz / 2 + sz * 0.03);
    ctx.strokeStyle = '#000'; ctx.lineWidth = 3; ctx.strokeRect(x + 6, y + 6, sz - 12, sz - 12);
    for (let k = 0; k < sz * 1.2; k++) { ctx.globalAlpha = R(0.3, 1); ctx.beginPath(); ctx.arc(x + R(0, sz), y + R(0, sz), R(0.5, 2.2), 0, 6.283); ctx.fill(); }
    ctx.restore();
  }
  // brush-textured text (dry edges)
  function inkText(ctx, txt, x, y, size, font, o = {}) {
    const c = document.createElement('canvas'); c.width = ctx.canvas.width; c.height = ctx.canvas.height; const t = c.getContext('2d');
    t.font = `${size}px ${font}`; t.textAlign = o.align || 'center'; t.textBaseline = 'alphabetic';
    if (o.halo) { t.save(); t.filter = 'blur(14px)'; t.fillStyle = `rgba(241,235,222,${o.halo})`; t.lineWidth = size * 0.3; t.strokeStyle = `rgba(241,235,222,${o.halo})`; t.strokeText(txt, x, y); t.restore(); }
    t.fillStyle = o.color || 'rgba(16,14,12,0.96)'; if (o.spacing) t.letterSpacing = o.spacing + 'px'; t.fillText(txt, x, y);
    t.globalCompositeOperation = 'destination-out'; const m = t.measureText(txt);
    const x0 = o.align === 'left' ? x : x - m.width / 2;
    for (let k = 0; k < (o.dry ?? 900); k++) { t.globalAlpha = R(0.25, 0.9); const px = x0 + R(-10, m.width + 10), py = y - size * R(-0.05, 0.85);
      if (rnd() < 0.85) { t.beginPath(); t.arc(px, py, R(0.4, 1.6), 0, 6.283); t.fill(); } else { t.save(); t.translate(px, py); t.rotate(R(-0.5, -0.2)); t.fillRect(0, 0, R(4, 12), R(0.5, 1)); t.restore(); } }
    ctx.drawImage(c, 0, 0);
  }
  window.Sumi = { bamboo, setSeed, R, rnd, fbm, n1, paper, stroke, wash, mountains, mist, sun, splatter, pine, person, seal, inkText, ink, resample };
})();
