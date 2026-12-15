"""Japanese trees for the town, modelled on how each species really grows (see the overnight build plan):

pine     black pine (kuromatsu): dark crooked trunk that leans, branches held out flat, needles in separate flat cloud pads
sugi     Japanese cedar: very tall straight red-brown trunk, bare below, narrow lumpy cone of dark blue-green clumps
sakura   cherry: short dark trunk splitting low into wide limbs, a broad flat umbrella of pale pink blossom
keyaki   zelkova: the big shade tree of shrines and crossings, a vase of upswept limbs under a wide rounded crown
maple    momiji: slender, several stems, layered sprays of small red leaves
bamboo   a clump of tall thin green culms that bow outward, leaf sprays in the top third
ume      plum: small gnarled tree with white blossom dots (back gardens)

Each foliage pad is ONE mesh of merged blobs, so the ink pass outlines the pad as a whole (a brush outline round a cloud),
not every blob. Built once into the town's model library and instanced.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from inklib import ink, seg, leaves, _obj

def mats():
    return dict(
        bark=ink('t_bark', (0.24, 0.22, 0.21), shade=0.25, grain='wood'), bark_red=ink('t_bark_red', (0.44, 0.30, 0.24), shade=0.28, grain='wood'),
        bark_sak=ink('t_bark_sak', (0.30, 0.25, 0.25), shade=0.25, grain='wood'), bark_grey=ink('t_bark_grey', (0.46, 0.44, 0.42), shade=0.25, grain='wood'),
        pineA=ink('t_pineA', (0.20, 0.29, 0.25), shade=0.42, wash=0.22), pineB=ink('t_pineB', (0.31, 0.40, 0.33), shade=0.4, wash=0.22),
        sugiA=ink('t_sugiA', (0.21, 0.31, 0.30), shade=0.42, wash=0.2), sugiB=ink('t_sugiB', (0.29, 0.39, 0.37), shade=0.4, wash=0.2),
        sakA=ink('t_sakA', (0.96, 0.84, 0.86), shade=0.18, wash=0.12), sakB=ink('t_sakB', (0.99, 0.93, 0.93), shade=0.15, wash=0.1),
        keyA=ink('t_keyA', (0.38, 0.50, 0.38), shade=0.38, wash=0.25), keyB=ink('t_keyB', (0.50, 0.61, 0.46), shade=0.36, wash=0.25),
        mapA=ink('t_mapA', (0.78, 0.30, 0.22), shade=0.3, wash=0.2), mapB=ink('t_mapB', (0.88, 0.50, 0.30), shade=0.3, wash=0.2),
        bamboo=ink('t_bamboo', (0.48, 0.60, 0.40), shade=0.3, wash=0.15), bambooL=ink('t_bambooL', (0.42, 0.56, 0.38), shade=0.3, wash=0.2),
        umeA=ink('t_umeA', (0.98, 0.96, 0.94), shade=0.12, wash=0.1),
    )

def blobs(name, items, mat, sub=2):
    """One mesh from many squashed spheres: items = [(centre, radius, (sx, sy, sz)), ...]."""
    bm = bmesh.new()
    for c, r, s in items:
        m = Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*[r * k for k in s], 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=m)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return _obj(name, me, (0, 0, 0), (0, 0, 0), mat, 'World', True)

def limb(name, pts, r0, r1, mat):
    """A branch through points, tapering from r0 to r1."""
    n = len(pts) - 1
    for k in range(n): seg(f'{name}_{k}', pts[k], pts[k + 1], r0 + (r1 - r0) * k / n, mat, r2=r0 + (r1 - r0) * (k + 1) / n)

def pine(s=1.0, seed=0, lean=None):
    r = random.Random(seed); M = mats()
    lean = r.uniform(0.15, 0.45) if lean is None else lean; la = r.uniform(0, 6.283); ld = Vector((math.cos(la), math.sin(la), 0))
    pts = [Vector((0, 0, 0))]; d = (Vector((0, 0, 1)) + ld * lean).normalized(); kink = 1
    for k in range(7):  # zig-zag trunk, leaning one way
        side = ld.cross(Vector((0, 0, 1))) * kink * r.uniform(0.15, 0.35); kink = -kink
        d = (d + side + Vector((0, 0, 0.15))).normalized(); pts.append(pts[-1] + d * r.uniform(1.05, 1.35) * s)
    limb(f'pine_trunk{seed}', pts, 0.36 * s, 0.11 * s, M['bark'])
    pads = []
    for b in range(r.randint(7, 9)):  # branches held out almost flat, tips turned up, each ending in a flat cloud pad
        k = 2 + b % 5; st = pts[k] + (pts[k + 1] - pts[k]) * r.uniform(0, 1); a = la + math.pi + b * 2.4 + r.uniform(-0.4, 0.4)
        L = r.uniform(1.6, 2.8) * s * (1.2 - k * 0.08); out = Vector((math.cos(a), math.sin(a), 0))
        mid = st + out * L * 0.55 + Vector((0, 0, -0.15 * s)); tip = st + out * L + Vector((0, 0, 0.25 * s))
        limb(f'pine_br{seed}_{b}', [st, mid, tip], 0.09 * s, 0.04 * s, M['bark']); pads.append((tip, r.uniform(1.2, 1.6) * s))
    pads.append((pts[-1] + Vector((0, 0, 0.3 * s)), 1.7 * s))
    for i, (c, R) in enumerate(pads):
        under = [(c + Vector((r.uniform(-.55, .55) * R, r.uniform(-.55, .55) * R, r.uniform(-0.05, 0.05) * R)), R * r.uniform(0.45, 0.62), (1.45, 1.25, 0.55)) for _ in range(10)]
        top = [(c + Vector((r.uniform(-.4, .4) * R, r.uniform(-.4, .4) * R, 0.22 * R)), R * r.uniform(0.36, 0.5), (1.4, 1.15, 0.45)) for _ in range(6)]
        blobs(f'pine_pad{seed}_{i}', under, M['pineA']); blobs(f'pine_top{seed}_{i}', top, M['pineB'])

def sugi(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); Ht = r.uniform(17, 23) * s
    lean = Vector((r.uniform(-.03, .03), r.uniform(-.03, .03), 1)).normalized()
    seg(f'sugi_trunk{seed}', (0, 0, 0), tuple(lean * Ht * 0.97), 0.42 * s, M['bark_red'], r2=0.08 * s, segs=10)
    items_a, items_b = [], []; z0 = Ht * r.uniform(0.3, 0.4); n = 26
    for k in range(n):  # stacked clumps that narrow to a point, set a little off the trunk in turn, so the outline is lumpy
        t = k / (n - 1); z = z0 + (Ht - z0) * t; R = (2.1 - 1.7 * t ** 0.9) * s * r.uniform(0.8, 1.1); a = k * 2.4 + r.uniform(-.5, .5)
        c = lean * z + Vector((math.cos(a), math.sin(a), 0)) * R * 0.45
        (items_a if k % 3 else items_b).append((c, R * 0.85, (1.0, 1.0, 0.7)))
        if R > 1.0 * s: items_a.append((c + Vector((math.cos(a + 2.5), math.sin(a + 2.5), -0.1)) * R * 0.7, R * 0.6, (1, 1, 0.7)))
    items_b.append((lean * Ht, 0.45 * s, (1, 1, 2.2)))
    blobs(f'sugi_a{seed}', items_a, M['sugiA']); blobs(f'sugi_b{seed}', items_b, M['sugiB'])
    for k in range(3):  # a few dead lower branch stubs on the bare trunk
        z = r.uniform(3, z0 - 1); a = r.uniform(0, 6.283); seg(f'sugi_stub{seed}_{k}', tuple(lean * z), tuple(lean * z + Vector((math.cos(a), math.sin(a), 0.2)) * 0.9 * s), 0.05 * s, M['bark_red'], r2=0.02 * s)

def sakura(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); fork = Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), 1.9 * s))
    seg(f'sak_trunk{seed}', (0, 0, 0), tuple(fork), 0.34 * s, M['bark_sak'], r2=0.26 * s, segs=10)
    clouds = []
    for b in range(r.randint(3, 4)):  # wide limbs that rise and spread, then arch out level
        a = b * 6.283 / 4 + r.uniform(-.4, .4); out = Vector((math.cos(a), math.sin(a), 0))
        p1 = fork + out * 1.6 * s + Vector((0, 0, 1.4 * s)); p2 = p1 + out * 1.8 * s + Vector((0, 0, 0.5 * s)); p3 = p2 + out * 1.3 * s + Vector((0, 0, -0.2 * s))
        limb(f'sak_limb{seed}_{b}', [fork, p1, p2, p3], 0.2 * s, 0.06 * s, M['bark_sak'])
        for p in (p1, p2, p3): clouds.append(p + Vector((0, 0, 0.5 * s)))
        for j in range(2):
            q = p2 + Vector((math.cos(a + (j - .5) * 1.4), math.sin(a + (j - .5) * 1.4), 0.1)) * 1.3 * s; seg(f'sak_tw{seed}_{b}{j}', tuple(p2), tuple(q), 0.05 * s, M['bark_sak'], r2=0.02 * s); clouds.append(q + Vector((0, 0, 0.4 * s)))
    clouds += [fork + Vector((math.cos(a) * 1.5 * s, math.sin(a) * 1.5 * s, 3.4 * s)) for a in (0, 2.1, 4.2)] + [fork + Vector((0, 0, 4.0 * s))]
    blobs(f'noline_sak_cloudA{seed}', [(c + Vector((r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(-.1, .3))) * s, r.uniform(1.3, 1.75) * s, (1.2, 1.2, 0.85)) for c in clouds], M['sakA'])
    blobs(f'noline_sak_cloudB{seed}', [(c + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 0.45)) * 1 + Vector((0, 0, 0.2 * s)), r.uniform(0.8, 1.1) * s, (1.25, 1.25, 0.6)) for c in clouds[::2]], M['sakB'])
    leaves(f'noline_sakpetal{seed}', [tuple(c + Vector((0, 0, -0.2 * s))) for c in clouds], M['sakB'], n=40, L=0.24 * s, W=0.1 * s, seed=seed, spread=1.9 * s)
    leaves(f'noline_sakpetal2_{seed}', [tuple(c + Vector((0, 0, 0.4 * s))) for c in clouds], M['sakA'], n=30, L=0.24 * s, W=0.1 * s, seed=seed + 1, spread=1.9 * s)

def keyaki(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); fork = Vector((0, 0, 3.0 * s))
    seg(f'key_trunk{seed}', (0, 0, 0), tuple(fork), 0.5 * s, M['bark_grey'], r2=0.38 * s, segs=10)
    crown = []
    for b in range(7):  # limbs sweeping up and out like a broom or a vase
        a = b * 6.283 / 7 + r.uniform(-.3, .3); out = Vector((math.cos(a), math.sin(a), 0)); spread = r.uniform(0.45, 0.75)
        p1 = fork + (out * spread + Vector((0, 0, 1))).normalized() * 3.2 * s; p2 = p1 + (out * (spread + 0.35) + Vector((0, 0, 1))).normalized() * 3.4 * s
        limb(f'key_limb{seed}_{b}', [fork, p1, p2], 0.22 * s, 0.07 * s, M['bark_grey']); crown += [p2, (p1 + p2) / 2 + out * 1.2 * s]
    crown += [fork + Vector((math.cos(a) * 1.6 * s, math.sin(a) * 1.6 * s, 7.4 * s)) for a in (0.5, 2.6, 4.7)]
    blobs(f'key_crownA{seed}', [(c + Vector((0, 0, 0.6 * s)), r.uniform(1.9, 2.5) * s, (1.15, 1.15, 0.72)) for c in crown], M['keyA'])
    blobs(f'key_crownB{seed}', [(c + Vector((r.uniform(-.6, .6) * s, r.uniform(-.6, .6) * s, 1.4 * s)), r.uniform(1.1, 1.6) * s, (1.2, 1.2, 0.6)) for c in crown[::2]], M['keyB'])

def maple(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); tiers = []
    for b in range(3):
        a = r.uniform(0, 6.283); top = Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0)) * s + Vector((0, 0, r.uniform(3.6, 4.6) * s))
        mid = top * 0.5 + Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), 0)) * s; limb(f'map_stem{seed}_{b}', [Vector((0, 0, 0)), mid, top], 0.13 * s, 0.05 * s, M['bark'])
        for z in (0.4, 0.62, 0.82, 1.0): tiers.append((top * z + Vector((r.uniform(-.4, .4), r.uniform(-.4, .4), 0)) * s, (1.1 + (1.0 - z) * 1.6) * s))
    blobs(f'map_tierA{seed}', [(c + Vector((r.uniform(-.5, .5) * R, r.uniform(-.5, .5) * R, 0)), R * r.uniform(0.6, 0.8), (1.5, 1.4, 0.38)) for c, R in tiers for _ in range(2)], M['mapA'])
    blobs(f'map_tierB{seed}', [(c + Vector((0, 0, 0.16 * R)), R * 0.5, (1.4, 1.3, 0.3)) for c, R in tiers], M['mapB'])

def bamboo(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); tops = []
    for k in range(r.randint(14, 22)):
        a = r.uniform(0, 6.283); rr = r.uniform(0, 1.3) * s; base = Vector((math.cos(a) * rr, math.sin(a) * rr, 0)); Ht = r.uniform(6, 9.5) * s
        out = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.05, 0.22); pts = [base]
        for j in range(1, 6):
            t = j / 5; pts.append(base + Vector((0, 0, Ht * t)) + out * Ht * t * t)
        limb(f'noline_bam{seed}_{k}', pts, 0.06 * s, 0.025 * s, M['bamboo']); tops += [tuple(p) for p in pts[3:]]
    leaves(f'noline_bamleaf{seed}', tops, M['bambooL'], n=34, L=0.42 * s, W=0.06 * s, seed=seed, spread=0.6 * s)

def ume(s=1.0, seed=0):
    r = random.Random(seed); M = mats(); pts = [Vector((0, 0, 0))]
    for k in range(4): pts.append(pts[-1] + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 0.8)) * s)
    limb(f'ume_trunk{seed}', pts, 0.16 * s, 0.06 * s, M['bark']); tips = []
    for b in range(6):
        st = pts[r.randint(1, 4)]; a = r.uniform(0, 6.283); tip = st + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, r.uniform(0.2, 0.9))) * s
        limb(f'ume_br{seed}_{b}', [st, (st + tip) / 2 + Vector((0, 0, 0.3 * s)), tip], 0.05 * s, 0.015 * s, M['bark']); tips.append(tuple(tip))
    leaves(f'noline_umeblos{seed}', tips, M['umeA'], n=60, L=0.16 * s, W=0.1 * s, seed=seed, spread=0.8 * s)

KINDS = {'pine': pine, 'sugi': sugi, 'sakura': sakura, 'keyaki': keyaki, 'maple': maple, 'bamboo': bamboo, 'ume': ume}
# library names: the town already uses pine_0.., sugi_0.., sakura_0.., maple_0.., leaf_0.. (leaf = keyaki now)
TREES = {f'{k}_{i}': (k, s) for k, s, n in [('pine', 1.0, 4), ('maple', 1.15, 2), ('sakura', 1.0, 3), ('sugi', 1.0, 3), ('keyaki', 0.9, 2), ('bamboo', 1.0, 2), ('ume', 1.4, 2)] for i in range(n)}
ALIAS = {'leaf_0': 'keyaki_0', 'leaf_1': 'keyaki_1', 'leaf_2': 'keyaki_0'}

def build(kind, s=1.0, seed=0):
    KINDS['keyaki' if kind == 'leaf' else kind](s, seed)

def at(x, y, s=1.0, kind='pine', seed=0, z=0.0, **_):
    """Build a tree standing at (x, y, z) (drop-in for inklib.tree inside the town's models)."""
    from inklib import Capture
    with Capture() as cp: build(kind, s, seed)
    for o in cp.objs: o.location = (o.location[0] + x, o.location[1] + y, o.location[2] + z)
    return cp.objs
