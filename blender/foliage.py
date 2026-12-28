"""Trees as a brush would dab them: crooked tapering limbs, and crowns made of thousands of small leaves, needles or five-petal
blossoms in a few tones, each catching the sun or falling into shade by itself (no outlines, a dark core so no sky shows through).
Used by the sets (inklib.tree) and by the town's tree library (town/trees.py). Everything is built round (0, 0, 0) and moved."""
import math, random
import bpy
from mathutils import Vector
from inklib import ink, MB, poly, Capture

def leaf_mat(name, rgb, vary=0.20, warm=(1.10, 1.03, 0.84), **kw):
    """Ink colour that differs a little from leaf to leaf; seasons.py can still recolour it (it changes the one RGB node)."""
    m = ink(name, rgb, **{**dict(shade=0.22, wash=0.10), **kw}); N, L = m.node_tree.nodes, m.node_tree.links
    if any(n.label == 'leaf' for n in N): return m
    cm = next(n for n in N if n.label == 'wash'); geo = N.new('ShaderNodeNewGeometry'); rnd = geo.outputs['Random Per Island']
    a = N.new('ShaderNodeMapRange'); a.inputs['To Min'].default_value = 1 - vary; a.inputs['To Max'].default_value = 1 + vary * 0.8; L.new(rnd, a.inputs['Value'])
    b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; L.new(cm.inputs['B'].links[0].from_socket, b.inputs[0]); L.new(a.outputs['Result'], b.inputs[1]); L.new(b.outputs[0], cm.inputs['B'])
    base = cm.inputs['A'].links[0].from_socket; tn = N.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.label = 'leaf'; tn.inputs['B'].default_value = (*warm, 1); L.new(base, tn.inputs['A'])
    f = N.new('ShaderNodeMath'); f.operation = 'FRACT'; g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = 7.31; L.new(rnd, g.inputs[0]); L.new(g.outputs[0], f.inputs[0]); L.new(f.outputs[0], tn.inputs['Factor']); L.new(tn.outputs['Result'], cm.inputs['A'])
    return m
def bark(name='t_bark', rgb=(0.27, 0.21, 0.20)): return ink(name, rgb, shade=0.28, grain='wood', wash=0.2)

SHAPES = {   # outline of one leaf in its own plane: (along, across) in units of its length and width
    'leaf': [(0, 0), (.45, .5), (1, 0), (.45, -.5)], 'needle': [(0, .5), (1, 0), (0, -.5)],
    'maple': [(0, 0), (.18, .52), (.34, .22), (.62, .62), (.62, .20), (1, 0), (.62, -.20), (.62, -.62), (.34, -.22), (.18, -.52)],
    'blossom': [(.5 + .5 * math.cos(t * .62832) * (1.0 if t % 2 else .48), .5 * math.sin(t * .62832) * (1.0 if t % 2 else .48)) for t in range(10)]}
def dabs(name, spots, mat, shape, L, W, seed, flat=0.0):
    """spots: (point, outward direction). Each gets one leaf lying roughly across the outward direction (flat 0) or pointing along it (1)."""
    r = random.Random(seed); vs, fs = [], []; sh = SHAPES[shape]; n = len(sh)
    for p, d in spots:
        j = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))); t = d.cross(j)
        if t.length < 1e-3: continue
        t.normalize(); a = (t * (1 - flat) + d * flat + j * 0.18).normalized(); w = a.cross(d + j * 0.35)
        if w.length < 1e-3: continue
        w.normalize(); l = L * r.uniform(.7, 1.25); wd = W * r.uniform(.8, 1.2); k = len(vs); vs += [tuple(p + a * (u * l) + w * (v * wd)) for u, v in sh]; fs.append(tuple(range(k, k + n)))
    return poly(name, vs, fs, mat)
def on_clumps(clumps, per_m2, r, low=-0.35):
    """Random spots on the skin of squashed balls (centre, radius, (sx, sy, sz)), fewer underneath."""
    out = []
    for c, R, s in clumps:
        n = int(per_m2 * 4 * math.pi * R * R * (s[0] * s[1] + s[0] * s[2] + s[1] * s[2]) / 3)
        for _ in range(n):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            if d.z < low and r.random() < 0.7: d.z = -d.z
            out.append((Vector(c) + Vector((d.x * s[0], d.y * s[1], d.z * s[2])) * R * r.uniform(.84, 1.08), Vector((d.x / s[0], d.y / s[1], d.z / s[2])).normalized()))
    return out
