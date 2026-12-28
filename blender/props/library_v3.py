"""Second half of the December 2026 rebuild: painted things (folding screen, scrolls, fan, cloth), woven baskets, food, shells, shoes
and temple instruments. Pictures come from props/paintings (made by make_paintings.py)."""
import math, os, random
import bpy
from mathutils import Vector, noise
from inklib import ink, poly, sphere, puff_mat, Capture
from inklib import seg as rod
import library as L
from library import m, prop, lathe, ring, prism, tube, bx, cy, pivot
from library_v2 import blob, arc, cut_line, green, tuft, lotus, mossy, stone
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

# ------------------------------------------------------------------ lanterns, banners, arms, cloth, jars
def _side(name, prof, pic, turns=1.0, a0=0.0, seg=60, loc=(0, 0, 0), u=1.0):
    """A lathed wall wearing a painting right round; a0: where the painting starts, z runs with the picture's height."""
    z0, z1 = prof[0][1], prof[-1][1]; vs, uv = [], []
    for i in range(seg + 1):
        a = 6.28318 * i / seg + a0
        for r, z in prof: vs.append((loc[0] + math.cos(a) * r, loc[1] + math.sin(a) * r, loc[2] + z)); uv.append((u * i / seg, (z - z0) / (z1 - z0)))
    n = len(prof); return painted(name, vs, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)], uv, pic, True)
@prop('household', 'chochin: folding paper lantern, ribs, black caps, festival writing and a red comma crest')
def chochin():
    R, H, z0 = .15, .42, .11; pr = []
    for k in range(20): t = k / 19; r = R * (1 - abs(2 * t - 1) ** 2.7 * .55); pr += [(r + .0035, z0 + H * t)] + ([(r - .0015, z0 + H * (t + .5 / 19))] if k < 19 else [])
    _side('ch', pr, 'chochin', a0=-1.5708 - 1.5708 - .55); [lathe(f'ch_cap{q}', [(.030, 0), (.078, 0), (.080, .004), (.080, .030), (.074, .034), (.030, .034)], m('lacquer'), loc=(0, 0, z), seg=36) for q, z in enumerate((z0 - .032, z0 + H - .002))]; [ring(f'ch_g{q}', .0795, .0024, m('gold'), loc=(0, 0, z), seg=40, seg2=6) for q, z in enumerate((z0 - .008, z0 + H + .012))]
    tube('ch_bail', [(-.076, 0, z0 + H + .02), (-.076, 0, z0 + H + .075), (-.04, 0, z0 + H + .105), (0, 0, z0 + H + .112), (.04, 0, z0 + H + .105), (.076, 0, z0 + H + .075), (.076, 0, z0 + H + .02)], .0035, m('iron'), seg=8); ring('ch_hook', .016, .0034, m('iron'), loc=(0, 0, z0 + H + .128), rot=(math.pi / 2, 0, 0), seg=20, seg2=6)
    rod('ch_tc', (0, 0, z0 - .03), (0, 0, z0 - .055), .0028, m('red'), segs=6); lathe('ch_tk', [(0, .055), (.009, .052), (.010, .040), (.006, .036), (.013, .0), (0, .0)], m('red'), loc=(0, 0, 0), seg=18)
@prop('weapons', 'nobori: tall war banner on its bent pole, three comma crests')
def war_banner():
    rod('nb_pole', (0, 0, 0), (0, 0, 3.66), .021, m('bamboo'), segs=14); [ring(f'nb_nd{k}', .0215, .003, m('bamboo'), loc=(0, 0, .35 + k * .48), seg=18, seg2=5) for k in range(7)]; rod('nb_arm', (-.02, 0, 3.58), (.60, 0, 3.60), .012, m('lacquer'), segs=10)
    wv = lambda u, v: .055 * math.sin(v * 5.2 + u * 2.2) * u ** .8 * (1.15 - v) + .012 * math.sin(v * 17 + u * 5) * u; f = lambda u, v: (.035 + .54 * u - .02 * math.sin(v * 6) * (1 - v) * u, wv(u, v), 1.02 + 2.54 * v)
    sheet('nb_cloth', f, 14, 60, 'banner')
    for k in range(9): z = 1.10 + k * .302; ring(f'nb_l{k}', .027, .0042, m('indigo_dark'), loc=(.004, 0, z), seg=16, seg2=5, sx=1.25)
    [ring(f'nb_t{k}', .017, .0035, m('indigo_dark'), loc=(.10 + k * .15, 0, 3.585), rot=(0, math.pi / 2, 0), seg=14, seg2=5) for k in range(4)]; lathe('nb_fin', [(0, 3.66), (.024, 3.66), (.026, 3.675), (.014, 3.69), (.030, 3.72), (.022, 3.755), (0, 3.79)], m('gold'), seg=20)
@prop('weapons', 'jindaiko: big war drum on a wooden stand, comma crest on the skin, two beaters')
def war_drum():
    R, L_, z = .38, .56, .80; prof = [(R * (1 + .125 * math.cos(t * math.pi / 2) ** .9), t * L_ / 2) for t in [-1 + i / 8 for i in range(17)]]; lathe('wd', prof, m('lacquer_red'), loc=(0, 0, z), rot=(math.pi / 2, 0, 0), seg=44)
    for s in (-1, 1):
        n = 48; o = painted(f'wd_skin{s}', [(math.cos(6.28318 * i / n) * (R + .006) * (1 if s < 0 else -1), s * (L_ / 2 + .004), z + math.sin(6.28318 * i / n) * (R + .006)) for i in range(n)], [tuple(range(n))], [(.5 + .5 * math.cos(6.28318 * i / n), .5 + .5 * math.sin(6.28318 * i / n)) for i in range(n)], 'drumskin'); lathe(f'wd_rim{s}', [(R + .006, -.004), (R + .010, 0), (R + .016, .034), (R + .010, .036)], m('paper_old'), loc=(0, s * (L_ / 2 + .001), z), rot=(s * math.pi / 2, 0, 0), seg=44)
        for row in range(2):
            for k in range(36): a = 6.28318 * (k + .5 * row) / 36; o = sphere(f'wd_tk{s}{row}{k}', (math.cos(a) * (R + .017 + row * .006), s * (L_ / 2 - .012 - row * .020), z + math.sin(a) * (R + .017 + row * .006)), .0085, m('iron'), sub=2)
        ring(f'wd_h{s}', .055, .009, m('iron'), loc=(s * (R * 1.125 + .012), 0, z - .02), rot=(0, math.pi / 2, 0), seg=26, seg2=8); lathe(f'wd_hb{s}', [(0, 0), (.030, 0), (.026, .010), (.012, .016), (0, .018)], m('gold'), loc=(s * R * 1.12, 0, z + .035), rot=(0, s * math.pi / 2, 0), seg=18)
        [rod(f'wd_l{s}{q}', (s * .46, q * .27, 0), (s * .27, q * .16, .60), .034, m('wood_dark'), segs=12) for q in (-1, 1)]; bx(f'wd_c{s}', (s * .30, 0, .495), (.07, .50, .07), m('wood_dark')); bx(f'wd_b{s}', (s * .42, 0, .16), (.05, .50, .05), m('wood_dark'))
    for q in (-1, 1): bx(f'wd_x{q}', (0, q * .19, .30), (.72, .045, .06), m('wood_dark'))
    for k in range(2): lathe(f'wd_ba{k}', [(0, 0), (.013, .002), (.016, .10), (.018, .34), (.015, .375), (0, .38)], m('cypress'), loc=(-.10 + k * .10, -.62, .019), rot=(0, math.pi / 2, .35 + k * .12), seg=14)
