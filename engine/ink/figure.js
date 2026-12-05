// Illustrated ink-and-wash people (replaces the stick figures). Same call as Sumi.person:
// Sumi.person2(ctx, x, feetY, s, o) with o = { arms:[L1,L2,R1,R2], legs:[...], look:'left'|'right', lean, face, brow, mouth,
//   hat, robe, obi, long, daisho, spear, fan, brush, holdItem(ctx, hand, s) }. Angles in degrees, 90 = straight down.
// Look: black brush outline of varying weight over flat watercolour washes with a wet darker edge, a face with real eyes,
// brows, nose and mouth that change with the expression, kimono with hanging sleeves, collar layers and an obi.
(function () {
  const S = window.Sumi; const R = (a = 0, b = 1) => S.R(a, b);
  const SKIN = [238, 214, 188], SKIN_SH = [214, 176, 146], WHITE = [244, 240, 230], HAIR = [26, 24, 26];
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  const dark = (c, k) => c.map(v => Math.round(v * k));
  // smooth closed path through points (Catmull-Rom to Bezier)
  function smooth(ctx, pts, closed = true) { const n = pts.length; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    const last = closed ? n : n - 1; for (let i = 0; i < last; i++) { const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
      const a = closed || i > 0 ? p0 : p1, d = closed || i < n - 2 ? p3 : p2;
      ctx.bezierCurveTo(p1[0] + (p2[0] - a[0]) / 6, p1[1] + (p2[1] - a[1]) / 6, p2[0] - (d[0] - p1[0]) / 6, p2[1] - (d[1] - p1[1]) / 6, p2[0], p2[1]); }
    if (closed) ctx.closePath(); }
  // watercolour fill: flat colour, a slightly darker wet edge, a soft shade on one side, then an ink outline
  function path(ctx, pts, sharp) { if (!sharp) return smooth(ctx, pts); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) ctx.lineTo(p[0], p[1]); ctx.closePath(); }
  // White Moon style fill: the shape is first knocked out in paper white (so nothing shows through), then the colour
  // goes on as a loose wash that is shifted off the outline toward the shadow side, leaving a sliver of bare paper on
  // the lit side; a flat, ragged-edged second tone gives the shadow (cel shading, no gradients); a few granulation
  // streaks; and the outline is a broken dry-brush line, heavy on the shadow side and the bottom, hairline on the lit side.
  const desat = (c, k) => { const m = (c[0] + c[1] + c[2]) / 3; return c.map(v => Math.round(v + (m - v) * k)); };
  function shape(ctx, pts, col, o = {}) {
    const sc = o.s || 1, xs = pts.map(p => p[0]), ys = pts.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, sd = o.shadeDir > 0 ? 1 : -1, big = (x1 - x0) > 30 * sc && o.shade !== false;
    const c = desat(col.map(v => Math.round(v + (255 - v) * (o.light ?? 0.1))), o.desat ?? 0.18);
    ctx.save(); path(ctx, pts, o.sharp);
    if (o.alpha == null) { ctx.fillStyle = 'rgb(243,239,229)'; ctx.fill(); }
    ctx.clip();
    if (big) { // colour wash slightly off-register
      const off = 5 * sc * sd, k = 0.97; path(ctx, pts.map(p => [cx + (p[0] - cx) * k + off, cy + (p[1] - cy) * k + 2 * sc]), o.sharp); ctx.fillStyle = rgba(c, o.alpha ?? 0.93); ctx.fill();
      // flat shadow tone with a ragged brush edge
      const ef = o.skin ? 0.74 : 0.6, edge = sd > 0 ? x0 + (x1 - x0) * (ef + R() * 0.06) : x1 - (x1 - x0) * (ef + R() * 0.06); ctx.beginPath(); const far = sd > 0 ? x1 + 10 : x0 - 10;
      ctx.moveTo(far, y0 - 5); const n = 9; for (let i = 0; i <= n; i++) { const yy = y0 - 5 + (y1 - y0 + 10) * i / n; ctx.lineTo(edge + (R() - 0.5) * 14 * sc + Math.sin(i * 1.7) * 6 * sc, yy); } ctx.lineTo(far, y1 + 5); ctx.closePath();
      ctx.save(); if (o.skin) ctx.filter = `blur(${3 * sc}px)`; ctx.fillStyle = rgba(dark(c, o.skin ? 0.88 : 0.74), o.skin ? 0.5 : 0.62); ctx.fill(); ctx.restore();
      // a soft lift of bare paper along the lit edge
      const g = ctx.createLinearGradient(sd > 0 ? x0 : x1, 0, sd > 0 ? x0 + 26 * sc : x1 - 26 * sc, 0); g.addColorStop(0, 'rgba(246,242,232,0.85)'); g.addColorStop(1, 'rgba(246,242,232,0)'); ctx.fillStyle = g; ctx.fillRect(x0 - 5, y0 - 5, x1 - x0 + 10, y1 - y0 + 10);
      ctx.filter = `blur(${6 * sc}px)`; const ng = Math.max(2, Math.round((x1 - x0) * (y1 - y0) / (2600 * sc * sc))); for (let i = 0; i < Math.min(ng, 14); i++) { // pigment blooms
        ctx.fillStyle = R() < 0.6 ? rgba(dark(c, 0.86), 0.16) : 'rgba(250,246,236,0.16)'; ctx.beginPath(); ctx.ellipse(x0 + R() * (x1 - x0), y0 + R() * (y1 - y0), (8 + R() * 18) * sc, (10 + R() * 26) * sc, R() * 3, 0, 6.283); ctx.fill(); } ctx.filter = 'none';
    } else { ctx.fillStyle = rgba(c, o.alpha ?? 0.95); ctx.fill(); }
    ctx.restore();
    if (o.line === false) return;
    const lw = (o.lw ?? 3.4) * sc, ink = o.ink ?? 0.9, ring = o.sharp ? [...pts, pts[0]] : outline(pts);
    if (o.sharp || !big) { if (o.sharp) pts.forEach((p, i) => line(ctx, [p, pts[(i + 1) % pts.length]], lw, ink, [0.05, 0.05])); else line(ctx, ring, lw, ink); return; }
    // broken outline: runs of 5-12 points, occasional gaps, weight from the side it is on
    let i = 0; const L = ring.length - 1;
    while (i < L) { const run = 5 + Math.floor(R() * 8), seg = ring.slice(i, Math.min(L + 1, i + run + 1)); i += run;
      if (seg.length < 2 || Math.hypot(seg[seg.length - 1][0] - seg[0][0], seg[seg.length - 1][1] - seg[0][1]) < 3) continue; if (R() < 0.14 && seg.length > 3) { i += 1; continue; }
      const mx = seg.reduce((a, p) => a + p[0], 0) / seg.length, my = seg.reduce((a, p) => a + p[1], 0) / seg.length;
      const side = ((mx - cx) / ((x1 - x0) / 2 + 1)) * sd, low = (my - cy) / ((y1 - y0) / 2 + 1);
      const wt = Math.max(0.6, 1.1 + side * 0.6 + Math.max(0, low) * 0.35) * (0.85 + R() * 0.3);
      S.stroke(ctx, seg, { width: lw * wt, ink, dry: 0.32, bristles: Math.max(5, Math.min(14, Math.round(lw * wt * 1.4))), taper: [0.2, 0.3] }); }
  }
  // points along the smooth closed curve, so the brush outline follows the same shape as the fill
  function outline(pts) { const n = pts.length, out = []; for (let i = 0; i < n; i++) { const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    for (let k = 0; k < 4; k++) { const t = k / 4, t2 = t * t, t3 = t2 * t; out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3))); } }
    out.push(out[0]); return out; }
  function line(ctx, pts, w, ink = 0.9, taper = [0.15, 0.2]) { S.stroke(ctx, pts, { width: w, ink, dry: 0.18, bristles: Math.max(5, Math.min(14, Math.round(w * 1.4))), taper }); }
  const P = (a, l, from, s) => [from[0] + Math.cos(a * Math.PI / 180) * l * s, from[1] + Math.sin(a * Math.PI / 180) * l * s];
  // a kimono sleeve wrapped round an arm (shoulder -> elbow -> wrist), with the wide sleeve bag hanging under the forearm
  function arm(ctx, sh, a1, a2, s, col, dir, long) { const el = P(a1, 74, sh, s), wr = P(a2, 66, el, s); const w = 24 * s;
    const up = Math.sin(a2 * Math.PI / 180) < -0.35; // forearm raised: the sleeve slides down to the elbow
    const n1 = norm(sh, el);
    if (up) { const mid = P(a2, 26, el, s), n2 = norm(el, mid); const hp = P(a2, 16, wr, s);
      shape(ctx, [[mid[0] + n2[0] * 9 * s, mid[1] + n2[1] * 9 * s], [wr[0] + n2[0] * 8 * s, wr[1] + n2[1] * 8 * s], [wr[0] - n2[0] * 8 * s, wr[1] - n2[1] * 8 * s], [mid[0] - n2[0] * 9 * s, mid[1] - n2[1] * 9 * s]], SKIN, { s, lw: 2.6, shade: false });
      const hang = (long ? 64 : 44) * s;
      shape(ctx, [[sh[0] + n1[0] * w, sh[1] + n1[1] * w], [el[0] + n1[0] * w, el[1] + n1[1] * w], [mid[0] + n2[0] * w * 1.1, mid[1] + n2[1] * w * 1.1], [mid[0] - n2[0] * w * 1.1, mid[1] - n2[1] * w * 1.1],
        [el[0] - 6 * s * dir, el[1] + hang], [el[0] - n1[0] * w, el[1] - n1[1] * w + hang * 0.5], [sh[0] - n1[0] * w, sh[1] - n1[1] * w]], col, { s, shadeDir: -dir });
      hand(ctx, hp, a2, s); return hp; }
    const n2 = norm(el, wr);
    const bag = Math.max(18, (long ? 70 : 46) * Math.max(0.2, Math.cos((a2 - 90) * Math.PI / 180) ** 2 + 0.3)) * s; // the sleeve hangs most when the forearm is level
    const poly = [[sh[0] + n1[0] * w, sh[1] + n1[1] * w], [el[0] + n1[0] * w, el[1] + n1[1] * w], [wr[0] + n2[0] * w * 1.1, wr[1] + n2[1] * w * 1.1],
      [wr[0] - n2[0] * w * 1.1, wr[1] - n2[1] * w * 1.1 + bag * 0.5], [(el[0] + wr[0]) / 2 - n2[0] * w, (el[1] + wr[1]) / 2 + bag], [el[0] - n1[0] * w, el[1] - n1[1] * w + bag * 0.4], [sh[0] - n1[0] * w, sh[1] - n1[1] * w]];
    shape(ctx, poly, col, { s, shadeDir: -dir });
    const hp = P(a2, 16, wr, s); hand(ctx, hp, a2, s); return hp; }
  // a small hand: palm oval turned along the forearm, with a thumb
  function hand(ctx, hp, a, s) { const r = a * Math.PI / 180, c = Math.cos(r), si = Math.sin(r), Q = (u, v) => [hp[0] + (u * c - v * si) * s, hp[1] + (u * si + v * c) * s];
    shape(ctx, [Q(-10, -9), Q(6, -10), Q(13, -3), Q(12, 7), Q(2, 10), Q(-10, 8)], SKIN, { s, lw: 2.4, shade: false, light: 0 }); line(ctx, [Q(-4, -9), Q(4, -15), Q(9, -12)], 2.4 * s, 0.85); }
  function norm(a, b) { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; }
  function leg(ctx, hip, a1, a2, s, col, dir) { const kn = P(a1, 92, hip, s), ft = P(a2, 86, kn, s), w = 17 * s, n1 = norm(hip, kn), n2 = norm(kn, ft);
    shape(ctx, [[hip[0] + n1[0] * w * 1.4, hip[1] + n1[1] * w], [kn[0] + n1[0] * w, kn[1] + n1[1] * w], [ft[0] + n2[0] * w * 0.8, ft[1] - 10 * s], [ft[0] - n2[0] * w * 0.8, ft[1] - 10 * s], [kn[0] - n1[0] * w, kn[1] - n1[1] * w], [hip[0] - n1[0] * w * 1.4, hip[1] - n1[1] * w]], col, { s, shadeDir: -dir });
    foot(ctx, ft, s, dir); return ft; }
  function foot(ctx, ft, s, dir) { shape(ctx, [[ft[0] - 12 * s * dir, ft[1] - 12 * s], [ft[0] + 20 * s * dir, ft[1] - 8 * s], [ft[0] + 24 * s * dir, ft[1]], [ft[0] - 14 * s * dir, ft[1]]], WHITE, { s, lw: 3, shade: false });
    line(ctx, [[ft[0] - 16 * s * dir, ft[1] + 2 * s], [ft[0] + 26 * s * dir, ft[1] + 2 * s]], 5 * s, 0.95); }

  function face(ctx, hx, hy, s, dir, o) { const f = o.face || 'neutral', E = (dx, dy) => [hx + (dx + 8) * dir * s, hy + dy * s];
    const eyeY = -2, eL = E(-10, eyeY), eR = E(12, eyeY);
    const wide = f === 'shock' || f === 'scared', closed = f === 'happy' || f === 'proud', half = f === 'bored' || f === 'sly';
    for (const [k, e] of [[0, eL], [1, eR]]) { const ew = (k ? 8 : 6.8) * s, eh = (wide ? 6.4 : half ? 3.2 : 5) * s;
      if (closed) { line(ctx, [[e[0] - ew, e[1] + 1 * s], [e[0], e[1] - 4 * s], [e[0] + ew, e[1] + 1 * s]], 3.4 * s, 1); continue; }
      const almond = () => { ctx.beginPath(); ctx.moveTo(e[0] - ew, e[1]); ctx.quadraticCurveTo(e[0], e[1] - eh * 1.6, e[0] + ew, e[1] - 0.5 * s); ctx.quadraticCurveTo(e[0], e[1] + eh * 1.1, e[0] - ew, e[1]); ctx.closePath(); };
      ctx.save(); almond(); ctx.fillStyle = rgba([248, 245, 238], 1); ctx.fill(); ctx.clip();
      const ix = e[0] + 1.6 * dir * s, iy = e[1] - 0.6 * s, ir = (wide ? 3 : 4.2) * s;
      ctx.fillStyle = rgba([58, 40, 32], 1); ctx.beginPath(); ctx.arc(ix, iy, ir, 0, 6.283); ctx.fill();
      ctx.fillStyle = rgba([12, 10, 10], 1); ctx.beginPath(); ctx.arc(ix, iy, ir * 0.55, 0, 6.283); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.beginPath(); ctx.arc(ix - ir * 0.35, iy - ir * 0.4, ir * 0.25, 0, 6.283); ctx.fill(); ctx.restore();
      // upper lid: heavy, with the outer corner flicked out; lower lid: a faint short line
      const outer = dir * (k ? 1 : -1) > 0 ? 1 : -1;
      line(ctx, [[e[0] - ew * 1.05, e[1] + 0.4 * s], [e[0], e[1] - eh * 1.25], [e[0] + ew * 1.05, e[1] - 0.8 * s], [e[0] + (ew + 4 * s) * (outer > 0 ? 1 : 1), e[1] - 3 * s]].map(q => q), 3.8 * s, 1, [0.12, 0.35]);
      line(ctx, [[e[0] - ew * 0.5, e[1] + eh * 0.85], [e[0] + ew * 0.6, e[1] + eh * 0.7]], 1.6 * s, 0.45, [0.3, 0.3]); }
    // brows
    const B = { neutral: [0, 0], worried: [-5, 4], sad: [-6, 5], shock: [-7, 0], scared: [-6, 4], angry: [5, -5], sly: [3, -4], happy: [-2, 0], proud: [-1, -2], bored: [2, 0] }[f] || [0, 0];
    for (const [k, e] of [[0, eL], [1, eR]]) { const inner = k ? -1 : 1, lift = B[0] + (f === 'sly' && k ? -5 : 0); const yIn = e[1] - 12 * s + (B[1] * -1 + (inner > 0 ? 0 : 0)) * s;
      const a = [e[0] - 8 * s * dir * (k ? 1 : 1), e[1] - 12 * s + lift * s * (k ? 0.4 : 1)], b = [e[0] + 8 * s * dir, e[1] - 12 * s + (k ? 1 : -1) * B[1] * s * dir * 0 + (k ? lift : -B[1]) * s * 0.6];
      line(ctx, k ? [[e[0] - 7 * s * dir, e[1] - 11 * s + B[1] * s], [e[0] + 8 * s * dir, e[1] - 13 * s + lift * s * 0.6]] : [[e[0] - 7 * s * dir, e[1] - 13 * s + lift * s * 0.6], [e[0] + 7 * s * dir, e[1] - 11 * s + B[1] * s]], 3.6 * s, 1, [0.1, 0.4]); void yIn; void a; void b; }
    // nose and mouth
    const n = E(24, 9); line(ctx, [[n[0] - 2 * s * dir, n[1] - 9 * s], [n[0] + 3 * s * dir, n[1]], [n[0] - 2 * s * dir, n[1] + 2 * s]], 2.6 * s, 0.85);
    const m = E(7, 20), M = (pts, w = 3) => line(ctx, pts.map(([dx, dy]) => [m[0] + dx * s * dir, m[1] + dy * s]), w * s, 1, [0.15, 0.15]);
    if (f === 'shock' || f === 'scared' || o.mouth === 'o') { ctx.fillStyle = rgba([90, 30, 30], 0.95); ctx.beginPath(); ctx.ellipse(m[0], m[1] + 1 * s, 4.5 * s, (f === 'shock' ? 7 : 5) * s, 0, 0, 6.283); ctx.fill(); }
    else if (f === 'happy' || f === 'proud') { ctx.fillStyle = rgba([120, 40, 36], 0.9); ctx.beginPath(); ctx.moveTo(m[0] - 8 * s * dir, m[1] - 2 * s); ctx.quadraticCurveTo(m[0], m[1] + 10 * s, m[0] + 8 * s * dir, m[1] - 3 * s); ctx.closePath(); ctx.fill(); M([[-8, -2], [0, 3], [8, -3]]); }
    else if (f === 'angry') { ctx.fillStyle = rgba(WHITE, 1); ctx.fillRect(m[0] - 7 * s, m[1] - 2 * s, 14 * s, 6 * s); M([[-8, -2], [8, -2]]); M([[-8, 4], [8, 4]]); }
    else if (f === 'sly') M([[-7, 1], [2, 2], [9, -3]]);
    else if (f === 'sad' || f === 'worried') M([[-6, 3], [0, 0], [6, 3]]);
    else M([[-6, 0], [6, 0]], 2.6);
    // cheek blush
    ctx.save(); ctx.filter = `blur(${4 * s}px)`; ctx.fillStyle = rgba([214, 110, 96], f === 'angry' ? 0.32 : 0.14); ctx.beginPath(); ctx.ellipse(hx + 6 * dir * s, hy + 10 * s, 9 * s, 5 * s, 0, 0, 6.283); ctx.fill(); ctx.restore();
    if (f === 'worried' || f === 'scared') { ctx.fillStyle = rgba([120, 170, 210], 0.85); ctx.beginPath(); ctx.ellipse(hx - 22 * dir * s, hy - 16 * s, 3.5 * s, 6 * s, 0, 0, 6.283); ctx.fill(); }
  }

  // brushed highlights on black hair: dry grey strokes from the crown toward the hairline
  function strands(ctx, crown, edge, s) { for (let k = 0; k < edge.length; k++) { if (R() < 0.35) continue; const e = edge[k], m = [(crown[0] + e[0]) / 2 + (R() - 0.5) * 6 * s, (crown[1] + e[1]) / 2 - 3 * s];
      S.stroke(ctx, [crown, m, [crown[0] + (e[0] - crown[0]) * 0.85, crown[1] + (e[1] - crown[1]) * 0.85]], { width: 3.2 * s, ink: 0.5, color: [120, 118, 126], dry: 0.6, bristles: 6, taper: [0.3, 0.5] }); } }
  function head(ctx, hx, hy, s, dir, o) { const hat = o.hat;
    // back hair (behind the face)
    if (hat === 'bun') shape(ctx, [[hx - 36 * s * dir, hy - 30 * s], [hx + 18 * s * dir, hy - 44 * s], [hx + 34 * s * dir, hy - 20 * s], [hx - 10 * s * dir, hy + 30 * s], [hx - 42 * s * dir, hy + 16 * s]], HAIR, { s, shade: false, lw: 3 }); if (hat === 'bun') strands(ctx, [hx + 6 * s * dir, hy - 40 * s], [[hx - 36 * s * dir, hy - 20 * s], [hx - 40 * s * dir, hy], [hx - 30 * s * dir, hy + 18 * s], [hx - 12 * s * dir, hy + 22 * s]], s);
    // face: a soft oval with a jaw toward the facing side, and an ear on the far side
    const fp = [[hx - 27 * s * dir, hy - 22 * s], [hx + 4 * s * dir, hy - 36 * s], [hx + 28 * s * dir, hy - 18 * s], [hx + 31 * s * dir, hy + 6 * s], [hx + 20 * s * dir, hy + 30 * s], [hx + 2 * s * dir, hy + 37 * s], [hx - 20 * s * dir, hy + 24 * s], [hx - 30 * s * dir, hy]];
    shape(ctx, fp, SKIN, { s, lw: 4, shadeDir: -dir, skin: true, desat: 0 });
    shape(ctx, [[hx - 22 * s * dir, hy - 4 * s], [hx - 31 * s * dir, hy - 2 * s], [hx - 30 * s * dir, hy + 12 * s], [hx - 21 * s * dir, hy + 12 * s]], SKIN_SH, { s, lw: 3, shade: false });
    face(ctx, hx, hy, s, dir, o);
    // hair and hats
    if (hat === 'kasa') { const p = [[hx - 92 * s, hy - 14 * s], [hx, hy - 84 * s], [hx + 92 * s, hy - 14 * s], [hx, hy - 24 * s]]; shape(ctx, p, [196, 160, 96], { s, shade: false, lw: 5 });
      for (let k = -3; k <= 3; k++) line(ctx, [[hx, hy - 80 * s], [hx + k * 26 * s, hy - 18 * s]], 2 * s, 0.45); return; }
    if (hat === 'jingasa') { shape(ctx, [[hx - 70 * s, hy - 22 * s], [hx, hy - 58 * s], [hx + 70 * s, hy - 22 * s], [hx, hy - 30 * s]], [34, 32, 34], { s, shade: false }); line(ctx, [[hx - 40 * s, hy - 38 * s], [hx + 40 * s, hy - 38 * s]], 2.5 * s, 0.4); return; }
    if (hat === 'hood') { ctx.save(); smooth(ctx, [[hx - 40 * s, hy - 10 * s], [hx - 6 * s, hy - 46 * s], [hx + 36 * s, hy - 24 * s], [hx + 38 * s, hy + 26 * s], [hx - 6 * s, hy + 44 * s], [hx - 40 * s, hy + 24 * s]]); smooth(ctx, [[hx - 18 * s * dir, hy - 12 * s], [hx + 30 * s * dir, hy - 12 * s], [hx + 30 * s * dir, hy + 6 * s], [hx - 18 * s * dir, hy + 6 * s]].reverse(), true);
      ctx.restore(); const outer = [[hx - 40 * s, hy - 10 * s], [hx - 6 * s, hy - 46 * s], [hx + 36 * s, hy - 24 * s], [hx + 38 * s, hy + 26 * s], [hx - 6 * s, hy + 44 * s], [hx - 40 * s, hy + 24 * s]];
      ctx.save(); ctx.beginPath(); smooth(ctx, outer); ctx.rect(hx - 20 * s, hy - 13 * s, 52 * s, 19 * s); ctx.fillStyle = rgba([30, 30, 40], 0.97); ctx.fill('evenodd'); ctx.restore(); line(ctx, [...outer, outer[0]], 4 * s, 0.95); return; }
    if (hat === 'monk') { ctx.save(); ctx.globalAlpha = 0.35; shape(ctx, [[hx - 27 * s * dir, hy - 22 * s], [hx + 4 * s * dir, hy - 37 * s], [hx + 27 * s * dir, hy - 20 * s], [hx, hy - 26 * s]], [120, 130, 150], { s, line: false, shade: false }); ctx.restore(); return; }
    // hair cap over the top of the head (everyone else)
    const cap = [[hx - 31 * s * dir, hy + 6 * s], [hx - 30 * s * dir, hy - 24 * s], [hx + 2 * s * dir, hy - 40 * s], [hx + 28 * s * dir, hy - 22 * s], [hx + 22 * s * dir, hy - 14 * s], [hx + 4 * s * dir, hy - 22 * s], [hx - 14 * s * dir, hy - 8 * s], [hx - 20 * s * dir, hy + 8 * s]];
    if (hat === 'topknot') { // shaved pate (sakayaki), side hair, and the folded topknot
      shape(ctx, [[hx - 22 * s * dir, hy - 28 * s], [hx + 6 * s * dir, hy - 38 * s], [hx + 24 * s * dir, hy - 24 * s], [hx, hy - 22 * s]], [176, 186, 200], { s, lw: 3, shade: false });
      shape(ctx, [[hx - 31 * s * dir, hy + 6 * s], [hx - 30 * s * dir, hy - 22 * s], [hx - 16 * s * dir, hy - 28 * s], [hx - 18 * s * dir, hy - 6 * s], [hx - 20 * s * dir, hy + 8 * s]], HAIR, { s, shade: false, lw: 3 });
      shape(ctx, [[hx - 10 * s * dir, hy - 40 * s], [hx + 26 * s * dir, hy - 50 * s], [hx + 30 * s * dir, hy - 43 * s], [hx - 6 * s * dir, hy - 34 * s]], HAIR, { s, shade: false, lw: 3 }); return; }
    shape(ctx, cap, HAIR, { s, shade: false, lw: 3 });
    strands(ctx, [hx + 2 * s * dir, hy - 38 * s], cap, s);
    if (hat === 'bun') { shape(ctx, [[hx - 30 * s * dir, hy - 52 * s], [hx - 2 * s * dir, hy - 70 * s], [hx + 20 * s * dir, hy - 52 * s], [hx - 4 * s * dir, hy - 36 * s]], HAIR, { s, shade: false, lw: 3 });
      line(ctx, [[hx - 34 * s * dir, hy - 64 * s], [hx + 24 * s * dir, hy - 44 * s]], 3 * s, 0.9); ctx.fillStyle = rgba([190, 50, 40], 0.95); ctx.beginPath(); ctx.arc(hx + 24 * s * dir, hy - 44 * s, 5 * s, 0, 6.283); ctx.fill(); }
    if (hat === 'eboshi') shape(ctx, [[hx - 22 * s * dir, hy - 30 * s], [hx - 12 * s * dir, hy - 110 * s], [hx + 18 * s * dir, hy - 96 * s], [hx + 22 * s * dir, hy - 30 * s]], [28, 26, 28], { s, shade: false, lw: 3 });
    if (hat === 'child') shape(ctx, [[hx - 6 * s * dir, hy - 40 * s], [hx + 10 * s * dir, hy - 52 * s], [hx + 18 * s * dir, hy - 38 * s]], HAIR, { s, shade: false, lw: 2 });
  }

  function person2(ctx, x, y, s, o = {}) {
    const dir = o.look === 'left' ? -1 : 1, lean = (o.lean || 0) * s;
    const hip = [x, y - 196 * s], sh = [x + lean * 0.8, y - 318 * s], hs = s * 0.88, hx = x + lean + 6 * s * dir, hy = y - 318 * s - 52 * hs;
    const robe = o.robe || [80, 90, 110], under = o.long ? robe : dark(robe, 0.75);
    const [la1, la2, ra1, ra2] = o.arms || [100, 95, 80, 85]; const [ll1, ll2, rl1, rl2] = o.legs || [100, 92, 80, 88];
    const shL = [sh[0] - 30 * s * dir, sh[1] + 6 * s], shR = [sh[0] + 30 * s * dir, sh[1] + 6 * s];
    // far arm first
    const farIsL = dir > 0; const handL0 = farIsL ? arm(ctx, shL, la1, la2, s, dark(robe, 0.85), dir, o.long) : null; const handR0 = !farIsL ? arm(ctx, shR, ra1, ra2, s, dark(robe, 0.85), dir, o.long) : null;
    // legs (short robes and hakama show them; long robes only show the feet under the hem)
    let feet = [];
    if (!o.long) { feet.push(leg(ctx, [hip[0] - 14 * s, hip[1] + 40 * s], ll1, ll2, s, under, dir)); feet.push(leg(ctx, [hip[0] + 14 * s, hip[1] + 40 * s], rl1, rl2, s, under, dir)); }
    else { const sp = (Math.cos(ll1 * Math.PI / 180) - Math.cos(rl1 * Math.PI / 180)) * 40 * s; foot(ctx, [x - 16 * s + sp * 0.5, y], s, dir); foot(ctx, [x + 18 * s - sp * 0.5, y], s, dir); }
    // body: kimono from shoulders to hem, crossed collar (left over right), obi, a few fold lines
    const hemY = o.long ? y - 16 * s : y - 112 * s, hw = o.long ? 66 : 58, sw = 44;
    const body = [[sh[0] - sw * s, sh[1] + 2 * s], [sh[0] + sw * s, sh[1] + 2 * s], [hip[0] + (hw - 10) * s, hip[1] - 10 * s], [x + hw * s, hemY], [x + 10 * s, hemY + 6 * s], [x - hw * s, hemY], [hip[0] - (hw - 10) * s, hip[1] - 10 * s]];
    shape(ctx, body, robe, { s, shadeDir: -dir });
    for (let k = -1; k <= 1; k += 2) line(ctx, [[hip[0] + k * 24 * s, hip[1] + 10 * s], [x + k * (hw - 16) * s, hemY - 6 * s]], 2.6 * s, 0.5);
    shape(ctx, [[sh[0] - 22 * s, sh[1] - 2 * s], [sh[0] + 4 * s * dir, sh[1] + 70 * s], [sh[0] + 24 * s, sh[1] - 2 * s], [sh[0] + 12 * s, sh[1] - 4 * s], [sh[0] + 2 * s * dir, sh[1] + 40 * s], [sh[0] - 12 * s, sh[1] - 4 * s]], WHITE, { s, lw: 3.4, shade: false });
    line(ctx, [[sh[0] - 26 * s * dir, sh[1] - 2 * s], [sh[0] + 10 * s * dir, sh[1] + 80 * s]], 6 * s, 0.95);
    if (o.obi) shape(ctx, [[hip[0] - 52 * s, hip[1] - 34 * s], [hip[0] + 52 * s, hip[1] - 34 * s], [hip[0] + 54 * s, hip[1] - 4 * s], [hip[0] - 54 * s, hip[1] - 4 * s]], o.obi, { s, lw: 2.6, shadeDir: -dir, sharp: true });
      line(ctx, [[hip[0] - 50 * s, hip[1] - 20 * s], [hip[0] + 50 * s, hip[1] - 20 * s]], 1.6 * s, 0.35);
    if (o.daisho) { const sw2 = (len, dy, wd) => { const a = [hip[0] + 30 * s * dir, hip[1] + dy * s], ang = 0.3, ex = -Math.cos(ang) * dir, ey = Math.sin(ang);
        const b = [a[0] + ex * len * s, a[1] + ey * len * s], h = [a[0] - ex * 40 * s, a[1] - ey * 40 * s], nx = -ey * wd * s, ny = ex * wd * s * dir;
        shape(ctx, [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]], [36, 30, 30], { s, sharp: true, shade: false, lw: 1.8, light: 0 });
        shape(ctx, [[h[0] + nx, h[1] + ny], [a[0] + nx, a[1] + ny], [a[0] - nx, a[1] - ny], [h[0] - nx, h[1] - ny]], [214, 204, 180], { s, sharp: true, shade: false, lw: 1.8, light: 0 });
        for (let k = 1; k < 5; k++) line(ctx, [[h[0] + (a[0] - h[0]) * k / 5 + nx, h[1] + (a[1] - h[1]) * k / 5 + ny], [h[0] + (a[0] - h[0]) * (k + 0.6) / 5 - nx, h[1] + (a[1] - h[1]) * (k + 0.6) / 5 - ny]], 1.6 * s, 0.8); };
      sw2(128, -26, 4.6); sw2(84, -12, 4); }
    const nearUp = Math.sin((farIsL ? ra1 : la1) * Math.PI / 180) < -0.3; let earlyHand = null;
    if (nearUp) earlyHand = farIsL ? arm(ctx, shR, ra1, ra2, s, robe, dir, o.long) : arm(ctx, shL, la1, la2, s, robe, dir, o.long);
    // neck and head
    shape(ctx, [[hx - 10 * s * dir - 2 * s, hy + 22 * hs], [hx + 10 * s * dir, hy + 22 * hs], [sh[0] + 12 * s * dir, sh[1] + 4 * s], [sh[0] - 10 * s * dir, sh[1] + 4 * s]], SKIN_SH, { s, lw: 3, shade: false });
    head(ctx, hx, hy, hs, dir, o);
    // near arm last, over the body
    const handR = farIsL ? (earlyHand || arm(ctx, shR, ra1, ra2, s, robe, dir, o.long)) : handR0; const handL = !farIsL ? (earlyHand || arm(ctx, shL, la1, la2, s, robe, dir, o.long)) : handL0;
    const hand = { L: handL, R: handR };
    if (o.spear) { const e = hand.R; line(ctx, [[e[0] + 30 * s, e[1] + 140 * s], [e[0] - 40 * s, e[1] - 260 * s]], 7 * s, 0.9); line(ctx, [[e[0] - 40 * s, e[1] - 260 * s], [e[0] - 50 * s, e[1] - 320 * s]], 11 * s, 1, [0.1, 0.9]); }
    if (o.holdItem) o.holdItem(ctx, hand, s);
    if (o.fan) { const e = hand.R; const pts = Array.from({ length: 10 }, (_, k) => { const a = -2.6 + k * 0.15; return [e[0] + Math.cos(a) * 60 * s, e[1] + Math.sin(a) * 60 * s]; }); shape(ctx, [...pts, e], [196, 56, 40], { s, lw: 3, shade: false }); }
    if (o.brush) { const e = hand.R; line(ctx, [e, [e[0] + 18 * s, e[1] - 50 * s]], 6 * s, 0.9); ctx.fillStyle = 'rgba(190,50,36,.95)'; ctx.beginPath(); ctx.ellipse(e[0] + 22 * s, e[1] - 60 * s, 5 * s, 11 * s, 0.35, 0, 6.283); ctx.fill(); }
    return { head: [hx, hy], hand, hip };
  }
  S.person2 = person2;
})();