def core(name, clumps, mat, k=0.86):
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    for c, R, s in clumps: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((R * k * s[0], R * k * s[1], R * k * s[2], 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); vs = [tuple(v.co) for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); return poly(name, vs, fs, mat, smooth=True)

class Limbs:
    """Grows a crooked, forking skeleton; twigs collects the points where leaves or blossom sit."""
    def __init__(self, name, mat, seed): self.b = MB(name); self.m = mat; self.r = random.Random(seed); self.twigs = []; self.tips = []
    def go(self, p, d, L, rad, depth, bend=0.28, lift=0.02, fork=(3, 4), spread=0.95, keep=2, thin=0.52):
        r = self.r; pts = [p]
        for j in range(3):
            d = (d + Vector((r.uniform(-bend, bend), r.uniform(-bend, bend), r.uniform(-bend * .45, bend * .55) + lift))).normalized(); pts.append(pts[-1] + d * L / 3)
            if depth <= keep: self.twigs.append(pts[-1].copy())
        self.b.path(self.m, pts, rad, 7 if rad > .05 else 4, rad * .58); q = pts[-1]
        if depth:
            for _ in range(fork[0] if depth > 1 else fork[1]): self.go(q, (d + Vector((r.uniform(-spread, spread), r.uniform(-spread, spread), r.uniform(-.35, .5)))).normalized(), L * r.uniform(.6, .8), rad * thin, depth - 1, bend, lift, fork, spread, keep, thin)
        else: self.tips.append(q)
    def finish(self): self.b.finish()

def pine(s=1.0, seed=0, lean=None, tag=''):
    """Black pine: a dark crooked leaning trunk, branches held out flat, needle clouds in separate layers."""
    r = random.Random(seed); bk = bark('t_bark', (0.25, 0.20, 0.19)); A = leaf_mat('t_pineA', (0.175, 0.285, 0.245)); B = leaf_mat('t_pineB', (0.315, 0.43, 0.32)); D = ink('t_pine_core', (0.115, 0.185, 0.165), shade=0.3)
    lean = r.uniform(0.15, 0.45) if lean is None else lean; la = r.uniform(0, 6.283); ld = Vector((math.cos(la), math.sin(la), 0)); b = MB(f'{tag}pine_wood{seed}'); pts = [Vector((0, 0, -0.1))]; d = (Vector((0, 0, 1)) + ld * lean).normalized(); kink = 1
    for k in range(7):
        side = ld.cross(Vector((0, 0, 1))) * kink * r.uniform(0.2, 0.42); kink = -kink; d = (d + side + Vector((0, 0, 0.15))).normalized(); pts.append(pts[-1] + d * r.uniform(1.05, 1.35) * s)
    b.path(bk, pts, 0.36 * s, 9, 0.10 * s); pads = [(pts[-1] + Vector((0, 0, .25 * s)), 1.5 * s)]
    for j in range(3): a = la + j * 2.1; b.bar(bk, pts[0] + Vector((0, 0, .35 * s)), pts[0] + Vector((math.cos(a), math.sin(a), 0)) * .62 * s, .16 * s, 6, .05 * s)   # roots
    for j in range(r.randint(8, 10)):
        k = 2 + j % 5; st = pts[k] + (pts[k + 1] - pts[k]) * r.uniform(0, 1); a = la + math.pi + j * 2.4 + r.uniform(-.4, .4); L = r.uniform(1.5, 2.8) * s * (1.2 - k * .08); o = Vector((math.cos(a), math.sin(a), 0))
        mid = st + o * L * .5 + Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), -.18)) * s; tip = st + o * L + Vector((0, 0, .22 * s)); b.path(bk, [st, mid, tip], .10 * s, 6, .035 * s); pads.append((tip, r.uniform(.95, 1.35) * s)); pads.append((mid + Vector((0, 0, .25 * s)), r.uniform(.6, .8) * s))
        for q in range(3): e = tip + Vector((r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(.05, .3))) * s; b.bar(bk, mid.lerp(tip, .6), e, .03 * s, 4, .012 * s)
    b.finish(); cl = [(c + Vector((r.uniform(-.5, .5) * R, r.uniform(-.5, .5) * R, r.uniform(-.05, .08) * R)), R * r.uniform(.42, .60), (1.4, 1.25, .46)) for c, R in pads for _ in range(6)]
    core(f'noline_{tag}pine_core{seed}', cl, D, .84); sp = on_clumps(cl, 26 / s / s, r, -.15); up = [q for q in sp if q[1].z > .35]; rest = [q for q in sp if q[1].z <= .35]
    dabs(f'noline_{tag}pine_a{seed}', rest + up[::2], A, 'needle', .34 * s, .050 * s, seed, .55); dabs(f'noline_{tag}pine_b{seed}', up[1::2] + up[::3], B, 'needle', .32 * s, .048 * s, seed + 1, .6)

