"""Second half of the December 2026 rebuild: painted things (folding screen, scrolls, fan, cloth), woven baskets, food, shells, shoes
and temple instruments. Pictures come from props/paintings (made by make_paintings.py)."""
import math, os, random
import bpy
from mathutils import Vector, noise
from inklib import ink, poly, sphere, puff_mat, Capture
from inklib import seg as rod
import library as L
from library import m, prop, lathe, ring, prism, tube, bx, cy, pivot
from library_v2 import blob, arc, cut_line, green, tuft
from foliage import dabs, leaf_mat
PIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paintings')
_P = {}
def paint(name, shade=0.0):
    """A material that shows one of the paintings by its UV map (repeats outside 0..1)."""
    if name not in _P or _P[name].name not in bpy.data.materials:
        mt = bpy.data.materials.new('pp_' + name); mt.use_nodes = True; N, K = mt.node_tree.nodes, mt.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tx = N.new('ShaderNodeTexImage')
        tx.image = bpy.data.images.load(os.path.join(PIC, name + '.jpg'), check_existing=True); K.new(tx.outputs['Color'], em.inputs['Color']); K.new(em.outputs[0], out.inputs['Surface']); _P[name] = mt
    return _P[name]
def painted(name, verts, faces, uv, pic, smooth=False):
    """A mesh with one uv per vertex, wearing a painting. Edges inside the picture get no computed outline."""
    o = poly(name, verts, faces, paint(pic), smooth=smooth); me = o.data; d = (me.uv_layers[0] if me.uv_layers else me.uv_layers.new()).data
    for l in me.loops: d[l.index].uv = uv[l.vertex_index]
    return o
def sheet(name, f, nu, nv, pic, uv=(0, 0, 1, 1), smooth=True):
    """Sheet f(u, v) -> point, u, v in 0..1, wearing the part uv = (u0, v0, u1, v1) of a painting."""
    vs = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; U = [(uv[0] + (uv[2] - uv[0]) * i / nu, uv[1] + (uv[3] - uv[1]) * j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    return painted(name, vs, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], U, pic, smooth)
def join_ell(name, items, mat, n=6, k=4):
    """Many small ellipsoids in one mesh: (centre, long axis direction, length, width)."""
    vs, fs = [], []
    for c, d, ln, w in items:
        c = Vector(c); d = Vector(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); s = len(vs); vs.append(tuple(c - d * ln / 2))
        for i in range(1, k): t = math.pi * i / k; q = c - d * (ln / 2 * math.cos(t)); vs += [tuple(q + (a * math.cos(6.28318 * j / n) + b * math.sin(6.28318 * j / n)) * (w / 2 * math.sin(t))) for j in range(n)]
        vs.append(tuple(c + d * ln / 2)); e = len(vs) - 1; fs += [(s, s + 1 + (j + 1) % n, s + 1 + j) for j in range(n)]
        for i in range(k - 2): o = s + 1 + i * n; fs += [(o + j, o + (j + 1) % n, o + n + (j + 1) % n, o + n + j) for j in range(n)]
        o = s + 1 + (k - 2) * n; fs += [(o + j, o + (j + 1) % n, e) for j in range(n)]
    return poly(name, vs, fs, mat, smooth=True)

# ------------------------------------------------------------------ gold
def koban(name, loc, lean=0.0, rz=0.0):
    a, b, t = .0205, .037, .0014; n = 40; E = [(math.cos(6.28318 * i / n), math.sin(6.28318 * i / n)) for i in range(n)]
    pr = [(.985, -t), (1.0, -t * .5), (1.0, t * .5), (.985, t)]; vs = [(x * a * q, y * b * q, z) for q, z in pr for x, y in E]
    o = poly(name, vs, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(3) for i in range(n)] + [tuple(range(n))[::-1]], m('gold'), smooth=True)
    f = painted('noline_' + name + '_face', [(x * a * .985, y * b * .985, t) for x, y in E], [tuple(range(n))], [(.5 + x * .5, .5 + y * .5) for x, y in E], 'koban'); f.parent = o
    o.location = loc; o.rotation_euler = (lean, 0, rz); return o
L.koban = koban
@prop('money', 'single koban gold coin at hand-prop size: chiselled ridges, crests, one-ryo and mint stamps')
def koban_coin(): koban('kc', (0, 0, .0016))

# ------------------------------------------------------------------ painted things
@prop('household', 'byobu: six-panel folding screen, an old pine over a stream on gold leaf')
def folding_screen():
    n, pw, H, a = 6, .52, 1.62, .42; x = -n * pw * math.cos(a) / 2; y = 0.0
    for k in range(n):
        s = 1 if k % 2 else -1; dx, dy = math.cos(a) * pw, -s * math.sin(a) * pw; c = Vector((x + dx / 2, y + dy / 2, H / 2 + .02)); rz = math.atan2(dy, dx); u = Vector((math.cos(rz), math.sin(rz), 0)); nrm = Vector((u.y, -u.x, 0))
        bx(f'by{k}', tuple(c), (pw - .004, .020, H), m('lacquer'), rot=(0, 0, rz)); bw, bh = pw / 2 - .035, H / 2 - .035
        for q, (w, h, off, mt) in enumerate(((pw / 2 - .016, H / 2 - .016, .0106, 'silk_gold'),)): p = c + nrm * off; poly(f'by_bor{k}', [tuple(p + u * sx * w + Vector((0, 0, sz * h))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m(mt))
        p = c + nrm * .0118; painted(f'noline_by_pic{k}', [tuple(p + u * sx * bw + Vector((0, 0, sz * bh))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [((k + .02) / n, 0), ((k + .98) / n, 0), ((k + .98) / n, 1), ((k + .02) / n, 1)], 'byobu')
        for z in (.05, H - .03): bx(f'by_fit{k}{z:.1f}', tuple(c + nrm * .004 + Vector((0, 0, z - H / 2))), (pw * .30, .024, .030), m('brass'), rot=(0, 0, rz))
        x += dx; y += dy
@prop('household', 'kakejiku: hanging scroll, ink mountains over a lake with a boat, on brocade')
def hanging_scroll():
    W, H = .52, 1.75; pw, z0, z1 = .40, .36, 1.44; curl = lambda z: -.012 - .010 * math.sin(math.pi * z / H)
    def strip(name, xa, xb, za, zb, mt, off): n = 10; vs = [(x, curl(za + (zb - za) * i / n) - off, .15 + za + (zb - za) * i / n) for i in range(n + 1) for x in (xa, xb)]; return poly(name, vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], m(mt), smooth=True)
    strip('hs_silk', -W / 2, W / 2, 0, H, 'green_cloth', 0); strip('hs_b1', -pw / 2 - .012, pw / 2 + .012, z0 - .055, z1 + .055, 'silk_gold', .0012)
    sheet('noline_hs_pic', lambda u, v: ((u - .5) * pw, curl(z0 + (z1 - z0) * v) - .0024, .15 + z0 + (z1 - z0) * v), 1, 12, 'scroll')
    for s in (-1, 1): strip(f'hs_futai{s}', s * .11 - .014, s * .11 + .014, z1 + .055, H, 'silk_gold', .003); rod(f'hs_tas{s}', (s * .11, -.03, .15 + z1 + .055), (s * .11, -.03, .15 + z1 + .035), .003, m('purple'), segs=5)
    cy('hs_roller', (0, -.018, .145), .017, W, m('lacquer'), rot=(0, math.pi / 2, 0), seg=18); [lathe(f'hs_end{s}', [(0, 0), (.019, 0), (.019, .008), (.015, .014), (.021, .034), (.018, .040), (0, .040)], m('gold'), loc=(s * W / 2, -.018, .145), rot=(0, s * math.pi / 2, 0), seg=18) for s in (-1, 1)]
    cy('hs_top', (0, -.006, .15 + H), .010, W + .01, m('wood_dark'), rot=(0, math.pi / 2, 0), seg=12); tube('hs_cord', [(-.12, 0, .15 + H), (-.05, 0, .15 + H + .07), (0, 0, .15 + H + .10), (.05, 0, .15 + H + .07), (.12, 0, .15 + H)], .0035, m('purple'), seg=6); tube('hs_cord2', [(-.012, -.004, .15 + H + .095), (-.02, -.008, .15 + H + .02), (-.016, -.012, .15 + H - .06)], .003, m('purple'), seg=6)
def _roll(name, c, r, w, turns, mat, ang):
    """A paper roll lying along local y, seen spiral at both ends."""
    n = 26 * turns; ca, sa = math.cos(ang), math.sin(ang); vs = []
    for i in range(n + 1):
        t = i / n; q = r * (.30 + .70 * t); a = 6.28318 * turns * t - 1.57
        for y in (-w / 2, w / 2): x = q * math.cos(a); vs.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + r + q * math.sin(a)))
    o = poly(name, vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat, smooth=True); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .0012; return o
@prop('household', 'hand scrolls: one tied in brocade, one unrolled to the opening lines of the Tale of the Heike')
def scrolls():
    sheet('scr2_sheet', lambda u, v: ((u - .5) * .42, (v - .5) * .28, .002 + .010 * (max(0, abs(u - .5) - .44) / .06) ** 2), 40, 1, 'handscroll'); poly('scr2_back', [(-.21, -.142, .0010), (.21, -.142, .0010), (.21, .142, .0010), (-.21, .142, .0010)], [(0, 1, 2, 3)], m('silk_gold'))
    for s, r in ((-1, .026), (1, .017)):
        _roll(f'scr2_r{s}', (s * (.21 + r * .55), 0, .001), r, .28, 4, m('paper_old'), 0)
        for y in (-1, 1): lathe(f'scr2_k{s}{y}', [(0, 0), (.0075, 0), (.0075, .012), (.011, .020), (.010, .027), (0, .027)], m('lacquer'), loc=(s * (.21 + r * .55), y * .140, .001 + r), rot=(-y * math.pi / 2, 0, 0), seg=14)
    c = Vector((-.03, .27, .032)); rz = .22; u = Vector((math.cos(rz), math.sin(rz), 0)); o = lathe('scr1', [(0, -.150), (.030, -.150), (.031, -.146), (.031, .146), (.030, .150), (0, .150)], m('purple'), seg=26); o.rotation_euler = (0, math.pi / 2, rz); o.location = c
    for s in (-1, 1): k = lathe(f'scr1_k{s}', [(0, 0), (.009, 0), (.009, .010), (.014, .020), (.012, .028), (0, .028)], m('gold'), seg=16); k.rotation_euler = (0, s * math.pi / 2, rz); k.location = c + u * s * .15
    for x in (-.012, -.004, .004, .012): r = ring(f'scr1_t{x}', .0318, .0022, m('white'), seg=26, seg2=5); r.rotation_euler = (0, math.pi / 2, rz); r.location = c + u * x
    p = c + Vector((0, -.022, .024)); tube('scr1_bow', [tuple(p + Vector(q)) for q in ((0, 0, 0), (.022, -.012, .010), (.034, -.012, .002), (.012, -.004, -.002), (0, 0, 0), (-.022, -.014, .010), (-.034, -.014, .001), (-.010, -.004, -.002), (0, 0, 0))], .0022, m('white'), seg=6)
    lab = c + u * -.085 + Vector((0, 0, .0316)); poly('scr1_label', [tuple(lab + u * a_ + Vector((-u.y, u.x, 0)) * b_ + Vector((0, 0, -(b_ * b_) / .062))) for a_, b_ in ((-.042, -.008), (.042, -.008), (.042, .008), (-.042, .008))], [(0, 1, 2, 3)], m('paper'))
@prop('household', 'a gold folding fan open to waves, sun and cranes, and a closed one')
def fans():
    n, a0, a1, R0, R1 = 24, math.radians(16), math.radians(164), .085, .285
    def P(i, r, off=0): a = a0 + (a1 - a0) * i / n; return (math.cos(a) * r, (-.006 if i % 2 else .002) * r / R1 + off, .030 + math.sin(a) * r)
    vs = [P(i, R0 + (R1 - R0) * j / 3) for i in range(n + 1) for j in range(4)]; uv = [(1 - i / n, j / 3) for i in range(n + 1) for j in range(4)]; painted('fn_pic', vs, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(n) for j in range(3)], uv, 'fan')
    for i in range(0, n + 1):
        e = i in (0, n); a = a0 + (a1 - a0) * i / n; w = .0042 if e else .0026; p, q = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); T = R1 * 1.0 if e else R0 + .01; b = -.0035 if e else .004; o = Vector((0, b, .030)); poly(f'fn_rib{i}', [tuple(o - p * .012 - q * w), tuple(o + p * T - q * w * 1.3), tuple(o + p * T + q * w * 1.3), tuple(o - p * .012 + q * w)], [(0, 1, 2, 3)], m('lacquer' if e else 'bamboo'))
    lathe('fn_rivet', [(0, -.006), (.006, -.005), (.007, 0), (.006, .005), (0, .006)], m('gold'), loc=(0, 0, .030), rot=(math.pi / 2, 0, 0), seg=14); tube('fn_cord', [(0, -.008, .030), (.012, -.014, .016), (.030, -.020, .004), (.060, -.030, .003)], .002, m('red'), seg=6); [rod(f'fn_ts{k}', (.060, -.030, .003), (.10, -.045 + k * .006, .002), .0016, m('red'), segs=4) for k in range(5)]
    with Capture() as cp:
        for k in range(12): e = k in (0, 11); prism(f'fc{k}', [(-.012, -.006), (.27, -.0105), (.275, 0), (.27, .0105), (-.012, .006)], .0016, m('lacquer' if e else 'paper' if k % 2 else 'silk_gold'), loc=(0, 0, .002 + k * .0018), plane='xy')
        lathe('fc_rv', [(0, -.001), (.005, 0), (.005, .024), (0, .025)], m('gold'), seg=12)
    pivot('fc', cp.objs, (.12, -.16, 0), (0, 0, .25))
