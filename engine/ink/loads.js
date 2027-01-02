// Things townspeople carry, drawn in the same ink-and-wash style as figure.js (Sumi.person2).
// Loads.make(load, col) -> extra options for person2: armHold / farHold (fixed arm angles), behind(ctx, W, s, dir)
// for things on the back (drawn behind the body), holdItem(ctx, hand, s, W, dir) for things in the hands or on the shoulder.
// W(u, v) maps body units (u forward of the hip when multiplied by dir, v up from the hip) to canvas pixels.
// Loads.kago(ctx, x, y, s, phase, o) draws a palanquin with its two bearers. Loads.horse(ctx, x, y, s, phase, o) a pack horse.
(function () {
  const S = window.Sumi, G = S.fig; const { shape, form, line, pen, rounded, dark, lighten } = G;
  const near = (hand, dir) => (dir > 0 ? hand.R : hand.L);
  const WOOD = [140, 100, 62], STRAW = [190, 160, 100], LACQ = [44, 36, 36], WHITE = [240, 236, 226];
  // a pole across the near shoulder that bows under two hanging loads
  function pole(ctx, W, s, dir, len = 140, v = 122) { const F = u => u * dir;
    line(ctx, [W(F(-len), v - 5), W(F(-len / 2), v - 1), W(F(0), v + 2), W(F(len / 2), v - 1), W(F(len), v - 5)], 7 * s, 0.92, [0.03, 0.03]); }
  function ropes(ctx, W, s, dir, u, v0, v1, half) { const F = x => x * dir; for (const k of [-1, 0, 1]) line(ctx, [W(F(u), v0), W(F(u + k * half), v1)], 1.6 * s, 0.75, [0.05, 0.05]); }
  const LOADS = {
    pole_buckets(c) { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; pole(ctx, W, s, dir);
      for (const u of [-118, 118]) { ropes(ctx, W, s, dir, u, 118, 0, 26); const b = [W(F(u - 32), 0), W(F(u + 32), 0), W(F(u + 27), -62), W(F(u - 27), -62)];
        form(ctx, rounded(b, 4 * s), c || WOOD, s, { lw: 2.6, shadeDir: -dir }); for (const v of [-10, -50]) line(ctx, [W(F(u - 31), v), W(F(u + 31), v)], 3 * s, 0.85);
        shape(ctx, [W(F(u - 30), 2), W(F(u + 30), 2), W(F(u + 30), -4), W(F(u - 30), -4)], [150, 176, 196], { s, shade: false, lw: 1.2 }); } } }; },
    pole_fish(c) { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; pole(ctx, W, s, dir);
      for (const u of [-118, 118]) { ropes(ctx, W, s, dir, u, 118, -20, 40);
        for (let k = 0; k < 3; k++) { const fu = u - 30 + k * 24, fv = -16 + (k % 2) * 6; // fish lying across the tub, heads out
          shape(ctx, [W(F(fu - 26), fv), W(F(fu), fv + 10), W(F(fu + 26), fv + 2), W(F(fu + 36), fv + 9), W(F(fu + 36), fv - 6), W(F(fu + 26), fv - 2), W(F(fu), fv - 5)], k === 1 ? [176, 90, 80] : [150, 170, 186], { s, lw: 1.8, shade: false }); }
        form(ctx, rounded([W(F(u - 44), -18), W(F(u + 44), -18), W(F(u + 40), -46), W(F(u - 40), -46)], 5 * s), c || WOOD, s, { lw: 2.6, shadeDir: -dir });
        line(ctx, [W(F(u - 43), -26), W(F(u + 43), -26)], 2.6 * s, 0.8); } } }; },
    pole_veg(c) { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; pole(ctx, W, s, dir);
      for (const u of [-118, 118]) { ropes(ctx, W, s, dir, u, 118, -6, 36);
        for (let k = 0; k < 3; k++) { const a = u - 22 + k * 20; shape(ctx, [W(F(a - 4), -6), W(F(a - 14), 40), W(F(a + 2), 52), W(F(a + 10), 30), W(F(a + 8), -6)], [86, 128, 66], { s, lw: 1.6, shade: false }); }
        shape(ctx, [W(F(u - 6), -2), W(F(u + 40), 34), W(F(u + 46), 28), W(F(u + 6), -6)], [236, 230, 214], { s, lw: 1.6, shade: false }); // a daikon
        const b = [W(F(u - 38), -4), W(F(u + 38), -4), W(F(u + 32), -56), W(F(u - 32), -56)]; form(ctx, rounded(b, 10 * s), c || STRAW, s, { lw: 2.6, shadeDir: -dir });
        for (let k = -3; k <= 3; k++) line(ctx, [W(F(u + k * 10 - 4), -6), W(F(u + k * 9 + 4), -54)], 1.1 * s, 0.35); line(ctx, [W(F(u - 36), -16), W(F(u + 36), -16)], 1.6 * s, 0.5); } } }; },
    pole_boxes(c) { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; pole(ctx, W, s, dir, 120);
      for (const u of [-100, 100]) { ropes(ctx, W, s, dir, u, 116, 60, 28);
        for (let k = 0; k < 3; k++) { const v = 60 - k * 30; form(ctx, rounded([W(F(u - 30), v), W(F(u + 30), v), W(F(u + 30), v - 28), W(F(u - 30), v - 28)], 3 * s), k === 1 ? (c || [160, 52, 40]) : LACQ, s, { lw: 2.2, shade: false }); } } } }; },
    hasamibako(c) { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; line(ctx, [W(F(60), 118), W(F(-150), 128)], 6 * s, 0.92);
      form(ctx, rounded([W(F(-150), 140), W(F(-70), 140), W(F(-70), 70), W(F(-150), 70)], 4 * s), c || LACQ, s, { lw: 2.6, shade: false });
      S.fig.shape(ctx, [W(F(-118), 112), W(F(-102), 112), W(F(-102), 96), W(F(-118), 96)], [214, 182, 90], { s, shade: false, lw: 1 }); } }; },
    bearer() { return { armHold: [60, -95], holdItem(ctx, hand, s, W, dir) { } }; }, // shoulder pole drawn by the palanquin
    // nothing drawn, the arm held as asked: the hand position is left in window.HAND for a 3D prop to be put there (Blender cast)
    hand(c, o = {}) { return { armHold: o.arm || [72, -78], holdItem(ctx, hand, s, W, dir) { window.HAND = near(hand, dir); } }; },
    umbrella(c, o = {}) { const R = (o.r || 104) * (window.STICK_UMB && !o.ax ? 1.42 : 1), tilt = o.tilt || 0; if (window.STICK_UMB && o.ax === undefined) o = { ...o, ax: 46 }; return { armHold: [72, -78], holdItem(ctx, hand, s, W, dir) {
      const F = u => u * dir, e = near(hand, dir), ax = o.ax ?? 18, ap = W(F(ax), o.h || window.STICK_UMB || 300); window.HAND = e;
      line(ctx, [[e[0], e[1] + 30 * s], ap], 3.2 * s, 0.9, [0.02, 0.02]); // shaft
      // canopy seen slightly from below: an outer shell from the apex to the rim, the ribs showing underneath
      const shell = [ap]; for (let k = 0; k <= 10; k++) { const side = 1 - k / 5, a = W(F(ax + side * R), (o.h || window.STICK_UMB || 300) - 50 + side * tilt); const t = 1; shell.push([ap[0] + (a[0] - ap[0]) * t, ap[1] + (a[1] - ap[1]) * t + (1 - side * side) * 10 * s]); }
      shape(ctx, shell, c || [196, 150, 80], { s, lw: 2.8, shadeDir: -dir, light: 0.05 });
      if (o.ring) { const band = []; for (const t of [0.42, 0.6]) for (let k = 0; k <= 10; k++) { const side = t === 0.42 ? -1 + k / 5 : 1 - k / 5, a = W(F(ax + side * R), (o.h || window.STICK_UMB || 300) - 50 + side * tilt);
          band.push([ap[0] + (a[0] - ap[0]) * t, ap[1] + (a[1] - ap[1]) * t + (1 - side * side) * 10 * s * t]); }
        shape(ctx, band, WHITE, { s, lw: 1.2, shade: false }); }
      for (let k = 0; k <= 8; k++) { const side = -1 + k / 4, a = W(F(ax + side * R), (o.h || window.STICK_UMB || 300) - 50 + side * tilt); line(ctx, [ap, [a[0], a[1] + (1 - side * side) * 10 * s]], 1.1 * s, 0.35); }
      for (let k = 0; k <= 6; k++) { const side = -1 + k / 3, a = W(F(ax + side * R * 0.98), (o.h || window.STICK_UMB || 300) - 52 + side * tilt); line(ctx, [[e[0] + (ap[0] - e[0]) * 0.72, e[1] + (ap[1] - e[1]) * 0.72], a], 1 * s, 0.4); } // ribs underneath
    } }; },
    parasol(c) { return LOADS.umbrella(c, window.STICK_UMB ? { r: 134, tilt: 22, ax: 34, h: 400 } : { r: 84, tilt: 26, ax: -6, h: 286 }); },
    bundle(c) { return { behind(ctx, W, s, dir) { const F = u => u * dir; const b = [W(F(-22), 132), W(F(-66), 126), W(F(-92), 96), W(F(-86), 56), W(F(-54), 38), W(F(-22), 50)];
        shape(ctx, b, c || [70, 110, 80], { s, lw: 2.8, shadeDir: -dir });
        for (let k = 0; k < 4; k++) { const cx = -50 - (k % 2) * 18, cy = 60 + k * 18; pen(ctx, [W(F(cx), cy), W(F(cx - 8), cy + 6), W(F(cx - 12), cy - 2), W(F(cx - 4), cy - 6)], 2 * s, 0.85, [0.2, 0.2], WHITE); } },
      holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; shape(ctx, [W(F(10), 126), W(F(28), 122), W(F(30), 112), W(F(14), 114)], c || [70, 110, 80], { s, lw: 1.8, shade: false }); } }; },
    peddler(c) { return { behind(ctx, W, s, dir) { const F = u => u * dir; form(ctx, rounded([W(F(-84), 186), W(F(-20), 186), W(F(-20), 30), W(F(-84), 30)], 5 * s), c || [52, 60, 92], s, { lw: 2.8, shadeDir: -dir });
        for (const v of [150, 112, 74]) line(ctx, [W(F(-82), v), W(F(-22), v)], 1.6 * s, 0.5); shape(ctx, [W(F(-60), 182), W(F(-44), 182), W(F(-44), 168), W(F(-60), 168)], WHITE, { s, lw: 1.2, shade: false }); },
      holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; line(ctx, [W(F(-20), 128), W(F(18), 120), W(F(24), 70)], 2.4 * s, 0.85); } }; },
    firewood(c) { return { behind(ctx, W, s, dir) { const F = u => u * dir;
        for (let k = 0; k < 9; k++) { const u = -88 + k * 7; line(ctx, [W(F(u - 4), 20 + (k % 3) * 4), W(F(u + 6), 214 - (k % 4) * 8)], 6 * s, 0.85, [0.05, 0.05]); }
        shape(ctx, rounded([W(F(-92), 210), W(F(-22), 210), W(F(-22), 18), W(F(-92), 18)], 6 * s), c || [150, 112, 70], { s, lw: 0, alpha: 0.45, shade: false, line: false });
        for (const v of [60, 170]) line(ctx, [W(F(-94), v), W(F(-20), v + 4)], 3 * s, 0.9); },
      holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; line(ctx, [W(F(-22), 126), W(F(16), 118), W(F(20), 66)], 2.4 * s, 0.85); } }; },
    mino(c) { return { holdItem(ctx, hand, s, W, dir) { const F = u => u * dir; const p = [W(F(-6), 142), W(F(22), 128), W(F(6), 60), W(F(-24), -30), W(F(-74), -44), W(F(-62), 40), W(F(-46), 118)];
        shape(ctx, p, c || [158, 136, 88], { s, lw: 2.4, shadeDir: -dir });
        for (let k = 0; k < 26; k++) { const t = k / 25, a = [p[0][0] + (p[4][0] - p[0][0]) * t * 0.9, p[0][1] + (p[4][1] - p[0][1]) * t], b = [a[0] + (8 - 16 * ((k * 7) % 3) / 2) * s, a[1] + 40 * s]; line(ctx, [a, b], 1.3 * s, 0.4); } } }; },
    punt() { return { armHold: [40, -50], farHold: [75, 20], holdItem(ctx, hand, s, W, dir) { // a long bamboo pole through both hands, pushed into the river bed
        const a = dir > 0 ? hand.R : hand.L, b = dir > 0 ? hand.L : hand.R, dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
        const g = W(0, -190)[1] + 120 * s, k = (g - a[1]) / (uy || 0.01); line(ctx, [[a[0] - ux * 170 * s, a[1] - uy * 170 * s], [a[0] + ux * k, a[1] + uy * k]], 5.5 * s, 0.92, [0.02, 0.02]); } }; },
    staff() { return { armHold: [70, -40], holdItem(ctx, hand, s, W, dir) { const e = near(hand, dir), g = W(0, -188); line(ctx, [[e[0] + 6 * s * dir, e[1] - 80 * s], [e[0] - 4 * s * dir, g[1]]], 5 * s, 0.9, [0.02, 0.02]); } }; },
    keyari(c) { return { spear: true, armHold: [80, -70], holdItem(ctx, hand, s, W, dir) { const e = near(hand, dir), t = [e[0] + 4 * s * dir, e[1] - 300 * s];
        if (window.STICK_POLE !== undefined) line(ctx, [[e[0], W(0, -186)[1]], t], 6 * s, 0.92, [0.02, 0.02]);      // (the old figure drew its own shaft)
        const p = [[t[0], t[1] - 80 * s], [t[0] + 22 * s, t[1] - 40 * s], [t[0] + 24 * s, t[1] + 10 * s], [t[0] + 10 * s, t[1] + 36 * s], [t[0] - 10 * s, t[1] + 36 * s], [t[0] - 24 * s, t[1] + 10 * s], [t[0] - 22 * s, t[1] - 40 * s]];
        shape(ctx, p, c || [30, 28, 30], { s, lw: 2.6, shade: false }); for (let k = -2; k <= 2; k++) line(ctx, [[t[0] + k * 6 * s, t[1] - 60 * s], [t[0] + k * 12 * s, t[1] + 30 * s]], 1.2 * s, 0.5); } }; },
    banner(c) { return { armHold: [80, -70], holdItem(ctx, hand, s, W, dir) { const e = near(hand, dir), top = [e[0] + 4 * s * dir, e[1] - 330 * s], bot = W(0, -150);
        line(ctx, [[e[0] - 2 * s * dir, bot[1]], top], 5 * s, 0.92, [0.02, 0.02]); const bw = 54 * s * -dir; // the banner hangs behind the pole from a crossbar
        line(ctx, [top, [top[0] + bw * 1.1, top[1]]], 3.5 * s, 0.9); form(ctx, [[top[0], top[1] + 2 * s], [top[0] + bw, top[1] + 2 * s], [top[0] + bw, top[1] + 200 * s], [top[0], top[1] + 200 * s]], c || [184, 46, 36], s, { lw: 2.2, shade: false });
        shape(ctx, Array.from({ length: 12 }, (_, k) => [top[0] + bw / 2 + Math.cos(k * 0.5236) * 16 * s, top[1] + 50 * s + Math.sin(k * 0.5236) * 16 * s]), WHITE, { s, lw: 1.6, shade: false }); } }; },
  };
  function make(load, col, o) { return load && LOADS[load] ? LOADS[load](col, o) : {}; }

  // a kago (palanquin): two bearers in step under one pole, the basket hanging between them
  function kago(ctx, x, y, s, phase, o) {
    const len = 340, front = x + 190 * s, back = x - 190 * s, pv = window.STICK_POLE ?? 122; // pole height in body units above the hip; hip ~ 190 above the feet
    const py = y - (190 + pv) * s;
    const draw = (bx, ph) => S.person2(ctx, bx, y, s, { robe: o.robe || [60, 70, 96], obi: [40, 40, 40], hat: 'topknot', band: WHITE, look: 'right', armHold: [60, -95], detail: true, pattern: 'plain', legwear: 'bare', cycle: { kind: 'walk', phase: ph }, dry: 0.3 });
    draw(back, (phase + 0.5) % 1);
    line(ctx, [[x - len * s, py + 4 * s], [x, py + 9 * s], [x + len * s, py + 4 * s]], 9 * s, 0.95, [0.03, 0.03]);
    const top = py + 8 * s, bot = y - 34 * s, b = [[x - 100 * s, top + 40 * s], [x + 100 * s, top + 40 * s], [x + 108 * s, bot], [x - 108 * s, bot]];
    for (const k of [-1, 1]) line(ctx, [[x + k * 60 * s, top], [x + k * 70 * s, top + 44 * s]], 4 * s, 0.9);
    form(ctx, rounded(b, 8 * s), o.body || [176, 146, 96], s, { lw: 2.6, shadeDir: -1 });
    form(ctx, rounded([[x - 120 * s, top + 44 * s], [x, top + 12 * s], [x + 120 * s, top + 44 * s], [x + 114 * s, top + 58 * s], [x - 114 * s, top + 58 * s]], 6 * s), o.roof || [60, 52, 46], s, { lw: 2.6, shade: false });
    const bl = [[x - 60 * s, top + 74 * s], [x + 60 * s, top + 74 * s], [x + 64 * s, bot - 40 * s], [x - 64 * s, bot - 40 * s]];
    form(ctx, rounded(bl, 4 * s), [210, 190, 150], s, { lw: 1.6, shade: false }); // rolled-up bamboo blind, the passenger behind it
    shape(ctx, [[x - 22 * s, top + 96 * s], [x + 12 * s, top + 92 * s], [x + 18 * s, top + 130 * s], [x - 20 * s, top + 132 * s]], [238, 214, 188], { s, lw: 1.6, shade: false });
    shape(ctx, [[x - 40 * s, top + 132 * s], [x + 36 * s, top + 128 * s], [x + 50 * s, bot - 42 * s], [x - 50 * s, bot - 42 * s]], [110, 60, 60], { s, lw: 1.6, shade: false });
    for (let k = 0; k < 4; k++) line(ctx, [[x - 60 * s, top + (78 + k * 6) * s], [x + 60 * s, top + (78 + k * 6) * s]], 1.2 * s, 0.45);
    draw(front, phase);
  }

  // a pack horse (side view, facing right): a small, stocky Japanese horse with a heavy head, short legs and a shaggy mane,
  // carrying two straw bales on a red saddle pad. phase drives a four-beat walk.
  function horse(ctx, x, y, s, phase, o = {}) {
    const T = phase * 6.283, body = o.coat || [120, 92, 66], dk = dark(body, 0.78), X = u => x + u * s, Y = v => y - v * s;
    const leg = (lx, ph, col) => { const sw = Math.sin(T + ph * 6.283), lift = Math.max(0, Math.cos(T + ph * 6.283)) * 12, a = sw * 0.3;
      const top = [X(lx), Y(150)], knee = [top[0] + Math.sin(a) * 66 * s, Y(84 - lift * 0.6)], hoof = [knee[0] + Math.sin(a * 0.3) * 8 * s + lift * 0.8 * s, Y(lift)];
      form(ctx, rounded([[top[0] - 17 * s, top[1]], [top[0] + 17 * s, top[1]], [knee[0] + 10 * s, knee[1]], [hoof[0] + 8 * s, hoof[1] - 14 * s], [hoof[0] + 10 * s, hoof[1]], [hoof[0] - 9 * s, hoof[1]], [hoof[0] - 8 * s, hoof[1] - 14 * s], [knee[0] - 10 * s, knee[1]]], 5 * s), col, s, { lw: 2.4, shade: false });
      shape(ctx, [[hoof[0] - 9 * s, hoof[1] - 12 * s], [hoof[0] + 10 * s, hoof[1] - 12 * s], [hoof[0] + 10 * s, hoof[1]], [hoof[0] - 9 * s, hoof[1]]], [40, 36, 34], { s, lw: 1.2, shade: false }); };
    leg(56, 0.5, dk); leg(-78, 0.0, dk);
    S.fig.pen(ctx, [[X(-108), Y(206)], [X(-132), Y(150)], [X(-128), Y(84)]], 16 * s, 0.85); // tail
    const bp = [[X(-112), Y(196)], [X(-96), Y(226)], [X(-20), Y(236)], [X(60), Y(232)], [X(96), Y(250)], [X(132), Y(300)], [X(158), Y(318)], [X(178), Y(316)],
      [X(222), Y(262)], [X(222), Y(244)], [X(204), Y(238)], [X(170), Y(256)], [X(128), Y(206)], [X(112), Y(160)], [X(80), Y(132)], [X(-60), Y(130)], [X(-104), Y(150)]];
    form(ctx, rounded(bp, 16 * s), body, s, { lw: 3, shadeDir: -1 });
    for (let k = 0; k < 6; k++) S.fig.pen(ctx, [[X(160 - k * 13), Y(322 - k * 14)], [X(146 - k * 14), Y(300 - k * 15)], [X(138 - k * 16), Y(272 - k * 15)]], 7 * s, 0.85); // mane
    S.fig.pen(ctx, [[X(170), Y(322)], [X(188), Y(312)], [X(196), Y(296)]], 8 * s, 0.85); // forelock
    shape(ctx, [[X(160), Y(318)], [X(166), Y(344)], [X(176), Y(318)]], body, { s, lw: 1.8, shade: false }); // ear
    ctx.fillStyle = 'rgba(20,18,18,.95)'; ctx.beginPath(); ctx.arc(X(186), Y(290), 4 * s, 0, 6.283); ctx.fill();
    line(ctx, [[X(214), Y(252)], [X(218), Y(246)]], 2.2 * s, 0.8); // nostril
    leg(70, 0.0, body); leg(-62, 0.5, body);
    // halter and lead rope, saddle pad and the load
    line(ctx, [[X(206), Y(270)], [X(176), Y(298)], [X(160), Y(312)]], 2.4 * s, 0.85); line(ctx, [[X(176), Y(298)], [X(184), Y(258)]], 2.2 * s, 0.8);
    if (o.rope !== false) line(ctx, [[X(206), Y(262)], [X(240), Y(210)], [X(262), Y(190)]], 2 * s, 0.8);
    form(ctx, rounded([[X(-78), Y(240)], [X(70), Y(240)], [X(76), Y(186)], [X(-84), Y(186)]], 8 * s), o.pad || [176, 50, 40], s, { lw: 2.2, shade: false });
    line(ctx, [[X(-78), Y(200)], [X(76), Y(200)]], 1.8 * s, 0.5);
    if (o.load !== 'none') for (const k of [-1, 1]) { const cx = X(k * 56 - 4), cy = Y(270);
      form(ctx, rounded([[cx - 56 * s, cy - 42 * s], [cx + 56 * s, cy - 42 * s], [cx + 56 * s, cy + 42 * s], [cx - 56 * s, cy + 42 * s]], 26 * s), STRAW, s, { lw: 2.6, shadeDir: -1 });
      for (const d of [-30, 0, 30]) line(ctx, [[cx + d * s, cy - 40 * s], [cx + d * s, cy + 40 * s]], 2.2 * s, 0.6);
      for (let j = 0; j < 8; j++) line(ctx, [[cx - 52 * s + j * 14 * s, cy - 30 * s], [cx - 48 * s + j * 14 * s, cy + 30 * s]], 1 * s, 0.25); }
  }
  // a street dog (shiba-like, side view, facing right): stocky body, short legs, pricked ears, tail curled over the back
  function dog(ctx, x, y, s, phase, o = {}) {
    const T = phase * 6.283, coat = o.coat || [232, 224, 206], X = u => x + u * s, Y = v => y - v * s;
    const leg = (lx, ph, col) => { const a = Math.sin(T + ph * 6.283) * 0.35, lift = Math.max(0, Math.cos(T + ph * 6.283)) * 6, top = [X(lx), Y(52)], ft = [top[0] + Math.sin(a) * 46 * s, Y(lift)];
      form(ctx, rounded([[top[0] - 10 * s, top[1]], [top[0] + 10 * s, top[1]], [ft[0] + 7 * s, ft[1]], [ft[0] - 7 * s, ft[1]]], 3 * s), col, s, { lw: 2, shade: false }); };
    leg(36, 0.5, dark(coat, 0.82)); leg(-44, 0, dark(coat, 0.82));
    S.fig.pen(ctx, [[X(-56), Y(88)], [X(-70), Y(118)], [X(-48), Y(134)], [X(-30), Y(116)]], 12 * s, 0.9, [0.2, 0.4], dark(coat, 0.55)); // curled tail
    form(ctx, rounded([[X(-62), Y(48)], [X(-64), Y(84)], [X(-40), Y(100)], [X(40), Y(98)], [X(56), Y(110)], [X(62), Y(128)], [X(84), Y(134)], [X(108), Y(116)], [X(116), Y(104)], [X(90), Y(96)], [X(72), Y(78)], [X(58), Y(46)], [X(-50), Y(40)]], 10 * s), coat, s, { lw: 2.6, shadeDir: -1 });
    for (const ex of [64, 80]) shape(ctx, [[X(ex), Y(128)], [X(ex + 5), Y(150)], [X(ex + 13), Y(130)]], coat, { s, lw: 1.6, shade: false });
    if (o.patch) shape(ctx, [[X(-36), Y(92)], [X(12), Y(94)], [X(8), Y(64)], [X(-30), Y(60)]], o.patch, { s, lw: 0, line: false, shade: false });
    ctx.fillStyle = 'rgba(20,18,18,.95)'; ctx.beginPath(); ctx.arc(X(90), Y(116), 3 * s, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.arc(X(114), Y(106), 3.5 * s, 0, 6.283); ctx.fill();
    leg(50, 0, coat); leg(-30, 0.5, coat);
  }
  // a crow in flight (side view): wings beat with the phase
  function bird(ctx, x, y, s, phase, o = {}) {
    const T = phase * 6.283 + 1.2, col = o.coat || [30, 28, 30], up = Math.sin(T);
    const wing = (k, c) => S.fig.pen(ctx, [[x - 4 * s, y - 4 * s], [x - 34 * s * k, y - (16 + 60 * up) * s * k], [x - 90 * s * k, y - (10 + 110 * up) * s * k]], 26 * s * k, 0.95, [0.1, 0.7], c);
    wing(0.75, dark(col, 1.6).map(v => Math.min(255, v)));
    S.fig.pen(ctx, [[x - 70 * s, y + 4 * s], [x - 20 * s, y - 6 * s], [x + 40 * s, y - 8 * s], [x + 62 * s, y - 2 * s]], 24 * s, 0.95, [0.3, 0.25], col);
    wing(1, col);
  }
  // a mikoshi (portable shrine) on two long poles, shouldered by bearers in white with headbands, bouncing as they chant
  function mikoshi(ctx, x, y, s, phase, o) {
    const bob = Math.sin(phase * 6.283 * 2) * 6 * s, pv = window.STICK_POLE ?? 122, py = y - (190 + pv) * s + bob, len = 330, GOLD = [214, 176, 76], BLACK = [40, 34, 36];
    const bearer = (bx, ph, near) => S.person2(ctx, bx, y, s, { robe: near ? [236, 232, 222] : [214, 210, 200], obi: [60, 70, 110], hat: 'topknot', band: [236, 232, 222], look: 'right', armHold: [60, -95],
      detail: true, pattern: 'plain', legwear: 'bare', cycle: { kind: 'walk', phase: ph }, dry: 0.3 });
    for (const [bx, ph] of [[-250, 0.25], [-90, 0.75], [90, 0.25], [250, 0.75]]) bearer(x + bx * s, (phase + ph) % 1, false);
    line(ctx, [[x - len * s, py + 4 * s], [x + len * s, py + 4 * s]], 10 * s, 0.95, [0.02, 0.02]);
    const base = py - 6 * s; // the shrine sits on the poles: black lacquer body, gold fittings, curved roof, a gold phoenix on top
    form(ctx, rounded([[x - 70 * s, base], [x + 70 * s, base], [x + 70 * s, base - 30 * s], [x - 70 * s, base - 30 * s]], 3 * s), BLACK, s, { lw: 2.4, shade: false });
    form(ctx, rounded([[x - 52 * s, base - 30 * s], [x + 52 * s, base - 30 * s], [x + 52 * s, base - 110 * s], [x - 52 * s, base - 110 * s]], 3 * s), BLACK, s, { lw: 2.4, shade: false });
    for (const k of [-1, 0, 1]) form(ctx, [[x + k * 34 * s - 8 * s, base - 36 * s], [x + k * 34 * s + 8 * s, base - 36 * s], [x + k * 34 * s + 8 * s, base - 104 * s], [x + k * 34 * s - 8 * s, base - 104 * s]], GOLD, s, { lw: 1.4, shade: false });
    form(ctx, rounded([[x - 96 * s, base - 108 * s], [x - 60 * s, base - 128 * s], [x, base - 170 * s], [x + 60 * s, base - 128 * s], [x + 96 * s, base - 108 * s], [x + 84 * s, base - 120 * s], [x, base - 150 * s], [x - 84 * s, base - 120 * s]], 4 * s), BLACK, s, { lw: 2.6, shade: false });
    form(ctx, rounded([[x - 14 * s, base - 168 * s], [x + 22 * s, base - 196 * s], [x + 30 * s, base - 186 * s], [x + 6 * s, base - 170 * s], [x + 10 * s, base - 160 * s], [x - 16 * s, base - 160 * s]], 2 * s), GOLD, s, { lw: 1.8, shade: false });
    for (const k of [-1, 1]) line(ctx, [[x + k * 96 * s, base - 108 * s], [x + k * 92 * s, base - 70 * s]], 2.2 * s, 0.7); // tassel cords
    for (const k of [-1, 1]) shape(ctx, [[x + k * 92 * s - 5 * s, base - 72 * s], [x + k * 92 * s + 5 * s, base - 72 * s], [x + k * 92 * s + 7 * s, base - 50 * s], [x + k * 92 * s - 7 * s, base - 50 * s]], [196, 50, 40], { s, lw: 1.2, shade: false });
    for (const [bx, ph] of [[-170, 0.5], [170, 0.0]]) bearer(x + bx * s, (phase + ph) % 1, true);
  }
  window.Loads = { make, kago, horse, dog, bird, mikoshi, LOADS };
})();
