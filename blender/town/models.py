# Reusable town models for the Japan in Ink town map. Every model is built once at the origin (front facing -y, ground z=0)
# into its own collection that is not in the scene, and the town places it many times as a collection instance.
import math, random
import bpy
from mathutils import Vector
from inklib import ink, C, INK, box, cyl, sphere, poly, seg, gable_roof, hip_roof, tree, lantern, Capture, srgb

M = {}
def mats():
    if M: return M
    M.update(
        plaster=ink('t_plaster', (0.90, 0.87, 0.80), shade=0.3, grain='plaster'),
        plaster2=ink('t_plaster2', (0.84, 0.80, 0.72), shade=0.3, grain='plaster'),
        mud=ink('t_mud', (0.76, 0.68, 0.55), shade=0.3, grain='plaster'),
        wood=ink('t_wood', (0.46, 0.38, 0.31), shade=0.3, grain='wood'),
        wood2=ink('t_wood2', (0.58, 0.49, 0.40), shade=0.3, grain='wood'),
        dark=ink('t_dark', C['darkwood'], shade=0.2, grain='wood'),
        tile=ink('t_tile', C['tile'], shade=0.35),
        tile2=ink('t_tile2', (0.40, 0.43, 0.48), shade=0.35),
        shingle=ink('t_shingle', (0.47, 0.43, 0.38), shade=0.35, grain='wood'),
        thatch=ink('t_thatch', C['thatch'], shade=0.4, grain='thatch', wash=0.12),
        stone=ink('t_stone', (0.66, 0.66, 0.63), shade=0.35, grain='stone'),
        black=ink('t_black', (0.20, 0.20, 0.21), shade=0.25),
        shoji=ink('t_shoji', (0.94, 0.92, 0.86), shade=0.15),
        n_indigo=ink('t_n_indigo', (0.26, 0.33, 0.48), shade=0.2, wash=0.15),
        n_white=ink('t_n_white', (0.93, 0.91, 0.86), shade=0.2, wash=0.15),
        n_brown=ink('t_n_brown', (0.46, 0.33, 0.24), shade=0.2, wash=0.15),
        n_red=ink('t_n_red', (0.78, 0.30, 0.22), shade=0.2, wash=0.15),
        sign=ink('t_sign', (0.80, 0.72, 0.58), shade=0.2, grain='wood'),
    )
    return M

def slats(name, x0, x1, z0, z1, y, step, wd, mat, axis='x'):
    """A lattice of thin vertical bars in one mesh (shop fronts, windows, fences)."""
    vs, fs = [], []; n = max(1, int((x1 - x0) / step))
    for i in range(n + 1):
        u = x0 + (x1 - x0) * i / n; k = len(vs)
        for (a, b) in ((u - wd / 2, y - wd / 2), (u + wd / 2, y - wd / 2), (u + wd / 2, y + wd / 2), (u - wd / 2, y + wd / 2)):
            vs += [(a, b, z0) if axis == 'x' else (b, a, z0)]
        for (a, b) in ((u - wd / 2, y - wd / 2), (u + wd / 2, y - wd / 2), (u + wd / 2, y + wd / 2), (u - wd / 2, y + wd / 2)):
            vs += [(a, b, z1) if axis == 'x' else (b, a, z1)]
        fs += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    return poly(name, vs, fs, mat)

def pent(name, w, y0, z0, depth, drop, mat, th=0.08):
    """Single-slope eave (hisashi) along the front: from the wall at height z0, out by depth, down by drop."""
    hw = w / 2
    vs = [(-hw, y0, z0), (hw, y0, z0), (hw, y0 - depth, z0 - drop), (-hw, y0 - depth, z0 - drop)]
    vs += [(x, y, z - th) for x, y, z in vs]
    return poly(name, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)