@prop('containers', "furoshiki: a traveller's bundle, hemp-leaf cloth knotted on top")
def bundle():
    r = random.Random(5)
    def f(u, v):
        a = 6.28318 * u; t = v; z = .27 * (1 - (1 - t) ** 2.0) if t < .82 else .2612 + .035 * (t - .82) / .18; sq = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25; R = (.66 * min(1, t / .02) + .28 * math.sin(math.pi / 2 * min(1, t / .5)) ) if t < .55 else (1.0 - ((t - .55) / .45) ** 1.7 * .93) * .94
        fold = 1 + .05 * max(0, t - .35) * math.sin(a * 9 + 1.2 * math.sin(a * 3)) + .035 * max(0, t - .4) * math.sin(a * 17 + 2) + .02 * math.sin(a * 5 + t * 5); return (math.cos(a) * sq * R * .205 * fold, math.sin(a) * sq * R * .165 * fold, z)
    sheet('fr', f, 120, 34, 'asanoha', (0, 0, 3, 1.1)); K = Vector((0, 0, .292)); blob('fr_knot', [((-.012, 0, .292), .026, (1.1, .9, .9)), ((.014, .004, .296), .024, (1, 1, .9))], m('indigo'))
    for s in (-1, 1):          # the four corners tied: two ears of folded cloth, two tails
        def ear(u, v, s=s): t = u; w = .010 + .040 * math.sin(math.pi * min(1, t * .85 + .02)) ** .8; x = s * (.012 + .135 * t); zc = .292 + .060 * math.sin(math.pi * t * .8) - .03 * t * t; q = (v - .5) * 2; return (x, q * w * .8 + .014 * math.sin(t * 5) * s, zc + .012 * math.cos(q * 4.7) * (1 - t * .5) + .010 * abs(q))
        o = sheet(f'fr_ear{s}', ear, 14, 10, 'asanoha', (0, 0, .5, .3)); o.modifiers.new('t', 'SOLIDIFY').thickness = .003
        def tail(u, v, s=s): t = u; w = .008 + .034 * t ** .7 * (1 - .55 * max(0, t - .7) / .3); q = (v - .5) * 2; return (s * .02 + q * w + s * .03 * t, -s * (.02 + .115 * t), .292 + .012 * math.sin(t * 3) - .055 * t * t + .008 * math.cos(q * 5))
        o = sheet(f'fr_tail{s}', tail, 12, 8, 'asanoha', (0, 0, .5, .3)); o.modifiers.new('t', 'SOLIDIFY').thickness = .003
    rod('fr_staff', (-.52, .06, .335), (.52, .06, .335), .012, m('bamboo'), segs=12); [ring(f'fr_nd{x}', .0126, .0022, m('bamboo'), loc=(x, .06, .335), rot=(0, math.pi / 2, 0), seg=16, seg2=5) for x in (-.36, -.12, .15, .38)]

# ------------------------------------------------------------------ basket work
def woven(name, prof, n, mat='bamboo', rim='wood_light', sx=1.0, sy=1.0, loc=(0, 0, 0), bw=.010, th=.0035, wall=None):
    """A basket: n upright splints and flat bands that pass in front of and behind them, row by row. prof: [(r, z)] of the wall."""
    d = [0]; [d.append(d[-1] + math.dist(a, b)) for a, b in zip(prof, prof[1:])]
    def at(s):
        for i in range(len(d) - 1):
            if s <= d[i + 1] or i == len(d) - 2: t = (s - d[i]) / max(1e-9, d[i + 1] - d[i]); a, b = prof[i], prof[i + 1]; dr, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dr, dz) or 1; return a[0] + dr * t, a[1] + dz * t, dz / l, -dr / l
    P = lambda a, r, z: (loc[0] + math.cos(a) * r * sx, loc[1] + math.sin(a) * r * sy, loc[2] + z); rows = int(d[-1] / bw); q = n * 4; vs, fs = [], []
    for k in range(rows):
        s0, s1 = bw * (k + .06), bw * (k + .94); base = len(vs)
        for i in range(q):
            a = 6.28318 * i / q; w = math.cos(a * n / 2 + (math.pi if k % 2 else 0)) * th
            for s, e in ((s0, -.0004), (s0 + .3 * bw, .0010), (s1 - .3 * bw, .0010), (s1, -.0004)): r, z, nr, nz = at(s); vs.append(P(a, r + nr * (w + e), z + nz * (w + e)))
        fs += [(base + 4 * i + j, base + 4 * ((i + 1) % q) + j, base + 4 * ((i + 1) % q) + j + 1, base + 4 * i + j + 1) for i in range(q) for j in range(3)]
    if n % 2: raise ValueError('woven: n must be even')
    o = poly(name, vs, fs, m(mat), smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .0018; vs, fs = [], []
    for i in range(n):
        a = 6.28318 * i / n; h = .22 * 6.28318 / n; b = len(vs); M = 14
        for j in range(M + 1): r, z, nr, nz = at(d[-1] * j / M); vs += [P(a - h, r, z), P(a + h, r, z)]
        fs += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(M)]
    poly(name + '_up', vs, fs, m(rim), smooth=True)
    if wall: lathe(name + '_in', wall, ink('p3_basket_in', (.34, .31, .20), shade=.2), loc=loc, seg=30, sx=sx, sy=sy)
    R, Z = prof[-1]; k = int(n * 2.5); T = lambda ph: [P(6.28318 * i / (k * 6), R + .0045 * math.cos(6.28318 * i / 12 + ph), Z + .0055 * math.sin(6.28318 * i / 12 + ph)) for i in range(k * 6 + 1)]; tube(name + '_rim', T(0), .0062, m(rim), seg=6); tube(name + '_rim2', T(math.pi), .0062, m(mat), seg=6)
def handle(name, R, z, h, mat='bamboo', loc=(0, 0, 0)): [tube(f'{name}{s}', [(loc[0] + math.cos(a) * (R + s * .004), loc[1] + s * .006 * math.cos(a * 11), loc[2] + z + math.sin(a) * h) for a in [math.pi * i / 40 for i in range(41)]], .0065, m(mat), seg=8) for s in (-1, 1)]
@prop('containers', 'woven bamboo carrying basket with a bent handle')
def basket(): woven('bs', [(.12, .012), (.155, .030), (.185, .085), (.200, .165)], 26, wall=[(0, .010), (.115, .010), (.150, .030), (.180, .085), (.194, .160)]); lathe('bs_foot', [(0, 0), (.125, 0), (.128, .010), (0, .012)], m('wood_light'), seg=26); handle('bs_h', .198, .165, .20)
@prop('containers', 'seoi-kago: tall basket worn on the back, with straw shoulder straps, full of firewood')
def back_basket():
    woven('bb', [(.150, .01), (.175, .06), (.200, .22), (.232, .50), (.245, .62)], 28, sy=.78, bw=.018, th=.004, wall=[(0, .02), (.145, .02), (.168, .06), (.193, .22), (.225, .50), (.236, .60)]); r = random.Random(5)
    for s in (-1, 1): tube(f'bb_strap{s}', [(s * .09, .168, .55), (s * .11, .235, .52), (s * .125, .28, .40), (s * .12, .27, .25), (s * .10, .19, .12), (s * .09, .145, .08)], .013, m('straw'), seg=10); [ring(f'bb_sr{s}{k}', .0135, .002, m('rope'), loc=(s * .12, .275 - abs(k - 2) * .008, .26 + k * .035), seg=12, seg2=4) for k in range(5)]
    for k in range(17):
        a = r.uniform(0, 6.28); q = .17 * math.sqrt(r.random()); x, y = math.cos(a) * q, math.sin(a) * q * .75; tx, ty = r.uniform(-.05, .05), r.uniform(-.04, .04); rr = r.uniform(.013, .022); top = r.uniform(.76, .96); rod(f'bb_w{k}', (x, y, .3), (x * 1.15 + tx, y * 1.15 + ty, top), rr, m('wood' if k % 3 else 'wood_dark'), segs=9); d = Vector((x * .15 + tx, y * .15 + ty, top - .3)).normalized(); c = cy(f'bb_we{k}', (x * 1.15 + tx + d.x * .0012, y * 1.15 + ty + d.y * .0012, top + .0012), rr * .86, .002, m('cypress'), seg=9); c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