def sugi(s=1.0, seed=0, tag=''):
    """Cedar: a tall red-brown trunk, bare below, a narrow crown of drooping blue-green sprays."""
    r = random.Random(seed); H = r.uniform(17, 23) * s; bk = bark('t_bark_red', (0.45, 0.29, 0.23)); A = leaf_mat('t_sugiA', (0.165, 0.275, 0.265)); B = leaf_mat('t_sugiB', (0.27, 0.40, 0.345)); D = ink('t_sugi_core', (0.10, 0.165, 0.165), shade=.3)
    b = MB(f'{tag}sugi_wood{seed}'); ln = Vector((r.uniform(-.03, .03), r.uniform(-.03, .03), 1)).normalized(); b.path(bk, [ln * H * k / 5 for k in range(6)], .46 * s, 10, .05 * s)
    for j in range(5): a = j * 1.26; b.bar(bk, (0, 0, .8 * s), (math.cos(a) * .72 * s, math.sin(a) * .72 * s, -.05), .20 * s, 6, .07 * s)
    z0 = H * r.uniform(.24, .34); cl = []; n = 30
    for k in range(n):
        t = k / (n - 1); z = z0 + (H - z0) * t; R = (2.15 - 1.85 * t ** .85) * s * r.uniform(.78, 1.12); a = k * 2.4 + r.uniform(-.5, .5); o = Vector((math.cos(a), math.sin(a), 0))
        if R > .45 * s: b.bar(bk, ln * z, ln * z + o * R * .9 + Vector((0, 0, -.12 * R)), .05 * s, 4, .02 * s)
        cl += [(ln * z + o * R * .48, R * .62, (1.05, 1.05, .74)), (ln * z - o * R * .35 + Vector((0, 0, .3 * R)), R * .5, (1, 1, .7))]
    cl.append((ln * H, .34 * s, (1, 1, 2.6)))
    for k in range(4): z = r.uniform(3 * s, z0 - .5); a = r.uniform(0, 6.283); b.bar(bk, ln * z, ln * z + Vector((math.cos(a), math.sin(a), .2)) * .9 * s, .05 * s, 4, .015 * s)
    b.finish(); core(f'noline_{tag}sugi_core{seed}', cl, D, .82); sp = on_clumps(cl, 15 / s / s, r, -.5); sp = [(p, (d + Vector((0, 0, -.55))).normalized()) for p, d in sp]
    dabs(f'noline_{tag}sugi_a{seed}', sp[::2], A, 'leaf', .52 * s, .17 * s, seed, .8); dabs(f'noline_{tag}sugi_b{seed}', sp[1::2], B, 'leaf', .46 * s, .15 * s, seed + 1, .8)

