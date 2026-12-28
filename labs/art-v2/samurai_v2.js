// Art test v2: the samurai, redrawn. Canvas 1000 x 1500, feet on (500, 1460), about 1090 px from sole to crown, facing right
// (three-quarter view), light from the upper left. One rig (feet, hips, shoulders, elbows, wrists, head) drives every pose,
// so the cloth is rebuilt round the limbs in each frame. window.drawSamurai(ctx, {pose, t: 0..1, face, blink, talk})
(function () {
  const TAU = Math.PI * 2, rad = a => a * Math.PI / 180, lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const V = (x, y) => [x, y], add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], len = a => Math.hypot(a[0], a[1]) || 1e-6;
  const unit = a => { const l = len(a); return [a[0] / l, a[1] / l]; }, perp = a => [-a[1], a[0]], mix = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)], pol = (a, l) => [Math.cos(rad(a)) * l, Math.sin(rad(a)) * l];
  const C = { ink: [30, 22, 24], skin: [241, 205, 172], skinSh: [214, 158, 128], robe: [62, 68, 88], robeSh: [34, 37, 56], robeHi: [96, 105, 128], juban: [250, 245, 232], obi: [186, 48, 38], obiSh: [132, 28, 30],
    hak: [150, 146, 142], hakSh: [98, 94, 104], hakHi: [186, 181, 172], tabi: [250, 246, 236], hair: [30, 26, 32], pate: [206, 200, 196], straw: [206, 172, 112], gold: [204, 158, 72], saya: [44, 26, 30], hilt: [236, 226, 204] };
  const rgba = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  let g, seed = 1; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  // ---- curves: a list of points; a point with a third value 1 is a hard corner, the rest is smoothed (centripetal enough for cloth)
  function curve(pts, closed, k = 9) { const n = pts.length, out = [], P = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)], m = closed ? n : n - 1;
    for (let i = 0; i < m; i++) { const b = P(i), c = P(i + 1), a = b[2] ? b : P(i - 1), d = c[2] ? c : P(i + 2), L = len(sub(c, b));
      const ta = unit(sub(c, a)), tb = unit(sub(d, b)), h = L * 0.36, c1 = b[2] ? mix(b, c, .33) : add(b, ta, h), c2 = c[2] ? mix(b, c, .67) : add(c, tb, -h);
      for (let j = 0; j < k; j++) { const t = j / k, u = 1 - t; out.push([0, 1].map(q => u * u * u * b[q] + 3 * u * u * t * c1[q] + 3 * u * t * t * c2[q] + t * t * t * c[q])); } }
    if (!closed) out.push(pts[n - 1].slice(0, 2)); return out; }
  const trace = q => { g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let i = 1; i < q.length; i++) g.lineTo(q[i][0], q[i][1]); };
  // ---- one brush stroke: a ribbon whose width swells and tapers
  function brush(pts, w, o = {}) { const q = o.raw ? pts : curve(pts, false, 10), n = q.length, L = [], R = [], t0 = o.t0 ?? .3, t1 = o.t1 ?? .45;
    for (let i = 0; i < n; i++) { const d = unit(sub(q[Math.min(n - 1, i + 1)], q[Math.max(0, i - 1)])), p = perp(d), t = i / (n - 1), pr = Math.min(1, (t / t0 + .10) , ((1 - t) / t1 + .06)), hw = w * .5 * Math.sqrt(Math.max(.02, pr)); L.push(add(q[i], p, hw)); R.push(add(q[i], p, -hw)); }
    trace([...L, ...R.reverse()]); g.closePath(); g.fillStyle = rgba(o.col || C.ink, o.a ?? .95); g.fill(); }
  // ---- closed contour, heavier where the form turns away from the light (right and underneath)
  function contour(q, w, col = C.ink) { const n = q.length, A = [], B = [];
    let area = 0; for (let i = 0; i < n; i++) { const a = q[i], b = q[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; } const sg = area > 0 ? 1 : -1;
    const ws = q.map((p, i) => { const d = unit(sub(q[(i + 2) % n], q[(i - 2 + n) % n])), out = [d[1] * sg, -d[0] * sg]; return w * (.62 + .62 * clamp(out[0] * .62 + out[1] * .62, 0, 1)); });
    for (let i = 0; i <= n; i++) { const k = i % n, d = unit(sub(q[(k + 1) % n], q[(k - 1 + n) % n])), p = perp(d), hw = .5 * (ws[(k - 1 + n) % n] + ws[k] + ws[(k + 1) % n]) / 3; A.push(add(q[k], p, hw)); B.push(add(q[k], p, -hw)); }
    g.beginPath(); g.moveTo(...A[0]); for (const p of A) g.lineTo(...p); g.closePath(); g.moveTo(...B[0]); for (const p of B) g.lineTo(...p); g.closePath(); g.fillStyle = rgba(col, .97); g.fill('evenodd');
    g.strokeStyle = rgba(col, .9); g.lineWidth = w * .25; g.lineJoin = 'round'; trace([...q, q[0], q[1]]); g.stroke(); }
  // ---- painted form: flat wash, lighter bloom towards the light, a hard-edged shade shape, pattern, then the contour
  function form(pts, col, o = {}) { const q = o.raw ? pts : curve(pts, true, o.k || 9), xs = q.map(p => p[0]), ys = q.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    g.save(); trace(q); g.closePath(); g.fillStyle = rgba(col); g.fill(); g.clip();
    if (o.hi) { const r = g.createRadialGradient(lerp(x0, x1, .25), lerp(y0, y1, .22), 4, lerp(x0, x1, .25), lerp(y0, y1, .22), Math.max(x1 - x0, y1 - y0) * .75); r.addColorStop(0, rgba(o.hi, .75)); r.addColorStop(1, rgba(o.hi, 0)); g.fillStyle = r; g.fillRect(x0, y0, x1 - x0, y1 - y0); }
    if (o.paint) o.paint(q);
    if (o.shade) for (const s of o.shade) { const sq = curve(s, true, 9); g.save(); trace(sq); g.closePath(); g.fillStyle = rgba(o.sh, .82); g.fill(); g.restore(); }
    if (o.edge !== 0) { g.filter = 'blur(5px)'; trace(q); g.closePath(); g.strokeStyle = rgba(o.sh || C.ink, .35); g.lineWidth = 12; g.stroke(); g.filter = 'none'; }
    if (o.after) o.after(q);
    g.restore(); if (o.line !== 0) contour(q, o.line || 6); return q; }
  // two-bone limb: hip + foot -> knee that bends forward
  function knee(h, f, l1, l2, dir = 1) { const d = sub(f, h), L = Math.min(len(d), (l1 + l2) * .999), a = Math.acos(clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1)), b = Math.atan2(d[1], d[0]) - a * dir; return [h[0] + Math.cos(b) * l1, h[1] + Math.sin(b) * l1]; }

  // ------------------------------------------------------------------ feet
  function foot(p, ang, far) { g.save(); g.translate(p[0], p[1]); g.rotate(rad(ang));
    form([[-50, 0, 1], [-52, -13], [-20, -15], [40, -13], [84, -12], [90, -5], [84, 1, 1]], C.straw, { sh: [140, 100, 60], line: 5, edge: 0 }); brush([[-48, -7], [20, -8], [86, -6]], 2.5, { a: .5 });
    form([[-40, -14, 1], [-44, -40], [-34, -92], [16, -94], [20, -58], [48, -42], [74, -28], [80, -16], [70, -13, 1]], C.tabi, { sh: [178, 176, 190], line: 5, shade: [[[-50, -10], [-10, -22], [30, -26], [90, -22], [90, 0], [-50, 0]]] });
    brush([[58, -36], [56, -24], [60, -15]], 3.5); brush([[14, -58], [34, -30], [62, -30]], 7, { col: C.obi, t0: .1, t1: .1 }); g.restore(); if (far) return; }
  // ------------------------------------------------------------------ hakama: one wide pleated leg from the waist to the ankle
  function hakama(w0, w1, kn, an, far, swing) { // w0 back of waist, w1 front of waist
    const sh = unit(sub(an, kn)), n = perp(sh), hemC = add(an, sh, -34), W = far ? 86 : 98, lag = -swing * 26;
    const hb = add(add(hemC, n, W), [lag, -4]), hf = add(add(hemC, n, -W * .92), [lag * .4, 2]);
    const back = [lerp(w0[0], hb[0], .52) - 18 + Math.min(0, kn[0] - w0[0]) * .10, lerp(w0[1], hb[1], .5)], front = [Math.max(kn[0] + 66, lerp(w1[0], hf[0], .5) + 14), kn[1] - 8];
    const col = far ? C.hak.map(v => v * .82) : C.hak, pts = [[...w0, 1], [w0[0] - 26, w0[1] + 90], back, [...hb, 1], [lerp(hb[0], hf[0], .33), lerp(hb[1], hf[1], .33) + 9], [lerp(hb[0], hf[0], .7), lerp(hb[1], hf[1], .7) + 6], [...hf, 1], front, [w1[0] + 20, w1[1] + 100], [...w1, 1]];
    // a pleat line: from u along the waist to v along the hem, bulging with the knee
    const pl = (u, v) => [mix(w0, w1, u), add(mix(back, front, lerp(u, v, .5)), [0, 0]), add(mix(hb, hf, v), [0, 6])];
    form(pts, col, { sh: far ? C.hakSh.map(v => v * .8) : C.hakSh, hi: far ? null : C.hakHi, line: 6.5,
      paint: () => { for (let i = 1; i < 26; i++) { const u = i / 26; g.strokeStyle = rgba([84, 78, 88], i % 2 ? .34 : .16); g.lineWidth = i % 2 ? 2.2 : 1.4; trace(curve(pl(u, u), false, 14)); g.stroke(); } },  // fine woven stripe that follows the cloth
      shade: [[...curve(pl(.66, .70), false, 4), [hf[0] + 40, hf[1] + 20], [front[0] + 40, front[1]], [w1[0] + 40, w1[1]]], [mix(w0, w1, .28), mix(back, front, .27), add(mix(hb, hf, .20), [0, 8]), add(mix(hb, hf, .34), [0, 8]), mix(back, front, .36)]],
      after: () => { for (const [u, v, w] of [[.30, .34, 6], [.52, .54, 5], [.70, .70, 6.5], [.86, .87, 4]]) brush(pl(u, v), w, { t0: .5, t1: .12, a: .85 }); brush([add(kn, [40, -34]), add(kn, [4, -6]), add(kn, [-34, 26])], 4, { a: .55 }); brush([add(kn, [48, 16]), add(kn, [16, 34]), add(kn, [-10, 66])], 3.4, { a: .45 }); } });
    return { hb, hf }; }
  // ------------------------------------------------------------------ hands, drawn along the forearm (u forward, v towards the thumb side)
  function hand(p, a, kind, flip, back) { g.save(); g.translate(p[0], p[1]); g.rotate(rad(a)); g.scale(1, flip ? -1 : 1); const S = C.skin, D = { sh: C.skinSh, line: 4.6, edge: 0 };
    form([[-34, -15], [4, -15], [10, 14], [-34, 15]], S, D);
    if (kind === 'grip') { form([[-4, -19], [20, -24], [40, -17], [44, 4], [34, 21], [8, 21], [-6, 14]], S, { ...D, shade: [[[-10, 8], [20, 10], [50, 0], [50, 30], [-10, 30]]] }); for (const k of [0, 1, 2]) brush([[14 + k * 9, -20 + k * 2], [17 + k * 9, -4], [13 + k * 9, 12]], 3, { a: .8 }); form([[2, -16], [16, -30], [34, -29], [36, -20], [18, -14]], S, D); }
    else if (kind === 'point') { form([[-6, -17], [24, -19], [36, 2], [28, 19], [0, 18]], S, D); form([[22, -18], [50, -16], [72, -13], [74, -6], [50, -4], [24, -3]], S, D); for (const k of [0, 1, 2]) form([[20 - k * 2, -2 + k * 7], [34 - k * 2, -1 + k * 7], [35 - k * 2, 6 + k * 6], [18, 7 + k * 6]], S, { ...D, line: 3.4 }); form([[0, -14], [12, -30], [26, -31], [27, -23], [14, -12]], S, D); }
    else if (kind === 'open') { // palm half turned up, fingers together and slightly curled: an easy talking gesture
      form([[-6, -16], [20, -20], [38, -12], [38, 10], [22, 19], [0, 16]], S, { ...D, shade: [[[-6, 8], [30, 6], [50, 12], [30, 30], [-6, 26]]] });
      for (const [v, l, b] of [[13, 24, 5], [5, 33, 2], [-3, 35, -2], [-11, 29, -7]]) form([[28, v - 5], [30 + l * .6, v - 6 + b * .4], [32 + l, v - 3 + b], [32 + l, v + 3 + b], [30 + l * .6, v + 4 + b * .4], [28, v + 5]], S, { ...D, line: 3.4 });
      form([[2, -14], [14, -32], [30, -42], [37, -35], [27, -22], [18, -10]], S, D); }
    else { form([[-6, -16], [18, -18], [34, -12], [52, -4], [60, 6], [52, 14], [30, 18], [2, 17]], S, { ...D, shade: [[[-6, 8], [30, 8], [64, 6], [50, 26], [-6, 28]]] }); brush([[24, 4], [40, 8], [54, 10]], 2.6, { a: .7 }); brush([[26, -3], [42, 1], [57, 5]], 2.4, { a: .6 }); form([[4, -14], [20, -24], [36, -21], [40, -14], [22, -8]], S, D); }
    g.restore(); }
  // ------------------------------------------------------------------ sleeve: a deep square bag hanging from the arm by its weight
  function arm(S, a1, a2, kind, far, o = {}) { const L1 = 168, L2 = 158, E = add(S, pol(a1, L1)), W = add(E, pol(a2, L2)), d1 = unit(sub(E, S)), d2 = unit(sub(W, E)), raise = clamp((E[1] - W[1]) / 120, 0, 1);
    const n1 = [d1[1], -d1[0]], n2 = [d2[1], -d2[0]], nm = unit(add(n1, n2)), bend = Math.acos(clamp(d1[0] * d2[0] + d1[1] * d2[1], -1, 1)), bent = clamp((bend - .5) / .5, 0, 1);   // the bag hangs on the outside of the elbow
    const slide = raise * 74, M = add(W, d2, -24 - slide), hz = clamp(Math.abs(d2[0]) * 1.15, 0, 1), hang = unit([lerp(-.55, d2[0] * -.10, hz) + (o.sway || 0) * .5, lerp(.80, 1, hz)]), D = lerp(118, 176, hz);
    if (slide > 12) { const e0 = add(W, d2, -slide - 40), w0 = add(W, d2, -8); form([add(e0, n2, 24), add(mix(e0, w0, .5), n2, 22), add(w0, n2, 15), add(w0, n2, -15), add(mix(e0, w0, .5), n2, -21), add(e0, n2, -24)], C.skin, { sh: C.skinSh, line: 4.6, edge: 0, shade: [[add(e0, n2, -6), add(w0, n2, -4), add(w0, n2, -30), add(e0, n2, -34)]] }); }
    hand(W, a2, kind, o.flip, far);
    const mt = add(M, n2, 30), mb = add(M, n2, -30), bagF = add(mb, hang, D), root = add(S, d1, 66), bagB = add(add(mix(E, M, .30), n2, -26), hang, D * .94), arm_ = add(add(S, d1, 78), n1, -42);
    const col = far ? C.robe.map(v => v * .74) : C.robe, sh = far ? C.robeSh.map(v => v * .8) : C.robeSh;
    // the dark inside of the sleeve and its white lining edge
    form([[...mt, 1], add(mix(mt, mb, .5), d2, 10), [...mb, 1], [...add(bagF, d2, 2), 1], add(mix(mt, bagF, .5), d2, -14)], sh.map(v => v * .7), { line: 5, edge: 0 });
    const crook = add(E, nm, lerp(35, 30, bent)), pts = [add(S, n1, o.cap ?? 30), add(mix(S, E, .5), n1, 38), ...(bent > .3 ? [[...crook, 1]] : [crook]), add(mix(E, M, .6), n2, 33), [...mt, 1], add(mix(mb, bagF, .5), d2, -9), add(bagF, [-hang[1] * 3, -14]), add(bagF, [-d2[0] * 16, 0]), mix(bagF, bagB, .5).map((v, i) => v + (i ? 7 : 0)), add(bagB, [d2[0] * 16, 0]), add(bagB, [-d2[0] * 6, -22]), ...(bent > .3 ? [add(E, nm, -44)] : []), arm_, add(S, n1, -40), add(S, [4, -34])];
    const q = form(pts, col, { sh, hi: far ? null : C.robeHi, line: 6.5,
      shade: [[add(mix(E, M, .1), n2, -14), add(mix(E, M, .7), n2, -20), add(mb, d2, 6), add(bagF, d2, 20), add(bagF, [0, 30]), add(bagB, [0, 30]), add(mix(bagB, bagF, .35), hang, -D * .30), add(mix(E, M, .22), hang, D * .32)]],
      after: () => { const f0 = add(E, n1, -8); brush([add(E, nm, 24), add(E, nm, -4), add(mix(E, bagB, .4), nm, -8)], 5, { a: .8 }); brush([add(f0, d2, 20), add(mix(E, bagF, .45), [0, 0]), add(mix(bagB, bagF, .55), hang, -26)], 5, { a: .7, t0: .15 }); brush([add(mix(E, M, .55), n2, -20), add(mix(M, bagF, .55), d2, -34), add(mix(bagB, bagF, .82), hang, -30)], 4, { a: .55 });
        brush([add(S, d1, 34), add(mix(S, E, .6), n1, 10), add(E, n1, 18)], 4, { a: .5 }); brush([add(mt, d2, -9), add(mix(mt, bagF, .5), d2, -17), add(bagF, d2, -10)], 3, { a: .6, t0: .1, t1: .1 }); } });
    if (!far) crest(add(mix(S, E, .50), n1, 2), 23, Math.atan2(d1[1], d1[0]) - Math.PI / 2); return { E, W, q }; }
  // family crest: a ring with three commas (mitsudomoe), hand-sized on chest and sleeve
  function crest(p, r, rot = 0) { g.save(); g.translate(p[0], p[1]); g.rotate(rot); g.strokeStyle = g.fillStyle = rgba(C.juban, .96); g.lineWidth = r * .15; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.stroke();
    for (let k = 0; k < 3; k++) { g.rotate(TAU / 3); g.beginPath(); g.arc(0, -r * .40, r * .27, 0, TAU); g.fill(); g.beginPath(); g.moveTo(r * .24, -r * .46); g.quadraticCurveTo(r * .74, -r * .30, r * .66, r * .30); g.quadraticCurveTo(r * .52, -r * .10, r * .05, -r * .18); g.fill(); } g.restore(); }
  // ------------------------------------------------------------------ swords in the sash: hilts forward, scabbards out behind
  function sword(p, a, hiltL, sayaL, w, part) { g.save(); g.translate(p[0], p[1]); g.rotate(rad(a));
    if (part === 'saya') { form([[0, -w, 1], [-sayaL * .5, -w - 8], [-sayaL, -w + 6], [-sayaL - 12, 2], [-sayaL + 2, w + 6], [-sayaL * .5, w - 8], [0, w, 1]], C.saya, { sh: [16, 8, 12], line: 5, edge: 0 }); brush([[-20, -w * .35], [-sayaL * .5, -w * .35 - 8], [-sayaL + 16, -w * .1 + 4]], 4, { col: [150, 96, 88], a: .8 }); form([[-sayaL - 13, -w + 8], [-sayaL + 18, -w + 3], [-sayaL + 18, w + 2], [-sayaL - 13, w + 3]], C.gold, { sh: [120, 80, 30], line: 4, edge: 0 }); }
    else { form([[2, -w, 1], [hiltL * .5, -w + 2], [hiltL, -w - 3], [hiltL, w - 1], [hiltL * .5, w], [2, w, 1]], C.hilt, { sh: [170, 150, 120], line: 4.5, edge: 0, after: () => { g.strokeStyle = rgba(C.robeSh); g.lineWidth = 6; for (let x = 10; x < hiltL; x += 17) { g.beginPath(); g.moveTo(x - 8, -w - 3); g.lineTo(x + 9, w + 3); g.moveTo(x + 9, -w - 3); g.lineTo(x - 8, w + 3); g.stroke(); } } });
      form([[hiltL - 5, -w - 2], [hiltL + 8, -w], [hiltL + 8, w], [hiltL - 5, w + 1]], C.gold, { sh: [120, 80, 30], line: 4, edge: 0 }); form([[-6, -w * 2.1], [6, -w * 2.1], [8, 0], [6, w * 2.1], [-6, w * 2.1], [-8, 0]], C.gold, { sh: [120, 80, 30], line: 4.5, edge: 0 }); }
    g.restore(); }
  // ------------------------------------------------------------------ head, three-quarter to the right. (0, 0) = between ear and eye, chin at +92
  const FACE = { // brow: [inner, outer] heights, eye openness, mouth
    calm: { b: [1, 0], e: .86, m: 'flat' }, stern: { b: [7, -3], e: .74, m: 'firm' }, talk: { b: [-3, -2], e: .95, m: 'open' }, smile: { b: [-4, -1], e: .62, m: 'smile' }, angry: { b: [13, -8], e: .88, m: 'shout' }, shock: { b: [-13, -8], e: 1.35, m: 'oh' }, worried: { b: [-12, 5], e: 1, m: 'frown' } };
  function head(p, tilt, o) { const f = FACE[o.face] || FACE.calm, open = o.blink ? 0 : f.e; g.save(); g.translate(p[0], p[1]); g.rotate(rad(tilt));
    // nape hair and neck are behind the face
    form([[-66, -30], [-78, 4], [-70, 40], [-52, 58], [-30, 34], [-30, -30]], C.hair, { line: 4, edge: 0 });
    const fq = form([[-52, -34], [-30, -70], [18, -82], [58, -58], [66, -26], [60, -8], [66, 14], [61, 42], [46, 74], [26, 93], [6, 92], [-20, 76], [-42, 50], [-50, 14]], C.skin, { sh: C.skinSh, line: 5.4, hi: [252, 226, 198],
      shade: [[[62, -60], [80, 0], [74, 60], [40, 104], [-30, 96], [-58, 40], [-34, 46], [-6, 74], [24, 78], [46, 58], [56, 30], [52, 8], [55, -14], [54, -40]]],
      after: () => { g.filter = 'blur(9px)'; g.fillStyle = 'rgba(214,96,78,.30)'; g.beginPath(); g.ellipse(2, 28, 20, 11, 0, 0, TAU); g.fill(); g.beginPath(); g.ellipse(56, 26, 9, 9, 0, 0, TAU); g.fill(); g.filter = 'blur(4px)'; g.fillStyle = rgba(C.pate, .95); g.beginPath(); g.moveTo(-50, -100); g.lineTo(80, -100); g.lineTo(68, -56); g.quadraticCurveTo(20, -66, -28, -46); g.lineTo(-54, -40); g.fill(); g.filter = 'none'; } });
    // eyes: near one full almond, far one narrower against the edge of the face
    for (const [ex, ey, w, h, far] of [[4, 0, 17, 10, 0], [47, -1, 11.5, 9.4, 1]]) { const H = h * open;
      if (open > .12) { const lid = [[ex - w, ey + 3, 1], [ex - w * .45, ey - H * .78], [ex + w * .30, ey - H * .92], [ex + w, ey + 1, 1], [ex + w * .35, ey + H * .62], [ex - w * .4, ey + H * .66]]; const q = curve(lid, true, 8); g.save(); trace(q); g.closePath(); g.fillStyle = rgba([253, 249, 240]); g.fill(); g.clip();
        const ix = ex + w * .24 + (o.look || 0) * 4, iy = ey - 1, r = h * .80; g.fillStyle = rgba([66, 38, 26]); g.beginPath(); g.arc(ix, iy, r, 0, TAU); g.fill(); g.fillStyle = rgba([18, 10, 12]); g.beginPath(); g.arc(ix, iy, r * .56, 0, TAU); g.fill(); g.fillStyle = 'rgba(90,60,70,.30)'; g.fillRect(ex - w, ey - H - 2, 2 * w, H * .55); g.fillStyle = '#fffdf6'; g.beginPath(); g.arc(ix - r * .34, iy - r * .38, r * .26, 0, TAU); g.fill(); g.restore();
        brush([[ex - w - 4, ey + 5], [ex - w * .45, ey - H * .80], [ex + w * .32, ey - H * .95], [ex + w + (far ? 1 : 3), ey + 1]], far ? 5 : 6.2, { t0: .22, t1: .3 }); brush([[ex - w * .5, ey + H * .70 + 1], [ex + w * .2, ey + H * .74 + 1], [ex + w * .8, ey + H * .4]], 2, { a: .55 }); brush([[ex - w * .7, ey - H * .9 - 4], [ex, ey - H * 1.15 - 5], [ex + w * .7, ey - H * .95 - 3]], 2, { a: .45 }); }
      else brush([[ex - w - 2, ey + 1], [ex, ey + 6], [ex + w + 2, ey + 1]], 5.5, { t0: .2, t1: .3 });
      // brows: sword-shaped, thick at the inner end for the near eye
      const [bi, bo] = f.b, y = ey - 24; if (!far) brush([[ex + 22, y + 4 + bi], [ex + 4, y - 4 + bi * .3], [ex - 15, y - 1 + bo * .6], [ex - 27, y + 7 + bo]], 10.5, { t0: .14, t1: .62 }); else brush([[ex - 9, y + 4 + bi], [ex + 2, y - 3 + bi * .3], [ex + 14, y + 4 + bo * .6]], 8.5, { t0: .14, t1: .6 }); }
    // nose: bridge, tip and wing; a small shade under it
    brush([[30, -7], [34, 6], [43, 22], [41, 29], [32, 31]], 4.4, { t0: .5, t1: .25 }); brush([[21, 24], [18, 30], [23, 33]], 3.2, { a: .8 }); g.fillStyle = rgba(C.skinSh, .7); g.beginPath(); g.ellipse(32, 35, 9, 3, 0, 0, TAU); g.fill();
    // mouth
    const m = o.mouth || f.m, mx = 30, my = 54; const cavity = (pts, teeth) => { const q = curve(pts, true, 8); g.save(); trace(q); g.closePath(); g.fillStyle = 'rgb(104,30,32)'; g.fill(); g.clip(); g.fillStyle = 'rgb(214,104,96)'; g.beginPath(); g.ellipse(mx, my + 20, 13, 9, 0, 0, TAU); g.fill(); if (teeth) { g.fillStyle = '#fbf6ea'; g.fillRect(mx - 30, my - 12, 60, teeth); } g.restore(); contour(q, 4); };
    if (m === 'open') cavity([[13, my - 3, 1], [30, my - 6], [46, my - 4, 1], [42, my + 11], [29, my + 16], [18, my + 10]], 9); else if (m === 'half') cavity([[14, my - 1, 1], [30, my - 4], [45, my - 2, 1], [39, my + 5], [28, my + 8], [19, my + 5]], 7); else if (m === 'oh') cavity([[20, my], [30, my - 9], [40, my], [39, my + 14], [30, my + 20], [21, my + 13]]);
    else if (m === 'shout') cavity([[9, my - 3, 1], [28, my - 9], [49, my - 6, 1], [45, my + 14], [28, my + 19], [13, my + 13]], 11); else if (m === 'smile') { brush([[9, my - 5], [18, my + 2], [32, my + 4], [44, my + 1], [50, my - 6]], 4.8, { t0: .2, t1: .2 }); brush([[5, my - 10], [7, my - 5], [11, my - 3]], 3, { a: .7 }); }
    else if (m === 'frown') brush([[14, my + 4], [30, my - 2], [46, my + 4]], 4.6, { t0: .25, t1: .25 }); else brush([[12, my + 1], [24, my - (m === 'firm' ? 2 : 0)], [32, my + 1], [47, my + (m === 'firm' ? 3 : 0)]], 4.8, { t0: .2, t1: .3 });
    if (m !== 'oh' && m !== 'shout') brush([[22, my + (m === 'open' ? 24 : 13)], [30, my + (m === 'open' ? 26 : 15)], [38, my + (m === 'open' ? 24 : 13)]], 2.6, { a: .45 });
    // ear, side hair (bin) swept back over it, topknot folded forward over the shaved crown
    form([[-36, -2], [-46, -8], [-57, 2], [-54, 22], [-43, 34], [-34, 26]], C.skin, { sh: C.skinSh, line: 4.4, edge: 0, shade: [[[-52, 0], [-40, 4], [-44, 24], [-54, 22]]] }); brush([[-40, 4], [-49, 6], [-46, 20]], 3, { a: .7 });
    form([[-22, 8, 1], [-24, -14], [-14, -40], [-28, -58], [-50, -62], [-74, -46], [-84, -14], [-80, 18], [-66, 36], [-60, 14], [-54, -8], [-40, -14], [-31, -6]], C.hair, { hi: [84, 82, 104], line: 4, edge: 0, after: () => { for (let k = 0; k < 7; k++) brush([[-20 - k * 4, -34 + k * 6], [-44 - k * 3, -40 + k * 8], [-72 - k, -12 + k * 6]], 2, { col: [120, 118, 142], a: .5 }); } });
    form([[-66, -48], [-58, -72], [-34, -80], [-22, -66], [-40, -54], [-52, -42]], C.hair, { line: 4, edge: 0 });
    form([[-50, -74], [-48, -92], [-28, -100], [6, -100], [30, -93], [34, -84], [24, -79], [-4, -83], [-28, -78], [-40, -68]], C.hair, { hi: [90, 88, 110], line: 4.4, edge: 0, after: () => { for (let k = 0; k < 3; k++) brush([[-40, -84 - k * 4], [-10, -92 - k * 3], [24, -86 - k * 3]], 2, { col: [130, 128, 150], a: .55 }); } });
    form([[-43, -72], [-40, -95], [-29, -99], [-30, -74]], C.juban, { sh: [170, 160, 160], line: 3.6, edge: 0 }); brush([[-37, -74], [-35, -96]], 2.2, { a: .6 });
    void fq; g.restore(); }

  // ------------------------------------------------------------------ poses
  function rig(pose, t) { const s = Math.sin(t * TAU), c = Math.cos(t * TAU), br = Math.sin(t * TAU);   // breathing for the still poses
    if (pose === 'walk') { const step = 210, F = ph => { ph = ((ph % 1) + 1) % 1; if (ph < .5) return { p: [step - 4 * step * ph, 0], a: ph < .07 ? -14 * (1 - ph / .07) : ph > .40 ? (ph - .40) * 260 : 0 }; const u = (ph - .5) * 2; return { p: [-step + 2 * step * (u * u * (3 - 2 * u)), -Math.sin(u * Math.PI) * 46 - (1 - u) * 10], a: lerp(26, -14, u) }; };
      const n = F(t), f = F(t + .5), bob = -9 * Math.cos(t * TAU * 2 + .4);
      return { near: n, far: f, hip: [6, -556 - 8 + bob], lean: 3.5, sn: -Math.cos(t * TAU) , sf: Math.cos(t * TAU), armN: [100 + 17 * c, 84 + 21 * c], armF: [84 - 15 * c, 66 - 20 * c], hn: 'rest', hf: 'rest', head: 1.4 * Math.sin(t * TAU * 2), sway: -.25 * s, ropeSway: s }; }
    const base = { near: { p: [-62, 0], a: 0 }, far: { p: [84, -10], a: 0 }, hip: [0, -562], lean: 0, sn: 0, sf: 0, head: br * .6, sway: .05 * br, breath: br };
    if (pose === 'hilt') return { ...base, armN: [128 + br, 20], armF: [100, 82], hn: 'grip', hf: 'rest', hiltHand: true };
    if (pose === 'talk') return { ...base, lean: 1.5 + br, armN: [106 + br, 88 + br], armF: [66 - 6 * s, -34 + 12 * s], hn: 'rest', hf: 'open', head: 2 * s };
    if (pose === 'point') return { ...base, near: { p: [-96, 0], a: 0 }, far: { p: [110, -10], a: 0 }, lean: 5, armN: [122, 96], armF: [30 + br, -16 + br], hn: 'rest', hf: 'point' };
    if (pose === 'bow') return { ...base, lean: 34, armN: [78, 92], armF: [70, 88], hn: 'rest', hf: 'rest', head: 12 };
    return { ...base, armN: [103 + br, 88 + br], armF: [82 - br, 72 - br], hn: 'rest', hf: 'rest' }; }

  window.drawSamurai = (ctx, o) => { g = ctx; seed = 7; const r = rig(o.pose || 'stand', o.t || 0); g.save(); g.translate(500, 1460); g.lineJoin = 'round'; g.lineCap = 'round';
    const H = r.hip, th = r.lean, R = p => { const a = rad(th), x = p[0], y = p[1]; return [H[0] + x * Math.cos(a) - y * Math.sin(a), H[1] + x * Math.sin(a) + y * Math.cos(a)]; };   // torso space: hip = 0, up = -y
    const b = (r.breath || 0) * 2.5, Sn = R([-68, -287 - b]), Sf = R([82, -284 - b]), an = f => { const q = pol(f.a - 90, 40); return add(f.p, [q[0], q[1] - 0]); };
    const kF = knee(add(H, [22, 0]), an(r.far), 262, 268, 1), kN = knee(add(H, [-14, 0]), an(r.near), 262, 268, 1);
    // scabbards behind everything
    const sp = R([-52, -30]), sa = th + 22; sword(add(sp, [6, 18]), sa + 7, 74, 230, 8, 'saya'); sword(sp, sa, 118, 380, 10, 'saya');
    // far arm, far leg
    const farArm = () => arm(Sf, r.armF[0] + th * .4, r.armF[1] + th * .3, r.hf, true, { sway: r.sway, cap: 34 });
    if (!(r.hf === 'open' || r.hf === 'point')) farArm();
    foot(r.far.p, r.far.a, true); hakama(R([-46, -44]), R([96, -46]), kF, an(r.far), true, r.sf);
    foot(r.near.p, r.near.a); 
    // torso: robe with folds, white under-collar, collar bands crossing left over right
    const neck = R([14, -322 - b]);
    form([R([-16, -300]), R([-22, -346]), R([-14, -392]), R([46, -386]), R([50, -346]), R([54, -300]), R([18, -276])], C.skin, { sh: C.skinSh, line: 5, edge: 0, shade: [[R([-20, -336]), R([10, -346]), R([50, -362]), R([54, -290]), R([20, -270])]] });
    form([[...R([-28, -322 - b])], R([-80, -306 - b]), R([-104, -262]), R([-100, -160]), R([-82, -40]), R([100, -40]), R([112, -150]), R([116, -250]), R([98, -302 - b]), R([52, -324 - b]), R([24, -268])], C.robe, { sh: C.robeSh, hi: C.robeHi, line: 6.5,
      shade: [[R([64, -330]), R([72, -210]), R([44, -120]), R([60, -30]), R([140, -30]), R([140, -330])], [R([-92, -210]), R([-62, -170]), R([-72, -90]), R([-110, -90])]],
      after: () => { brush([R([-84, -196]), R([-44, -150]), R([-30, -96])], 5, { a: .75 }); brush([R([-92, -140]), R([-60, -112]), R([-50, -84])], 4, { a: .6 }); brush([R([100, -220]), R([80, -160]), R([72, -100])], 5, { a: .75 }); brush([R([30, -190]), R([24, -140]), R([4, -96])], 4.5, { a: .6 }); brush([R([62, -180]), R([52, -130]), R([44, -92])], 4, { a: .5 }); } });
    crest(R([72, -214]), 19, rad(th));
    const band = (a, m, z, w, col, sh, lw = 5) => { const q = curve([a, m, z], false, 12), n = q.length, L = [], Q = []; q.forEach((p, i) => { const d = unit(sub(q[Math.min(n - 1, i + 1)], q[Math.max(0, i - 1)])), k = perp(d); L.push(add(p, k, w)); Q.push(add(p, k, -w)); }); form([...L, ...Q.reverse()], col, { raw: true, sh, line: lw, edge: 0 }); };
    // the skin and white under-robe in the V, then the far-side band, then the near-side band over it
    form([R([-22, -330 - b]), R([10, -336 - b]), R([48, -330 - b]), R([42, -262]), R([22, -216]), R([0, -262])], C.juban, { sh: [190, 184, 196], line: 4, edge: 0, shade: [[R([30, -340]), R([24, -250]), R([20, -210]), R([60, -240]), R([60, -340])]] });
    form([R([-6, -338 - b]), R([14, -342 - b]), R([36, -338 - b]), R([28, -292]), R([18, -270])], C.skin, { sh: C.skinSh, line: 3.6, edge: 0, shade: [[R([-10, -345]), R([14, -322]), R([40, -345]), R([44, -300]), R([20, -262]), R([24, -300]), R([10, -312])]] });
    band(R([-36, -330 - b]), R([-6, -250]), R([50, -150]), 13, C.robe.map(v => v * .86), C.robeSh); band(R([54, -334 - b]), R([34, -240]), R([-34, -112]), 14, C.robe.map(v => v * 1.10), C.robeSh);
    // sash, near leg over it, hakama waistband with its knot
    form([R([-88, -116]), R([10, -108]), R([106, -118]), R([104, -44]), R([10, -34]), R([-86, -44])], C.obi, { sh: C.obiSh, line: 5.5, shade: [[R([62, -124]), R([54, -30]), R([130, -30]), R([130, -124])]], after: () => { brush([R([-86, -92]), R([10, -84]), R([104, -94])], 3, { col: C.obiSh, a: .8 }); } });
    hakama(R([-92, -54]), R([86, -52]), kN, an(r.near), false, r.sn);
    form([R([-94, -76]), R([8, -66]), R([106, -78]), R([104, -44]), R([8, -34]), R([-92, -44])], C.hakHi, { sh: C.hakSh, line: 5, edge: 0, shade: [[R([60, -80]), R([56, -30]), R([120, -30]), R([120, -90])]] }); brush([R([-92, -58]), R([8, -50]), R([104, -60])], 2.6, { a: .6 });
    const kx = R([38, -54]), sw = (r.ropeSway || 0) * 10; for (const [dx, l] of [[-12, 128], [16, 112]]) form([add(kx, [dx - 9, 4]), add(kx, [dx * 1.5 - 12 - sw, l * .55]), add(kx, [dx * 1.7 - 14 - sw * 1.6, l]), add(kx, [dx * 1.7 + 8 - sw * 1.6, l + 5]), add(kx, [dx * 1.5 + 9 - sw, l * .55]), add(kx, [dx + 9, 4])], C.hakHi, { sh: C.hakSh, line: 4.4, edge: 0 });
    form([add(kx, [-24, -13]), add(kx, [0, -18]), add(kx, [24, -13]), add(kx, [26, 10]), add(kx, [0, 17]), add(kx, [-25, 11])], C.hakHi, { sh: C.hakSh, line: 4.6, edge: 0 }); brush([add(kx, [-14, -12]), add(kx, [-6, 2]), add(kx, [-12, 12])], 3, { a: .7 });
    // hilts in front of the sash
    const hp = R([40, -84]); sword(add(hp, [34, 34]), sa + 4, 66, 0, 9, 'hilt'); sword(hp, sa, 118, 0, 11, 'hilt');
    if (r.hf === 'open' || r.hf === 'point') farArm();
    head(R([18, -434 - b]), th * .45 + r.head, { ...o, mouth: o.mouth });
    arm(Sn, r.armN[0] + th * .4, r.armN[1] + th * .3, r.hn, false, { sway: r.sway }); void neck; g.restore(); };
})();