@prop('containers', 'mi: bamboo winnowing basket with rice in it')
def winnowing_basket():
    W, D = .31, .27; N = 40; g = lambda x, y: .012 + .085 * max(0, (max(abs(x) / W, y / D if y > 0 else 0) - .72) / .28) ** 1.6; out = lambda x, y: (x * x) / (W * W) + (max(0, y) / D) ** 2 < 1 and y > -D * .86 and abs(x) < W * (1 - .10 * (y < 0))
    for q, mt in ((0, 'bamboo'), (1, 'wood_light')):      # twill: bands two over, two under
        vs, fs = [], []
        for k in range(N):
            c = -1 + 2 * (k + .5) / N; hw = .86 / N
            for i in range(64):
                t = -1 + 2 * i / 64; t2 = t + 2 / 64; x, y = ((t + 1 / 64) * W, c * D) if q == 0 else (c * W, (t + 1 / 64) * D)
                if not out(x, y): continue
                b = len(vs)
                for tt in (t, t2): lift = .0022 * math.sin(math.pi * (tt * N / 2 / 2 * 1.0 + k * .5) + (0 if q == 0 else math.pi / 1)); vs += [(X, Y, g(X, Y) + lift) for X, Y in (((tt * W, (c - hw) * D), (tt * W, (c + hw) * D)) if q == 0 else (((c - hw) * W, tt * D), ((c + hw) * W, tt * D)))]
                fs.append((b, b + 1, b + 3, b + 2) if q else (b, b + 2, b + 3, b + 1))
        poly(f'wn_{q}', vs, fs, m(mt), smooth=True)
    E = [(math.cos(a) * W, math.sin(a) * D) if math.sin(a) >= 0 else (math.copysign(W * (1 - .10 * min(1, -math.sin(a) * 6)), math.cos(a)), math.sin(a) * D * .92) for a in [(-.42 + 1.84 * i / 50) * math.pi * .5 * 1.0 * 1.0 + 0 for i in range(0)]]
    P = [(-W * .92, -D * .84), (-W * .97, -D * .4), (-W, 0)] + [(-W * math.cos(a), D * math.sin(a)) for a in [math.pi * i / 30 for i in range(1, 30)]] + [(W, 0), (W * .97, -D * .4), (W * .92, -D * .84)]; tube('wn_rim', [(x, y, g(x, y) + .010) for x, y in P], .0105, m('wood_light'), seg=8); [ring(f'wn_t{k}', .0118, .0024, m('rope'), loc=(P[k][0], P[k][1], g(*P[k]) + .010), rot=(math.pi / 2, 0, math.atan2(P[k + 1][1] - P[k][1], P[k + 1][0] - P[k][0]) + math.pi / 2), seg=12, seg2=4) for k in range(3, 32, 4)]
    r = random.Random(4); grains('wn_rice', (0, .03, .016), .15, .11, .050, 1500, r)
def grains(name, c, rx, ry, h, n, r, size=.0062, flat=False):
    """A heap of rice: a soft mound and real grains lying on it."""
    sphere(name + '_m', c, 1, m('rice'), scale=(rx * .97, ry * .97, h * .95), sub=4) if not flat else None; it = []
    for _ in range(n):
        a = r.uniform(0, 6.28); q = math.sqrt(r.random()) * 1.06; x, y = math.cos(a) * q, math.sin(a) * q; z = h * math.sqrt(max(0, 1 - min(1, q) ** 2)); nn = Vector((x / rx, y / ry, max(.15, z / h) / h)).normalized(); t = nn.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))); it.append(((c[0] + x * rx, c[1] + y * ry, c[2] + z + .0006), t if t.length > 1e-4 else (1, 0, 0), size * r.uniform(.85, 1.15), size * .42))
    join_ell('noline_' + name, it, ink('p3_grain', (.985, .975, .94), shade=.35))

# ------------------------------------------------------------------ fish, rice, vegetables
FISH = {'tai': dict(h=.36, w=.15, top='fish_red', belly=(.97, .80, .72)), 'saba': dict(h=.21, w=.14, top='p3_saba', belly=(.93, .94, .92)), 'aji': dict(h=.27, w=.13, top='fish', belly=(.94, .95, .94))}
def fish(name, L_, kind='tai', loc=(0, 0, 0), rz=0.0, lean=0.0):
    """A whole fish lying on its side, head to -x: body, back and belly colour, gill, eye, fins and scale rows."""
    F = FISH[kind]; H, W = F['h'] * L_, F['w'] * L_; top = ink('p3_saba', (.27, .40, .50), shade=.4, hi=.6, tight=.92) if F['top'] == 'p3_saba' else m(F['top']); bel = ink('p3_belly_' + kind, F['belly'], shade=.35, hi=.5, tight=.93); fin = ink('p3_fin_' + kind, {'tai': (.88, .38, .30), 'saba': (.36, .46, .53), 'aji': (.55, .60, .62)}[kind], shade=.35)
    hh = lambda t: H / 2 * (math.sin(math.pi * min(1, t * 1.02) ** (.62 if kind == 'tai' else .72)) ** (.75 if kind == 'tai' else .85) * (1 - .10 * t) + .10 * (t > .86) * (t - .86) / .14 + .045 * t); M, Q = 34, 28
    with Capture() as cp:
        vs = []; X = lambda t: (t - .5) * L_ * .84
        for i in range(M + 1):
            t = .004 + .996 * i / M; h = max(.002 * L_, hh(t)); w = W / 2 * min(1, (h / (H / 2)) ** .7) * (1 - .25 * t)
            vs += [(X(t), h * math.cos(6.28318 * j / Q) - .035 * L_ * math.sin(t * 2.6) * 0, w * math.sin(6.28318 * j / Q)) for j in range(Q)]
        A, B = [], []
        for i in range(M):
            for j in range(Q): f = (i * Q + j, i * Q + (j + 1) % Q, (i + 1) * Q + (j + 1) % Q, (i + 1) * Q + j); c = math.cos(6.28318 * (j + .5) / Q); (A if c > (-.18 if i > 6 else .10) else B).append(f)
        poly(name + '_b', vs, A + [tuple(range(Q))[::-1]], top, smooth=True); poly('noline_' + name + '_v', vs, B + [tuple(range(M * Q, (M + 1) * Q))], bel, smooth=True); z = lambda t, y: W / 2 * min(1, (hh(t) / (H / 2)) ** .7) * (1 - .25 * t) * math.sqrt(max(0, 1 - (y / max(1e-6, hh(t))) ** 2)) + .0008
        g = .25 if kind == 'tai' else .22; line = ink('p3_fline_' + kind, {'tai': (.58, .20, .17), 'saba': (.16, .24, .32), 'aji': (.36, .40, .44)}[kind], shade=.1)
        tube(name + '_gill', [(X(g + .045 * math.cos(q * 1.4)), q * hh(g) * .80, z(g + .045 * math.cos(q * 1.4), q * hh(g) * .80)) for q in [i / 8 - 1 for i in range(17)]], .0045 * L_, line, seg=5); tube(name + '_mouth', [(X(.0), -.02 * H, 0), (X(.04), -.09 * H, z(.04, -.09 * H)), (X(.075), -.12 * H, z(.075, -.12 * H))], .004 * L_, line, seg=5)
        ex, ey = X(.115), .13 * H * (1 if kind == 'tai' else .6); ez = z(.115, ey); [sphere(f'noline_{name}_e{k}', (ex, ey, ez + k * .0035 * L_), rr * L_, mt, scale=(1, 1, .45), sub=2) for k, (rr, mt) in enumerate(((.030, m('gold') if kind != 'saba' else m('white')), (.018, m('ink'))))]; sphere(f'noline_{name}_eg', (ex - .006 * L_, ey + .007 * L_, ez + .0135 * L_), .005 * L_, m('white'), sub=1)
        lat = [(X(t), hh(t) * .34 * (1 - t * .6), z(t, hh(t) * .34 * (1 - t * .6))) for t in [.27 + .66 * i / 24 for i in range(25)]]; tube('noline_' + name + '_lat', lat, .0022 * L_, line, seg=4)
        sc = [(Vector((X(t), y, z(t, y) + .0004)), Vector((0, .2 * y / H, 1))) for t in [.31 + .036 * i for i in range(17)] for y in [hh(t) * (q / 4.6 + (.11 if round(t * 27.8) % 2 else 0)) for q in range(-1 if kind == 'saba' else -3, 5)] if abs(y) < hh(t) * .9]
        if kind == 'saba': [tube(f'noline_{name}_st{k}', [(X(.28 + k * .044 + .018 * math.sin(q * 5 + k)), hh(.28 + k * .044) * (.25 + .7 * q), z(.28 + k * .044, hh(.28 + k * .044) * (.25 + .7 * q))) for q in [i / 6 for i in range(7)]], .0055 * L_, line, seg=4) for k in range(14)]
        else:
            vv, ff = [], []
            for p, _ in sc: b = len(vv); rr = .019 * L_; vv += [(p.x + rr * math.cos(a), p.y + rr * math.sin(a), p.z + .0006) for a in [-1.2 + 2.4 * i / 6 for i in range(7)]] + [(p.x + rr * .84 * math.cos(a), p.y + rr * .84 * math.sin(a), p.z + .0006) for a in [-1.2 + 2.4 * i / 6 for i in range(7)]]; ff += [(b + i, b + i + 1, b + i + 8, b + i + 7) for i in range(6)]
            poly(f'noline_{name}_sc', vv, ff, line)
        def finp(nm, base, tipd, n, notch=.16):          # rays between a base line and its tips
            vs, fs = [], []
            for i in range(2 * n + 1): t = i / (2 * n); p = Vector(base[0]).lerp(Vector(base[1]), t); d = Vector(tipd[0]).lerp(Vector(tipd[1]), t) * (1 - (notch if i % 2 else 0)) * (.62 + .38 * math.sin(math.pi * min(1, t * .9 + .16))); vs += [tuple(p), tuple(p + d)]
            poly(f'{name}_{nm}', vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(2 * n)], fin); [rod(f'noline_{name}_{nm}r{i}', vs[2 * i], vs[2 * i + 1], .0018 * L_, line, segs=4) for i in range(0, 2 * n + 1, 2)]
        k = 1 if kind == 'tai' else .55; finp('dor', ((X(.27), hh(.27) * .93, .001), (X(.84), hh(.84) * .8, .001)), ((.05 * L_, .115 * L_ * k, 0), (.06 * L_, .035 * L_ * k, 0)), 11); finp('an', ((X(.62), -hh(.62) * .93, .001), (X(.84), -hh(.84) * .8, .001)), ((.03 * L_, -.085 * L_ * k, 0), (.04 * L_, -.03 * L_ * k, 0)), 5); finp('pel', ((X(.32), -hh(.32) * .93, .001), (X(.38), -hh(.38) * .95, .001)), ((.05 * L_, -.10 * L_ * k, 0), (.08 * L_, -.05 * L_, 0)), 4); finp('pec', ((X(.31), -.02 * H, z(.31, 0) + .002), (X(.31), -.16 * H, z(.31, -.16 * H) + .002)), ((.17 * L_, .02 * L_, .006), (.10 * L_, -.05 * L_, .004)), 5)
        for s in (-1, 1): finp(f'ta{s}', ((X(.985), s * .004 * L_, .001), (X(.97), s * hh(.98) * .8, .001)), ((.075 * L_, s * .02 * L_, 0), (.17 * L_, s * .135 * L_, .004)), 6, .08)
    return pivot(name, cp.objs, (loc[0], loc[1], loc[2] + W / 2 * .92), (lean, 0, rz))