def sakura(s=1.0, seed=0, tag=''):
    """Cherry in full bloom: a short dark forking trunk, crooked limbs, a cloud of real five-petal blossoms in three pinks."""
    bk = bark('t_bark_sak', (0.29, 0.20, 0.20)); A = leaf_mat('t_sakA', (0.925, 0.665, 0.725), vary=.16, warm=(1.06, 1.12, 1.10)); B = leaf_mat('t_sakB', (0.99, 0.885, 0.885), vary=.08, warm=(1, 1.03, 1.02)); D = ink('t_sak_core', (0.90, 0.69, 0.735), shade=.25)
    t = Limbs(f'{tag}sakura_wood{seed}', bk, seed); r = t.r; fork = Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), 1.9)) * s; t.b.path(bk, [Vector((0, 0, -.1)), fork * .5 + Vector((.08, -.05, 0)) * s, fork], .32 * s, 10, .23 * s)
    for j in range(4): a = j * 1.6 + .4; t.b.bar(bk, (0, 0, .4 * s), (math.cos(a) * .55 * s, math.sin(a) * .55 * s, -.05), .15 * s, 6, .05 * s)
    for j in range(6): a = j * 1.2566 + r.uniform(-.3, .3); t.go(fork, Vector((math.cos(a), math.sin(a), r.uniform(.5, .85) if j < 5 else 3.2)).normalized(), r.uniform(1.9, 2.4) * s, .14 * s, 2, .22, .02, (3, 3), .95, 1)
    t.finish(); cl = [(c + Vector((0, 0, .08 * s)), r.uniform(.46, .78) * s, (1.3, 1.3, .8)) for c in t.twigs[::3] + t.tips[::2]]; core(f'noline_{tag}sak_core{seed}', cl[::2], D, .50)
    sp = on_clumps(cl, 30 / s / s, r, -.8); dabs(f'noline_{tag}sak_a{seed}', [q for i, q in enumerate(sp) if i % 5 < 2], A, 'blossom', .115 * s, .115 * s, seed); dabs(f'noline_{tag}sak_b{seed}', [q for i, q in enumerate(sp) if i % 5 >= 2], B, 'blossom', .115 * s, .115 * s, seed + 1)

def keyaki(s=1.0, seed=0, tag=''):
    """Zelkova: the big shade tree, a vase of upswept limbs under a wide layered crown."""
    bk = bark('t_bark_grey', (0.40, 0.34, 0.31)); A = leaf_mat('t_keyA', (0.30, 0.44, 0.285), warm=(1.22, 1.06, .75)); B = leaf_mat('t_keyB', (0.475, 0.605, 0.355), warm=(1.15, 1.04, .75)); D = ink('t_key_core', (0.19, 0.285, 0.205), shade=.3)
    t = Limbs(f'{tag}keyaki_wood{seed}', bk, seed); r = t.r; fork = Vector((0, 0, 3.0 * s)); t.b.path(bk, [Vector((0, 0, -.1)), Vector((.06, .04, 1.5)) * s, fork], .50 * s, 11, .36 * s)
    for j in range(6): a = j * 1.05; t.b.bar(bk, (0, 0, .7 * s), (math.cos(a) * .95 * s, math.sin(a) * .95 * s, -.05), .22 * s, 6, .07 * s)
    for j in range(7): a = j * .8976 + r.uniform(-.3, .3); q = r.uniform(.38, .72); t.go(fork, Vector((math.cos(a) * q, math.sin(a) * q, 1)).normalized(), r.uniform(3.4, 4.2) * s, .20 * s, 1, .16, .02, (3, 4), .8, 1)
    t.finish(); cl = [(c + Vector((0, 0, .35 * s)), r.uniform(.95, 1.55) * s, (1.2, 1.2, .74)) for c in t.twigs[1::2] + t.tips]; core(f'noline_{tag}key_core{seed}', cl, D, .78)
    sp = on_clumps(cl, 13 / s / s, r); up = [q for q in sp if q[1].z > .3]; rest = [q for q in sp if q[1].z <= .3]; dabs(f'noline_{tag}key_a{seed}', rest + up[::3], A, 'leaf', .34 * s, .18 * s, seed, .25); dabs(f'noline_{tag}key_b{seed}', up[1::3] + up[2::3], B, 'leaf', .32 * s, .17 * s, seed + 1, .25)