def machiya(w, d, two=False, shop=True, noren='n_indigo', roof='tile', udatsu=False, lantern_=False, balcony=False, seed=0):
    m = mats(); r = random.Random(seed)
    H = 5.4 if two else 3.3
    fy = -d / 2
    box('m_body', (0, 0, H / 2), (w, d, H), m['plaster'])
    box('m_base', (0, 0, 0.12), (w + 0.06, d + 0.06, 0.24), m['stone'])
    for sx in (-1, 1):
        for sy in (-1, 1): box('m_post', (sx * (w / 2 - 0.07), sy * (d / 2 - 0.07), H / 2), (0.17, 0.17, H), m['dark'])
    # ground floor front: wood wall, lattice, door with curtain
    box('m_front', (0, fy - 0.02, 1.32), (w - 0.25, 0.05, 2.4), m['wood'])
    door = r.uniform(-w / 4, w / 4)
    box('m_door', (door, fy - 0.05, 1.05), (1.3, 0.04, 2.0), m['black'])
    slats('m_lattice', -w / 2 + 0.3, door - 0.8, 0.35, 2.35, fy - 0.07, 0.12, 0.045, m['dark'])
    slats('m_lattice2', door + 0.8, w / 2 - 0.3, 0.35, 2.35, fy - 0.07, 0.12, 0.045, m['dark'])
    box('m_beam', (0, fy - 0.06, 2.58), (w, 0.14, 0.18), m['dark'])
    if shop:
        box('m_noren', (door, fy - 0.11, 2.05), (1.4, 0.02, 0.75), m[noren])
        for k in (-1, 0, 1): box('m_noren_slit', (door + k * 0.35, fy - 0.125, 1.85), (0.03, 0.01, 0.4), m['plaster'])
    pent('m_hisashi', w + 0.3, fy, 2.95, 1.0, 0.35, m['tile2' if roof == 'tile' else 'shingle'])
    if two:
        # upper floor: clay-barred mushiko window, plaster
        box('m_mushi', (0, fy - 0.03, 4.15), (w * 0.62, 0.05, 0.85), m['black'])
        slats('m_mushibars', -w * 0.3, w * 0.3, 3.75, 4.55, fy - 0.07, 0.22, 0.09, m['plaster2'])
        if udatsu:
            for sx in (-1, 1):
                box('m_udatsu', (sx * (w / 2 - 0.15), fy - 0.45, 3.7), (0.3, 1.0, 1.6), m['plaster'])
                pent('m_udatsu_cap', 0.5, fy + 0.05, 4.6, 1.1, 0.12, m['tile2']).location.x = sx * (w / 2 - 0.15)
        if balcony:
            box('m_balc', (0, fy - 0.55, 3.15), (w - 0.4, 1.1, 0.1), m['wood'])
            slats('m_balc_rail', -w / 2 + 0.3, w / 2 - 0.3, 3.2, 3.95, fy - 1.08, 0.18, 0.05, m['dark'])
            box('m_balc_top', (0, fy - 1.08, 3.97), (w - 0.5, 0.08, 0.06), m['dark'])
            box('m_shoji_up', (0, fy - 0.02, 4.3), (w * 0.7, 0.04, 1.4), m['shoji'])
    else:
        box('m_band', (0, fy - 0.03, 3.0), (w, 0.04, 0.5), m['plaster'])
    if shop and r.random() < 0.7:
        box('m_sign', (r.uniform(-w / 4, w / 4), fy - 1.05, 2.45 if not two else 3.35), (1.4 if not two else 1.8, 0.06, 0.45), m['sign'])
    if lantern_:
        lantern(door + 0.9, fy - 0.75, 2.1, red=r.random() < 0.5, hang=True, s=0.8)
    rt = m['tile'] if roof == 'tile' else m['shingle']
    gable_roof('m_roof', 0, 0, w, d, H, d * 0.2, 0.45, rt, axis='x', ribs=(roof == 'tile'))
    if roof != 'tile':
        for k in range(4): box('m_roofstone', (-w / 2 + (k + 0.5) * w / 4, -d * 0.25, H + d * 0.1 + 0.1), (0.2, 0.2, 0.14), m['stone'])
    box('m_backdoor', (r.uniform(-w / 3, w / 3), d / 2 + 0.02, 0.95), (0.9, 0.04, 1.8), m['dark'])

def kura(w=5.0, d=6.5):
    m = mats(); H = 6.2; fy = -d / 2
    box('k_body', (0, 0, H / 2), (w, d, H), ink('t_kura', (0.95, 0.93, 0.88), shade=0.3, grain='plaster'))
    box('k_base', (0, 0, 0.7), (w + 0.08, d + 0.08, 1.4), ink('t_namako', (0.30, 0.31, 0.33), shade=0.25, grain='stone'))
    box('k_door', (0, fy - 0.06, 1.3), (1.3, 0.12, 2.2), m['black'])
    box('k_win', (0, fy - 0.06, 4.4), (0.9, 0.12, 0.9), m['black'])
    for sx in (-1, 1): box('k_shutter', (sx * 0.75, fy - 0.09, 4.4), (0.5, 0.1, 1.0), ink('t_kura', (0.95, 0.93, 0.88), shade=0.3, grain='plaster'))
    pent('k_hisashi', 2.0, fy, 2.75, 0.7, 0.2, m['tile2'])
    gable_roof('k_roof', 0, 0, w, d, H, 1.7, 0.55, m['tile'], axis='y')