@prop('food', 'sea bream on a cutting board with a kitchen knife, slices already cut')
def fish_board():
    bx('fb', (0, 0, .035), (.62, .34, .04), m('cypress')); [bx(f'fb_leg{s}', (s * .22, 0, .0075), (.04, .30, .015), m('cypress')) for s in (-1, 1)]; fish('fb_fish', .38, 'tai', (-.06, .055, .055), .06)
    for k in range(6): o = blob(f'fb_sl{k}', [((0, 0, 0), .020, (1.9, .9, .24)), ((.014, .004, .001), .014, (1.4, .9, .24))], ink('p3_flesh', (.97, .87, .82), shade=.35, hi=.5, tight=.93), .004); o.location = (-.13 + k * .021, -.105 + .004 * math.sin(k * 2), .062 + k * .0006); o.rotation_euler = (0, -.45, 1.45)
    with Capture() as cp: poly('fb_blade', [(0, -.012, .001), (.19, .010, .001), (.195, .016, .001), (0, .026, .001), (0, -.012, -.001), (.19, .010, -.001), (.195, .016, -.001), (0, .026, -.001)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m('steel')); poly('noline_fb_edge', [(0, -.012, .0014), (.19, .010, .0014), (.188, .0125, .0014), (0, -.006, .0014)], [(0, 1, 2, 3)], m('white')); lathe('fb_h', [(0, 0), (.010, 0), (.0115, .02), (.0125, .10), (.0105, .125), (0, .127)], m('wood_light'), loc=(0, .007, 0), rot=(0, -math.pi / 2, 0), seg=16); ring('fb_hb', .0112, .0018, m('brass'), loc=(-.008, .007, 0), rot=(0, math.pi / 2, 0), seg=16, seg2=5)
    pivot('fb_kn', cp.objs, (.10, -.115, .068), (0, 0, .10)); [prism(f'fb_lf{k}', [(-.045, 0), (-.01, .022), (.045, 0), (-.01, -.022)], .001, m('leaf'), loc=(-.21 + k * .03, -.10 + k * .012, .057 + k * .001), rot=(0, 0, .5 + k * .7), plane='xy') for k in range(2)]
@prop('dressing', "fishmonger's trestle: bream, mackerel and jack in rows on wet boards, a tub of clams")
def fish_display():
    for k in range(4): bx(f'fd_b{k}', (0, -.27 + k * .18, .555), (1.44, .172, .03), m('cypress'))
    for s in (-1, 1): bx(f'fd_tr{s}', (s * .58, 0, .52), (.07, .72, .05), m('wood')); [rod(f'fd_l{s}{q}', (s * .58, q * .10, .50), (s * .60, q * .32, 0), .022, m('wood'), segs=10) for q in (-1, 1)]; bx(f'fd_x{s}', (s * .59, 0, .22), (.03, .46, .04), m('wood'))
    r = random.Random(91); kinds = [('tai', .34, 3), ('saba', .31, 5), ('aji', .24, 6)]; x = -.62
    fish('fd_t0', .40, 'tai', (-.46, -.14, .57), .12); fish('fd_t1', .38, 'tai', (-.45, .13, .57), .05)
    for k in range(5): fish(f'fd_s{k}', .33, 'saba', (.02, -.25 + k * .115, .57), r.uniform(-.05, .05))
    for k in range(6): fish(f'fd_a{k}', .25, 'aji', (.42, -.27 + k * .095, .57), r.uniform(-.06, .06))
    [dabs(f'noline_fd_g{q}', [(Vector((r.uniform(-.70, .62), r.choice((-.335, .325)) + r.gauss(0, .015), .575)), Vector((0, 0, 1))) for _ in range(70)], green(c), 'leaf', .07, .035, q) for q, c in enumerate(('mid', 'light'))]
    L.stave_bucket('fd_tub', .22, .24, .2, m('cypress'), hoops=(.3, .8)); [setattr(o, 'location', o.location + Vector((.98, .12, 0))) for o in list(bpy.data.objects) if o.name.startswith('fd_tub') and o.parent is None]
    for k in range(46): a = r.uniform(0, 6.28); q = .19 * math.sqrt(r.random()); o = lathe(f'fd_sh{k}', [(0, -.010), (.013, -.007), (.021, 0), (.013, .007), (0, .010)], ink(f'p3_clam{k % 3}', ((.72, .62, .50), (.52, .44, .40), (.86, .80, .70))[k % 3], shade=.4, hi=.3), loc=(.98 + math.cos(a) * q, .12 + math.sin(a) * q, .185 + r.uniform(0, .02)), rot=(r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(0, 3)), seg=14, sy=.76)
def rice_ball(name, loc, rz=0.0, nori=True, seed=0):
    R, T = .043, .034; r = random.Random(seed); pts = []
    for i in range(60): a = 6.28318 * i / 60; k = R / max(.5, max(math.cos(a - b) for b in (math.pi / 2 * 3, math.pi / 6, math.pi * 5 / 6))) * .5 * 1.12; k = min(k, R * 1.02); pts.append((math.cos(a) * k, math.sin(a) * k))
    with Capture() as cp:
        vs = []; prof = ((.0, -.5), (.72, -.5), (.94, -.36), (1, 0), (.94, .36), (.72, .5), (.0, .5)); [vs.append((x * q, w * T, z * q)) for q, w in prof[1:-1] for x, z in pts]; n = 60; poly(name, vs, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(4 * n, 5 * n))], m('rice'), smooth=True); it = []
        for _ in range(620):
            s = r.choice((-1, 1)) if r.random() < .6 else 0; i = r.randrange(60); x, z = pts[i]; q = math.sqrt(r.random()) * .86 if s else 1.0; w = s * .5 * T if s else r.uniform(-.40, .40) * T; q = q if s else 1 - .22 * (abs(w) / T * 2) ** 2.5; nn = Vector((0, s, 0)) if s else Vector((x, 0, z)); t = nn.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))); it.append(((x * q, w, z * q), t, .0062 * r.uniform(.9, 1.1), .0027))
        join_ell('noline_' + name + '_g', it, ink('p3_grain', (.985, .975, .94), shade=.35))
        if nori: z0 = -.030; hw = .020; o = poly(name + '_nori', [(sx * hw, sy * (T / 2 + .0016), zz) for sy, zz in ((-1, .012), (-1, z0 + .002), (-.75, z0 - .0008 + -.0), (.75, z0 - .0008), (1, z0 + .002), (1, .012)) for sx in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], m('nori')); o.modifiers.new('t', 'SOLIDIFY').thickness = .0012
    return pivot(name, cp.objs, (loc[0], loc[1], loc[2] + .0308), (.0, 0, rz))
@prop('food', 'onigiri rice balls with nori on a bamboo leaf, pickled plum and yellow radish')
def onigiri():
    for k, (x, y, rz) in enumerate(((0, .012, .1), (.02, -.016, -.12))): sheet_ = [(t, math.sin(math.pi * (t * .92 + .04)) ** .6 * .058) for t in [i / 20 for i in range(21)]]; vs = []; [vs.extend([(x + ((t - .5) * .40) * math.cos(rz) - s * w * math.sin(rz), y + ((t - .5) * .40) * math.sin(rz) + s * w * math.cos(rz), .001 + k * .0012 + .012 * abs(t * 2 - 1) ** 4) for s in (-1, 0, 1)]) for t, w in sheet_]; poly(f'og_leaf{k}', vs, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(20) for j in range(2)], m('leaf' if k else 'leaf_light'), smooth=True); [tube(f'noline_og_v{k}{j}', [(vs[3 * i + 1][0] - math.sin(rz) * j * sheet_[i][1], vs[3 * i + 1][1] + math.cos(rz) * j * sheet_[i][1], vs[3 * i + 1][2] + .0006) for i in range(21)], .0007, m('leaf'), seg=4) for j in (-.6, -.3, 0, .3, .6)]
    rice_ball('og0', (-.075, .012, .003), .10, True, 1); rice_ball('og1', (.005, .022, .003), -.06, True, 2); rice_ball('og2', (.052, -.035, .003), .35, True, 3); blob('og_ume', [((.125, .012, .012), .013, (1, 1, .8)), ((.121, .016, .013), .008, (1, 1, 1))], ink('p3_ume', (.80, .24, .22), shade=.4, hi=.6, tight=.93), .004)
    for k in range(4): lathe(f'og_t{k}', [(0, 0), (.0125, 0), (.0132, .002), (.0125, .004), (0, .004)], m('egg'), loc=(.115 + k * .0075, -.035 + k * .004, .004 + k * .0018), rot=(0, .34, 0), seg=18)
@prop('food', 'bowl of white rice heaped high, chopsticks on a rest, a cup of tea')
def rice_bowl():
    lathe('rb', [(0, .006), (.026, .006), (.027, 0), (.030, 0), (.031, .009), (.048, .022), (.060, .045), (.064, .066), (.0625, .0665), (.058, .046), (.045, .024), (0, .016)], m('glaze_white'), seg=34); [ring(f'rb_l{z}', r, .0009, m('glaze_blue'), loc=(0, 0, z), seg=40, seg2=5) for r, z in ((.0632, .060), (.0622, .055), (.0318, .0095))]
    grains('rb_rice', (0, 0, .050), .0575, .0575, .036, 900, random.Random(3), .0066)
    lathe('rb_cup', [(0, .004), (.018, .004), (.019, 0), (.022, 0), (.028, .012), (.031, .040), (.032, .066), (.030, .066), (.028, .038), (0, .030)], m('celadon'), loc=(.13, .05, 0), seg=28); cy('rb_tea', (.13, .05, .055), .0285, .001, ink('p3_tea', (.62, .64, .34), shade=.15, hi=.5, tight=.95), seg=26); sphere('rb_rest', (.055, -.085, .006), .010, m('glaze_blue'), scale=(.8, 2.0, .6)); [rod(f'rb_ch{k}', (.075, -.086 + k * .010, .013), (-.145, -.094 + k * .013, .004), .0036, m('lacquer_red'), segs=10, r2=.0018) for k in range(2)]