def maple(s=1.0, seed=0, tag=''):
    """Momiji: several slender stems, layered sprays of small star leaves in reds and orange."""
    bk = bark('t_bark', (0.25, 0.20, 0.19)); A = leaf_mat('t_mapA', (0.70, 0.205, 0.145), warm=(1.2, 1.35, .9)); B = leaf_mat('t_mapB', (0.90, 0.47, 0.20), warm=(1.05, 1.25, 1.1)); D = ink('t_map_core', (0.42, 0.13, 0.11), shade=.3)
    r = random.Random(seed); b = MB(f'{tag}maple_wood{seed}'); cl = []
    for j in range(4):
        a = j * 1.57 + r.uniform(-.4, .4); top = Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, r.uniform(3.4, 4.6))) * s; mid = top * .5 + Vector((r.uniform(-.35, .35), r.uniform(-.35, .35), 0)) * s; b.path(bk, [Vector((0, 0, -.1)), mid, top], .15 * s, 7, .04 * s)
        for z in (.45, .65, .84, 1.0):
            p = top * z; o = Vector((math.cos(a + z * 5), math.sin(a + z * 5), 0)); R = (.95 + (1 - z) * 1.1) * s; b.bar(bk, p, p + o * R * .9 + Vector((0, 0, .1 * s)), .04 * s, 4, .012 * s)
            cl += [(p + o * R * q + Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), .1)) * s, R * r.uniform(.45, .62), (1.45, 1.35, .30)) for q in (.25, .85)]
    b.finish(); core(f'noline_{tag}map_core{seed}', cl, D, .74); sp = on_clumps(cl, 30 / s / s, r); up = [q for q in sp if q[1].z > 0]; rest = [q for q in sp if q[1].z <= 0]
    dabs(f'noline_{tag}map_a{seed}', rest + up[::2], A, 'maple', .24 * s, .22 * s, seed); dabs(f'noline_{tag}map_b{seed}', up[1::2], B, 'maple', .22 * s, .20 * s, seed + 1)

def bamboo(s=1.0, seed=0, tag=''):
    r = random.Random(seed); cu = leaf_mat('t_bamboo', (0.47, 0.60, 0.33), vary=.10, warm=(1.18, 1.04, .8)); nd = ink('t_bam_node', (0.72, 0.76, 0.55), shade=.25); A = leaf_mat('t_bambooL', (0.35, 0.50, 0.255), warm=(1.35, 1.12, .8)); b = MB(f'noline_{tag}bamboo_wood{seed}'); sp = []
    for k in range(r.randint(14, 22)):
        a = r.uniform(0, 6.283); q = r.uniform(0, 1.3) * s; base = Vector((math.cos(a) * q, math.sin(a) * q, 0)); H = r.uniform(6, 9.5) * s; o = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.05, .22); pt = lambda t: base + Vector((0, 0, H * t * (1 - .06 * t * t))) + o * H * t * t
        b.path(cu, [pt(j / 6) for j in range(7)], .058 * s, 6, .018 * s); [b.bar(nd, pt(z), pt(z + .006), .062 * s * (1 - z * .6), 6) for z in [j / 16 for j in range(1, 13)]]
        for j in range(9):
            t = .42 + .58 * j / 8; p = pt(t); an = r.uniform(0, 6.283); tip = p + Vector((math.cos(an), math.sin(an), .25)) * r.uniform(.5, 1.0) * s; b.bar(cu, p, tip, .012 * s, 3, .006 * s, caps=False)
            sp += [(p.lerp(tip, r.uniform(.3, 1.05)) + Vector((r.gauss(0, .1), r.gauss(0, .1), r.gauss(0, .08))) * s, Vector((r.gauss(0, .6), r.gauss(0, .6), -1)).normalized()) for _ in range(22)]
    b.finish(); dabs(f'noline_{tag}bamboo_leaf{seed}', sp, A, 'leaf', .34 * s, .055 * s, seed, .75)