@prop('money', 'daifukucho: the thick account ledger every shop hung by the counter, string-bound')
def ledger():
    W, D, H = .175, .27, .066; vs = [];
    for k in range(26): z = .004 + k * .0024; e = .0016 * math.sin(k * 1.9) + .0012 * math.sin(k * 5.1); bx(f'lg_p{k}', (e, e * .7, z), (W - .006, D - .008, .0021), m('paper_old' if k % 4 else 'paper'), bevel=0)
    for q, z in ((0, .0015), (1, H + .001)): sheet(f'lg_c{q}', lambda u, v, z=z, q=q: ((u - .5) * W, (v - .5) * D, z + (.006 * max(0, u - .75) / .25 if q else 0)), 8, 1, 'ledger', (.5, .02, .5, .02)).data.materials[0] = m('indigo_dark'); bx(f'lg_k{q}', (-W * .1, 0, z - .0004 + q * 0), (W * .78, D, .0028), m('indigo_dark'))
    z = H + .0036; x0, x1 = -.030, .038; painted('lg_lab', [(x0, -.085, z), (x1, -.085, z), (x1, .088, z), (x0, .088, z)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'ledger')
    for k in range(4): y = -.095 + k * .063; tube(f'lg_s{k}', [(-W / 2 - .003, y, .0), (-W / 2 - .003, y, H + .003), (-W / 2 + .022, y, H + .0036)], .0019, m('white'), seg=6)
    tube('lg_sl', [(-W / 2 + .022, -.095, H + .0036), (-W / 2 + .022, .094, H + .0036)], .0019, m('white'), seg=6); tube('lg_lp', [(-W / 2 + .022, .094, H + .004), (-W / 2 + .010, .15, H + .012), (-W / 2 - .010, .185, H + .002), (-W / 2 - .030, .150, H - .010), (-W / 2 - .003, .094, H + .002)], .0028, m('rope'), seg=7)
@prop('containers', 'mizugame: big glazed water jar, celadon glaze run down over brown, wooden lid and bamboo ladle')
def water_jar():
    p = [(0, 0), (.165, 0), (.172, .010), (.215, .08), (.250, .17), (.262, .26), (.255, .35), (.228, .43), (.192, .485), (.178, .505), (.190, .525), (.196, .540), (.188, .552), (.165, .545), (.160, .50), (0, .49)]; lathe('wj', p, m('glaze_brown'), seg=48)
    n = 120; P = [(.262, .26), (.2605, .30), (.255, .35), (.228, .43), (.192, .485), (.1795, .505)]; low = [.05 * abs(math.sin(i * .131)) ** 3 * 2.2 + .035 * abs(math.sin(i * .262 + 1)) ** 5 + .012 * math.sin(i * .5) for i in range(n)]; vs = []
    rad = lambda z: next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(p[1:], p[2:]) if a[1] <= z <= b[1])
    for i in range(n):
        for j in range(12): t = j / 11; zl = .33 - low[i]; z = zl + (.500 - zl) * t; r = rad(z) + .0035 * min(1, .35 + t * 4); a = 6.28318 * i / n; vs.append((math.cos(a) * r, math.sin(a) * r, z))
    poly('wj_g', vs, [(i * 12 + j, ((i + 1) % n) * 12 + j, ((i + 1) % n) * 12 + j + 1, i * 12 + j + 1) for i in range(n) for j in range(11)], m('celadon'), smooth=True)
    for s in (-1, 1): tube(f'wj_e{s}', [(s * .225, -.03, .435), (s * .262, -.018, .452), (s * .270, 0, .455), (s * .262, .018, .452), (s * .225, .03, .435)], .010, m('glaze_brown'), seg=8)
    for k in range(5): w = 2 * math.sqrt(max(0, .205 ** 2 - (.082 * (k - 2)) ** 2)); bx(f'wj_l{k}', (0, .080 * (k - 2), .562), (w, .078, .018), m('cypress'))
    bx('wj_kn', (0, 0, .582), (.035, .30, .022), m('cypress')); lathe('wj_lc', [(0, 0), (.036, 0), (.038, .004), (.038, .062), (.034, .062), (.033, .008), (0, .008)], m('bamboo'), loc=(.07, -.08, .572), seg=26); rod('wj_lh', (.095, -.105, .612), (.36, -.30, .628), .0065, m('bamboo'), segs=10)
@prop('containers', 'hyotan: dried-gourd water flask with a red cord and stopper, as travellers hung at the hip')
def gourd():
    P = [(0, .002), (.020, .0), (.052, .008), (.072, .030), (.078, .058), (.070, .088), (.050, .110), (.034, .122), (.031, .130), (.036, .142), (.043, .158), (.043, .176), (.034, .194), (.020, .206), (.013, .216), (.012, .228), (0, .228)]; Q = []
    for a, b in zip(P, P[1:]): Q += [a, ((a[0] + b[0]) / 2 + .0008, (a[1] + b[1]) / 2)]
    lathe('gd', Q + [P[-1]], ink('p3_gourd', (.86, .64, .34), shade=.42, wash=.16, hi=.6, tight=.93), seg=36); lathe('gd_c', [(0, .226), (.009, .226), (.0105, .244), (.012, .250), (0, .254)], m('wood_dark'), seg=16); [ring(f'gd_r{k}', .0335, .0034, m('red'), loc=(0, 0, .122 + k * .0062), seg=30, seg2=7) for k in range(3)]
    tube('gd_t', [(.030, -.018, .128), (.052, -.034, .120), (.062, -.046, .080), (.070, -.052, .030), (.085, -.062, .006), (.110, -.075, .004)], .0030, m('red'), seg=8); sphere('gd_k', (.060, -.043, .092), .0075, m('gold'), sub=2); [rod(f'gd_f{k}', (.108, -.074, .005), (.140, -.098 + k * .0052, .002), .0018, m('red'), segs=4) for k in range(8)]; tube('gd_t2', [(-.02, -.026, .128), (-.012, -.036, .160), (.0, -.028, .215), (.0, -.012, .240)], .0022, m('red'), seg=6)
@prop('weapons', 'tate: tall wooden field shield with a brace leg, a painted crest, arrows stuck in it')
def field_shield():
    r = random.Random(3)
    with Capture() as cp:
        for k in range(4): bx(f'td{k}', (-.2625 + k * .175, r.uniform(-.002, .002), .75 + r.uniform(-.008, .008)), (.171, .040, 1.50), m('wood_light'))
        for z in (.30, 1.20): bx(f'td_b{z}', (0, .038, z), (.70, .036, .075), m('wood')); [sphere(f'td_n{z}{k}{q}', (-.2625 + k * .175 + q * .045, -.0215, z), .0095, m('iron'), scale=(1, .5, 1), sub=2) for k in range(4) for q in (-1, 1)]
        n = 72; ln = ink('p3_mark', (.13, .12, .14), shade=0, wash=.3); y = -.0232; poly('noline_td_c', [(math.cos(6.28318 * i / n) * q, y, .88 + math.sin(6.28318 * i / n) * q) for q in (.185, .225) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ln); [poly(f'noline_td_s{k}', [(sx * w, y, .88 + zc + sz * .026) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], ln) for k, (zc, w) in enumerate(((-.085, .145), (0, .168), (.085, .145)))]
        for k, (x, z) in enumerate(((-.20, 1.16), (.13, 1.30), (.24, .62))): d = Vector((r.uniform(-.12, .12), -1, .22)).normalized(); _arrow(f'td_a{k}', Vector((x, -.015, z)), d, .62)
    o = pivot('td', cp.objs, (0, 0, 0), (-.16, 0, 0)); rod('td_leg', (0, .235, 1.10), (0, .78, 0), .024, m('wood'), segs=10)
def _arrow(name, tip, d, L_, vane=('feather', 'wood_dark', 'feather')):
    """An arrow whose point is at tip; the shaft runs back along d. Three hawk-feather vanes with barbs, red thread at both ends."""
    d = d.normalized(); a = d.orthogonal().normalized(); b = d.cross(a); e = tip + d * L_; rod(name + '_s', tuple(tip), tuple(e), .0042, m('bamboo'), segs=8); rod(name + '_nk', tuple(e - d * .004), tuple(e + d * .010), .0050, m('lacquer'), segs=8)
    for k in range(3):
        t = 2.0944 * k + .5; n = a * math.cos(t) + b * math.sin(t); s0, s1, h, M = L_ - .150, L_ - .022, .017, 16; vs = []
        for i in range(M + 1): u = i / M; hh = h * min(1, u * 5) ** .7 * (1 - .12 * (i % 4 == 3)) * (1 - .25 * max(0, u - .85) / .15); vs += [tuple(tip + d * (s0 + (s1 - s0) * u) + n * .0040), tuple(tip + d * (s0 + (s1 - s0) * u + .012 * (u < 1)) + n * (.004 + hh))]
        poly(f'{name}_v{k}', vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(M)], m(vane[k])); [rod(f'noline_{name}_b{k}{q}', tuple(tip + d * (s0 + (s1 - s0) * q) + n * .005), tuple(tip + d * (s0 + (s1 - s0) * q + .012) + n * .019), .0007 if q not in (.35, .65) else .0022, m('wood_dark'), segs=4) for q in (.2, .35, .5, .65, .8)]
    q = d.to_track_quat('Z', 'Y').to_euler(); [setattr(cy(f'{name}_t{k}', tuple(tip + d * (L_ + x)), .0052, .008, m('red'), seg=12), 'rotation_euler', q) for k, x in enumerate((-.158, -.016))]
@prop('weapons', 'single arrow (ya): bamboo shaft, three hawk-feather fletchings, iron arrowhead')
def arrow():
    _arrow('ar', Vector((.42, 0, .022)), Vector((-1, 0, 0)), .86); o = lathe('ar_h', [(0, -.012), (.0055, -.010), (.0060, 0), (.0040, .012), (.0125, .026), (.0085, .050), (0, .082)], m('steel'), loc=(.42, 0, .022), rot=(0, math.pi / 2, 0), seg=8, sx=.42); [ring(f'ar_b{k}', .0046, .0010, m('ink'), loc=(.16 - k * .02, 0, .022), rot=(0, math.pi / 2, 0), seg=14, seg2=4) for k in range(3)]