def _nigiri(k, x, kind, r):
    top = {'maguro': ('p3_maguro', (.62, .14, .16)), 'tamago': ('p3_tamago', (.97, .80, .34)), 'ebi': ('p3_ebi', (.98, .88, .80)), 'kohada': ('p3_kohada', (.70, .77, .80)), 'anago': ('p3_anago', (.52, .30, .17))}[kind]; mt = ink(top[0], top[1], shade=.4, hi=.55, tight=.92); W, D = .020, .040
    blob(f'su_r{k}', [((x, -.018, .057), .017, (1.12, 1.1, .92)), ((x, .018, .057), .017, (1.12, 1.1, .92)), ((x, 0, .058), .019, (1.12, 1.4, .92))], m('rice'), .004); it = []
    for _ in range(170): a = r.uniform(0, 6.28); u = r.uniform(-1, .35); q = math.sqrt(1 - u * u); it.append(((x + math.cos(a) * q * .0205, math.sin(a) * q * .0385, .057 + u * .0165), (r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .4)), .0062, .0027))
    join_ell(f'noline_su_g{k}', it, ink('p3_grain', (.985, .975, .94), shade=.35)); z = lambda u, v: .0755 - .006 * (abs(v) ** 2.4) * 1.6 - .0065 * u * u + .0008 * math.sin(v * 9)
    if kind == 'tamago': o = bx(f'su_t{k}', (x, 0, .079), (.040, .086, .013), mt); o2 = poly(f'su_n{k}', [(x + s * W * 1.05, y, zz) for s, zz in ((-1, .046), (-1, .0862), (1, .0862), (1, .046)) for y in (-.007, .007)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], m('nori')); o2.modifiers.new('t', 'SOLIDIFY').thickness = .001; return
    vs = [(x + u * W * (1.12 - .25 * abs(v) ** 4), v * D * 1.18, z(u, v)) for v in [-1 + i / 10 for i in range(21)] for u in [-1 + j / 4 for j in range(9)]]; o = poly(f'su_t{k}', vs, [(9 * i + j, 9 * i + j + 1, 9 * i + j + 10, 9 * i + j + 9) for i in range(20) for j in range(8)], mt, smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .0065
    def bands(nm, vv, w, mt2): [poly(f'noline_su_{nm}{k}{i}', [(x + u * W * 1.05, (v + sl * u + s * w) * D * 1.15, z(u, v + sl * u + s * w) + .0045) for u in [-1 + j / 4 for j in range(9)] for s in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], mt2, smooth=True) for i, (v, sl) in enumerate(vv)]
    if kind == 'ebi': bands('eb', [(v, .10) for v in (-.72, -.42, -.12, .18, .48)], .075, ink('p3_ebi2', (.93, .42, .24), shade=.35, hi=.5, tight=.92)); [prism(f'su_tail{k}{s}', [(0, -.004), (.024, -.010), (.027, 0), (.020, .009), (0, .004)], .0016, ink('p3_ebi2', (.93, .42, .24), shade=.35), loc=(x + s * .004, .046, .071), rot=(0, 0, math.pi / 2 - s * .28), plane='xy') for s in (-1, 1)]
    if kind == 'maguro': bands('mg', [(v, .22) for v in (-.6, -.25, .1, .45)], .018, ink('p3_maguro2', (.80, .38, .36), shade=.2))
    if kind == 'kohada': bands('kh', [(0, 0)], .0, mt); [sphere(f'noline_su_kd{k}{q}', (x + ((q % 5) / 2 - 1) * W * .72, ((q // 5) / 4.5 - 1) * D * .92, z(((q % 5) / 2 - 1) * .72, (q // 5) / 4.5 - 1) + .0045), .0015, m('ink'), scale=(1, 1.5, .4), sub=1) for q in range(48)]
    if kind == 'anago': [poly(f'noline_su_gl{k}', [(x + (.35 + .16 * s) * W, v * D * 1.02, z(.35, v) + .0046) for v in [-.9 + i * .1 for i in range(19)] for s in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(18)], ink('p3_gloss', (.86, .64, .42), shade=.1), smooth=True)]
@prop('food', 'Edo nigiri sushi on a wooden stand: soaked tuna, gizzard shad, egg, prawn and sea eel, with ginger')
def sushi():
    bx('su_board', (0, 0, .031), (.38, .17, .018), m('cypress')); [bx(f'su_leg{s}', (s * .13, 0, .011), (.018, .165, .022), m('cypress')) for s in (-1, 1)]; r = random.Random(7); [_nigiri(k, -.135 + k * .058, t, r) for k, t in enumerate(('maguro', 'kohada', 'tamago', 'ebi', 'anago'))]
    lf = [(-.030, -.004), (-.030, .034), (-.022, .020), (-.016, .040), (-.009, .022), (-.002, .043), (.005, .022), (.012, .039), (.019, .020), (.027, .032), (.030, -.004)]; prism('su_leaf', lf, .0012, m('leaf'), loc=(.158, .038, .044), rot=(-.12, 0, 0), plane='xz')
    for k in range(7): o = blob(f'su_gari{k}', [((0, 0, 0), .010, (1.3, 1, .22)), ((.007, .003, .002), .008, (1, 1.2, .24))], ink('p3_gari', (.98, .84, .76), shade=.4, hi=.3), .004); o.location = (.158 + r.uniform(-.008, .008), .008 + r.uniform(-.014, .012), .043 + k * .0024); o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6))
def daikon(name, loc, rz=0.0, s=1.0, leaves=True, seed=0):
    r = random.Random(seed)
    with Capture() as cp:
        lathe(name, [(0, -.30), (.003, -.29), (.010, -.25), (.026, -.16), (.034, -.05), (.036, .03), (.030, .062), (.016, .072), (0, .074)], m('daikon'), rot=(0, math.pi / 2, 0), seg=22); lathe(name + '_c', [(.0305, .058), (.017, .074), (0, .076)], m('leaf_light'), rot=(0, math.pi / 2, 0), seg=22)
        for k in range(5): x = r.uniform(-.24, .03); ring(f'{name}_w{k}', .0355 if x > -.06 else .0345 - (abs(x) - .06) * .13, .0009, ink('p3_dk', (.78, .75, .66), shade=.2), loc=(x, 0, 0), rot=(0, math.pi / 2, 0), seg=24, seg2=4)
        if leaves:
            for k in range(7):
                a = (k - 3) * .17; ln = r.uniform(.20, .30); el = r.uniform(.05, .55); P = [Vector((.07 + math.cos(a) * ln * t, math.sin(a) * ln * t, math.sin(el) * ln * .55 * math.sin(math.pi * t * .75))) for t in [i / 8 for i in range(9)]]; tube(f'{name}_s{k}', [tuple(p) for p in P], .0042, m('leaf_light'), seg=6, r1=.0014); sp = []
                for i in range(2, 9): d = Vector((-math.sin(a), math.cos(a), .25)); sp += [(P[i] + d * s_ * .012 * q, Vector((0, 0, 1))) for s_ in (-1, 1) for q in (1, 2, 3)]
                dabs(f'noline_{name}_l{k}', sp, green('mid' if k % 2 else 'dark'), 'leaf', .040, .022, seed * 9 + k)
    o = pivot(name, cp.objs, loc, (0, 0, rz)); o.scale = (s, s, s); return o
def nasu(name, loc, rz=0.0, tilt=0.0, s=1.0):
    with Capture() as cp:
        sk = ink('p3_nasu', (.24, .16, .34), shade=.45, hi=.8, tight=.93); n, M = 20, 14; P = [Vector((.055 - .12 * t, 0, .010 * math.sin(t * 3.0))) for t in [i / M for i in range(M + 1)]]; R = [.0285 * math.sqrt(max(0, 1 - ((t - .34) / (.345 if t < .34 else .90)) ** 2)) + (.004 if t > .3 else 0) for t in [i / M for i in range(M + 1)]]; vs = [tuple(p + Vector((0, math.cos(6.28318 * j / n), math.sin(6.28318 * j / n))) * max(.0006, r)) for p, r in zip(P, R) for j in range(n)]; poly(name, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(M) for j in range(n)] + [tuple(range(n))[::-1], tuple(range(M * n, (M + 1) * n))], sk, smooth=True); cap = ink('p3_nasu_c', (.34, .26, .36), shade=.4)
        for k in range(5): a = k * 1.2566; d = Vector((0, math.cos(a), math.sin(a))); t = Vector((0, -math.sin(a), math.cos(a))); c = P[-1]; poly(f'{name}_k{k}', [tuple(c + d * .010 + t * .007), tuple(c + d * .010 - t * .007), tuple(c + Vector((.018, 0, .0)) + d * .021 - t * .004), tuple(c + Vector((.028, 0, 0)) + d * .024)], [(0, 1, 2, 3)], cap)
        tube(name + '_st', [tuple(P[-1]), tuple(P[-1] + Vector((-.012, 0, .003))), tuple(P[-1] + Vector((-.026, .002, .010)))], .005, cap, seg=8)
    o = pivot(name, cp.objs, loc, (0, tilt, rz)); o.scale = (s, s, s); return o
def kaki(name, loc, seed=0, s=1.0):
    r = random.Random(seed)
    with Capture() as cp:
        n, M = 32, 14; vs = [(math.cos(a) * q * (1 + .05 * math.cos(4 * a)) * .036, math.sin(a) * q * (1 + .05 * math.cos(4 * a)) * .036, .024 * h) for q, h in [(math.sin(t) ** .85, -math.cos(t) * (1 - .22 * math.exp(-(math.sin(t) / .35) ** 2))) for t in [.02 + (math.pi - .04) * i / M for i in range(M + 1)]] for a in [6.28318 * j / n for j in range(n)]]; poly(name, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(M) for j in range(n)], m('persimmon'), smooth=True)
        for k in range(4): a = k * 1.5708 + .3; d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0)); poly(f'{name}_c{k}', [(0, 0, .0205)] + [tuple(d * x + t * y + Vector((0, 0, z))) for x, y, z in ((.010, .009, .0215), (.020, .008, .0235), (.025, 0, .0225), (.020, -.008, .0235), (.010, -.009, .0215))], [(0, 1, 2, 3, 4, 5)], m('leaf'))
        rod(name + '_st', (0, 0, .018), (.002, .001, .031), .003, m('wood'), segs=7)
    o = pivot(name, cp.objs, (loc[0], loc[1], loc[2] + .0235 * s), (r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(0, 6))); o.scale = (s, s, s); return o
