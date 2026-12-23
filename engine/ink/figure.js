// Illustrated ink-and-wash people (replaces the stick figures). Same call as Sumi.person:
// Sumi.person2(ctx, x, feetY, s, o) with o = { arms:[L1,L2,R1,R2], legs:[...], look:'left'|'right', lean, face, brow, mouth,
//   hat, robe, obi, long, daisho, spear, fan, brush, holdItem(ctx, hand, s) }. Angles in degrees, 90 = straight down.
// Look: black brush outline of varying weight over flat watercolour washes with a wet darker edge, a face with real eyes,
// brows, nose and mouth that change with the expression, kimono with hanging sleeves, collar layers and an obi.
(function () {
  const S = window.Sumi; const R = S.R;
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
  // watercolour fill, White Moon style: a light, uneven wash (paper shows through on the lit side), pigment pooling
  // in a darker wet edge, a few granulation streaks, then a fine ink outline of varying weight
  function shape(ctx, pts, col, o = {}) {
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const light = o.light ?? 0.12, c = col.map(v => Math.round(v + (255 - v) * light));
    ctx.save(); path(ctx, pts, o.sharp); if (o.alpha == null) { ctx.fillStyle = 'rgb(240,234,220)'; ctx.fill(); } ctx.fillStyle = rgba(c, o.alpha ?? 0.9); ctx.fill(); ctx.clip();
    if (o.shade !== false) { const lit = o.shadeDir > 0 ? x0 : x1, g = ctx.createLinearGradient(lit, 0, o.shadeDir > 0 ? x1 : x0, 0);
      g.addColorStop(0, 'rgba(250,246,236,0.42)'); g.addColorStop(0.28, 'rgba(250,246,236,0)'); g.addColorStop(0.7, rgba(dark(col, 0.75), 0)); g.addColorStop(1, rgba(dark(col, 0.7), 0.45));
      ctx.fillStyle = g; ctx.fillRect(x0 - 5, y0 - 5, x1 - x0 + 10, y1 - y0 + 10);

    }
    ctx.filter = `blur(${1.5 * (o.s || 1)}px)`; path(ctx, pts, o.sharp); ctx.strokeStyle = rgba(dark(col, 0.62), 0.55); ctx.lineWidth = (o.s || 1) * 6; ctx.stroke(); ctx.restore();
    if (o.line !== false) { const lw = (o.lw ?? 3.4) * (o.s || 1), ink = o.ink ?? 0.88;
      if (o.sharp) pts.forEach((p, i) => line(ctx, [p, pts[(i + 1) % pts.length]], lw, ink, [0.05, 0.05])); else { const r = outline(pts); line(ctx, [...r, r[1], r[2], r[3]], lw, ink, [0.04, 0.06]); } }
  }
  // points along the smooth closed curve, so the brush outline follows the same shape as the fill
  function outline(pts) { const n = pts.length, out = []; for (let i = 0; i < n; i++) { const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    for (let k = 0; k < 4; k++) { const t = k / 4, t2 = t * t, t3 = t2 * t; out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3))); } }
    out.push(out[0]); return out; }
  function spline(pts, k = 6) { if (pts.length < 3) { const out = []; for (let i = 0; i <= k; i++) out.push([pts[0][0] + (pts[1][0] - pts[0][0]) * i / k, pts[0][1] + (pts[1][1] - pts[0][1]) * i / k]); return out; }
    const out = [], n = pts.length; for (let i = 0; i < n - 1; i++) { const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(n - 1, i + 2)];
      for (let j = 0; j < k; j++) { const t = j / k, t2 = t * t, t3 = t2 * t; out.push([0, 1].map(q => 0.5 * ((2 * p1[q]) + (-p0[q] + p2[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t2 + (-p0[q] + 3 * p1[q] - 3 * p2[q] + p3[q]) * t3))); } }
    out.push(pts[n - 1]); return out; }
  function pen(ctx, pts, w, ink = 0.95, taper = [0.25, 0.35], col = [22, 18, 18]) { const P2 = spline(pts), L = [], Rr = [], N = P2.length;
    for (let i = 0; i < N; i++) { const a = P2[Math.max(0, i - 1)], b = P2[Math.min(N - 1, i + 1)], t = i / (N - 1); let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const pr = Math.max(0.12, Math.min(1, t / taper[0], (1 - t) / taper[1])), hw = w * 0.5 * Math.sqrt(pr); L.push([P2[i][0] + nx * hw, P2[i][1] + ny * hw]); Rr.push([P2[i][0] - nx * hw, P2[i][1] - ny * hw]); }
    ctx.beginPath(); ctx.moveTo(L[0][0], L[0][1]); for (const q of L.slice(1)) ctx.lineTo(q[0], q[1]); for (const q of Rr.reverse()) ctx.lineTo(q[0], q[1]); ctx.closePath(); ctx.fillStyle = rgba(col, ink); ctx.fill(); }
  function line(ctx, pts, w, ink = 0.9, taper = [0.15, 0.2]) {
    if (S.cleanLines) {  // town crowds: one solid, slightly tapered ink line, no dry-brush gaps or speckles around the figure
      const closed = pts.length > 3 && Math.hypot(pts[0][0] - pts[pts.length - 1][0], pts[0][1] - pts[pts.length - 1][1]) < w * 4;
      if (closed || pts.length > 14) { ctx.save(); ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = rgba([24, 20, 20], Math.min(1, ink + 0.05)); ctx.lineWidth = w * 0.78;
        ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (const q of pts.slice(1)) ctx.lineTo(q[0], q[1]); ctx.stroke(); ctx.restore(); return; }
      return pen(ctx, pts, w * 0.85, Math.min(1, ink + 0.05), taper.map(t => Math.max(0.08, t)), [24, 20, 20]); }
    S.stroke(ctx, pts, { width: w, ink, dry: 0.18, bristles: Math.max(5, Math.min(14, Math.round(w * 1.4))), taper }); }
  const P = (a, l, from, s) => [from[0] + Math.cos(a * Math.PI / 180) * l * s, from[1] + Math.sin(a * Math.PI / 180) * l * s];
  const add = (p, n, k) => [p[0] + n[0] * k, p[1] + n[1] * k];
  function norm(a, b) { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; }
  // a polygon with softly rounded corners, sampled densely so the fill and the ink outline follow the same edge
  function rounded(pts, r) { const out = [], n = pts.length;
    for (let i = 0; i < n; i++) { const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], rr = Array.isArray(r) ? r[i] : r;
      const d1 = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) || 1, d2 = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) || 1, k1 = Math.min(rr, d1 * 0.45) / d1, k2 = Math.min(rr, d2 * 0.45) / d2;
      const a = [p1[0] + (p0[0] - p1[0]) * k1, p1[1] + (p0[1] - p1[1]) * k1], c = [p1[0] + (p2[0] - p1[0]) * k2, p1[1] + (p2[1] - p1[1]) * k2];
      for (let j = 0; j <= 5; j++) { const t = j / 5, u = 1 - t; out.push([u * u * a[0] + 2 * u * t * p1[0] + t * t * c[0], u * u * a[1] + 2 * u * t * p1[1] + t * t * c[1]]); } }
    return out; }
  // fill + one continuous ink outline (no per-segment dots) for a dense outline
  let PAT = null; // active cloth pattern for the person being drawn (detail mode)
  function form(ctx, pts, col, s, o = {}) { const lw = (o.lw ?? 3.2) * s;
    shape(ctx, pts, col, { ...o, s, sharp: true, line: false });
    if (o.robe && PAT) { ctx.save(); path(ctx, pts, true); ctx.clip(); const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); PAT(ctx, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], s, col); ctx.restore(); }
    line(ctx, [...pts, pts[0], pts[1]], lw, o.ink ?? 0.9, [0.02, 0.02]); }
  const turn = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  // does a closed polygon cut through itself?
  function crosses(pts) { const n = pts.length; for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue;
    const a = pts[i], b = pts[i + 1], c = pts[j], d = pts[(j + 1) % n]; if (turn(a, b, c) * turn(a, b, d) < 0 && turn(c, d, a) * turn(c, d, b) < 0) return true; } return false; }
  function hull(pts) { const q = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const half = list => { const h = []; for (const p of list) { while (h.length > 1 && turn(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; };
    return [...half(q), ...half(q.reverse())]; }
  // kimono sleeve over the arm: upper arm and forearm inside a sleeve whose wide bag hangs down under the arm.
  // A raised forearm lets the sleeve slide back to the elbow and shows the bare forearm. Returns the hand point.
  function armGeom(sh, a1, a2, s) { const el = P(a1, 70, sh, s), wr = P(a2, 62, el, s); return { el, wr, hp: P(a2, 4, wr, s) }; }
  function arm(ctx, sh, a1, a2, s, col, dir, long, holding) { const { el, wr } = armGeom(sh, a1, a2, s);
    let n1 = norm(sh, el), n2 = norm(el, wr); if (n1[1] > 0) n1 = [-n1[0], -n1[1]]; if (n2[1] > 0) n2 = [-n2[0], -n2[1]]; // normals that point up
    const raised = wr[1] < el[1] - 14 * s;
    const open = raised ? P(a2, 20, el, s) : wr; // where the sleeve ends
    const horiz = Math.abs(Math.cos(a2 * Math.PI / 180)), hang = (long ? 62 : 44) * s * (raised ? 0.85 : 0.35 + 0.65 * horiz);
    const low = Math.max(el[1], open[1]) + hang, back = (raised ? el : open)[0], front = el[0];
    if (raised || horiz > 0.2) { // forearm across or up: the bag hangs as a soft rectangle under it
      const lip = add(open, n2, -16 * s), x0 = Math.min(back, front, lip[0]), x1 = Math.max(back, front, lip[0]), mid = (x0 + x1) / 2, wdt = Math.max(46 * s, x1 - x0);
      const bag = [[mid - wdt / 2, low - 8 * s], [mid - wdt / 2 + 6 * s, low], [mid + wdt / 2 - 6 * s, low], [mid + wdt / 2, low - 8 * s]];
      const poly = [add(sh, n1, 17 * s), add(el, n1, 15 * s), add(open, n2, 17 * s), add(open, n2, -17 * s),
        ...(lip[0] > mid ? [bag[3], bag[2], bag[1], bag[0]] : [bag[0], bag[1], bag[2], bag[3]]), add(sh, n1, -26 * s)];
      if (raised) { const skin = [add(open, n2, 9 * s), add(wr, n2, 8 * s), add(wr, n2, -8 * s), add(open, n2, -9 * s)]; form(ctx, rounded(skin, 4 * s), SKIN, s, { lw: 2.4, shade: false }); }
      // a sharply bent elbow folds this outline over itself, which leaves a see-through gap between forearm and bag: use its outer hull then
      if (crosses(poly)) { const h = hull(poly); form(ctx, rounded(h, 12 * s), col, s, { shadeDir: -dir, robe: true }); }
      else form(ctx, rounded(poly, [10, 10, 4, 4, 14, 14, 14, 14, 10].map(v => v * s)), col, s, { shadeDir: -dir, robe: true });
      { const c0 = add(el, n1, -6 * s); line(ctx, [c0, [c0[0] + (mid - c0[0]) * 0.5, c0[1] + (low - c0[1]) * 0.55], [mid - 4 * s, low - 14 * s]], 1.5 * s, 0.32); line(ctx, [add(open, n2, -10 * s), [(open[0] + mid) / 2 + 6 * s, low - 22 * s]], 1.3 * s, 0.26); }
    } else { // arm hanging down: the sleeve falls straight beside it, a little wider behind the arm
      const bk = -dir, poly = [add(sh, [dir, 0], 16 * s), [el[0] + 16 * s * dir, el[1]], [wr[0] + 15 * s * dir, wr[1] - 2 * s], [wr[0] - 10 * s * dir, wr[1] + 6 * s], [wr[0] + bk * 30 * s, wr[1] + (long ? 26 : 10) * s], [el[0] + bk * 30 * s, el[1] + 10 * s], add(sh, [bk, 0.4], 22 * s)];
      form(ctx, rounded(poly, [12, 8, 4, 6, 14, 12, 12].map(v => v * s)), col, s, { shadeDir: -dir, robe: true });
      line(ctx, [[el[0] - 4 * s * dir, el[1] + 18 * s], [wr[0] - 6 * s * dir, wr[1] - 10 * s]], 1.6 * s, 0.35); }
    const hp = P(a2, 4, wr, s); hand(ctx, hp, a2, s, dir, holding); return hp; }
  // a hand: palm, closed fingers and a thumb on the upper side, turned along the forearm
  function hand(ctx, hp, a, s, dir, fist) { const r = a * Math.PI / 180, c = Math.cos(r), si = Math.sin(r); let side = (-si * 0 + c) >= 0 ? -1 : 1; // thumb toward the top of the hand
    if (Math.abs(c) < 0.3) side = dir > 0 ? -1 : 1;
    const Q = (u, v) => [hp[0] + (u * c - v * side * si) * s, hp[1] + (u * si + v * side * c) * s];
    const pts = fist ? [Q(-2, -8), Q(8, -9), Q(14, -6), Q(16, 2), Q(12, 8), Q(-2, 8)] : [Q(-2, -7), Q(9, -8), Q(19, -6), Q(24, -1), Q(23, 4), Q(12, 7), Q(-2, 7)];
    form(ctx, rounded(pts, 3.5 * s), SKIN, s, { lw: 2.2, shade: false, light: 0 });
    form(ctx, rounded([Q(2, -6), Q(10, -12), Q(15, -12), Q(14, -8), Q(8, -4)], 2.5 * s), SKIN, s, { lw: 2, shade: false, light: 0 });
    if (!fist) pen(ctx, [Q(12, -1), Q(21, 0)], 1.2 * s, 0.45); }
  // a leg from hip to ankle; wear = bare (shin shows under a short robe), pants, gaiters or hakama (wide pleated trousers)
  function leg(ctx, hip, a1, a2, s, col, dir, wear, kneel) { let kn = P(a1, 94, hip, s), ft = P(a2, 90, kn, s);
    if (kneel) { kn = [hip[0] + 74 * s * dir, hip[1] + 76 * s]; ft = [hip[0] - 18 * s * dir, hip[1] + 92 * s]; }
    const n1 = norm(hip, kn), n2 = norm(kn, ft);
    if (wear === 'hakama') { const w0 = 22 * s, w1 = 30 * s; const poly = [add(hip, n1, w0), add(kn, n1, w1 * 0.95), add(ft, n2, w1), add(ft, n2, -w1), add(kn, n1, -w1 * 0.95), add(hip, n1, -w0)];
      form(ctx, rounded(poly, 6 * s), col, s, { shadeDir: -dir }); for (const k of [-0.4, 0.35]) line(ctx, [add(hip, n1, w0 * k), add(kn, n1, w1 * k * 0.95), add(ft, n2, w1 * k)], 1.8 * s, 0.4); }
    else { const skin = wear === 'bare', c = skin ? SKIN : col, w = 15 * s, cf = [kn[0] + (ft[0] - kn[0]) * 0.32, kn[1] + (ft[1] - kn[1]) * 0.32];
      const back = dir > 0 ? 1 : -1, cw = k => (k === back ? 1.12 : 0.9) * w;   // the calf swells at the back of the shin, the shin bone stays straight in front
      const poly = skin && !kneel ? [add(hip, n1, w * 1.3), add(kn, n1, w * 0.96), add(cf, n2, cw(1)), add(ft, n2, w * 0.66), add(ft, n2, -w * 0.66), add(cf, n2, -cw(-1)), add(kn, n1, -w * 0.96), add(hip, n1, -w * 1.3)]
        : [add(hip, n1, w * 1.3), add(kn, n1, w), add(ft, n2, w * 0.72), add(ft, n2, -w * 0.72), add(kn, n1, -w), add(hip, n1, -w * 1.3)];
      form(ctx, rounded(poly, 6 * s), c, s, { shadeDir: -dir, lw: skin ? 2.6 : 3, shade: !skin });
      if (wear === 'gaiters') { const g0 = [kn[0] + (ft[0] - kn[0]) * 0.18, kn[1] + (ft[1] - kn[1]) * 0.18]; form(ctx, rounded([add(g0, n2, w * 0.95), add(ft, n2, w * 0.8), add(ft, n2, -w * 0.8), add(g0, n2, -w * 0.95)], 4 * s), [206, 200, 184], s, { lw: 2.4, shade: false });
        for (let k = 1; k < 4; k++) { const q = [g0[0] + (ft[0] - g0[0]) * k / 4, g0[1] + (ft[1] - g0[1]) * k / 4]; line(ctx, [add(q, n2, w * 0.85), add(q, n2, -w * 0.85)], 1.4 * s, 0.4); } } }
    foot(ctx, kneel ? [ft[0], ft[1]] : ft, s, dir, kneel); return ft; }
  // tabi sock on a zori sandal, toes toward the facing side
  function foot(ctx, ft, s, dir, flat) { const X = u => ft[0] + u * s * dir;
    if (flat) { form(ctx, rounded([[X(-4), ft[1] - 12 * s], [X(10), ft[1] - 12 * s], [X(12), ft[1]], [X(-6), ft[1]]], 4 * s), WHITE, s, { lw: 2.4, shade: false }); return; }
    line(ctx, [[X(-16), ft[1] + 1 * s], [X(30), ft[1] + 1 * s]], 5 * s, 0.95, [0.05, 0.05]);
    form(ctx, rounded([[X(-14), ft[1] - 2 * s], [X(-12), ft[1] - 14 * s], [X(6), ft[1] - 16 * s], [X(22), ft[1] - 9 * s], [X(28), ft[1] - 2 * s]], [6, 5, 6, 5, 3].map(v => v * s)), WHITE, s, { lw: 2.6, shade: false });
    pen(ctx, [[X(18), ft[1] - 10 * s], [X(19), ft[1] - 3 * s]], 1.2 * s, 0.5); }

  function face(ctx, hx, hy, s, dir, o) { o = Object.assign({}, o, { soft: o.soft ?? (o.hat === 'bun' || o.hat === 'child') }); const f = o.face || 'neutral', E = (dx, dy) => [hx + (dx + 8) * dir * s, hy + dy * s];
    const eyeY = -2, eL = E(-10, eyeY), eR = E(12, eyeY);
    const wide = f === 'shock' || f === 'scared', closed = f === 'happy' || f === 'proud', half = f === 'bored' || f === 'sly';
    for (const [k, e] of [[0, eL], [1, eR]]) { const ew = (k ? 7.5 : 6.5) * s;
      if (closed) { pen(ctx, [[e[0] - ew, e[1] + 1 * s], [e[0], e[1] - 4 * s], [e[0] + ew, e[1] + 1 * s]], 3.2 * s, 1); continue; }
      ctx.fillStyle = rgba(WHITE, 1); ctx.beginPath(); ctx.ellipse(e[0], e[1], ew, (wide ? 6.5 : 4.6) * s, 0, 0, 6.283); ctx.fill();
      { const ix = e[0] + 2 * dir * s, iy = e[1] + (half ? 1.2 : 0.4) * s, ir = (wide ? 2.8 : 3.6) * s; ctx.fillStyle = rgba([48, 34, 28], 1); ctx.beginPath(); ctx.arc(ix, iy, ir, 0, 6.283); ctx.fill(); ctx.fillStyle = rgba(HAIR, 1); ctx.beginPath(); ctx.arc(ix, iy, ir * 0.55, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.95)'; ctx.beginPath(); ctx.arc(ix - ir * 0.35, iy - ir * 0.4, ir * 0.28, 0, 6.283); ctx.fill(); }
      pen(ctx, [[e[0] - ew - 1 * s, e[1] + (half ? -0.5 : 0.5) * s], [e[0], e[1] - (half ? 2 : 5.2) * s - (wide ? 2 * s : 0)], [e[0] + ew + 1.5 * s, e[1] - 0.2 * s]], (o.soft ? 2.4 : 2.8) * s, 1, [0.05, 0.35]);
      if (!wide) pen(ctx, [[e[0] - ew * 0.5, e[1] + 4.2 * s], [e[0] + ew * 0.6, e[1] + 3.6 * s]], 1.0 * s, 0.35, [0.3, 0.3]); }  // a faint lower lid
    // brows
    const B = { neutral: [0, 0], worried: [-5, 4], sad: [-6, 5], shock: [-7, 0], scared: [-6, 4], angry: [5, -5], sly: [3, -4], happy: [-2, 0], proud: [-1, -2], bored: [2, 0] }[f] || [0, 0];
    for (const [k, e] of [[0, eL], [1, eR]]) { const inner = k ? -1 : 1, lift = B[0] + (f === 'sly' && k ? -5 : 0); const yIn = e[1] - 12 * s + (B[1] * -1 + (inner > 0 ? 0 : 0)) * s;
      const a = [e[0] - 8 * s * dir * (k ? 1 : 1), e[1] - 12 * s + lift * s * (k ? 0.4 : 1)], b = [e[0] + 8 * s * dir, e[1] - 12 * s + (k ? 1 : -1) * B[1] * s * dir * 0 + (k ? lift : -B[1]) * s * 0.6];
      const calm = !['angry', 'sly'].includes(f), up = o.soft ? -2.0 : 0, bw = (o.soft ? 2.0 : 3.0) * s;
      if (calm) { const yin = e[1] - (12.5 + up) * s - B[1] * s * 0.8, yout = e[1] - (11 + up) * s + lift * s * 0.3, ymid = Math.min(yin, yout) - 2.2 * s;  // soft arch, inner end level or raised
        const pin = [e[0] + (k ? -7 : 7) * s * dir, yin], pout = [e[0] + (k ? 9 : -8) * s * dir, yout];
        pen(ctx, [pin, [(pin[0] + pout[0]) / 2, ymid], pout], bw, 0.95, [0.15, 0.55]); }
      else pen(ctx, k ? [[e[0] - 7 * s * dir, e[1] - 11 * s - B[1] * s], [e[0] + 8 * s * dir, e[1] - 13 * s + lift * s * 0.6]] : [[e[0] - 7 * s * dir, e[1] - 13 * s + lift * s * 0.6], [e[0] + 7 * s * dir, e[1] - 11 * s - B[1] * s]], 3.4 * s, 1, [0.1, 0.4]);
      void yIn; void a; void b; }
    // nose and mouth
    const n = E(24, 9); pen(ctx, [[n[0] - 2 * s * dir, n[1] - 9 * s], [n[0] + 3 * s * dir, n[1]], [n[0] - 2 * s * dir, n[1] + 2 * s]], 2.6 * s, 0.85);
    const m = E(7, 20), M = (pts, w = 3) => pen(ctx, pts.map(([dx, dy]) => [m[0] + dx * s * dir, m[1] + dy * s]), w * s, 1, [0.15, 0.15]);
    if (f === 'shock' || f === 'scared' || o.mouth === 'o') { ctx.fillStyle = rgba([90, 30, 30], 0.95); ctx.beginPath(); ctx.ellipse(m[0], m[1] + 1 * s, 4.5 * s, (f === 'shock' ? 7 : 5) * s, 0, 0, 6.283); ctx.fill(); }
    else if (f === 'happy' || f === 'proud') { ctx.fillStyle = rgba([120, 40, 36], 0.9); ctx.beginPath(); ctx.moveTo(m[0] - 8 * s * dir, m[1] - 2 * s); ctx.quadraticCurveTo(m[0], m[1] + 10 * s, m[0] + 8 * s * dir, m[1] - 3 * s); ctx.closePath(); ctx.fill(); M([[-8, -2], [0, 3], [8, -3]]); }
    else if (f === 'angry') { const Mp = (dx, dy) => [m[0] + dx * s * dir, m[1] + dy * s]; ctx.beginPath(); const q = [Mp(-8, 0), Mp(0, -2), Mp(8, 1), Mp(6, 7), Mp(-6, 6)]; ctx.moveTo(...q[0]); for (const v of q.slice(1)) ctx.lineTo(...v); ctx.closePath(); ctx.fillStyle = rgba([80, 26, 24], 0.95); ctx.fill();
      ctx.beginPath(); ctx.moveTo(...Mp(-7, 0.4)); ctx.lineTo(...Mp(0, -1.4)); ctx.lineTo(...Mp(7, 1.2)); ctx.lineTo(...Mp(6.6, 3.4)); ctx.lineTo(...Mp(-6.6, 2.6)); ctx.closePath(); ctx.fillStyle = rgba(WHITE, 1); ctx.fill(); M([[-8, 0], [0, -2], [8, 1]], 2.6); }
    else if (f === 'sly') M([[-7, 1], [2, 2], [9, -3]]);
    else if (f === 'sad' || f === 'worried') M([[-6, 3], [0, 0], [6, 3]]);
    else M([[-5, -0.2], [0, 1.2], [5, -0.8]], 2.2);
    if (o.detail && o.hat === 'bun') { for (const [k, e] of [[0, eL], [1, eR]]) { const out = k ? dir : -dir, ew = (k ? 7.5 : 6.5) * s;  // a lash flick at the OUTER corner of each eye
        pen(ctx, [[e[0] + out * (ew - 1 * s), e[1] - 2 * s], [e[0] + out * (ew + 3.5 * s), e[1] - 4.5 * s]], 1.6 * s, 0.9, [0.1, 0.5]); }
      if (!(f === 'shock' || f === 'scared' || f === 'happy' || f === 'proud' || f === 'angry')) { ctx.fillStyle = 'rgba(196,52,52,0.85)'; ctx.beginPath(); ctx.ellipse(m[0], m[1] + 1 * s, 4.5 * s, 2.6 * s, 0, 0, 6.283); ctx.fill(); } }
    // cheek blush
    ctx.save(); ctx.filter = `blur(${4 * s}px)`; ctx.fillStyle = rgba([214, 110, 96], f === 'angry' ? 0.45 : 0.25); ctx.beginPath(); ctx.ellipse(hx + 6 * dir * s, hy + 10 * s, 9 * s, 5 * s, 0, 0, 6.283); ctx.fill(); ctx.restore();
    if (f === 'worried' || f === 'scared') { ctx.fillStyle = rgba([120, 170, 210], 0.85); ctx.beginPath(); ctx.ellipse(hx - 22 * dir * s, hy - 16 * s, 3.5 * s, 6 * s, 0, 0, 6.283); ctx.fill(); }
  }

  function head(ctx, hx, hy, s, dir, o) { const hat = o.hat;
    // back hair (behind the face)
    if (hat === 'bun') shape(ctx, [[hx - 36 * s * dir, hy - 30 * s], [hx + 18 * s * dir, hy - 44 * s], [hx + 34 * s * dir, hy - 20 * s], [hx - 10 * s * dir, hy + 30 * s], [hx - 42 * s * dir, hy + 16 * s]], HAIR, { s, shade: false, lw: 3 });
    // face: a soft oval with a jaw toward the facing side, and an ear on the far side
    const fp = [[hx - 27 * s * dir, hy - 22 * s], [hx + 4 * s * dir, hy - 36 * s], [hx + 28 * s * dir, hy - 18 * s], [hx + 31 * s * dir, hy + 6 * s], [hx + 20 * s * dir, hy + 30 * s], [hx + 2 * s * dir, hy + 37 * s], [hx - 20 * s * dir, hy + 24 * s], [hx - 30 * s * dir, hy]];
    shape(ctx, fp, SKIN, { s, lw: 4, shadeDir: -dir });
    const ear = () => {
    shape(ctx, [[hx - 22 * s * dir, hy - 6 * s], [hx - 30 * s * dir, hy - 8 * s], [hx - 35 * s * dir, hy + 1 * s], [hx - 31 * s * dir, hy + 12 * s], [hx - 22 * s * dir, hy + 14 * s]], SKIN, { s, lw: 2.6, shade: false, light: 0 });
      pen(ctx, [[hx - 25 * s * dir, hy - 3 * s], [hx - 31 * s * dir, hy + 1 * s], [hx - 27 * s * dir, hy + 8 * s]], 1.8 * s, 0.6);
    }; ear();
    face(ctx, hx, hy, s, dir, o);
    // hair and hats
    if (hat === 'kasa') { const p = [[hx - 92 * s, hy - 14 * s], [hx, hy - 84 * s], [hx + 92 * s, hy - 14 * s], [hx, hy - 24 * s]]; shape(ctx, p, [196, 160, 96], { s, shade: false, lw: 5 });
      for (let k = -3; k <= 3; k++) line(ctx, [[hx, hy - 80 * s], [hx + k * 26 * s, hy - 18 * s]], 2 * s, 0.45); return; }
    if (hat === 'jingasa') { shape(ctx, [[hx - 70 * s, hy - 22 * s], [hx, hy - 58 * s], [hx + 70 * s, hy - 22 * s], [hx, hy - 30 * s]], [34, 32, 34], { s, shade: false }); line(ctx, [[hx - 40 * s, hy - 38 * s], [hx + 40 * s, hy - 38 * s]], 2.5 * s, 0.4); return; }
    if (hat === 'hood') { ctx.save(); smooth(ctx, [[hx - 40 * s, hy - 10 * s], [hx - 6 * s, hy - 46 * s], [hx + 36 * s, hy - 24 * s], [hx + 38 * s, hy + 26 * s], [hx - 6 * s, hy + 44 * s], [hx - 40 * s, hy + 24 * s]]); smooth(ctx, [[hx - 18 * s * dir, hy - 12 * s], [hx + 30 * s * dir, hy - 12 * s], [hx + 30 * s * dir, hy + 6 * s], [hx - 18 * s * dir, hy + 6 * s]].reverse(), true);
      ctx.restore(); const outer = [[hx - 40 * s, hy - 10 * s], [hx - 6 * s, hy - 46 * s], [hx + 36 * s, hy - 24 * s], [hx + 38 * s, hy + 26 * s], [hx - 6 * s, hy + 44 * s], [hx - 40 * s, hy + 24 * s]];
      ctx.save(); ctx.beginPath(); smooth(ctx, outer); ctx.rect(hx - 20 * s, hy - 13 * s, 52 * s, 19 * s); ctx.fillStyle = rgba([30, 30, 40], 0.97); ctx.fill('evenodd'); ctx.restore(); line(ctx, [...outer, outer[0]], 4 * s, 0.95); return; }
    if (hat === 'tengai') { // komuso's woven basket hat that hides the whole head
      const b = [[hx - 40 * s, hy + 34 * s], [hx - 44 * s, hy - 20 * s], [hx - 30 * s, hy - 58 * s], [hx, hy - 66 * s], [hx + 30 * s, hy - 58 * s], [hx + 44 * s, hy - 20 * s], [hx + 40 * s, hy + 34 * s], [hx, hy + 40 * s]];
      shape(ctx, b, [182, 150, 98], { s, lw: 3.4, shadeDir: -dir }); for (let k = -3; k <= 4; k++) line(ctx, [[hx - 42 * s, hy + k * 10 * s - 8 * s], [hx, hy + k * 10 * s - 4 * s], [hx + 42 * s, hy + k * 10 * s - 8 * s]], 1.4 * s, 0.35); return; }
    if (hat === 'monk') { ctx.save(); ctx.globalAlpha = 0.35; shape(ctx, [[hx - 27 * s * dir, hy - 22 * s], [hx + 4 * s * dir, hy - 37 * s], [hx + 27 * s * dir, hy - 20 * s], [hx, hy - 26 * s]], [120, 130, 150], { s, line: false, shade: false }); ctx.restore(); return; }
    // hair cap over the top of the head (everyone else)
    const cap = [[hx - 31 * s * dir, hy + 6 * s], [hx - 30 * s * dir, hy - 24 * s], [hx + 2 * s * dir, hy - 40 * s], [hx + 28 * s * dir, hy - 22 * s], [hx + 22 * s * dir, hy - 14 * s], [hx + 4 * s * dir, hy - 22 * s], [hx - 14 * s * dir, hy - 8 * s], [hx - 20 * s * dir, hy + 8 * s]];
    if (hat === 'topknot') { // shaved pate (sakayaki), side hair, and the folded topknot
      shape(ctx, [[hx - 22 * s * dir, hy - 28 * s], [hx + 6 * s * dir, hy - 38 * s], [hx + 24 * s * dir, hy - 24 * s], [hx, hy - 22 * s]], [222, 210, 204], { s, lw: 3, shade: false });
      shape(ctx, [[hx - 12 * s * dir, hy - 26 * s], [hx - 28 * s * dir, hy - 24 * s], [hx - 36 * s * dir, hy - 6 * s], [hx - 33 * s * dir, hy + 16 * s], [hx - 26 * s * dir, hy + 22 * s], [hx - 27 * s * dir, hy + 4 * s], [hx - 22 * s * dir, hy - 14 * s]], HAIR, { s, shade: false, lw: 2.6 });
      for (let k = 0; k < 3; k++) pen(ctx, [[hx - (16 + k * 4) * s * dir, hy - 22 * s], [hx - (30 + k * 1.5) * s * dir, hy - 8 * s], [hx - (30 + k) * s * dir, hy + 12 * s]], 1.2 * s, 0.35, [0.3, 0.3], [150, 150, 160]);
      ear();
      shape(ctx, [[hx - 16 * s * dir, hy - 33 * s], [hx - 10 * s * dir, hy - 41 * s], [hx + 8 * s * dir, hy - 45 * s], [hx + 20 * s * dir, hy - 43 * s], [hx + 21 * s * dir, hy - 39 * s], [hx + 6 * s * dir, hy - 38 * s], [hx - 8 * s * dir, hy - 33 * s]], HAIR, { s, shade: false, lw: 2.6 });
      shape(ctx, [[hx - 13 * s * dir, hy - 33 * s], [hx - 8 * s * dir, hy - 41 * s], [hx - 4 * s * dir, hy - 40 * s], [hx - 8 * s * dir, hy - 32 * s]], [244, 240, 230], { s, shade: false, lw: 1.6 });  // motoyui paper tie
      if (o.detail) pen(ctx, [[hx - 2 * s * dir, hy - 41 * s], [hx + 9 * s * dir, hy - 43 * s], [hx + 18 * s * dir, hy - 41.5 * s]], 1.0 * s, 0.4, [0.3, 0.3], [150, 150, 160]);
      if (o.band) shape(ctx, [[hx - 32 * s, hy - 16 * s], [hx + 31 * s, hy - 22 * s], [hx + 31 * s, hy - 12 * s], [hx - 32 * s, hy - 6 * s]], o.band, { s, shade: false, lw: 2.2 }); // hachimaki towel
      return; }
    shape(ctx, cap, HAIR, { s, shade: false, lw: 3 });
    if (o.detail) { strands(ctx, [[[hx - 26 * s * dir, hy - 22 * s], [hx + 4 * s * dir, hy - 36 * s], [hx + 22 * s * dir, hy - 20 * s]], [[hx - 22 * s * dir, hy + 4 * s], [hx - 14 * s * dir, hy - 12 * s], [hx + 6 * s * dir, hy - 24 * s]]], s, 5);
      ctx.save(); ctx.filter = `blur(${2 * s}px)`; ctx.strokeStyle = 'rgba(200,200,215,0.35)'; ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.arc(hx - 2 * s * dir, hy - 4 * s, 30 * s, dir > 0 ? 3.6 : 5.1, dir > 0 ? 4.4 : 5.9); ctx.stroke(); ctx.restore(); }
    if (hat === 'bun') { shape(ctx, [[hx - 30 * s * dir, hy - 52 * s], [hx - 2 * s * dir, hy - 70 * s], [hx + 20 * s * dir, hy - 52 * s], [hx - 4 * s * dir, hy - 36 * s]], HAIR, { s, shade: false, lw: 3 });
      line(ctx, [[hx - 34 * s * dir, hy - 64 * s], [hx + 24 * s * dir, hy - 44 * s]], 3 * s, 0.9); ctx.fillStyle = rgba([190, 50, 40], 0.95); ctx.beginPath(); ctx.arc(hx + 24 * s * dir, hy - 44 * s, 5 * s, 0, 6.283); ctx.fill();
      if (o.detail) { strands(ctx, [[[hx - 26 * s * dir, hy - 52 * s], [hx - 2 * s * dir, hy - 66 * s], [hx + 16 * s * dir, hy - 52 * s]], [[hx - 20 * s * dir, hy - 44 * s], [hx - 4 * s * dir, hy - 42 * s], [hx + 10 * s * dir, hy - 48 * s]]], s, 4);
        for (let k = 0; k < 3; k++) { const fx = hx + (12 + k * 7) * s * dir, fy = hy - (40 + k * 3) * s; pen(ctx, [[fx, fy], [fx + 4 * s * dir, fy + (10 + k * 4) * s]], 1.4 * s, 0.9, [0.1, 0.1], [190, 50, 40]); ctx.fillStyle = 'rgba(230,180,70,.95)'; ctx.beginPath(); ctx.arc(fx + 4 * s * dir, fy + (11 + k * 4) * s, 2.2 * s, 0, 6.283); ctx.fill(); } } }
    if (hat === 'eboshi') shape(ctx, [[hx - 22 * s * dir, hy - 30 * s], [hx - 12 * s * dir, hy - 110 * s], [hx + 18 * s * dir, hy - 96 * s], [hx + 22 * s * dir, hy - 30 * s]], [28, 26, 28], { s, shade: false, lw: 3 });
    if (hat === 'child') shape(ctx, [[hx - 6 * s * dir, hy - 40 * s], [hx + 10 * s * dir, hy - 52 * s], [hx + 18 * s * dir, hy - 38 * s]], HAIR, { s, shade: false, lw: 2 });
  }

  // walk and run cycles (phase 0-1, facing right): bent knees on the swinging leg, arms swing against the legs,
  // the body leans into a run. Angles in degrees, 90 = straight down, smaller = forward.
  function cyclePose(kind, phase) { const T = phase * 2 * Math.PI, run = kind === 'run';
    const legAt = (f) => { const th = 90 - (run ? 38 : 22) * Math.sin(f), swing = Math.max(0, Math.cos(f)); // cos > 0 while the leg swings forward
      const bend = run ? 14 + 70 * Math.pow(swing, 1.2) : 3 + 34 * Math.pow(swing, 1.6); return [th, th + bend]; };
    const armAt = (f) => { const up = 90 + (run ? 46 : 18) * Math.sin(f), bendF = run ? 84 : 14 + 10 * Math.max(0, -Math.sin(f)); return [up, up - bendF]; };
    const [l1, l2] = legAt(T), [r1, r2] = legAt(T + Math.PI), [a1, a2] = armAt(T), [b1, b2] = armAt(T + Math.PI);
    return { legs: [l1, l2, r1, r2], arms: [a1, a2, b1, b2], lean: run ? 14 : 3, lift: run ? 14 * Math.max(0, Math.cos(2 * T)) : 0 }; }

  // ---- detail mode (o.detail): cloth patterns, crests, kesa, hair strands, lashes. Patterns are anchored to the hip so they move with the body.
  let ANC = [0, 0];
  const hash = (i, j) => { const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return h - Math.floor(h); };
  const lighten = (c, k) => c.map(v => Math.round(v + (255 - v) * k));
  const PATTERNS = {
    kasuri: (ctx, b, s, col) => { const g = 24 * s, c = rgba(lighten(col, 0.55), 0.85); ctx.strokeStyle = c; ctx.lineCap = 'round';
      for (let j = Math.floor((b[1] - ANC[1]) / g) - 1; j * g + ANC[1] < b[3] + g; j++) for (let i = Math.floor((b[0] - ANC[0]) / g) - 1; i * g + ANC[0] < b[2] + g; i++) {
        const x = ANC[0] + i * g + (j % 2) * g / 2, y = ANC[1] + j * g; ctx.lineWidth = 2.6 * s; ctx.beginPath(); ctx.moveTo(x - 5 * s, y); ctx.lineTo(x - 1 * s, y); ctx.moveTo(x + 2 * s, y); ctx.lineTo(x + 6 * s, y); ctx.moveTo(x, y - 5 * s); ctx.lineTo(x, y - 1.5 * s); ctx.moveTo(x, y + 2 * s); ctx.lineTo(x, y + 5 * s); ctx.stroke(); } },
    stripes: (ctx, b, s, col) => { const g = 10 * s; ctx.strokeStyle = rgba(dark(col, 0.72), 0.7); ctx.lineWidth = 2.2 * s;
      for (let x = ANC[0] + Math.floor((b[0] - ANC[0]) / g) * g; x < b[2]; x += g) { ctx.beginPath(); ctx.moveTo(x, b[1]); ctx.lineTo(x, b[3]); ctx.stroke(); }
      ctx.strokeStyle = rgba(lighten(col, 0.3), 0.5); ctx.lineWidth = 1 * s; for (let x = ANC[0] + Math.floor((b[0] - ANC[0]) / g) * g + g / 2; x < b[2]; x += g) { ctx.beginPath(); ctx.moveTo(x, b[1]); ctx.lineTo(x, b[3]); ctx.stroke(); } },
    sakura: (ctx, b, s, col) => { const g = 44 * s;
      for (let j = Math.floor((b[1] - ANC[1]) / g) - 1; j * g + ANC[1] < b[3] + g; j++) for (let i = Math.floor((b[0] - ANC[0]) / g) - 1; i * g + ANC[0] < b[2] + g; i++) {
        const x = ANC[0] + (i + 0.5 * (j % 2) + 0.3 * hash(i, j)) * g, y = ANC[1] + (j + 0.3 * hash(j, i)) * g, r = (5 + 3 * hash(i + 3, j)) * s, rot = hash(i, j + 7) * 6.28;
        const big = hash(i + 9, j) > 0.55; ctx.fillStyle = big ? 'rgba(246,226,226,0.92)' : rgba(lighten(col, 0.45), 0.8);
        for (let k = 0; k < 5; k++) { const a = rot + k * 1.2566; ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.75, r * 0.5, a, 0, 6.283); ctx.fill(); }
        ctx.fillStyle = 'rgba(230,180,70,0.95)'; ctx.beginPath(); ctx.arc(x, y, r * 0.35, 0, 6.283); ctx.fill(); }
      // bokashi: the hem darkens toward the feet
      const gr = ctx.createLinearGradient(0, b[1] + (b[3] - b[1]) * 0.55, 0, b[3]); gr.addColorStop(0, rgba(dark(col, 0.6), 0)); gr.addColorStop(1, rgba(dark(col, 0.55), 0.55)); ctx.fillStyle = gr; ctx.fillRect(b[0], b[1], b[2] - b[0], b[3] - b[1]); },
    seigaiha: (ctx, b, s, col) => { const g = 26 * s; ctx.strokeStyle = rgba(lighten(col, 0.4), 0.55); ctx.lineWidth = 1.6 * s;
      for (let j = Math.floor((b[1] - ANC[1]) / (g / 2)) - 1; j * g / 2 + ANC[1] < b[3] + g; j++) for (let i = Math.floor((b[0] - ANC[0]) / g) - 1; i * g + ANC[0] < b[2] + g; i++) {
        const x = ANC[0] + i * g + (j % 2) * g / 2, y = ANC[1] + j * g / 2; for (const r of [0.5, 0.36, 0.22]) { ctx.beginPath(); ctx.arc(x, y, g * r, Math.PI, 2 * Math.PI); ctx.stroke(); } } },
    plain: (ctx, b, s, col) => { // fine weave so a plain robe still reads as cloth
      ctx.strokeStyle = rgba(dark(col, 0.8), 0.07); ctx.lineWidth = 0.7 * s; const g = 4 * s; for (let y = b[1]; y < b[3]; y += g) { ctx.beginPath(); ctx.moveTo(b[0], y); ctx.lineTo(b[2], y + 2 * s); ctx.stroke(); } },
  };
  function crest(ctx, c, r, s) { ctx.fillStyle = 'rgba(246,242,232,0.97)'; ctx.beginPath(); ctx.arc(c[0], c[1], r, 0, 6.283); ctx.fill();
    ctx.fillStyle = 'rgba(40,36,36,0.95)'; for (let k = 0; k < 3; k++) { const a = k * 2.094 - 1.57, hx = c[0] + Math.cos(a) * r * 0.36, hy = c[1] + Math.sin(a) * r * 0.36;
      ctx.beginPath(); ctx.arc(hx, hy, r * 0.27, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(hx + Math.cos(a + 1.57) * r * 0.27, hy + Math.sin(a + 1.57) * r * 0.27);
      ctx.quadraticCurveTo(c[0] + Math.cos(a + 1.2) * r * 0.85, c[1] + Math.sin(a + 1.2) * r * 0.85, c[0] + Math.cos(a + 2.2) * r * 0.62, c[1] + Math.sin(a + 2.2) * r * 0.62); ctx.lineTo(hx, hy); ctx.fill(); }
    ctx.strokeStyle = 'rgba(40,36,36,0.8)'; ctx.lineWidth = 1.3 * s; ctx.beginPath(); ctx.arc(c[0], c[1], r * 0.93, 0, 6.283); ctx.stroke(); }
  function strands(ctx, pts, s, n, col = [120, 118, 128], a = 0.55) { for (let k = 0; k < n; k++) { const t = (k + 0.5) / n; const q = pts.map(([p0, p1]) => [p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t]); pen(ctx, q, 1.1 * s, a, [0.3, 0.3], col); } }
  function person2(ctx, x, y, s, o = {}) {
    if (o.cycle) { const c = cyclePose(o.cycle.kind, o.cycle.phase), m = a => 180 - a; o = { ...o, lean: c.lean * (o.look === 'left' ? -1 : 1) };
      o.arms = o.look === 'left' ? [m(c.arms[2]), m(c.arms[3]), m(c.arms[0]), m(c.arms[1])] : c.arms; o.legs = o.look === 'left' ? [m(c.legs[2]), m(c.legs[3]), m(c.legs[0]), m(c.legs[1])] : c.legs; o.lift = c.lift; }
    if (o.armHold || o.farHold) { const a = [...(o.arms || [100, 95, 80, 85])], ni = o.look === 'left' ? 0 : 2, fi = 2 - ni; // arms fixed by a load (pole, umbrella)
      if (o.armHold) { a[ni] = o.look === 'left' ? 180 - o.armHold[0] : o.armHold[0]; a[ni + 1] = o.look === 'left' ? 180 - o.armHold[1] : o.armHold[1]; }
      if (o.farHold) { a[fi] = o.look === 'left' ? 180 - o.farHold[0] : o.farHold[0]; a[fi + 1] = o.look === 'left' ? 180 - o.farHold[1] : o.farHold[1]; }
      o = { ...o, arms: a }; }
    const dir = o.look === 'left' ? -1 : 1, kneel = !!o.kneel;
    const wear = o.long ? 'long' : (o.legwear || (o.daisho ? 'hakama' : o.spear ? 'gaiters' : (o.hat === 'hood' || o.hat === 'none') ? 'pants' : 'bare'));
    const LG = o.legs || [100, 92, 80, 88], reach = (a, b) => 94 * Math.sin(a * Math.PI / 180) + 90 * Math.sin(b * Math.PI / 180);
    const hipH = kneel ? 96 : Math.min(190, Math.max(reach(LG[0], LG[1]), reach(LG[2], LG[3])) + 6) + (o.lift || 0);
    const hip = [x, y - hipH * s];
    ANC = [hip[0], hip[1]]; PAT = o.detail ? (PATTERNS[o.pattern] || PATTERNS.plain) : null;
    // the upper body bends at the hip (bows, running, sneaking); everything above the waist goes through W()
    const rot = Math.max(-50, Math.min(50, o.lean || 0)) * Math.PI / 180, cr = Math.cos(rot), sr = Math.sin(rot);
    const W = (u, v) => { const px = u * s, py = -v * s; return [hip[0] + px * cr - py * sr, hip[1] + px * sr + py * cr]; }; // u: screen x offset, v: up from the hip
    const F = u => u * dir; // forward along the facing
    const robe = o.robe || [80, 90, 110], robeFar = dark(robe, 0.84), under = dark(robe, 0.72);
    const deg = rot * 180 / Math.PI; let [la1, la2, ra1, ra2] = o.arms || [100, 95, 80, 85]; const [ll1, ll2, rl1, rl2] = o.legs || [100, 92, 80, 88];
    if (deg) { la1 -= deg * 0.6; ra1 -= deg * 0.6; la2 -= deg * 0.3; ra2 -= deg * 0.3; } // arms keep hanging roughly with gravity
    const farIsL = dir > 0, shoulder = (k) => W(F(k * 34), 122); // k = -1 far (back) shoulder, +1 near
    const shFar = W(F(-30), 120), shNear = W(F(30), 120);
    const [fa1, fa2, na1, na2] = farIsL ? [la1, la2, ra1, ra2] : [ra1, ra2, la1, la2];
    const [fl1, fl2, nl1, nl2] = farIsL ? [ll1, ll2, rl1, rl2] : [rl1, rl2, ll1, ll2];
    // swords sit on the far (left) hip: scabbards behind the body, hilts forward of the obi
    const swordAt = [hip[0] + F(18) * s, hip[1] - 46 * s];
    const scab = (len, dy, wd) => { const a = [swordAt[0], swordAt[1] + dy * s], ang = 0.36, b = [a[0] - Math.cos(ang) * len * s * dir, a[1] + Math.sin(ang) * len * s], n = norm(a, b);
      form(ctx, rounded([add(a, n, wd * s), add(b, n, wd * s * 0.8), add(b, n, -wd * s * 0.8), add(a, n, -wd * s)], 2 * s), [34, 30, 32], s, { lw: 1.8, shade: false, light: 0 }); };
    const hilt = (len, dy, wd) => { const a = [swordAt[0], swordAt[1] + dy * s], ang = 0.36, h = [a[0] + Math.cos(ang) * len * s * dir, a[1] - Math.sin(ang) * len * s], n = norm(a, h);
      form(ctx, rounded([add(a, n, wd * s * 1.6), add(a, n, -wd * s * 1.6), add(a, n, -wd * s * 1.6).map((v, i) => v + (h[i] - a[i]) * 0.08), add(a, n, wd * s * 1.6).map((v, i) => v + (h[i] - a[i]) * 0.08)], 1 * s), [60, 56, 50], s, { lw: 1.4, shade: false, light: 0 }); // guard
      form(ctx, rounded([add(a, n, wd * s), add(h, n, wd * s), add(h, n, -wd * s), add(a, n, -wd * s)], 2.5 * s), [222, 212, 188], s, { lw: 1.8, shade: false, light: 0 });
      for (let k = 1; k < 5; k++) { const q = [a[0] + (h[0] - a[0]) * (k + 0.5) / 6, a[1] + (h[1] - a[1]) * (k + 0.5) / 6]; line(ctx, [add(q, n, wd * s * 0.9), add([q[0] + (h[0] - a[0]) * 0.07, q[1] + (h[1] - a[1]) * 0.07], n, -wd * s * 0.9)], 1.4 * s, 0.8); } };
    if (o.daisho) { scab(132, -8, 4.4); scab(92, 6, 4); }
    if (o.behind) o.behind(ctx, W, s, dir); // loads carried on the back sit behind the far arm and the body
    // far arm (behind the body)
    let handFar = null; if (!o.nofar) handFar = arm(ctx, shFar, fa1, fa2, s, robeFar, dir, o.long);
    // legs
    const hipFar = [hip[0] - F(10) * s, hip[1] + 4 * s], hipNear = [hip[0] + F(10) * s, hip[1] + 4 * s];
    const hak = dark(robe, 0.9);
    if (wear === 'hakama' && kneel) { // kneeling in hakama: one wide pleated mound from the waist over the knees
      foot(ctx, [x - F(52) * s, y], s, dir, true);
      form(ctx, rounded([W(-42, 40), W(42, 40), [x + F(84) * s, y - 70 * s], [x + F(96) * s, y - 4 * s], [x - F(54) * s, y - 2 * s], [x - F(56) * s, y - 50 * s]].map((p, i, a) => dir > 0 ? p : a[[1, 0, 5, 4, 3, 2][i]] && p), 10 * s), hak, s, { shadeDir: -dir });
      for (const k of [0.2, 0.55]) line(ctx, [W(F(k * 60), 36), [x + F(k * 150) * s, y - 8 * s]], 1.8 * s, 0.4); }
    else if (wear !== 'long') { leg(ctx, hipFar, fl1, fl2, s, wear === 'hakama' ? dark(robe, 0.78) : under, dir, wear, kneel); leg(ctx, hipNear, nl1, nl2, s, wear === 'hakama' ? hak : under, dir, wear, kneel);
      if (wear === 'hakama') form(ctx, rounded([W(-42, 40), W(42, 40), [hip[0] + 40 * s, hip[1] + 26 * s], [hip[0] + 6 * s, hip[1] + 34 * s], [hip[0] - 40 * s, hip[1] + 26 * s]], 8 * s), hak, s, { shadeDir: -dir }); }
    // skirt of the robe (hakama-wearers tuck the kimono in, so they have none)
    const waistL = W(-40, 38), waistR = W(40, 38);
    if (wear === 'long') { const sp = (Math.cos(ll1 * Math.PI / 180) - Math.cos(rl1 * Math.PI / 180)) * 30 * s;
      if (kneel) { foot(ctx, [x - 30 * s * dir, y], s, dir, true); }
      else { foot(ctx, [x - 10 * s * dir + sp * 1.1 * dir, y], s, dir); foot(ctx, [x + 10 * s * dir - sp * 1.1 * dir, y], s, dir); }  // small kimono steps, the tabi peeking out in turn
      const sw = Math.abs(sp) * 0.45, hem = kneel ? [[x + F(96) * s, y - 4 * s], [x - F(58) * s, y - 2 * s]] : [[x + F(58) * s + sw * dir, y - 10 * s], [x - F(56) * s + sw * dir, y - 12 * s]];  // hem swings forward a little with each step
      const skirt = kneel ? [waistL, waistR, [x + F(92) * s, y - 70 * s], hem[0], hem[1], [x - F(60) * s, y - 60 * s]].map(p => p) : [waistL, waistR, ...(dir > 0 ? [hem[0], hem[1]] : [hem[1], hem[0]])];
      form(ctx, rounded(dir > 0 || kneel ? skirt : skirt, 10 * s), robe, s, { shadeDir: -dir, robe: true });
      line(ctx, [W(F(12), 36), [x + F(kneel ? 40 : 16) * s, y - 14 * s]], 2.6 * s, 0.6); // front edge of the kimono
      for (const k of [-0.5, 0.45]) line(ctx, [W(k * 70, 30), [x + k * 96 * s, y - 20 * s]], 1.6 * s, 0.3); }
    else if (wear !== 'hakama') { const hemY = kneel ? y - 30 * s : y - 104 * s;
      const sk = kneel ? [waistL, waistR, [x + F(70) * s, hemY], [x - F(40) * s, hemY + 6 * s]] : [waistL, waistR, [x + 50 * s, hemY], [x + F(6) * s, hemY + 4 * s], [x - 50 * s, hemY]];
      form(ctx, rounded(sk, 9 * s), robe, s, { shadeDir: -dir, robe: true });
      line(ctx, [W(F(12), 36), [x + F(14) * s, hemY - 2 * s]], 2.4 * s, 0.55); for (const k of [-30, 34]) line(ctx, [W(F(k * 0.8), 30), [x + F(k) * s, hemY - 6 * s]], 1.4 * s, 0.25); }
    // torso: shoulders, chest, waist
    const torso = [W(-40, 38), W(-44, 98), W(-48, 116), W(-30, 128), W(30, 128), W(48, 116), W(44, 98), W(40, 38)];
    form(ctx, rounded(torso, [8, 14, 12, 10, 10, 12, 14, 8].map(v => v * s)), robe, s, { shadeDir: -dir, robe: true });
    line(ctx, [W(F(-30), 112), W(F(-26), 80), W(F(-30), 46)], 1.6 * s, 0.3); line(ctx, [W(F(32), 108), W(F(26), 76), W(F(30), 44)], 1.6 * s, 0.28);
    line(ctx, [W(F(-14), 92), W(F(-4), 70), W(F(-8), 48)], 1.3 * s, 0.22);
    // crossed collar, left over right: white under-collar inside a darker collar band
    const nk = W(F(2), 128), cTop1 = W(F(-14), 130), cTop2 = W(F(16), 130), cBot = W(F(12), 62);
    form(ctx, rounded([cTop1, cTop2, W(F(6), 100), cBot, W(F(-4), 100)], 3 * s), WHITE, s, { lw: 2.2, shade: false });
    form(ctx, rounded([W(F(-20), 130), W(F(-12), 132), W(F(18), 66), W(F(10), 60)], 3 * s), dark(robe, 0.62), s, { lw: 2.2, shade: false });
    form(ctx, rounded([W(F(22), 130), W(F(14), 132), W(F(2), 104), W(F(8), 98)], 3 * s), dark(robe, 0.62), s, { lw: 2, shade: false });
    void nk;
    if (o.detail && o.crest) { crest(ctx, W(F(-22), 108), 8.5 * s, s); crest(ctx, W(F(30), 106), 7.5 * s, s); }
    if (o.detail && o.kesa) { // monk's patchwork stole over the far shoulder, across the chest
      const band = [W(F(-36), 124), W(F(-18), 128), W(F(40), 40), W(F(22), 34)]; form(ctx, band, o.kesa, s, { lw: 2, shade: false });
      for (let k = 1; k < 6; k++) { const t = k / 6, a = [band[0][0] + (band[3][0] - band[0][0]) * t, band[0][1] + (band[3][1] - band[0][1]) * t], b2 = [band[1][0] + (band[2][0] - band[1][0]) * t, band[1][1] + (band[2][1] - band[1][1]) * t]; line(ctx, [a, b2], 1.3 * s, 0.55); }
      line(ctx, [[(band[0][0] + band[1][0]) / 2, (band[0][1] + band[1][1]) / 2], [(band[2][0] + band[3][0]) / 2, (band[2][1] + band[3][1]) / 2]], 1.1 * s, 0.4); }
    // obi (a woman's is taller, with the knot behind)
    if (o.obi) { const tall = o.hat === 'bun', t0 = tall ? 84 : 62, t1 = 32;
      if (tall) form(ctx, rounded([W(F(-38), 92), W(F(-70), 96), W(F(-72), 50), W(F(-40), 46)], 5 * s), dark(o.obi, 0.85), s, { lw: 2.4, shade: false });
      form(ctx, rounded([W(-42, t0), W(42, t0), W(41, t1), W(-41, t1)], 3 * s), o.obi, s, { lw: 2.4, shadeDir: -dir });
      line(ctx, [W(-40, (t0 + t1) / 2), W(40, (t0 + t1) / 2)], 1.4 * s, 0.3); }
    if (o.daisho) { hilt(44, -8, 4.6); hilt(34, 6, 4.2); }
    // spear (behind the near hand, so the fingers close over it)
    const nearHand = armGeom(shNear, na1, na2, s).hp;
    if (o.spear) { const e = nearHand, top = [e[0] + 4 * s * dir, e[1] - 290 * s], bot = [e[0] - 2 * s * dir, Math.min(y - 2 * s, e[1] + 170 * s)];
      line(ctx, [bot, top], 6.5 * s, 0.92, [0.02, 0.02]); const n = norm(bot, top);
      form(ctx, rounded([add(top, n, 5 * s), [top[0] + 2 * s * dir, top[1] - 70 * s], add(top, n, -5 * s)], 2 * s), [196, 198, 204], s, { lw: 2, shade: false }); }
    // a raised near arm goes behind the head; a lowered one in front of the body
    const nearUp = Math.sin(na1 * Math.PI / 180) < -0.3 || Math.sin(na2 * Math.PI / 180) < -0.6; let handNear = null;
    if (nearUp) handNear = arm(ctx, shNear, na1, na2, s, robe, dir, o.long, !!(o.spear || o.holdItem));
    // neck and head
    const hx = W(F(6), 178)[0], hy = W(F(6), 178)[1];
    form(ctx, rounded([W(F(-6), 160), W(F(12), 160), W(F(14), 126), W(F(-10), 126)], 4 * s), SKIN_SH, s, { lw: 2.6, shade: false });
    { const hs = o.headScale || 1; head(ctx, hx, hy + 37 * s * (1 - hs), s * hs, dir, o); }  // children: a bigger head on the small body
    if (!nearUp) handNear = arm(ctx, shNear, na1, na2, s, robe, dir, o.long, !!(o.spear || o.holdItem));
    const hand = farIsL ? { L: handFar || nearHand, R: handNear } : { L: handNear, R: handFar || nearHand };
    if (o.holdItem) o.holdItem(ctx, hand, s, W, dir);
    const e = farIsL ? hand.R : hand.L;
    if (o.fan) { const pts = Array.from({ length: 9 }, (_, k) => { const a = (dir > 0 ? -2.5 : -0.64) + k * 0.14; return [e[0] + Math.cos(a) * 46 * s, e[1] + Math.sin(a) * 46 * s]; });
      form(ctx, [...pts, e], [232, 224, 200], s, { lw: 2.4, shade: false }); for (const q of pts.filter((_, k) => k % 2)) line(ctx, [e, q], 1.2 * s, 0.4); form(ctx, rounded(pts.slice(0, 3).concat([[e[0] + (pts[2][0] - e[0]) * 0.7, e[1] + (pts[2][1] - e[1]) * 0.7], [e[0] + (pts[0][0] - e[0]) * 0.7, e[1] + (pts[0][1] - e[1]) * 0.7]]), 2 * s), [196, 56, 40], s, { lw: 1.6, shade: false }); }
    if (o.brush) { line(ctx, [[e[0] - 4 * s * dir, e[1] + 8 * s], [e[0] + 14 * s * dir, e[1] - 46 * s]], 5 * s, 0.9); ctx.fillStyle = 'rgba(190,50,36,.95)'; ctx.beginPath(); ctx.ellipse(e[0] + 17 * s * dir, e[1] - 56 * s, 4.5 * s, 10 * s, 0.3 * dir, 0, 6.283); ctx.fill(); }
    return { head: [hx, hy], hand, hip };
  }
  S.person2 = person2; S.fig = { shape, form, line, pen, rounded, smooth, dark, lighten, rgba };
})();