def ume(s=1.0, seed=0, tag=''):
    bk = bark('t_bark', (0.25, 0.20, 0.19)); A = leaf_mat('t_umeA', (0.985, 0.95, 0.93), vary=.07, warm=(1, .93, .95)); t = Limbs(f'{tag}ume_wood{seed}', bk, seed); r = t.r; f = Vector((r.uniform(-.4, .4), r.uniform(-.4, .4), 1.2)) * s; t.b.path(bk, [Vector((0, 0, -.1)), f * .5 + Vector((.18, .1, 0)) * s, f], .17 * s, 8, .12 * s)
    for j in range(4): a = j * 1.571 + r.uniform(-.5, .5); t.go(f, Vector((math.cos(a), math.sin(a), .8)).normalized(), 1.0 * s, .075 * s, 2, .45, .05, (2, 3), .9, 2)
    t.finish(); dabs(f'noline_{tag}ume_b{seed}', [(p + Vector((r.gauss(0, .10), r.gauss(0, .10), r.gauss(0, .10))) * s, Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.3, 1))).normalized()) for p in t.twigs for _ in range(14)], A, 'blossom', .085 * s, .085 * s, seed)

def willow(s=1.0, seed=0, tag=''):
    """Weeping willow by the canal: a leaning trunk, arching limbs, long strands of slim leaves hanging almost to the ground."""
    r = random.Random(seed); bk = bark('t_bark', (0.25, 0.20, 0.19)); A = leaf_mat('t_willowA', (0.40, 0.545, 0.29), warm=(1.2, 1.05, .75)); B = leaf_mat('t_willowB', (0.60, 0.70, 0.385), warm=(1.12, 1.04, .8)); b = MB(f'{tag}willow_wood{seed}'); sp = [[], []]
    p = Vector((0, 0, -.1)); d = Vector((r.uniform(-.25, .25), r.uniform(-.25, .25), 1)).normalized(); pts = [p]
    for k in range(4): d = (d + Vector((r.uniform(-.28, .28), r.uniform(-.28, .28), .4))).normalized(); pts.append(pts[-1] + d * 1.15 * s)
    b.path(bk, pts, .33 * s, 9, .17 * s); top = pts[-1]
    for j in range(15):
        a = j * 2.4 + r.uniform(-.3, .3); o = Vector((math.cos(a), math.sin(a), 0)); R = r.uniform(1.0, 2.7) * s; h = r.uniform(.5, 1.5) * s; st = pts[3].lerp(top, r.random()); arc = [st, st + o * R * .4 + Vector((0, 0, h)), st + o * R * .8 + Vector((0, 0, h * .95)), st + o * R + Vector((0, 0, h * .55))]; b.path(bk, arc, .09 * s, 5, .02 * s)
        for q in range(13):
            t = r.uniform(.15, 1) * 3; i = min(2, int(t)); q0 = arc[i].lerp(arc[i + 1], t - i) + Vector((r.gauss(0, .16), r.gauss(0, .16), 0)) * s; L = min(q0.z - .5 * s, r.uniform(2.0, 4.6) * s); sway = Vector((r.gauss(0, .05), r.gauss(0, .05), 0)) + o * .06; n = int(L / (.105 * s))
            for m in range(n): z = m * .105 * s; sp[(q + m // 9) % 2].append((q0 + sway * z * (1 - z / L * .4) + Vector((r.gauss(0, .02), r.gauss(0, .02), 0)) * s - Vector((0, 0, z)), Vector((r.gauss(0, .55), r.gauss(0, .55), -1)).normalized()))
    b.finish(); dabs(f'noline_{tag}willow_a{seed}', sp[0], A, 'leaf', .27 * s, .060 * s, seed, .85); dabs(f'noline_{tag}willow_b{seed}', sp[1], B, 'leaf', .27 * s, .060 * s, seed + 1, .85)

KINDS = {'willow': willow, 'pine': pine, 'sugi': sugi, 'sakura': sakura, 'keyaki': keyaki, 'leaf': keyaki, 'maple': maple, 'bamboo': bamboo, 'ume': ume}
def at(x, y, s=1.0, kind='pine', seed=0, lean=0.0, z=0.0, tag=''):
    """Build a tree standing at (x, y, z)."""
    kw = dict(tag=tag); k = KINDS[kind]
    if kind == 'pine' and lean: kw['lean'] = abs(lean)
    if kind in ('leaf', 'keyaki'): s *= 0.62 if tag else 1.0      # the sets ask for a modest garden tree
    with Capture() as cp: k(s, seed, **kw)
    for o in cp.objs: o.location = (o.location[0] + x, o.location[1] + y, o.location[2] + z)
    return cp.objs