def kabocha(name, loc, R=.085, seed=0):
    n, M = 60, 14; vs = []
    for i in range(M + 1):
        t = .03 + (math.pi - .06) * i / M
        for j in range(n): a = 6.28318 * j / n; g = 1 - .13 * (1 - abs(math.cos(a * 5))) ** 2 * math.sin(t); q = math.sin(t) ** .8 * g; vs.append((loc[0] + math.cos(a) * q * R, loc[1] + math.sin(a) * q * R, loc[2] + R * .62 * (1 - math.cos(t) * (1 - .30 * math.exp(-(math.sin(t) / .4) ** 2)))))
    poly(name, vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(M) for j in range(n)], ink('p3_kabocha', (.28, .38, .27), shade=.45, grain='granite', hi=.3), smooth=True); tube(name + '_st', [(loc[0], loc[1], loc[2] + R * 1.02), (loc[0] + .004, loc[1], loc[2] + R * 1.25), (loc[0] + .016, loc[1] + .004, loc[2] + R * 1.36)], .010, m('straw'), seg=8, r1=.007)
def negi(name, loc, n, rz=0.0, L_=.46, seed=0):
    r = random.Random(seed)
    with Capture() as cp:
        for k in range(n):
            y, z = (k % 6 - 2.5) * .017 + r.gauss(0, .002), .010 + (k // 6) * .015; e = r.uniform(-.03, .03); tube(f'{name}_a{k}', [(-L_ / 2, y, z), (0, y, z)], .0085, m('daikon'), seg=9); tube(f'{name}_b{k}', [(0, y, z), (L_ * .18, y, z + .001)], .0088, m('leaf_light'), seg=9); [tube(f'{name}_g{k}{s}', [(L_ * .16, y, z), (L_ * .34, y + s * .008 + e * .4, z + .004), (L_ * r.uniform(.50, .60), y + s * .018 + e, z + .002)], .0072, green('mid' if (k + s) % 2 else 'dark'), seg=7, r1=.002) for s in (-1, 1)]
            [rod(f'noline_{name}_r{k}{q}', (-L_ / 2, y, z), (-L_ / 2 - .022, y + r.gauss(0, .006), z + r.gauss(0, .005)), .0008, m('straw'), segs=3) for q in range(5)]
        for x in (-.10, .06): ring(f'{name}_t{x}', .055, .0045, m('straw'), loc=(x, 0, .017), rot=(0, math.pi / 2, 0), seg=24, seg2=5, sx=.42)
    return pivot(name, cp.objs, loc, (0, 0, rz))
def greens(name, loc, n, seed=0, R=.07):
    r = random.Random(seed)
    for k in range(n):
        a = r.uniform(0, 6.28); c = Vector(loc) + Vector((math.cos(a) * R * r.random(), math.sin(a) * R * r.random(), .004 + k * .004)); h = r.uniform(0, 6.28)
        for q in range(5): b = h + (q - 2) * .22; ln = r.uniform(.08, .12); d = Vector((math.cos(b), math.sin(b), .15)); rod(f'{name}_s{k}{q}', tuple(c), tuple(c + d * ln * .6), .004, m('leaf_light'), segs=6); dabs(f'noline_{name}_l{k}{q}', [(c + d * ln * (.6 + .1 * j) + Vector((r.gauss(0, .004), r.gauss(0, .004), .004)), Vector((0, 0, 1))) for j in range(6)], green(('mid', 'dark', 'light')[(k + q) % 3]), 'leaf', .046, .034, seed + k * 7 + q)
@prop('food', 'daikon tied in a bunch with their leaves, and a basket of small aubergines')
def vegetables():
    [daikon(f'dk{k}', ((k % 3) * .008 - .06, (k % 3 - 1) * .074 + (k // 3) * .037, .036 + (k // 3) * .060), .03 * (k % 3 - 1), 1, True, k) for k in range(5)]; tube('dk_tie', [(.01, math.cos(a) * .118, .070 + math.sin(a) * .073) for a in [6.28318 * i / 30 for i in range(31)]], .0052, m('straw'), seg=7)
    woven('ve_bk', [(.085, .008), (.115, .025), (.135, .070)], 22, loc=(-.02, .30, 0), wall=[(0, .010), (.082, .010), (.110, .026), (.129, .066)]); r = random.Random(2); [nasu(f've_n{k}', (-.02 + math.cos(k * 1.05) * (.060 if k < 6 else .02), .30 + math.sin(k * 1.05) * (.060 if k < 6 else .02), .048 if k < 6 else .085), k * 1.05 + r.uniform(-.4, .4), r.uniform(-.3, .3)) for k in range(9)]
@prop('dressing', "greengrocer's stepped stall: baskets of persimmons, aubergines, radish, leeks, pumpkins and greens")
def vegetable_stall():
    for k in range(3): bx(f'vs_t{k}', (0, k * .30, .22 + k * .24), (1.64, .32, .028), m('wood_light')); bx(f'vs_f{k}', (0, k * .30 - .165, .225 + k * .24), (1.64, .014, .05), m('wood'))
    for s in (-1, 1): [bx(f'vs_p{s}{k}', (s * .79, k * .30, (.22 + k * .24) / 2), (.045, .045, .22 + k * .24), m('wood')) for k in range(3)]; rod(f'vs_br{s}', (s * .79, -.12, .05), (s * .79, .66, .62), .016, m('wood'), segs=8)
    r = random.Random(90); q = 0; X = [-.64, -.32, 0, .32, .64]; plan = [['kaki', 'nasu', 'kabocha', 'greens', 'kaki'], ['negi', 'greens', 'kaki', 'nasu', 'imo'], ['daikon', 'daikon', 'kabocha', 'negi', 'greens']]
    for k in range(3):
        for j, g in enumerate(plan[k]):
            x, y, z = X[j], k * .30, .235 + k * .24; nm = f'vs{k}{j}'
            if g in ('kaki', 'nasu', 'imo', 'greens'): woven(nm + '_b', [(.080, .006), (.108, .020), (.124, .052)], 18, loc=(x, y, z), bw=.012, wall=[(0, .010), (.078, .010), (.103, .022), (.118, .050)])
            if g == 'kaki': [kaki(f'{nm}_{i}', (x + math.cos(i * 1.047) * .066 * (i < 6), y + math.sin(i * 1.047) * .066 * (i < 6), z + (.022 if i < 6 else .058)), i + q) for i in range(7)]
            if g == 'nasu': [nasu(f'{nm}_{i}', (x + math.cos(i * 1.05) * .055 * (i < 6), y + math.sin(i * 1.05) * .055 * (i < 6), z + (.042 if i < 6 else .078)), i * 1.05, 0, .95) for i in range(8)]
            if g == 'imo': [blob(f'{nm}_{i}', [((x + math.cos(i * 1.047) * .064 * (i < 6), y + math.sin(i * 1.047) * .064 * (i < 6), z + (.038 if i < 6 else .070)), .024, (1.2, .95, .9), (0, 0, i))], ink('p3_imo', (.50, .38, .28), shade=.4, grain='granite')) for i in range(8)]
            if g == 'greens': greens(nm, (x, y, z + .02), 7, q + 5)
            if g == 'kabocha': kabocha(nm + 'a', (x - .075, y, z), .078); kabocha(nm + 'b', (x + .080, y + .02, z), .070)
            if g == 'negi': negi(nm, (x, y, z), 12, math.pi / 2 - .1, .34, q)
            if g == 'daikon': [daikon(f'{nm}_{i}', (x - .08 + i * .055, y - .02, z + .034), math.pi / 2 + r.uniform(-.06, .06), .8, True, i + q) for i in range(4)]
            q += 7
@prop('food', 'hanami dango: skewers of pink, white and green rice dumplings on a celadon plate, with tea')
def dango():
    lathe('dg_plate', [(0, .004), (.055, .004), (.058, 0), (.062, 0), (.064, .006), (.110, .014), (.118, .020), (.116, .022), (.105, .017), (0, .010)], m('celadon'), seg=36)
    for k in range(3):
        y = -.042 + k * .042; w = .1 * (k - 1); rod(f'dg_st{k}', (-.150, y - .15 * w, .029), (.062, y + .06 * w, .031), .0022, m('bamboo'), segs=6)
        for j, c in enumerate(('dango_g', 'dango_w', 'dango_p')): sphere(f'dg{k}{j}', (-.034 + j * .0345, y + (-.034 + j * .0345) * w, .031), .0185, ink('p3_' + c, {'dango_g': (.62, .74, .46), 'dango_w': (.97, .95, .91), 'dango_p': (.96, .72, .76)}[c], shade=.4, hi=.6, tight=.94), scale=(.97, 1, .96), sub=3)
    lathe('dg_tea', [(0, .004), (.022, .004), (.023, 0), (.027, 0), (.033, .014), (.035, .046), (.036, .072), (.034, .072), (.032, .044), (0, .034)], m('glaze_brown'), loc=(.17, .04, 0), seg=30); cy('dg_teaw', (.17, .04, .060), .0325, .001, ink('p3_tea', (.62, .64, .34), shade=.15, hi=.5, tight=.95), seg=28)

# ------------------------------------------------------------------ shell, hat, shoes, temple things
CONCH = (math.pi * 1.833, -math.pi / 2 + .12, 0)
@prop('weapons', 'horagai: conch-shell war trumpet with its brass mouthpiece, cord and tassels')
def conch():
    W, k = 7.2, .088; n, q = 330, 30; vs, uv = [], []
    with Capture() as cp:
        for i in range(n + 1):
            th = 6.28318 * W * i / n; g = math.exp(k * (th - 6.28318 * W)); R = .050 * g; rr = .053 * g; z = -.235 * g; fl = max(0, (i / n - .955) / .045); lip = 1 + .42 * fl ** 1.5
            for j in range(q):
                a = 6.28318 * j / q; rib = 1 + .035 * math.sin(th * 5.0) * (1 - fl) + .02 * math.cos(a * 13) + .05 * math.exp(-((a - 2.2) / .35) ** 2) * (.6 + .4 * math.sin(th * 4)); x = R + math.cos(a) * rr * rib * lip; zz = z + math.sin(a) * rr * 1.32 * rib * lip - .045 * g * max(0, -math.sin(a)) ** 3 * (1 + fl); vs.append((math.cos(th) * x, math.sin(th) * x, zz)); uv.append((i / n * 1.0, j / q))
        painted('cc_shell', vs, [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(n) for j in range(q)], uv, 'shell', True); ip = [vs[n * q + j] for j in range(q)]; c = sum((Vector(p) for p in ip), Vector()) / q; back = [tuple(c + (Vector(p) - c) * .55 + Vector((0, -.0, 0)) + (Vector(vs[(n - 26) * q + j]) - Vector(p)) * .5) for j, p in enumerate(ip)]
        poly('cc_mouth', ip + back, [(j, (j + 1) % q, q + (j + 1) % q, q + j) for j in range(q)] + [tuple(range(q, 2 * q))], ink('p3_shell_in', (.96, .70, .56), shade=.45, hi=.6, tight=.93), smooth=True); tube('cc_lip', ip + [ip[0]], .0045, ink('p3_shell_lip', (.97, .90, .80), shade=.4, hi=.5), seg=8)
        lathe('cc_mp', [(.012, -.030), (.015, -.012), (.014, .010), (.010, .026), (.012, .040), (.020, .050), (.021, .054), (.015, .053), (.008, .040), (0, .036)], m('brass'), loc=(0, 0, .004), seg=22)
    o = pivot('cc', cp.objs, (.10, .0, .078), (0, -math.pi / 2 - .10, 0)); o.rotation_euler = CONCH
    tube('cc_cord', [(.075, -.012, .085), (.070, -.05, .060), (.045, -.11, .018), (.02, -.17, .008), (.05, -.205, .007), (.09, -.21, .007), (.13, -.20, .007), (.17, -.185, .007)], .0055, m('purple'), seg=8); sphere('cc_kn', (.17, -.185, .009), .011, m('purple'), sub=2); [rod(f'cc_ts{j}', (.172, -.185, .008), (.235, -.205 + j * .0055, .003), .0024, m('purple'), segs=5) for j in range(9)]
@prop('weapons', "jingasa: lacquered conical war hat of foot soldiers, with the lord's crest in gold")
def jingasa():
    lathe('jg', [(0, .150), (.012, .149), (.05, .132), (.13, .083), (.205, .030), (.222, .014), (.224, .008), (.218, .007), (.20, .022), (.125, .074), (.05, .120), (0, .138)], m('lacquer'), loc=(0, 0, 0), seg=44); ring('jg_rim', .2225, .0032, m('gold'), loc=(0, 0, .010), seg=60, seg2=6)
    for k in range(16): a = 6.28318 * k / 16; cut_ = [(math.cos(a) * r, math.sin(a) * r, z + .0004) for r, z in ((.02, .1462), (.05, .132), (.09, .1078), (.13, .083), (.17, .055), (.205, .030))]; tube(f'jg_rg{k}', cut_, .0014, ink('p3_jg', (.24, .22, .23), shade=.3, hi=.5), seg=5)
    lathe('jg_knob', [(0, .150), (.016, .149), (.018, .153), (.010, .158), (.011, .166), (0, .172)], m('gold'), seg=20); s = (.150 - .060) / (.02 - .165); zz = lambda r: .083 + (r - .13) * (.055 - .083) / .04
    P = lambda x, y: (x, -(.130 + y) * math.cos(x / .13), .0022 + zz(.130 + y)); ring_ = lambda R, w, nm: poly(f'noline_jg_{nm}', [P(math.cos(a) * r, math.sin(a) * r * .84) for a in [6.28318 * i / 40 for i in range(40)] for r in (R - w, R)], [(2 * i, 2 * i + 1, 2 * ((i + 1) % 40) + 1, 2 * ((i + 1) % 40)) for i in range(40)], m('gold')); ring_(.036, .0045, 'c'); [poly(f'noline_jg_b{q}', [P(x, y * .84) for x, y in ((-w, y0 - .0035), (w, y0 - .0035), (w, y0 + .0035), (-w, y0 + .0035))], [(0, 1, 2, 3)], m('gold')) for q, (y0, w) in enumerate(((.011, .0285), (-.011, .0285)))]
    for s in (-1, 1): tube(f'jg_cord{s}', [(s * .17, -.02, .045), (s * .20, -.10, .012), (s * .16, -.24, .005), (s * .06, -.29, .005), (s * .02, -.33, .005)], .0045, m('red'), seg=8)
def _braid(name, P, r, mat, tw=9):          # two strands twisted together along a path
    n = len(P) * 6; V = [Vector(p) for p in P]; at = lambda t: V[min(len(V) - 2, int(t * (len(V) - 1)))].lerp(V[min(len(V) - 1, int(t * (len(V) - 1)) + 1)], t * (len(V) - 1) - min(len(V) - 2, int(t * (len(V) - 1))))
    for s in (0, math.pi): Q = []; [Q.append(tuple(p + (u * math.cos(ph) + w * math.sin(ph)) * r * .55)) for i in range(n + 1) for p, d, ph in [(at(i / n), (at(min(1, i / n + .01)) - at(max(0, i / n - .01))).normalized(), 6.28318 * tw * i / n + s)] for u in [d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .95 else Vector((1, 0, 0))] for w in [d.cross(u)]]; tube(f'{name}{s:.0f}', Q, r * .62, m(mat), seg=6)
@prop('household', 'footwear: geta clogs with red thongs, straw waraji sandals and white tabi socks')
def footwear():
    red = 'red'
    for s in (-1, 1):
        x = s * .062 - .17; n = 40; out = [(.046 * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), .115 * math.copysign(abs(math.sin(a)) ** .62, math.sin(a))) for a in [6.28318 * i / n for i in range(n)]]; vs = [(x + px * q, py * q, z) for q, z in ((.96, .046), (1, .050), (1, .062), (.96, .066)) for px, py in out]; poly(f'gt{s}', vs, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))], m('cypress')); [bx(f'gt_t{s}{y}', (x, y, .024), (.086, .017, .048), m('cypress')) for y in (-.050, .052)]
        for q in (-1, 1): tube(f'gt_s{s}{q}', [(x, -.060, .066), (x + q * .012, -.045, .088), (x + q * .034, -.005, .094), (x + q * .044, .035, .080), (x + q * .040, .050, .062)], .0075, m(red), seg=10, r1=.0058)
        tube(f'gt_f{s}', [(x, -.062, .062), (x, -.060, .078), (x, -.050, .089)], .0045, m('white'), seg=8)
        x = .07 + s * .055; L_, W = .118, .042; vs, fs = [], []; m_ = 26          # straw sole: rows of plaited straw across
        for k in range(m_): t0, t1 = -1 + 2 * k / m_, -1 + 2 * (k + 1) / m_; w = W * (1 - abs((t0 + t1) / 2) ** 3.2 * .45); y = (t0 + t1) / 2 * L_; tube(f'wj{s}{k}', [(x + u * w, y + .0022 * math.cos(u * 14 + k * math.pi), .0075 + .0026 * math.sin(u * 14 + k * math.pi)) for u in [-1 + i / 10 for i in range(21)]], .0056, m('straw' if k % 5 else 'rope'), seg=6)
        _braid(f'wj_e{s}a', [(x - W * (1 - abs(t) ** 3.2 * .45), t * L_, .008) for t in [-1 + i / 6 for i in range(13)]], .0045, 'rope', 14); _braid(f'wj_e{s}b', [(x + W * (1 - abs(t) ** 3.2 * .45), t * L_, .008) for t in [-1 + i / 6 for i in range(13)]], .0045, 'rope', 14)
        for q in (-1, 1): _braid(f'wj_c{s}{q}', [(x, -.095, .012), (x + q * .016, -.06, .034), (x + q * .040, -.01, .038), (x + q * .044, .03, .018)], .0052, 'rope', 7); _braid(f'wj_h{s}{q}', [(x + q * .044, .03, .018), (x + q * .040, .075, .045), (x + q * .012, .118, .040), (x, .120, .036)], .0045, 'rope', 7); tube(f'wj_l{s}{q}', [(x + q * .010, .120, .038), (x + q * .06, .15, .008), (x + q * .035, .19, .004), (x + q * .055, .23, .004)], .0032, m('rope'), seg=6)
        x = .29 + s * .052; w = ink('p3_tabi', (.97, .965, .94), shade=.45); blob(f'tb{s}', [((x + s * .008, -.070, .020), .026, (.80, 1.25, .78)), ((x - s * .022, -.078, .020), .016, (.80, 1.5, .95)), ((x + s * .002, -.020, .026), .032, (.90, 1.35, .85)), ((x, .040, .030), .030, (.92, 1.3, 1.0)), ((x, .062, .060), .028, (.90, 1.05, 1.2)), ((x, .062, .095), .027, (.88, 1.0, 1.1))], w, .006); [sphere(f'tb_h{s}{q}', (x + s * .0245, .070, .050 + q * .018), .0035, m('brass'), sub=1) for q in range(4)]; cut_line(f'tb_c{s}', [(x + s * .0245, .078, .040), (x + s * .0255, .080, .075), (x + s * .0245, .078, .115)], .0011)
@prop('shrine', 'temple instruments: brass rin bowl on its cushion, carved mokugyo wood drum and beater')
def temple_instruments():
    lathe('ti_cu', [(0, .002), (.10, .004), (.135, .018), (.140, .034), (.125, .050), (.085, .056), (0, .050)], m('purple'), seg=36, sx=1, sy=1); tube('ti_pipe', [(math.cos(a) * .139, math.sin(a) * .139, .034) for a in [6.28318 * i / 48 for i in range(49)]], .005, m('silk_gold'), seg=7); [tube(f'ti_ts{k}', [(math.cos(a) * .125, math.sin(a) * .125, .02), (math.cos(a) * .16, math.sin(a) * .16, .006), (math.cos(a) * .185, math.sin(a) * .185, .003)], .005, m('silk_gold'), seg=6, r1=.007) for k, a in enumerate((.785, 2.356, 3.927, 5.498))]
    lathe('ti_rin', [(0, .054), (.045, .056), (.082, .075), (.100, .110), (.104, .150), (.107, .176), (.109, .180), (.106, .183), (.101, .178), (.097, .150), (.092, .112), (.075, .082), (0, .066)], m('brass'), seg=44); [ring(f'ti_rl{z}', r, .0014, m('gold'), loc=(0, 0, z), seg=48, seg2=5) for r, z in ((.1035, .140), (.1042, .147))]
    with Capture() as cp:         # mokugyo: a round wooden fish-bell with a slit mouth, carved scales and two dragon heads as its handle
        red = m('lacquer_red'); blob('ti_mk', [((0, 0, .105), .105, (1.05, 1.0, .92)), ((0, -.030, .095), .088, (1.12, 1.0, .80))], red, .012); ln = m('gold')
        S = lambda th, ph, k=1.0: (math.sin(th) * math.cos(ph) * .128 * k, -math.cos(th) * math.cos(ph) * .128 * k - .006, .101 + math.sin(ph) * .108 * k); sl = ink('p3_slit', (.10, .06, .05), shade=0); tube('ti_slit', [S(-1.25 + 2.5 * i / 30, -.10, 1.005) for i in range(31)], .0075, sl, seg=8); [sphere(f'ti_se{s}', S(s * 1.25, -.10, 1.0), .013, sl, sub=2) for s in (-1, 1)]
        for s in (-1, 1):
            tube(f'ti_sw{s}', [S(s * (.62 + .36 * (1 - t) * math.cos(t * 11)), .36 + .27 * (1 - t) * math.sin(t * 11), 1.012) for t in [i / 40 for i in range(41)]], .0032, ln, seg=6); [tube(f'ti_sc{s}{k}', [S(s * (1.30 + .22 * (k % 3)) + .11 * math.cos(a), -.02 + .26 * (k // 3) + .10 * math.sin(a), 1.012) for a in [-1.5 + 3 * i / 8 for i in range(9)]], .0022, ln, seg=5) for k in range(9)]
            blob(f'ti_dr{s}', [((s * .030, .020, .222), .022, (1.3, 1, .9)), ((s * .054, .016, .216), .016, (1.3, 1, .8)), ((s * .010, .022, .214), .018, (1, 1, 1))], red, .006); sphere(f'ti_de{s}', (s * .044, .002, .228), .0048, ln, sub=2); tube(f'ti_dh{s}', [(s * .030, .022, .238), (s * .016, .030, .256), (s * .004, .040, .262)], .0035, ln, seg=6, r1=.0012)
    pivot('ti_m', cp.objs, (.37, .02, .042), (0, 0, 0)); lathe('ti_cu2', [(0, .002), (.11, .004), (.145, .016), (.148, .030), (.12, .046), (0, .044)], m('purple'), loc=(.37, .02, 0), seg=36)
    rod('ti_b', (.10, -.24, .016), (.36, -.22, .020), .0065, m('wood_light'), segs=10); blob('ti_bh', [((.385, -.218, .026), .024, (1.25, 1, 1))], m('brown_cloth'), .008); lathe('ti_s', [(0, -.11), (.006, -.108), (.0075, -.03), (.006, .05), (.009, .06), (.009, .11), (0, .112)], m('wood_dark'), loc=(-.06, -.22, .009), rot=(0, math.pi / 2, .12), seg=12)
@prop('shrine', 'incense burner: big bronze censer on lion-foot legs before a temple hall, sticks smoking in the ash')
def incense_burner():
    br = m('bronze'); g = ink('p3_patina', (.46, .56, .48), shade=.35)
    lathe('ib', [(0, .330), (.18, .335), (.32, .385), (.420, .480), (.450, .570), (.430, .635), (.425, .660), (.470, .690), (.490, .705), (.490, .728), (.445, .730), (.410, .690), (.400, .640), (0, .640)], br, seg=52); [ring(f'ib_b{z}', r, .008, g, loc=(0, 0, z), seg=56, seg2=7) for r, z in ((.430, .505), (.449, .585))]
    for k in range(22): a = 6.28318 * k / 22; o = ring(f'ib_c{k}', .024, .0045, g, loc=(math.cos(a) * .447, math.sin(a) * .447, .545), rot=(math.pi / 2, 0, a + math.pi / 2), seg=18, seg2=5)
    for k in range(3): a = 6.28318 * k / 3 + .52; c, s = math.cos(a), math.sin(a); blob(f'ib_l{k}', [((c * .33, s * .33, .36), .085, (1, 1, 1.1)), ((c * .39, s * .39, .27), .062, (1, 1, 1.2)), ((c * .385, s * .385, .17), .046, (1, 1, 1.4)), ((c * .375, s * .375, .08), .046, (1, 1, 1.2)), ((c * .40, s * .40, .028), .055, (1.25, 1.25, .62))], br, .02); [sphere(f'ib_t{k}{q}', (c * .445 - s * (q - 1) * .034, s * .445 + c * (q - 1) * .034, .020), .021, br, scale=(1.3, 1, .9), sub=2) for q in range(3)]
    for s in (-1, 1): tube(f'ib_e{s}', [(s * .455, 0, .700), (s * .545, 0, .735), (s * .575, 0, .820), (s * .545, 0, .895), (s * .470, 0, .910), (s * .430, 0, .860), (s * .440, 0, .790), (s * .455, 0, .728)], .022, br, seg=12)
    lathe('ib_ash', [(.402, .655), (.30, .668), (.12, .676), (0, .678)], m('ash'), seg=30); r = random.Random(15); glow = m('ember')
    for k in range(34): a = r.uniform(0, 6.28); q = .24 * math.sqrt(r.random()); x, y = math.cos(a) * q, math.sin(a) * q; h = r.uniform(.10, .20); tx, ty = r.gauss(0, .012), r.gauss(0, .012); rod(f'ib_s{k}', (x, y, .67), (x + tx, y + ty, .67 + h), .0035, m('green_cloth' if k % 3 else 'brown_cloth'), segs=5); sphere(f'ib_g{k}', (x + tx, y + ty, .672 + h), .0048, glow, sub=1)
    sm = puff_mat('smoke_ib', (.86, .86, .88), .42)
    for k in range(7): t = k / 6; sphere(f'noline_smoke_ib{k}', (.05 * math.sin(t * 6) + .10 * t * t, .03 * math.cos(t * 5), .92 + t * .78), .07 + .13 * t, sm, scale=(1, 1, 1.25), sub=3)
@prop('containers', 'komodaru: sake barrel wrapped in painted straw matting and roped, as stacked at shrines')
def sake_barrel():
    R, H = .27, .60; pr = lambda t: R * (1 + .055 * math.sin(math.pi * t)); lathe('sk', [(0, .02)] + [(pr(i / 12), .02 + H * i / 12) for i in range(13)] + [(R * .93, H + .035), (0, H + .035)], m('straw'), seg=40); a0, a1, z0, z1 = -1.12, 1.12, .10, .54
    sheet('sk_label', lambda u, v: (math.sin(a0 + (a1 - a0) * u) * (pr((z0 + (z1 - z0) * v - .02) / H) + .004), -math.cos(a0 + (a1 - a0) * u) * (pr((z0 + (z1 - z0) * v - .02) / H) + .004), z0 + (z1 - z0) * v), 30, 10, 'label')
    for q, z in enumerate((.055, .085, .575, .605)): _braid(f'sk_h{q}', [(math.cos(a) * (pr((z - .02) / H) + .006), math.sin(a) * (pr((z - .02) / H) + .006), z) for a in [6.28318 * i / 48 for i in range(49)]], .010, 'rope', 34)
    for k in range(8): a = 6.28318 * (k + .5) / 8; tube(f'sk_v{k}', [(math.cos(a + d) * (pr((z - .02) / H) + .013), math.sin(a + d) * (pr((z - .02) / H) + .013), z) for z, d in [(.045 + .57 * i / 10, .10 * math.sin(i / 10 * math.pi) * (1 if k % 2 else -1)) for i in range(11)]], .0075, m('rope'), seg=7)
    lathe('sk_lid', [(0, H + .045), (R * .82, H + .045), (R * .84, H + .040), (R * .84, H + .03)], m('cypress'), seg=36); _braid('sk_top', [(math.cos(a) * R * .90, math.sin(a) * R * .90, H + .04) for a in [6.28318 * i / 40 for i in range(41)]], .014, 'rope', 24); [sphere(f'sk_kn{s}', (s * .05, 0, H + .055), .024, m('rope'), sub=2) for s in (-1, 1)]; [_braid(f'sk_x{s}', [(s * R * .88, 0, H + .045), (s * .12, 0, H + .062), (0, 0, H + .060)], .010, 'rope', 5) for s in (-1, 1)]

# ------------------------------------------------------------------ oiled-paper umbrellas
def wagasa_at(name, loc, open_=True, mat='red'):
    """Bangasa: forty split-bamboo ribs, paper stretched and sagging a little between them, a white eye-ring, threads round the struts."""
    x, y, z = loc; n = 40; R = .52; P = lambda a, r, h: (x + math.cos(a) * r, y + math.sin(a) * r, z + h); top = lambda t: .860 - .165 * t ** 1.35
    if open_:
        T = [.05, .22, .40, .43, .56, .60, .80, 1.0]; S = 4; q = n * S; vs = [P(6.28318 * i / q, R * t * (1 - .016 * t * (i % S == 2) - .010 * t * (i % S in (1, 3))), top(t) - .012 * t * (.0, .72, 1, .72)[i % S]) for t in T for i in range(q)]
        for nm, rows, mt in (('', [0, 1, 2, 4, 5, 6], mat), ('_ring', [3], 'white')):
            if nm: vs2 = [P(6.28318 * i / q, R * t * (1 - .016 * t * (i % S == 2) - .010 * t * (i % S in (1, 3))), top(t) - .012 * t * (.0, .72, 1, .72)[i % S] + .0012) for t in (.42, .58) for i in range(q)]; poly('noline_' + name + nm, vs2, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)], m(mt), smooth=True)
            else: poly(name, vs, [(k * q + i, k * q + (i + 1) % q, (k + 1) * q + (i + 1) % q, (k + 1) * q + i) for k in range(len(T) - 1) for i in range(q)], m(mt), smooth=True)
        for k in range(n):
            a = 6.28318 * k / n; tube(f'noline_{name}_rib{k}', [P(a, R * t * 1.008, top(t) - .004) for t in (.05, .5, 1.0)], .0030, m('bamboo'), seg=5); rod(f'noline_{name}_str{k}', P(a, .020, .560), P(a, R * .56, top(.56) - .010), .0022, m('bamboo'), segs=4)
        for t, h, mt in ((.30, .655, 'red'), (.36, .672, 'white'), (.42, .690, 'indigo')): tube(f'noline_{name}_th{h}', [P(6.28318 * k / n, R * .56 * t * 1.32, .560 + (top(.56) - .57) * t * 1.32) for k in range(n + 1)], .0016, m(mt), seg=4)
        lathe(name + '_hub', [(.010, .535), (.024, .540), (.026, .570), (.010, .575)], m('wood_light'), loc=loc, seg=20); lathe(name + '_top', [(.034, .848), (.044, .846), (.046, .858), (.030, .880), (.012, .890), (0, .892)], m('lacquer'), loc=loc, seg=22)
        rod(name + '_shaft', P(0, 0, 0), P(0, 0, .86), .0105, m('bamboo'), segs=12)
        for k in range(12): ring(f'{name}_wrap{k}', .0112, .0024, m('rope'), loc=(x, y, z + .04 + k * .0046), seg=16, seg2=5)
    else:
        S = 6; q = 22 * S; pr = [(.012, .165), (.030, .175), (.041, .26), (.043, .45), (.036, .52), (.040, .60), (.036, .76), (.026, .865), (.012, .880)]; vs = [P(6.28318 * i / q + .10 * math.sin(h * 5), r * (1 - .20 * abs((i % S) / S * 2 - 1) ** 1.5), h) for r, h in pr for i in range(q)]; poly(name, vs, [(k * q + i, k * q + (i + 1) % q, (k + 1) * q + (i + 1) % q, (k + 1) * q + i) for k in range(len(pr) - 1) for i in range(q)], m(mat))
        for k in range(22): a = 6.28318 * (k + .5) / 22; rod(f'{name}_rb{k}', P(a, .032, .20), P(a, .026, .150), .0028, m('bamboo'), segs=5)
        [ring(f'{name}_tie{k}', .0385, .0028, m('white'), loc=(x, y, z + .517 + k * .005), seg=26, seg2=5) for k in range(3)]; lathe(name + '_top', [(.024, .862), (.031, .866), (.030, .885), (.016, .905), (.008, .925), (0, .928)], m('lacquer'), loc=loc, seg=20); rod(name + '_shaft', P(0, 0, 0), P(0, 0, .22), .0105, m('bamboo'), segs=12); [ring(f'{name}_wrap{k}', .0112, .0024, m('rope'), loc=(x, y, z + .03 + k * .0046), seg=16, seg2=5) for k in range(10)]
L.wagasa_at = wagasa_at