@prop('weapons', 'yazutsu: lacquered quiver with a bundle of feathered arrows and its indigo cord')
def quiver():
    lathe('qv', [(0, 0), (.040, 0), (.052, .008), (.054, .05), (.056, .56), (.066, .60), (.068, .625), (.060, .625), (.050, .57), (0, .55)], m('lacquer'), seg=34, sy=.72); [ring(f'qv_b{z}', r, .0036, m('gold'), loc=(0, 0, z), seg=36, seg2=6, sy=.72) for z, r in ((.030, .0545), (.130, .0552), (.470, .0562), (.602, .067))]
    n = 40; poly('noline_qv_m', [(.026 * math.cos(6.28318 * i / n) * q, -.0412 + .002 * (math.cos(6.28318 * i / n) * q) ** 2 * 2, .30 + .026 * math.sin(6.28318 * i / n) * q) for q in (.80, 1) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m('gold')); [sphere(f'noline_qv_d{k}', (.0105 * math.cos(a), -.0412, .30 + .0105 * math.sin(a)), .0075, m('gold'), scale=(1, .2, 1), sub=2) for k, a in enumerate((1.57, 3.67, 5.76))]
    r = random.Random(8)
    for k in range(9): x, y = ((k % 3) - 1) * .026 + r.gauss(0, .003), ((k // 3) - 1) * .019 + r.gauss(0, .002); d = Vector((x * .55 + r.gauss(0, .008), y * .55 + r.gauss(0, .008), .50)); _arrow(f'qv_a{k}', Vector((x, y, .42)), d, .56 + r.uniform(-.015, .015), ('feather', 'feather', 'wood_dark') if k % 3 else ('wood_dark',) * 3)
    for s in (0, 1): tube(f'qv_c{s}', [(.050, .012 * s, .53), (.092, .030, .47 - .02 * s), (.115, .035, .34), (.098, .025, .21 + .02 * s), (.052, .010 * s, .14)], .0050, m('indigo'), seg=8)
    tube('qv_tl', [(.054, -.02, .53), (.066, -.046, .46), (.060, -.052, .38)], .0042, m('indigo'), seg=8); [rod(f'qv_tf{k}', (.060, -.052, .385), (.046 + k * .0050, -.058, .325), .0020, m('indigo'), segs=4) for k in range(7)]
@prop('weapons', 'yumi: tall asymmetric bamboo longbow, rattan-bound, strung, with its leather grip')
def bow():
    H, g = 2.21, .76; pts = []
    for i in range(61): z = H * i / 60; t = (z - g) / (H - g) if z > g else (g - z) / g; pts.append((-.150 * (1 - t ** 2.2) + .035 * max(0, t - .86) / .14 * (1 if t > .86 else 0) + .02 * math.sin(math.pi * t) * -1, 0, z))
    V = [Vector(p) for p in pts]; vs, fs = [], []
    for i, p in enumerate(V):
        d = (V[min(60, i + 1)] - V[max(0, i - 1)]).normalized(); n = Vector((d.z, 0, -d.x)); t = abs(i / 60 - .35) / .65; w, h = .0135 * (1 - .35 * t), .0105 * (1 - .30 * t)
        vs += [tuple(p + n * h * sx + Vector((0, w * sy, 0))) for sx, sy in ((-1, -.7), (-.6, -1), (.6, -1), (1, -.7), (1, .7), (.6, 1), (-.6, 1), (-1, .7))]
    poly('bw', vs, [(8 * i + j, 8 * i + (j + 1) % 8, 8 * i + 8 + (j + 1) % 8, 8 * i + 8 + j) for i in range(60) for j in range(8)] + [tuple(range(8))[::-1], tuple(range(480, 488))], m('lacquer'), smooth=True)
    def band(i0, k, mt, r=.0142):
        for q in range(k): u = i0 + q * .16; a = V[int(u)].lerp(V[int(u) + 1], u - int(u)); d = (V[int(u) + 1] - V[int(u)]).normalized(); o = ring(f'bw_r{i0}{q}', r, .0021, m(mt), seg=16, seg2=5, sx=.86); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = a
    for i0 in (3, 7, 11, 15, 26, 30, 34, 38, 42, 46, 50, 54, 57): band(i0, 6 if i0 % 2 else 4, 'rope' if i0 % 3 else 'red')
    band(18.2, 24, 'brown_cloth', .0165); s0, s1 = V[1] + Vector((.012, 0, 0)), V[59] + Vector((.012, 0, 0)); tube('bw_st', [tuple(s0), tuple(s0.lerp(s1, .5) + Vector((.006, 0, 0))), tuple(s1)], .0019, m('white'), seg=6); tube('bw_nk', [tuple(s0.lerp(s1, .31)), tuple(s0.lerp(s1, .37))], .0032, m('straw'), seg=6)
@prop('household', 'zabuton: three floor cushions with stitched corners and tassels')
def cushions():
    r = random.Random(4)
    for k, c in enumerate(('indigo', 'purple', 'brown_cloth')):
        S, T, z0, rz = .285, .044, .046 + k * .078, (.06, -.05, .11)[k]; N = 28; cr, sr = math.cos(rz), math.sin(rz)
        def f(u, v, s): x, y = 2 * u - 1, 2 * v - 1; pin = 1 - .055 * (1 - x * x) * abs(y) ** 3 - 0; pin2 = 1 - .055 * (1 - y * y) * abs(x) ** 3; h = T * ((1 - abs(x) ** 4.5) * (1 - abs(y) ** 4.5)) ** .30 * (1 - .55 * math.exp(-(x * x + y * y) / .018)); X, Y = x * S * pin2, y * S * pin; return (X * cr - Y * sr, X * sr + Y * cr, z0 + s * h)
        for s in (-1, 1): poly(f'zb{k}{s}', [f(i / N, j / N, s) for i in range(N + 1) for j in range(N + 1)], [(i * (N + 1) + j, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1, i * (N + 1) + j + 1)[::s] for i in range(N) for j in range(N)], m(c), smooth=True)
        E = [f(t, 0, 1) for t in [i / 16 for i in range(17)]] + [f(1, t, 1) for t in [i / 16 for i in range(1, 17)]] + [f(1 - t, 1, 1) for t in [i / 16 for i in range(1, 17)]] + [f(0, 1 - t, 1) for t in [i / 16 for i in range(1, 17)]]; tube(f'zb_p{k}', E, .0042, m(c), seg=6)
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = Vector(f(u, v, 1)); d = Vector((p.x, p.y, 0)).normalized(); [rod(f'zb_t{k}{u}{v}{q}', tuple(p - d * .006), tuple(p + d * .036 + Vector((r.gauss(0, .007), r.gauss(0, .007), -.012 + r.gauss(0, .004)))), .0022, m('white'), segs=4) for q in range(8)]
        c0 = Vector(f(.5, .5, 1)); [rod(f'zb_c{k}{q}', tuple(c0), tuple(c0 + Vector((.018 * math.cos(q * 1.57 + .5), .018 * math.sin(q * 1.57 + .5), .006))), .0024, m('white'), segs=4) for q in range(4)]
@prop('household', 'futon rolled up in hemp-leaf cloth and tied, with a buckwheat pillow')
def futon():
    n, turns, w = 150, 3.2, .50; vs, uv = [], []
    for i in range(n + 1):
        t = i / n; a = 6.28318 * turns * t; q = .045 + .125 * t
        for x in (-w, w): vs.append((x, math.sin(a) * q, .172 - math.cos(a) * q)); uv.append((x * 1.1, a * q * .55))
    o = painted('ft', vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], uv, 'asanoha', True)
    for s in (-1, 1):                  # quilt edge: the white padding winds between the cloth
        for nm, off, mt, rr in (('w', -.019, 'white', .017),): tube(f'ft_{nm}{s}', [(s * (w - .012), math.sin(6.28318 * turns * t) * (.045 + .125 * t + off), .172 - math.cos(6.28318 * turns * t) * (.045 + .125 * t + off)) for t in [i / 90 for i in range(8, 91)]], rr, m(mt), seg=8)
    for x in (-.26, .26): [ring(f'ft_t{x}{q}', .1725, .0062, m('rope'), loc=(x + q * .012, 0, .172), rot=(0, math.pi / 2, 0), seg=44, seg2=6) for q in range(2)]; tube(f'ft_b{x}', [(x, -.09, .322), (x + .05, -.13, .325), (x + .055, -.15, .300), (x, -.10, .322), (x - .045, -.14, .322), (x - .05, -.16, .298), (x, -.09, .322)], .005, m('rope'), seg=7)
    lathe('ft_pl', [(0, -.17), (.030, -.168), (.052, -.150), (.056, 0), (.052, .150), (.030, .168), (0, .17)], m('brown_cloth'), loc=(.06, -.33, .056), rot=(0, math.pi / 2, .12), seg=28); [ring(f'ft_pt{s}', .034, .0045, m('white'), loc=(.06 + s * .158 * math.cos(.12), -.33 + s * .158 * math.sin(.12), .056), rot=(0, math.pi / 2, .12), seg=22, seg2=6) for s in (-1, 1)]

# ------------------------------------------------------------------ things that dress the streets
def pic_quad(name, c, w, h, pic, rz=0.0, tilt=0.0, uv=(0, 0, 1, 1)):
    """A flat painting w by h, centred on c, facing -y, turned by rz about z and leaning by tilt."""
    from mathutils import Euler
    R = Euler((tilt, 0, rz)).to_matrix(); c = Vector(c); return painted(name, [tuple(c + R @ Vector((sx * w / 2, 0, sz * h / 2))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])], pic)
def cloth_on(name, x0, x1, z0, z1, mat, y=0.0, folds=5, deep=.022, pic=None, uv=(0, 0, 1, 1), seed=0):
    f = lambda u, v: (x0 + (x1 - x0) * u + .012 * math.sin(v * 7 + seed) * (1 - v), y + (deep * math.sin(u * folds * 6.28318 + seed + .6 * math.sin(v * 3)) + .03 * math.sin(v * 2.4 + seed)) * (1 - v) ** .6, z0 + (z1 - z0) * v + .012 * math.sin(u * 9 + seed) * (1 - v))
    if pic: return sheet(name, f, 40, 14, pic, uv)
    o = poly(name, [f(i / 40, j / 14) for i in range(41) for j in range(15)], [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(40) for j in range(14)], m(mat) if isinstance(mat, str) else mat, smooth=True); return o
@prop('dressing', "laundry on a bamboo pole: a hemp-leaf yukata with its sleeves threaded on the pole, towels, a red child's coat")
def laundry_pole():
    for s in (-1, 1): rod(f'lp_p{s}', (s * 1.45, 0, 0), (s * 1.43, 0, 1.98), .032, m('wood'), segs=12); [rod(f'lp_f{s}{q}', (s * 1.43, 0, 1.86), (s * 1.43 + q * .09, 0, 1.98), .016, m('wood'), segs=8) for q in (-1, 1)]
    rod('lp_pole', (-1.62, 0, 1.90), (1.62, 0, 1.90), .020, m('bamboo'), segs=14); [ring(f'lp_n{k}', .0205, .003, m('bamboo'), loc=(-1.4 + k * .4, 0, 1.90), rot=(0, math.pi / 2, 0), seg=18, seg2=5) for k in range(8)]
    for s in (-1, 1): cloth_on(f'lp_sl{s}', -.62 + s * .66 - .24, -.62 + s * .66 + .24, 1.38, 1.925, None, s * .002, 2, .02, 'asanoha', (0, 0, .7, .75), s)
    cloth_on('lp_k', -1.04, -.20, .52, 1.93, None, -.012, 4, .035, 'asanoha', (0, 0, 1.25, 2.0), 1); poly('lp_kc', [(-.72, -.030, 1.93), (-.62, -.034, 1.66), (-.52, -.030, 1.93), (-.545, -.032, 1.93), (-.62, -.036, 1.72), (-.695, -.032, 1.93)], [(0, 1, 4, 5), (1, 2, 3, 4)], m('indigo_dark'))
    for k, (x, w, c) in enumerate(((.30, .20, 'white'), (.56, .20, 'indigo'))): cloth_on(f'lp_t{k}', x, x + w, 1.30, 1.925, c, 0, 1.5, .014, seed=k * 2)
    cloth_on('lp_r', .92, 1.28, 1.28, 1.925, 'red', -.004, 2, .02, seed=4); [cloth_on(f'lp_rs{s}', 1.10 + s * .27 - .10, 1.10 + s * .27 + .10, 1.62, 1.925, 'red', 0, 1, .012, seed=5 + s) for s in (-1, 1)]; cloth_on('lp_rb', .92, 1.28, 1.28, 1.36, 'white', -.010, 2, .02, seed=4)
@prop('shrine', 'saisen-bako: slatted offering box before a shrine, coins on it, bell and striped bell rope above')
def offering_box():
    W, D, H = 1.05, .56, .62
    for s in (-1, 1): bx(f'ob_f{s}', (0, s * (D / 2 - .015), .33), (W, .030, H - .10), m('wood')); bx(f'ob_s{s}', (s * (W / 2 - .015), 0, .33), (.030, D, H - .10), m('wood')); [bx(f'ob_c{s}{q}', (s * (W / 2 - .02), q * (D / 2 - .02), .32), (.06, .06, .64), m('wood_dark')) for q in (-1, 1)]; bx(f'ob_t{s}', (0, s * (D / 2 - .01), .625), (W + .03, .05, .05), m('wood_dark')); bx(f'ob_b{s}', (0, s * (D / 2 - .01), .05), (W + .03, .05, .07), m('wood_dark')); bx(f'ob_u{s}', (s * (W / 2 - .01), 0, .625), (.05, D, .05), m('wood_dark'))
    [prism(f'ob_sl{k}', [(-.018, 0), (.018, 0), (.004, .034), (-.004, .034)], W - .06, m('wood_light'), loc=(0, -.21 + k * .06, .600), rot=(0, 0, math.pi / 2), plane='xz') for k in range(8)]; pic_quad('ob_w', (0, -D / 2 - .0012, .335), .72, .42, 'saisen')
    r = random.Random(6); [L.mon(f'ob_m{k}', (r.uniform(-.42, .42), -.21 + r.randrange(8) * .06 + .03, .626), (r.uniform(-.5, .5), r.uniform(-.3, .3), k)) for k in range(7)]
    Q = [(.012 * math.sin(t * 5), .52 - .05 * t * t, 2.62 - 1.72 * t) for t in [i / 30 for i in range(31)]]; n = 420
    for k, c in enumerate(('red', 'white', 'purple')): tube(f'ob_r{k}', [(Q[min(29, int(t * 30))][0] + .026 * math.cos(t * 60 + k * 2.094), Q[min(29, int(t * 30))][1] + .026 * math.sin(t * 60 + k * 2.094), 2.62 - 1.72 * t) for t in [i / n for i in range(n + 1)]], .0245, m(c), seg=8)
    lathe('ob_kn', [(0, .0), (.05, .004), (.056, .03), (.05, .055), (0, .06)], m('wood_light'), loc=(0, .47, .86), seg=22); [rod(f'ob_ts{k}', (.030 * math.cos(k * .7), .47 + .030 * math.sin(k * .7), .87), (.052 * math.cos(k * .7), .47 + .052 * math.sin(k * .7), .70), .012, m(('red', 'white', 'purple')[k % 3]), segs=7, r2=.009) for k in range(9)]
    b = blob('ob_bell', [((0, .52, 2.70), .12, (1, 1, .92))], m('gold'), .016); ring('ob_be', .122, .010, m('gold'), loc=(0, .52, 2.70), seg=40, seg2=8); tube('ob_bs', [(-.085, .435, 2.645), (0, .400, 2.625), (.085, .435, 2.645)], .009, m('ink'), seg=8); rod('ob_bh', (0, .52, 2.80), (0, .52, 2.90), .012, m('iron'), segs=8); bx('ob_beam', (0, .52, 2.96), (1.5, .14, .15), m('wood_dark')); [prism(f'ob_be{s}', [(0, 0), (.06, 0), (.05, .05), (.06, .10), (0, .15)], .14, m('wood_dark'), loc=(s * .75, .52, 2.885), rot=(0, 0, 0 if s > 0 else math.pi), plane='xz') for s in (-1, 1)]
@prop('food', 'dried persimmons (hoshigaki) hanging on straw cords from a bamboo rail, and fresh ones in a basket')
def persimmons():
    r = random.Random(3); [rod(f'ps_l{s}{q}', (s * .52, q * .16, 0), (s * .50, 0, 1.46), .016, m('bamboo'), segs=10) for s in (-1, 1) for q in (-1, 1)]; rod('ps_bar', (-.60, 0, 1.44), (.60, 0, 1.44), .014, m('bamboo'), segs=12); hm = ink('p3_hoshi', (.80, .38, .15), shade=.45, wash=.25, hi=.35, tight=.92)
    for c in range(6):
        x = -.42 + c * .168; sw = r.uniform(-.01, .01); n = 7; _braid(f'ps_c{c}', [(x, 0, 1.45), (x + sw * .5, 0, .95), (x + sw, 0, .52)], .0045, 'straw', 26)
        for k in range(n): z = 1.36 - k * .118; s = 1 if k % 2 else -1; blob(f'ps_d{c}{k}', [((x + sw * k / n + s * .010, r.uniform(-.006, .006), z - .012), .031, (1, 1, 1.12)), ((x + sw * k / n + s * .008, 0, z - .038), .020, (1, 1, 1.2))], hm, .010); o = lathe(f'ps_k{c}{k}', [(0, 0), (.019, -.004), (.021, -.002), (.004, .007), (0, .012)], m('leaf'), loc=(x + sw * k / n + s * .010, 0, z + .020), seg=8)
    woven('ps_b', [(.125, .008), (.165, .030), (.190, .095)], 24, loc=(0, -.40, 0), wall=[(0, .010), (.120, .010), (.160, .032), (.184, .090)]); [kaki(f'ps_f{k}', (math.cos(k * 1.047) * .100 * (k < 6), -.40 + math.sin(k * 1.047) * .100 * (k < 6), .034 if k < 6 else .078), k, 1.25) for k in range(8) if k != 7]
@prop('dressing', 'kanban: a standing signboard under a little shingled roof, "rest house, tea"')
def sign_stand():
    bx('ss_b', (0, 0, .90), (.44, .045, 1.36), m('wood_light')); pic_quad('ss_p', (0, -.0236, .90), .40, 1.32, 'sign'); pic_quad('ss_q', (0, .0236, .90), .40, 1.32, 'sign', math.pi)
    for s in (-1, 1): bx(f'ss_s{s}', (s * .245, 0, .86), (.05, .07, 1.62), m('wood_dark')); bx(f'ss_f{s}', (s * .245, 0, .05), (.09, .56, .09), m('wood_dark')); [prism(f'ss_a{s}{q}', [(0, 0), (.17, 0), (0, .30)], .035, m('wood_dark'), loc=(s * .245, q * .033, .09), rot=(0, 0, q * math.pi / 2), plane='xz') for q in (-1, 1)]
    for s in (-1, 1): [bx(f'ss_r{s}{k}', (0, s * (.050 + k * .055), 1.735 - k * .030), (.72, .075, .016), m('wood_dark'), rot=(-s * .42, 0, 0)) for k in range(3)]
    bx('ss_ri', (0, 0, 1.762), (.76, .05, .035), m('wood_dark')); bx('ss_lo', (0, 0, .20), (.49, .05, .05), m('wood_dark'))
@prop('shrine', 'butsudan: household Buddhist altar, doors open on a gilded inside with a seated Buddha, candles, flowers and incense')
def house_altar():
    W, D, z0, H = .64, .44, .34, .92; lac, g = m('lacquer'), m('gold')
    bx('bd_low', (0, 0, .17), (W, D, .34), lac); [bx(f'bd_dr{k}', ((k - .5) * .30, -D / 2 - .004, .17), (.285, .012, .25), lac) for k in range(2)]; [ring(f'bd_h{k}', .018, .003, g, loc=((k - .5) * .30, -D / 2 - .014, .18), rot=(math.pi / 2, 0, 0), seg=18, seg2=6) for k in range(2)]; bx('bd_back', (0, D / 2 - .01, z0 + H / 2), (W, .02, H), m('lacquer_gold')); [bx(f'bd_w{s}', (s * (W / 2 - .012), 0, z0 + H / 2), (.024, D, H), lac) for s in (-1, 1)]; [bx(f'bd_wg{s}', (s * (W / 2 - .026), 0, z0 + H / 2), (.004, D - .02, H - .02), m('lacquer_gold')) for s in (-1, 1)]; bx('bd_top', (0, 0, z0 + H + .02), (W + .08, D + .06, .04), lac); bx('bd_top2', (0, 0, z0 + H + .055), (W + .02, D, .03), lac); bx('bd_fl', (0, 0, z0 + .01), (W, D, .02), lac)
    for s in (-1, 1): [bx(f'bd_d{s}{q}', (s * (W / 2 + .075 + q * .135), -D / 2 - .035 - .055 * (q == 0) - .02 * q, z0 + H / 2), (.145, .016, H - .02), lac if q else lac, rot=(0, 0, s * (.62 if q == 0 else -.32))) for q in (0, 1)]; [bx(f'bd_dg{s}{q}', (s * (W / 2 + .072 + q * .135), -D / 2 - .046 - .055 * (q == 0) - .02 * q, z0 + H / 2), (.118, .004, H - .09), m('lacquer_gold'), rot=(0, 0, s * (.62 if q == 0 else -.32))) for q in (0, 1)]
    for k in range(3): bx(f'bd_st{k}', (0, .04 + k * .055 - .06, z0 + .06 + k * .09), (W - .08, .20 - k * .02, .025), lac); bx(f'bd_sg{k}', (0, .04 + k * .055 - .06 - .10 + k * .01, z0 + .06 + k * .09), (W - .08, .004, .012), g)
    c = z0 + .29; lotus('bd_lo', c, .078, g, 12); blob('bd_bu', [((0, .070 - .07, c + .055), .062, (1.5, .95, .55)), ((0, 0, c + .115), .046, (1.05, .8, 1.35)), ((-.040, 0, c + .125), .020, (.9, .9, 1.6), (0, .35, 0)), ((.040, 0, c + .125), .020, (.9, .9, 1.6), (0, -.35, 0)), ((0, -.035, c + .080), .022, (1.6, .8, .6)), ((0, -.002, c + .200), .029, (.92, 1, 1.12)), ((0, .002, c + .234), .014, (1, 1, .9))], g, .007); ring('bd_ha', .070, .006, g, loc=(0, .045, c + .205), rot=(math.pi / 2, 0, 0), seg=36, seg2=7); [rod(f'bd_hr{k}', (.075 * math.cos(k * .524), .045, c + .205 + .075 * math.sin(k * .524)), (.100 * math.cos(k * .524), .045, c + .205 + .100 * math.sin(k * .524)), .0032, g, segs=5, r2=.001) for k in range(12)]
    for s in (-1, 1):
        x = s * .17; lathe(f'bd_ck{s}', [(0, 0), (.028, 0), (.026, .010), (.008, .018), (.007, .060), (.020, .070), (.021, .076), (0, .074)], g, loc=(x, -.10, z0 + .075), seg=22); cy(f'bd_ca{s}', (x, -.10, z0 + .185), .010, .075, m('white'), seg=14); sphere(f'bd_fm{s}', (x, -.10, z0 + .240), .0085, m('flame'), scale=(1, 1, 2.0), sub=2); lathe(f'bd_va{s}', [(0, 0), (.020, 0), (.024, .03), (.012, .055), (.018, .070), (.015, .070), (0, .05)], g, loc=(s * .245, -.09, z0 + .075), seg=20); r = random.Random(7 + s); [rod(f'bd_fs{s}{k}', (s * .245, -.09, z0 + .13), (s * .245 + r.uniform(-.035, .035), -.09 + r.uniform(-.03, .02), z0 + .22 + r.uniform(0, .06)), .0018, m('leaf'), segs=4) for k in range(6)]; dabs(f'noline_bd_fb{s}', [(Vector((s * .245 + r.gauss(0, .022), -.09 + r.gauss(0, .016), z0 + .245 + r.gauss(0, .025))), Vector((r.gauss(0, 1), -1, .6)).normalized()) for _ in range(70)], leaf_mat('p2_white', (.97, .95, .90), vary=.05) if s < 0 else leaf_mat('p2_yellow', (.97, .82, .32), vary=.08), 'leaf', .020, .012, 5)
    lathe('bd_ko', [(0, 0), (.030, 0), (.040, .020), (.036, .042), (.040, .048), (.034, .048), (0, .036)], g, loc=(0, -.115, z0 + .075), seg=26); [rod(f'bd_in{k}', ((k - 1) * .008, -.115, z0 + .11), ((k - 1) * .010, -.115, z0 + .185), .0016, m('green_cloth'), segs=5) for k in range(3)]
@prop('dressing', 'wooden water trough at a well or shrine: bamboo spout running, ladles laid across')
def water_trough():
    W, D, z0, h = 1.30, .52, .42, .30
    for s in (-1, 1): bx(f'wt_l{s}', (0, s * (D / 2 - .02), z0 + h / 2), (W + .08, .04, h), m('cypress')); bx(f'wt_e{s}', (s * (W / 2 - .03), 0, z0 + h / 2 - .01), (.04, D - .06, h - .02), m('cypress')); bx(f'wt_f{s}', (s * .46, 0, z0 - .03), (.09, D + .12, .07), m('wood')); [bx(f'wt_g{s}{q}', (s * .46, q * .22, (z0 - .06) / 2), (.075, .075, z0 - .06), m('wood')) for q in (-1, 1)]
    bx('wt_b', (0, 0, z0 + .02), (W, D - .06, .04), m('cypress')); n = 36; poly('wt_w', [(-(W - .10) / 2 + (W - .10) * i / n, -(D - .08) / 2 + (D - .08) * j / 14, z0 + h - .055 + .003 * math.sin(math.hypot((i / n - .80) * W, (j / 14 - .5) * D) * 60) * math.exp(-math.hypot((i / n - .80) * W, (j / 14 - .5) * D) * 3)) for i in range(n + 1) for j in range(15)], [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(n) for j in range(14)], m('water'), smooth=True); [ring(f'noline_wt_r{k}', .05 + k * .045, .0025, m('white'), loc=(.39, 0, z0 + h - .050), seg=36, seg2=4) for k in range(3)]
    for k in range(3): x = -.45 + k * .24; rod(f'wt_h{k}', (x, .20, z0 + h + .035), (x + .03, -.42, z0 + h + .005), .0065, m('bamboo'), segs=10); lathe(f'wt_c{k}', [(0, 0), (.036, 0), (.038, .004), (.038, .062), (.034, .062), (.033, .008), (0, .008)], m('bamboo'), loc=(x - .001, .225, z0 + h + .002), seg=26)
    rod('wt_p', (.86, 0, 0), (.86, 0, 1.18), .038, m('wood'), segs=12); rod('wt_s', (.98, 0, 1.12), (.42, 0, 1.00), .032, m('bamboo_green'), segs=16); [ring(f'wt_n{k}', .0335, .004, m('bamboo_green'), loc=(.90 - k * .22, 0, 1.103 - k * .047), rot=(0, math.pi / 2 - .21, 0), seg=22, seg2=6) for k in range(3)]; _braid('wt_t', [(.86 + .05 * math.cos(a), .05 * math.sin(a), 1.09) for a in [i * .4 for i in range(17)]], .010, 'rope', 12); tube('noline_wt_f', [(.41, 0, .998), (.385, 0, .97), (.375, 0, .86), (.372, 0, z0 + h - .05)], .013, m('water'), seg=8, r1=.009)
@prop('shrine', 'ema rack: votive plaques with a galloping horse and a wish, hung in rows under a shingled roof')
def ema_rack():
    for s in (-1, 1): bx(f'er_p{s}', (s * .86, 0, .92), (.08, .08, 1.84), m('wood')); bx(f'er_f{s}', (s * .86, 0, .04), (.12, .46, .08), m('wood')); [bx(f'er_r{s}{k}', (0, s * (.06 + k * .095), 1.955 - k * .048), (2.10, .115, .018), m('wood_dark'), rot=(-s * .46, 0, 0)) for k in range(4)]
    bx('er_ri', (0, 0, 1.985), (2.16, .06, .045), m('wood_dark')); [bx(f'er_b{k}', (0, 0, z), (1.80, .035, .045), m('wood')) for k, z in enumerate((.62, 1.04, 1.46))]; r = random.Random(13); pt = [(-.066, 0), (.066, 0), (.066, .070), (0, .100), (-.066, .070)]
    for row, z in enumerate((.62, 1.04, 1.46)):
        for lay in range(2):
            for k in range(10):
                if r.random() < .10 + .12 * lay: continue
                x = -.72 + k * .160 + lay * .06 + r.uniform(-.012, .012); a = r.uniform(-.14, .14); y = -.030 - .013 * lay - r.uniform(0, .004); zz = z - .115 - lay * .030
                with Capture() as cp:
                    prism(f'er_e{row}{lay}{k}', pt, .008, m('cypress'), plane='xz')
                    if r.random() < .72: painted(f'er_h{row}{lay}{k}', [(px * .96, -.0046, .002 + pz * .96) for px, pz in pt], [(0, 1, 2, 3, 4)], [(.5 + px / .138, pz / .100) for px, pz in pt], 'ema')
                    else: [poly(f'noline_er_t{row}{lay}{k}{q}', [(.040 - q * .020 + sx * .0035, -.0046, .012 + sz * r.uniform(.035, .055)) for sx, sz in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m('ink')) for q in range(4)]
                    tube(f'er_c{row}{lay}{k}', [(-.014, -.004, .088), (0, 0, .128), (.014, -.004, .088)], .0026, m('red'), seg=5)
                pivot(f'er_q{row}{lay}{k}', cp.objs, (x, y, zz), (r.uniform(-.03, .06), a, r.uniform(-.10, .10)))
@prop('shrine', 'omikuji: fortune slips folded and knotted on lines between posts, and the hexagonal draw box')
def omikuji():
    for s in (-1, 1): bx(f'om_p{s}', (s * .72, 0, .66), (.06, .06, 1.32), m('wood')); bx(f'om_f{s}', (s * .72, 0, .03), (.09, .40, .06), m('wood')); [rod(f'om_b{s}{q}', (s * .72, q * .16, .06), (s * .72, 0, .42), .014, m('wood'), segs=8) for q in (-1, 1)]
    bx('om_top', (0, 0, 1.30), (1.62, .07, .05), m('wood')); r = random.Random(14); pp = [m('paper'), ink('p3_slip', (.99, .97, .93), shade=.25), ink('p3_slip2', (.97, .86, .84), shade=.25)]
    for row, z in enumerate((.72, .92, 1.12)):
        tube(f'om_l{row}', [(-.70 + 1.40 * i / 20, 0, z - .025 * math.sin(math.pi * i / 20)) for i in range(21)], .0035, m('rope'), seg=6)
        for k in range(30):
            x = -.66 + k * .0455 + r.uniform(-.006, .006); zl = z - .025 * math.sin(math.pi * (x + .7) / 1.4); mt = pp[0 if r.random() < .5 else 1 if r.random() < .8 else 2]; w = .0085; sphere(f'noline_om_k{row}{k}', (x, -.004, zl), .0125, mt, scale=(1.05, .8, .85), sub=1)
            for s in (-1, 1): L_ = r.uniform(.045, .075); a = s * r.uniform(.12, .55); d = Vector((math.sin(a), -.12 * r.random(), -math.cos(a))); q = Vector((d.z, 0, -d.x)).normalized() * w; p = Vector((x, -.008 - .003 * s, zl - .004)); poly(f'noline_om_s{row}{k}{s}', [tuple(p + q), tuple(p - q), tuple(p + d * L_ - q), tuple(p + d * L_ + q)], [(0, 1, 2, 3)], mt)
    bx('om_ta', (1.12, -.05, .50), (.36, .36, .03), m('wood_light')); [bx(f'om_tl{sx}{sy}', (1.12 + sx * .14, -.05 + sy * .14, .245), (.035, .035, .49), m('wood')) for sx in (-1, 1) for sy in (-1, 1)]; n = 6; hx = lambda R, z: [(1.12 + math.cos(6.28318 * (i + .5) / n) * R, -.05 + math.sin(6.28318 * (i + .5) / n) * R, .515 + z) for i in range(n)]; vs = hx(.070, 0) + hx(.070, .26); poly('om_box', vs, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6))[::-1], tuple(range(6, 12))], m('lacquer_red')); [poly(f'om_bd{q}', hx(.0725, z) + hx(.0725, z + .016), [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], m('gold')) for q, z in enumerate((.002, .243))]; [rod(f'om_t{k}', (1.12 + (k - 1) * .006, -.05, .70), (1.12 + (k - 1) * .022, -.055, .86), .0034, m('bamboo'), segs=6) for k in range(3)]