def farmhouse(w=10.0, d=7.0, seed=0):
    m = mats(); r = random.Random(seed); H = 2.5; fy = -d / 2
    box('f_body', (0, 0, H / 2), (w, d, H), m['mud'])
    for i in range(int(w / 1.8) + 1): box('f_post', (-w / 2 + i * w / int(w / 1.8), fy - 0.04, H / 2), (0.16, 0.12, H), m['dark'])
    box('f_door', (r.uniform(-w / 4, w / 4), fy - 0.05, 0.95), (1.6, 0.04, 1.9), m['black'])
    box('f_engawa', (0, fy - 0.5, 0.42), (w * 0.6, 0.9, 0.08), m['wood2'])
    box('f_shoji', (w * 0.2, fy - 0.03, 1.3), (w * 0.35, 0.04, 1.6), m['shoji'])
    hip_roof('f_roof', 0, 0, w, d, H, 3.4, 0.9, m['thatch'], flare=0.05, ribs=False)
    box('f_ridge', (0, 0, H + 3.45), (w * 0.45, 0.6, 0.35), m['dark'])

def samurai_wall(L=22.0, gate=False, seed=0):
    m = mats(); r = random.Random(seed)
    xs = [(-L / 2, -2.4), (2.4, L / 2)] if gate else [(-L / 2, L / 2)]
    for a, b in xs:
        cx, lw = (a + b) / 2, b - a
        box('s_base', (cx, 0, 0.3), (lw, 0.8, 0.6), m['stone'])
        box('s_wall', (cx, 0, 1.6), (lw, 0.45, 2.0), m['plaster'])
        box('s_band', (cx, -0.24, 1.2), (lw, 0.02, 0.08), m['dark'])
        gable_roof('s_cap', cx, 0, lw, 0.5, 2.65, 0.3, 0.3, m['tile2'], axis='x', ribs=False)
    if gate:
        for sx in (-1, 1): box('s_gpost', (sx * 2.2, 0, 1.9), (0.35, 0.4, 3.8), m['dark'])
        box('s_gbeam', (0, 0, 3.65), (4.8, 0.45, 0.3), m['dark'])
        for sx in (-1, 1): box('s_gdoor', (sx * 0.95, 0.05, 1.6), (1.85, 0.12, 3.1), m['wood'])
        gable_roof('s_groof', 0, 0, 5.4, 2.2, 3.9, 0.9, 0.5, m['tile'], axis='x', ribs=True)
    # residence behind the wall
    hw, hd = r.uniform(11, 14), r.uniform(8, 10)
    box('s_house', (r.uniform(-2, 2), 8.5, 1.7), (hw, hd, 3.0), m['plaster'])
    box('s_house_shoji', (0, 8.5 - hd / 2 - 0.03, 1.4), (hw * 0.7, 0.04, 1.6), m['shoji'])
    hip_roof('s_hroof', 0, 8.5, hw, hd, 3.2, 2.8, 0.9, m['tile'], flare=0.3, ribs=False)
    tree(L * 0.3 * (1 if r.random() < 0.5 else -1), 3.0, 0.8, 'pine', seed=7000 + seed)

def shed(w=4.0, d=3.5, seed=0):
    m = mats(); H = 2.3
    box('h_body', (0, 0, H / 2), (w, d, H), m['wood2'])
    slats('h_boards', -w / 2, w / 2, 0.0, H, -d / 2 - 0.02, 0.35, 0.03, m['dark'])
    box('h_door', (0, -d / 2 - 0.04, 0.85), (1.0, 0.04, 1.7), m['black'])
    gable_roof('h_roof', 0, 0, w, d, H, 0.9, 0.35, m['shingle'], axis='x', ribs=False)
    for k in range(3): box('h_stone', (-w / 2 + (k + 0.5) * w / 3, -d * 0.25, H + 0.55), (0.22, 0.22, 0.15), m['stone'])

VARIANTS = {
    # name: (builder, kwargs, width along the road, depth)
    'machiya_a': (machiya, dict(w=6.0, d=10.0, noren='n_indigo', seed=1), 6.0, 10.0),
    'machiya_b': (machiya, dict(w=7.5, d=11.0, noren='n_white', lantern_=True, seed=2), 7.5, 11.0),
    'machiya_c': (machiya, dict(w=6.5, d=10.0, shop=False, roof='shingle', seed=3), 6.5, 10.0),
    'machiya2_a': (machiya, dict(w=7.0, d=11.0, two=True, noren='n_brown', udatsu=True, seed=4), 7.0, 11.0),
    'machiya2_b': (machiya, dict(w=8.5, d=12.0, two=True, noren='n_indigo', lantern_=True, seed=5), 8.5, 12.0),
    'machiya2_c': (machiya, dict(w=9.0, d=12.0, two=True, noren='n_red', balcony=True, seed=6), 9.0, 12.0),
    'inn': (machiya, dict(w=12.0, d=13.0, two=True, noren='n_white', balcony=True, lantern_=True, udatsu=True, seed=7), 12.0, 13.0),
    'kura': (kura, dict(), 5.0, 6.5),
    'farmhouse_a': (farmhouse, dict(w=10.0, d=7.0, seed=8), 10.0, 7.0),
    'farmhouse_b': (farmhouse, dict(w=12.0, d=8.0, seed=9), 12.0, 8.0),
    'shed': (shed, dict(), 4.0, 3.5),
    'samurai_wall': (samurai_wall, dict(L=22.0, seed=10), 22.0, 14.0),
    'samurai_gate': (samurai_wall, dict(L=22.0, gate=True, seed=11), 22.0, 14.0),
}
TREES = {f'{k}_{i}': (k, s) for k, s, n in [('pine', 1.3, 3), ('maple', 1.2, 2), ('sakura', 1.25, 2), ('sugi', 1.15, 3), ('leaf', 1.3, 3)] for i in range(n)}

def to_collection(name, objs):
    col = bpy.data.collections.new(name)
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col

def library():
    """Build every variant once; returns {name: collection}. The collections are kept under one hidden 'Library' collection."""
    lib = {}
    for name, (fn, kw, _, _) in VARIANTS.items():
        with Capture() as cp: fn(**kw)
        lib[name] = to_collection('lib_' + name, cp.objs)
    for i, (name, (kind, s)) in enumerate(TREES.items()):
        with Capture() as cp: tree(0, 0, s, kind, seed=8000 + i * 7)
        lib[name] = to_collection('lib_' + name, cp.objs)
    return lib

def instance(lib, name, loc, rot, scale=1.0, coll=None):
    ob = bpy.data.objects.new(f'{name}@{loc[0]:.0f},{loc[1]:.0f}', None)
    ob.instance_type = 'COLLECTION'; ob.instance_collection = lib[name]
    ob.location = loc; ob.rotation_euler = (0, 0, rot); ob.scale = (scale, scale, scale)
    coll.objects.link(ob)
    return ob

def bridge(name, p0, p1, width=6.0, rise=2.2, z0=0.0):
    """Arched wooden bridge from p0 to p1 (2D points), deck rising by `rise` in the middle, posts into the river, railings."""
    m = mats(); a, b = Vector((*p0, 0)), Vector((*p1, 0)); d = b - a; L = d.length; u = d.normalized(); n = Vector((-u.y, u.x, 0))
    N = 24; vs, fs = [], []
    for i in range(N + 1):
        t = i / N; c = a + d * t; z = z0 + rise * math.sin(math.pi * t)
        for s_ in (-1, 1): vs.append(tuple(c + n * s_ * width / 2 + Vector((0, 0, z))))
        for s_ in (-1, 1): vs.append(tuple(c + n * s_ * width / 2 + Vector((0, 0, z - 0.35))))
        if i:
            k = 4 * i; fs += [(k - 4, k - 3, k + 1, k), (k - 2, k + 2, k + 3, k - 1), (k - 4, k, k + 2, k - 2), (k - 3, k - 1, k + 3, k + 1)]
    poly(name + '_deck', vs, fs, m['wood2'])
    for i in range(1, N, 3):
        t = i / N; c = a + d * t; z = z0 + rise * math.sin(math.pi * t)
        for s_ in (-1, 1):
            seg(f'{name}_pile{i}{s_}', tuple(c + n * s_ * (width / 2 - 0.3) + Vector((0, 0, -3.0))), tuple(c + n * s_ * (width / 2 - 0.3) + Vector((0, 0, z - 0.3))), 0.18, m['dark'], segs=8)
        seg(f'{name}_cross{i}', tuple(c + n * (width / 2 - 0.3) + Vector((0, 0, z - 0.6))), tuple(c - n * (width / 2 - 0.3) + Vector((0, 0, z - 0.6))), 0.1, m['dark'], segs=6)
    for s_ in (-1, 1):
        pts = [a + d * (i / N) + n * s_ * (width / 2 - 0.1) + Vector((0, 0, z0 + rise * math.sin(math.pi * i / N) + 0.95)) for i in range(N + 1)]
        for i in range(N): seg(f'{name}_rail{s_}_{i}', tuple(pts[i]), tuple(pts[i + 1]), 0.06, ink('t_verm', (0.78, 0.34, 0.24), shade=0.3), segs=6)
        for i in range(0, N + 1, 2):
            p = pts[i]; seg(f'{name}_bal{s_}_{i}', tuple(p - Vector((0, 0, 0.95))), tuple(p), 0.06, ink('t_verm', (0.78, 0.34, 0.24), shade=0.3), segs=6)
        for i in (0, N):
            p = pts[i]; sphere(f'{name}_giboshi{s_}{i}', tuple(p + Vector((0, 0, 0.22))), 0.16, ink('t_bronze', (0.42, 0.46, 0.40), shade=0.35), scale=(1, 1, 1.4), sub=2)