@prop('tools', 'shoulder pole (tenbin-bo) with two woven baskets: radishes on one side, greens and aubergines on the other')
def vendor_load():
    P = [(-.92 + 1.84 * i / 20, 0, .66 + .035 * math.sin(math.pi * i / 20)) for i in range(21)]; tube('vl_p', P, .018, m('bamboo'), seg=12); [ring(f'vl_n{k}', .0185, .003, m('bamboo'), loc=P[2 + k * 4], rot=(0, math.pi / 2, 0), seg=18, seg2=5) for k in range(5)]; r = random.Random(12)
    for s in (-1, 1):
        x = s * .72; woven(f'vl_b{s}', [(.165, .008), (.205, .035), (.235, .110), (.240, .185)], 28, loc=(x, 0, 0), wall=[(0, .010), (.160, .010), (.198, .036), (.229, .110), (.233, .180)]); [tube(f'vl_r{s}{a}', [(x + math.cos(a * 1.5708 + .785) * .236, math.sin(a * 1.5708 + .785) * .236, .180), (x + math.cos(a * 1.5708 + .785) * .10, math.sin(a * 1.5708 + .785) * .10, .46), (x, 0, .672)], .0052, m('rope'), seg=7) for a in range(4)]; ring(f'vl_k{s}', .022, .006, m('rope'), loc=(x, 0, .672), rot=(0, math.pi / 2, 0), seg=18, seg2=6)
    for k in range(9): o = daikon(f'vl_d{k}', (-.72 + (k % 3 - 1) * .085, (k // 3 - 1) * .080, .150), 0, .62, True, k); o.rotation_euler = (r.uniform(-.25, .25), -1.15 + r.uniform(-.2, .2), r.uniform(0, 6.28))
    greens('vl_g', (.72, .06, .14), 14, 3, .10); [nasu(f'vl_e{k}', (.72 + math.cos(k * .8) * .11, -.08 + math.sin(k * .8) * .05, .175 + .02 * (k % 2)), k * 1.3, .2, 1.05) for k in range(7)]
@prop('dressing', 'firewood stack: split logs end-on in a rack, bark side and pale split faces, under a shingled roof')
def firewood_stack():
    r = random.Random(21); bark, face = ink('p3_bark', (.40, .31, .25), shade=.35, grain='granite'), m('cypress')
    for row in range(8):
        for k in range(12):
            x = -.92 + k * .168 + (row % 2) * .08; z = .155 + row * .128; R = r.uniform(.066, .080); a0 = r.uniform(0, 6.28); split = r.random() < .72; ang = [a0 + t for t in ([0, .52, 1.05, 1.57, 2.1] if split else [i * .628 for i in range(10)])]; pts = [(math.cos(a) * R, math.sin(a) * R) for a in ang] + ([(-.35 * R * math.cos(a0 + 1.05), -.35 * R * math.sin(a0 + 1.05))] if split else []); n = len(pts); y0, y1 = -.30 + r.uniform(-.025, .025), .30
            if x > .98: continue
            v = [(x + px, y0, z + pz) for px, pz in pts] + [(x + px, y1, z + pz) for px, pz in pts]; poly(f'fw{row}_{k}', v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bark if row % 3 or not split else m('wood')); poly(f'fw_f{row}_{k}', v[:n], [tuple(range(n))], face if r.random() < .75 else m('wood_light')); [tube(f'noline_fw_r{row}_{k}{q}', [(x + math.cos(a) * R * q, y0 - .001, z + math.sin(a) * R * q) for a in ([a0 + i * .26 for i in range(9)] if split else [i * .35 for i in range(19)])], .0016, m('wood'), seg=4) for q in (.45, .75)]
    for s in (-1, 1): [bx(f'fw_p{s}{q}', (s * 1.08, q * .24, .64), (.06, .06, 1.28 - .10 * (q < 0)), m('wood_dark')) for q in (-1, 1)]; bx(f'fw_s{s}', (0, s * .20, .045), (2.24, .07, .07), m('wood_dark'))
    for k in range(5): bx(f'fw_r{k}', (0, -.46 + k * .20, 1.245 + k * .034), (2.44, .235, .018), m('wood_dark'), rot=(.17 + .02, 0, 0))
    r2 = random.Random(5); [stone(f'fw_st{k}', (-1.0 + k * .66 + r2.uniform(-.1, .1), .02 + r2.uniform(-.2, .2), 1.335), .07, (1.2, 1, .7)) for k in range(4)]
@prop('shrine', 'shimenawa: thick twisted straw rope with zigzag paper streamers and tassels round a sacred rock')
def sacred_rope():
    stone('sr_rock', (0, .16, .42), .62, (1.35, .85, .95)); stone('sr_r2', (.72, -.02, .06), .22, (1.1, .9, .8), True); tuft('sr_g', 40, .16, (.08, .24), .012, 4, at=(-.70, -.10)); tuft('sr_g2', 26, .12, (.08, .20), .012, 6, at=(.42, -.38)); mossy('sr_m', (0, .16, .40), .62, (1.25, .78, .92), 7, 240)
    f = lambda t: Vector((-1.10 + 2.20 * t, -.36, 1.62 - .30 * math.sin(math.pi * t))); n = 260
    for k in range(3): tube(f'sr_s{k}', [tuple(f(i / n) + Vector((0, math.cos(i / n * 75 + k * 2.094), math.sin(i / n * 75 + k * 2.094))) * (.016 + .026 * math.sin(math.pi * i / n))) for i in range(n + 1)], .034, m('straw'), seg=9)
    for s in (-1, 1): rod(f'sr_p{s}', (s * 1.12, -.36, 0), (s * 1.12, -.36, 1.86), .042, m('wood'), segs=14); _braid(f'sr_w{s}', [(s * 1.12 + .055 * math.cos(a), -.36 + .055 * math.sin(a), 1.585 + a * .004) for a in [i * .4 for i in range(33)]], .012, 'straw', 22)
    pp = ink('p3_shide', (.99, .98, .95), shade=.30)
    for k in range(4):
        t = .20 + k * .20; p = f(t) + Vector((0, -.045, -.045)); w, h = .062, .090
        for q in range(4): x0 = p.x + (q % 2) * w * .62 - .03; z = p.z - q * h * .80; y = p.y - .006 - q * .007; poly(f'sr_z{k}{q}', [(x0, y, z), (x0 + w, y - .004, z), (x0 + w, y - .010, z - h), (x0, y - .006, z - h)], [(0, 1, 2, 3)], pp)
    for k in range(3): t = .30 + k * .20; p = f(t) + Vector((0, 0, -.04)); r = random.Random(k); [rod(f'sr_t{k}{q}', tuple(p + Vector((r.gauss(0, .006), r.gauss(0, .006), .01))), tuple(p + Vector((r.gauss(0, .024), r.gauss(0, .020), -.24 + r.uniform(-.02, .02)))), .0045, m('straw'), segs=4) for q in range(18)]; ring(f'sr_k{k}', .020, .007, m('rope'), loc=tuple(p + Vector((0, 0, -.045))), seg=18, seg2=6)
@prop('tools', 'fire brigade (hikeshi): matoi standard with its paper streamers, fire hooks, and buckets stacked in a pyramid')
def fire_brigade():
    rod('fb_p', (0, 0, 0), (0, 0, 2.30), .024, m('lacquer'), segs=14); bx('fb_ft', (0, 0, .04), (.34, .34, .08), m('wood_dark')); w = m('white'); lathe('fb_h1', [(0, 2.36), (.15, 2.37), (.17, 2.40), (.17, 2.47), (.15, 2.50), (0, 2.51)], w, seg=32); poly('fb_sq', [(x * .13, y * .13, z) for z in (2.50, 2.70) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], w); lathe('fb_h2', [(0, 2.70), (.10, 2.71), (.13, 2.77), (.115, 2.84), (.05, 2.89), (0, 2.90)], w, seg=32); ln = m('ink')
    for a in range(4): c, s = math.cos(a * 1.5708), math.sin(a * 1.5708); pt = lambda u, z: (s * -.1312 + c * u if 0 else c * u + s * .1312, s * u - c * .1312, z); [poly(f'noline_fb_m{a}{q}', [pt(u0, z0), pt(u1, z0), pt(u1, z1), pt(u0, z1)], [(0, 1, 2, 3)], ln) for q, (u0, u1, z0, z1) in enumerate(((-.095, .095, 2.525, 2.548), (-.095, .095, 2.575, 2.598), (-.095, .095, 2.625, 2.648), (-.012, .012, 2.52, 2.68)))]
    r = random.Random(2); n = 40
    for k in range(n):
        a = 6.28318 * k / n; sw = r.uniform(.02, .10); L_ = r.uniform(.72, .82); vs = []
        for i in range(9): t = i / 8; q = .162 + .05 * math.sin(t * 2.2) + sw * t; b = a + .05 * math.sin(t * 5 + k); vs += [(math.cos(b - .062) * q, math.sin(b - .062) * q, 2.40 - L_ * t), (math.cos(b + .062) * q, math.sin(b + .062) * q, 2.40 - L_ * t)]
        poly(f'fb_b{k}', vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], w if k % 2 else ink('p3_baren', (.20, .20, .25), shade=.3))
    for k in range(3): x = .46 + k * .13; rod(f'fb_hk{k}', (x, -.34, 0), (x - .02 * k, .02, 2.0 + .06 * k), .016, m('wood'), segs=10); tube(f'fb_hi{k}', [(x - .02 * k, .02, 1.98 + .06 * k), (x - .02 * k, .03, 2.10 + .06 * k), (x - .02 * k, -.03, 2.14 + .06 * k), (x - .02 * k, -.10, 2.10 + .06 * k), (x - .02 * k, -.13, 2.03 + .06 * k)], .011, m('iron'), seg=8, r1=.003)
    bx('fb_ra', (.60, .10, 1.10), (.62, .05, .07), m('wood_dark')); [bx(f'fb_rp{s}', (.60 + s * .29, .12, .58), (.06, .06, 1.16), m('wood_dark')) for s in (-1, 1)]; bx('fb_bench', (-.72, .28, .15), (1.16, .36, .05), m('wood_dark')); [bx(f'fb_bl{s}', (-.72 + s * .48, .28, .065), (.06, .34, .13), m('wood_dark')) for s in (-1, 1)]
    for row, c in enumerate((4, 3, 2, 1)):
        for k in range(c):
            x, z = -.72 + (k - c / 2 + .5) * .275, .175 + row * .225
            for o in L.stave_bucket(f'fb_k{row}{k}', .105, .125, .215, m('wood'), hoops=(.18, .80), seg=18): o.location = o.location + Vector((x, .28, z))
            pic_quad(f'fb_km{row}{k}', (x, .28 - .1215, z + .11), .10, .10, 'drumskin', uv=(.12, .12, .88, .88))
@prop('dressing', 'tower of nested bamboo baskets and a round tray leaning on it')
def basket_stack():
    for k in range(6): R = .235 - k * .008; woven(f'bks{k}', [(R * .74, 0), (R * .86, .020), (R * .97, .085), (R, .135)], 26, loc=(.004 * math.sin(k * 2), .004 * math.cos(k * 3), .008 + k * .072), bw=.0135, wall=[(0, .004), (R * .70, .004), (R * .83, .022), (R * .94, .085), (R * .965, .130)] if k == 5 else None)
    with Capture() as cp:
        n = 30; R = .30
        for q in (0, 1):
            vs, fs = [], []
            for k in range(n):
                c = -1 + 2 * (k + .5) / n; e = math.sqrt(max(0, 1 - c * c)); M = 40
                for i in range(M): t0, t1 = (-e + 2 * e * i / M), (-e + 2 * e * (i + 1) / M); l = lambda t: .0024 * math.sin(math.pi * (t * n / 4 + k * .5) + q * math.pi); b = len(vs); h = .84 / n; vs += [((t0 if q == 0 else c + sg * h) * R, (c + sg * h if q == 0 else t0) * R, l(t0)) for sg in (-1, 1)] + [((t1 if q == 0 else c + sg * h) * R, (c + sg * h if q == 0 else t1) * R, l(t1)) for sg in (-1, 1)]; fs.append((b, b + 2, b + 3, b + 1))
            poly(f'bks_w{q}', vs, fs, m('bamboo' if q else 'wood_light'), smooth=True)
        ring('bks_r', R, .012, m('wood_light'), seg=60, seg2=8); [ring(f'bks_rt{k}', .0135, .0024, m('rope'), loc=(math.cos(k * .628) * R, math.sin(k * .628) * R, 0), rot=(math.pi / 2, 0, k * .628), seg=12, seg2=4) for k in range(10)]
    pivot('bks_t', cp.objs, (.375, .06, .285), (0, -1.12, .16))
@prop('dressing', 'bundles of rice straw stood up to dry, ears drooping, and a coil of straw rope')
def straw_bundles():
    r = random.Random(80); dry = leaf_mat('p3_straw', (.84, .70, .40), vary=.10)
    for k in range(6):
        x, y = -.86 + k * .34 + r.uniform(-.04, .04), r.uniform(-.10, .10); sp = []
        lathe(f'sb{k}', [(0, 0), (.135, 0), (.125, .06), (.070, .46), (.066, .52), (.085, .66), (.05, .74), (0, .74)], m('straw'), loc=(x, y, 0), seg=20)
        for q in range(95):
            a = r.uniform(0, 6.28); rr = .135 * math.sqrt(r.uniform(.55, 1.1)); p0, p1 = (x + math.cos(a) * rr, y + math.sin(a) * rr, 0), (x + math.cos(a) * .070, y + math.sin(a) * .070, .49); o = r.uniform(.07, .22); top = (x + math.cos(a) * (.07 + o * .5), y + math.sin(a) * (.07 + o * .5), .76 + r.uniform(-.05, .10)); end = (x + math.cos(a) * (.07 + o), y + math.sin(a) * (.07 + o), .74 + r.uniform(-.16, .06))
            if q % 3 == 0: tube(f'noline_sb_l{k}{q}', [p0, p1], .0032, m('straw'), seg=4)
            tube(f'noline_sb_t{k}{q}', [p1, top, end], .0028, m('straw'), seg=4, r1=.0012); sp += [(Vector(top).lerp(Vector(end), t), (Vector(end) - Vector(top)).normalized()) for t in (.2, .5, .8, 1.0)]
        dabs(f'noline_sb_e{k}', sp, dry, 'leaf', .034, .010, k, flat=.9); [ring(f'sb_y{k}{q}', .073, .0075, m('rope'), loc=(x, y, .475 + q * .013), seg=24, seg2=6) for q in range(3)]
    for k in range(5): _braid(f'sb_c{k}', [(.30 + math.cos(a) * (.20 - .006 * (k % 2)), -.52 + math.sin(a) * (.20 - .006 * (k % 2)), .018 + k * .032) for a in [6.28318 * i / 36 for i in range(37)]], .019, 'rope', 16)
@prop('dressing', 'yatai food stall: skewers over a charcoal grill, dango on a red tray, bowls, a striped awning and a lantern')
def food_table():
    W, D = 1.56, .74
    for k in range(4): bx(f'ft_t{k}', (0, -.27 + k * .18, .76), (W, .174, .030), m('wood_light'))
    for sx in (-1, 1): [bx(f'ft_l{sx}{sy}', (sx * .72, sy * .32, 1.02 if sy > 0 else .97), (.05, .05, 2.04 if sy > 0 else 1.94), m('wood')) for sy in (-1, 1)]; bx(f'ft_e{sx}', (sx * .72, 0, .70), (.045, .62, .06), m('wood'))
    bx('ft_sh', (0, 0, .24), (W - .1, .58, .025), m('wood')); bx('ft_ap', (0, -.355, .68), (W - .1, .02, .10), m('wood')); n = 12
    f = lambda u, v: (-.94 + 1.88 * u, -.56 + 1.06 * v, 2.06 + .13 * math.sin(math.pi * min(1, v * .62 + .30)) - .035 * abs(math.sin(u * math.pi * n / 2)) * (1 - v) * 0 - .02 * math.sin(u * math.pi))
    for k in range(n): poly(f'ft_aw{k}', [f((k + i / 4) / n, j / 10) for i in range(5) for j in range(11)], [(i * 11 + j, (i + 1) * 11 + j, (i + 1) * 11 + j + 1, i * 11 + j + 1) for i in range(4) for j in range(10)], m('indigo' if k % 2 else 'white'), smooth=True); x0, x1 = -.94 + 1.88 * k / n, -.94 + 1.88 * (k + 1) / n; y, z = f((k + .5) / n, 0)[1:]; poly(f'ft_vl{k}', [(x0, y, z), (x1, y, z)] + [(x1 - (x1 - x0) * i / 8, y - .006, z - .12 - .035 * math.sin(math.pi * i / 8)) for i in range(9)], [tuple(range(11))], m('indigo' if k % 2 else 'white'))
    rod('ft_pf', (-.94, -.555, f(.5, 0)[2]), (.94, -.555, f(.5, 0)[2]), .013, m('bamboo'), segs=10)
    gx = -.42; [bx(f'ft_gw{q}', (gx, .02 + q * .145, .845), (.56, .025, .14), m('clay')) for q in (-1, 1)]; [bx(f'ft_ge{q}', (gx + q * .27, .02, .845), (.025, .30, .14), m('clay')) for q in (-1, 1)]; bx('ft_ga', (gx, .02, .80), (.52, .27, .05), m('ash')); r = random.Random(9); [blob(f'ft_co{k}', [((gx + r.uniform(-.22, .22), .02 + r.uniform(-.10, .10), .838), .026, (1.3, 1, .7), (0, 0, k))], m('ember') if k % 3 else m('iron'), .014) for k in range(16)]
    for k in range(7): x = gx - .225 + k * .075; rod(f'ft_sk{k}', (x, -.24, .925), (x, .17, .925), .0024, m('bamboo'), segs=5); [blob(f'ft_mt{k}{j}', [((x, -.055 + j * .055, .926), .019, (1.0, 1.25, .8))], ink('p3_grill', (.62, .34, .17), shade=.45, wash=.3, hi=.5, tight=.92), .010) for j in range(4)]
    lathe('ft_tr', [(0, .0), (.20, .0), (.215, .022), (.205, .022), (.195, .008), (0, .008)], m('lacquer_red'), loc=(.16, .03, .776), seg=40, sy=.72)
    for k in range(6): x = .035 + k * .050; rod(f'ft_ds{k}', (x, -.13, .797), (x, .10, .797), .0020, m('bamboo'), segs=5); [sphere(f'ft_d{k}{j}', (x, -.02 + j * .035, .798), .0175, ink('p3_' + c, {'dango_g': (.62, .74, .46), 'dango_w': (.97, .95, .91), 'dango_p': (.96, .72, .76)}[c], shade=.4, hi=.6, tight=.94), sub=2) for j, c in enumerate(('dango_g', 'dango_w', 'dango_p'))]
    for q in range(3): [lathe(f'ft_bo{q}{k}', [(0, .006), (.028, .006), (.029, 0), (.033, 0), (.034, .009), (.054, .024), (.064, .048), (.061, .048), (.050, .026), (0, .018)], m(('glaze_white', 'glaze_blue', 'celadon')[q]), loc=(.50 + (q % 2) * .14, -.12 + q * .14, .776 + k * .016), seg=26) for k in range(4)]
    lathe('ft_jar', [(0, 0), (.055, 0), (.075, .06), (.070, .13), (.045, .16), (.048, .175), (.040, .175), (0, .15)], m('glaze_brown'), loc=(.30, .24, .776), seg=26); L.stave_bucket('ft_bk', .13, .16, .20, m('cypress'), hoops=(.25, .8)); [setattr(o, 'location', o.location + Vector((-.40, 0, .255))) for o in list(bpy.data.objects) if o.name.startswith('ft_bk') and o.parent is None]
    with Capture() as cp: chochin()
    pivot('ft_ln', cp.objs, (.84, -.50, 1.32), (0, 0, .5)).scale = (.85, .85, .85)
