"""The river and harbour as in Hiroshige's ferry prints: rows of wooden piles standing in the water in front of the stone
embankments, stone steps down to the water with boats moored at them, long cargo boats piled with straw bales and barrels,
boatmen poling, ferries full of passengers, and big white-sailed coastal cargo ships (bezaisen) out in the harbour.
"""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from inklib import ink, C, box, cyl, poly, seg, _obj
import models

def M():
    m = models.mats()
    return dict(m, pile=ink('t_pile', (0.36, 0.31, 0.27), shade=0.3, grain='wood'), hull=ink('t_hull', (0.44, 0.36, 0.29), shade=0.3, grain='wood'),
                hull2=ink('t_hull2', (0.30, 0.26, 0.23), shade=0.25, grain='wood'), straw=ink('t_bale', C['straw'], shade=0.35, grain='thatch'),
                sail=ink('t_sail', (0.94, 0.92, 0.87), shade=0.25, wash=0.12), seam=ink('t_seam', (0.70, 0.67, 0.62), shade=0.1),
                step=ink('t_steps', (0.64, 0.63, 0.60), shade=0.4, grain='stone'), mat=ink('t_rushmat', (0.66, 0.58, 0.42), shade=0.3, grain='thatch'),
                barrel=ink('t_barrel', (0.62, 0.50, 0.36), shade=0.3, grain='wood'), red=ink('t_n_red', (0.78, 0.30, 0.22), shade=0.2, wash=0.15))

def merged_boxes(name, items, mat):
    """Many boxes as one mesh: items = [(centre, size, angle_z), ...]."""
    bm = bmesh.new()
    for c, s, a in items:
        m = Matrix.Translation(Vector(c)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((*s, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return _obj(name, me, (0, 0, 0), (0, 0, 0), mat, 'World', False)

def hull(name, L, W, H, mat, rise=0.5):
    """Flat-bottomed plank hull: pointed raised bow at +x, square stern."""
    vs = []; xs = (-L / 2, -L / 4, 0, L / 4, L / 2 - 1.2, L / 2)
    for x in xs:
        bow = x >= L / 2 - 1.2; hw = W / 2 * (0.12 if x == L / 2 else 0.8 if bow else 1.0); z0 = rise if x == L / 2 else rise * 0.3 if bow else 0.0
        vs += [(x, -hw, z0 + H), (x, hw, z0 + H), (x, hw * 0.75, z0), (x, -hw * 0.75, z0)]
    fs = []
    for i in range(len(xs) - 1):
        a, b = 4 * i, 4 * (i + 1); fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
    n = 4 * (len(xs) - 1); fs += [(0, 1, 2, 3), (n + 3, n + 2, n + 1, n)]
    return poly(name, vs, fs, mat)

def cargo_boat(seed=0):
    """Long river cargo boat (takasebune) piled with straw rice bales, or barrels of sake and soy, under a rush mat."""
    r = random.Random(seed); m = M(); L, W = 11.0, 2.4
    hull('cb_hull', L, W, 0.7, m['hull']); box('cb_gun', (0, 0, 0.68), (L * 0.8, W * 1.02, 0.08), m['hull2'])
    box('cb_deck', (0, 0, 0.62), (L * 0.78, W * 0.95, 0.04), m['wood'])
    if seed % 3 != 2:  # a pyramid of bales lying across the boat, the way they were stacked in the prints
        k = 0
        for j, n in enumerate((6, 5, 4, 2)):
            for i in range(n):
                x = (i - (n - 1) / 2) * 0.82 - 0.6; cyl(f'cb_bale{k}', (x, 0, 0.98 + j * 0.56), 0.34, 2.0, m['straw'], rot=(math.pi / 2, 0, 0), seg=12); k += 1
        for i in range(3): seg(f'cb_rope{i}', (-3.0 + i * 2.4, -1.05, 0.7), (-3.0 + i * 2.4, 1.05, 0.7 + 0.0), 0.03, m['dark'], segs=4)
    else:
        for i in range(4):
            for j in range(2): cyl(f'cb_bar{i}{j}', (-2.6 + i * 1.1, (j - 0.5) * 1.0, 1.05), 0.42, 0.85, m['barrel'], seg=12)
        for i in range(3): cyl(f'cb_bar2{i}', (-2.0 + i * 1.1, 0, 1.9), 0.42, 0.85, m['barrel'], seg=12)
        box('cb_label', (-2.6, -0.43, 1.1), (0.3, 0.02, 0.4), m['red'])
    seg('cb_pole', (-L / 2 + 0.6, 0.9, 0.75), (L / 2 - 1.0, 0.95, 0.9), 0.03, m['wood2'], segs=5)  # pole laid along the gunwale

def ferry(seed=0):
    """Open passenger ferry (watashi-bune): a long low hull with thwarts; passengers are added as people."""
    m = M(); L, W = 9.0, 2.0
    hull('fy_hull', L, W, 0.55, m['hull']); box('fy_gun', (0, 0, 0.53), (L * 0.8, W * 1.02, 0.07), m['hull2'])
    for i in range(4): box(f'fy_thwart{i}', (-2.6 + i * 1.6, 0, 0.42), (0.18, W * 0.9, 0.05), m['wood2'])
    box('fy_floor', (0, 0, 0.2), (L * 0.75, W * 0.7, 0.03), m['wood'])

def bezaisen(seed=0):
    """Coastal cargo ship (bezaisen): deep curved hull, high stern, one tall mast with a huge square sail of cloth strips."""
    r = random.Random(seed); m = M(); L, W = 24.0, 6.5
    vs = []; xs = [-L / 2, -L / 2 + 2, -L / 4, 0, L / 4, L / 2 - 3, L / 2]
    for x in xs:
        t = (x + L / 2) / L; hw = W / 2 * (0.15 if x == L / 2 else 0.6 if x > L / 2 - 4 else 0.82 if x == -L / 2 else 1.0)
        top = 2.6 + 1.6 * (1 - t) ** 3 + 2.2 * max(0, t - 0.8) * 5; keel = -1.4 + 0.9 * max(0, t - 0.75) * 4 + 0.5 * (1 - t) ** 4
        vs += [(x, -hw, top), (x, hw, top), (x, hw * 0.55, keel), (x, -hw * 0.55, keel)]
    fs = []
    for i in range(len(xs) - 1):
        a, b = 4 * i, 4 * (i + 1); fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
    n = 4 * (len(xs) - 1); fs += [(0, 1, 2, 3), (n + 3, n + 2, n + 1, n)]
    poly('bz_hull', vs, fs, m['hull'])
    box('bz_wale', (0, 0, 2.6), (L * 0.85, W * 1.04, 0.25), m['hull2']); box('bz_deck', (-1, 0, 2.5), (L * 0.75, W * 0.9, 0.05), m['wood'])
    box('bz_house', (-L / 2 + 3.2, 0, 3.6), (4.0, W * 0.75, 2.0), m['wood2']); box('bz_house_roof', (-L / 2 + 3.2, 0, 4.7), (4.6, W * 0.85, 0.2), m['hull2'])
    seg('bz_rudder', (-L / 2 - 0.3, 0, 3.4), (-L / 2 - 1.4, 0, -1.2), 0.25, m['hull2'], segs=6)
    mast = (1.0, 0, 2.5); H = 19.0; seg('bz_mast', mast, (1.0, 0, 2.5 + H), 0.28, m['dark'], segs=8, r2=0.18)
    if seed % 3 == 2:  # at anchor: sail lowered and furled on its yard
        cyl('bz_furled', (1.0, 0, 4.2), 0.45, 13.0, m['sail'], rot=(math.pi / 2, 0, 0), seg=10)
    else:
        sw, sh = 13.0, 14.5; top = 2.5 + H - 1.0; bow = 0.9  # the sail bellies forward a little
        cyl('bz_yard', (1.3, 0, top + 0.15), 0.16, sw + 1.2, m['dark'], rot=(math.pi / 2, 0, 0), seg=6)
        nx, nz = 10, 6; vs, fs = [], []
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = i / nx, j / nz; vs.append((1.3 + bow * math.sin(math.pi * u) * math.sin(math.pi * (0.2 + 0.8 * v)), (u - 0.5) * sw, top - v * sh))
        for j in range(nz):
            for i in range(nx): a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
        poly('bz_sail', vs, fs, m['sail'], smooth=True)
        for i in range(1, nx):  # seams between the cloth strips, drawn as thin dark strips just in front of the sail
            u = i / nx; pts = [(1.32 + bow * math.sin(math.pi * u) * math.sin(math.pi * (0.2 + 0.8 * j / nz)), (u - 0.5) * sw, top - j / nz * sh) for j in range(nz + 1)]
            for j in range(nz): seg(f'noline_bz_seam{i}_{j}', pts[j], pts[j + 1], 0.05, m['seam'], segs=3)
        for s_ in (-1, 1): seg(f'bz_sheet{s_}', (1.3, s_ * sw / 2, top - sh), (-L / 2 + 3, s_ * 1.5, 3.0), 0.03, m['dark'], segs=4)
    seg('bz_stay', (1.0, 0, 2.5 + H), (L / 2 + 0.5, 0, 4.6), 0.04, m['dark'], segs=4)

LIB_ITEMS = {'cargo_boat_0': (cargo_boat, {'seed': 0}), 'cargo_boat_1': (cargo_boat, {'seed': 1}), 'cargo_boat_2': (cargo_boat, {'seed': 2}),
             'ferry_0': (ferry, {'seed': 0}), 'bezaisen_0': (bezaisen, {'seed': 0}), 'bezaisen_1': (bezaisen, {'seed': 1}), 'bezaisen_2': (bezaisen, {'seed': 2})}

def library(lib):
    from inklib import Capture
    for name, (fn, kw) in LIB_ITEMS.items():
        with Capture() as cp: fn(**kw)
        lib[name] = models.to_collection('lib_' + name, cp.objs)
    models.sweep()

def build(T, lib):
    """Piles, water steps, moored and moving boats with their boatmen, ferries with passengers, ships in the harbour."""
    import crowd
    rnd = random.Random(31); m = M(); col = bpy.data.collections.new('Waterfront'); bpy.context.scene.collection.children.link(col)
    RW = T.RIVER_W; piles, steps = [], []; nb = 0; cams = T.cam_clear()
    bridges = [(bx, (by0 + by1) / 2) for _, (bx, by0), (_, by1) in T.BRIDGES]
    def near_bridge(p, r=14): return any(abs(p[0] - bx) < r and abs(p[1] - by) < 30 for bx, by in bridges)
    def boatman(x, y, z, face, move=None, kind='boatman'):
        if kind not in crowd.POSES: kind = 'craftsman'
        return crowd.spawn(kind, 'stand', x, y, z, face, 1.62, bpy.data.collections['Crowds'], move=move, rnd=rnd)
    for i in range(len(T.RIVER) - 1):
        a, b = np.array(T.RIVER[i], float), np.array(T.RIVER[i + 1], float)
        if max(abs(a[0]), abs(b[0])) > 700: continue
        d = b - a; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]]); ang = math.atan2(u[1], u[0])
        for s in (-1, 1):
            k = 1.0; run = rnd.uniform(8, 22)
            while k < L - 1:
                p = a + u * k; wall = p + n * s * (RW / 2 - 0.45)
                if near_bridge(p): k += 2; continue
                if run <= 0:  # a gap; every other gap is a flight of stone steps down to the water with a boat moored at it
                    if rnd.random() < 0.55:
                        for st in range(5):
                            c = p + n * s * (RW / 2 - 0.4 - st * 0.42)
                            steps.append(((c[0], c[1], -0.1 - st * 0.19), (3.2, 0.44, 0.2 + 0.0), ang))
                        bp = p + u * 6.0 + n * s * (RW / 2 - 2.0)
                        T.place(lib, rnd.choice(['cargo_boat_0', 'cargo_boat_1', 'cargo_boat_2', 'boat_0']), bp[0], bp[1], ang + (0 if rnd.random() < 0.5 else math.pi), col, z=-1.05); nb += 1
                        c = p + n * s * (RW / 2 + 1.5); crowd.spawn(rnd.choice(['craftsman', 'wood_porter', 'water_seller', 'merchant_grey']), 'stand', c[0], c[1], T.hz(*c), -n * s, 1.62, bpy.data.collections['Crowds'], rnd=rnd)
                    k += rnd.uniform(4, 7); run = rnd.uniform(8, 24); continue
                for j in range(int(rnd.uniform(1, 3))):  # piles stand in a slightly ragged double row, a few leaning
                    q = wall - n * s * (j * 0.28 + rnd.uniform(0, 0.08)) + u * rnd.uniform(-0.05, 0.05); top = rnd.uniform(-0.25, 0.45)
                    piles.append(((q[0], q[1], (top - 1.6) / 2), (0.2, 0.2, top + 1.6), ang + rnd.uniform(-0.2, 0.2)))
                k += 0.34; run -= 0.34
    if piles: merged_boxes('embank_piles', piles, m['pile'])
    if steps: merged_boxes('embank_steps', steps, m['step'])
    # boats on the river: cargo boats poled along by boatmen, ferries crossing with passengers
    for k, (p, u) in enumerate(T.road_points(T.RIVER, 26.0)):
        if abs(p[0]) > 680 or near_bridge(p, 10) or T.near_cam(p, cams, 22): continue
        n = np.array([-u[1], u[0]]); lane = rnd.choice((-1, 1)); c = p + n * lane * rnd.uniform(2.5, 5.0); dirn = rnd.choice((-1, 1)); ang = math.atan2(u[1], u[0]) + (0 if dirn > 0 else math.pi)
        v = u * dirn * rnd.uniform(0.5, 0.9); r_ = rnd.random()
        if r_ < 0.55:
            name = rnd.choice(['cargo_boat_0', 'cargo_boat_1', 'cargo_boat_2']); ob = T.place(lib, name, c[0], c[1], ang, col, z=-1.05)
            stern = c - u * dirn * 4.3; boatman(stern[0], stern[1], -0.4, u * dirn, move=tuple(v))
        elif r_ < 0.8:
            ob = T.place(lib, 'ferry_0', c[0], c[1], ang, col, z=-1.05); stern = c - u * dirn * 3.6; boatman(stern[0], stern[1], -0.5, u * dirn, move=tuple(v))
            for j in range(rnd.randint(4, 7)):
                q = c + u * dirn * (-2.4 + j * 0.75) + n * rnd.uniform(-0.4, 0.4)
                crowd.spawn(rnd.choice(crowd.KNEEL + ['samurai_kasa', 'woman_umbrella', 'farmer_mino', 'traveller']), 'kneel', q[0], q[1], -0.62, u * dirn * rnd.choice((1, -1)), 1.6, bpy.data.collections['Crowds'], move=tuple(v), rnd=rnd)
        else:
            ob = T.place(lib, 'boat_' + str(k % 2), c[0], c[1], ang, col, z=-1.05); stern = c - u * dirn * 2.8; boatman(stern[0], stern[1], -0.5, u * dirn, move=tuple(v))
        if ob is not None:
            T0 = (T.NF - 1) / T.FPS; ob.keyframe_insert('location', frame=1); ob.location = (ob.location[0] + v[0] * T0, ob.location[1] + v[1] * T0, ob.location[2]); ob.keyframe_insert('location', frame=T.NF)
            ob.location = (c[0], c[1], -1.05); nb += 1
    # a cargo boat poled past close in front of the print_bridge camera, low in the frame like the boats under Hiroshige's bridges
    bx, by = -13.0, -225.6; v = np.array([0.55, 0.0]); T0 = (T.NF - 1) / T.FPS
    ob = T.place(lib, 'cargo_boat_1', bx, by, 0.0, col, z=-1.05)
    ob.keyframe_insert('location', frame=1); ob.location = (bx + v[0] * T0, by, -1.05); ob.keyframe_insert('location', frame=T.NF); ob.location = (bx, by, -1.05)
    boatman(bx - 4.3, by, -0.4, (1, 0), move=tuple(v))
    # the ferry of the print view: a boat full of passengers crossing right in front of the camera
    fx, fy = 171.5, -265.6; ang = math.atan2(-60, 280); u = np.array([math.cos(ang), math.sin(ang)]); n = np.array([-u[1], u[0]]); v = u * 0.45
    ob = T.place(lib, 'ferry_0', fx, fy, ang, col, z=-1.05); T0 = (T.NF - 1) / T.FPS
    ob.keyframe_insert('location', frame=1); ob.location = (fx + v[0] * T0, fy + v[1] * T0, -1.05); ob.keyframe_insert('location', frame=T.NF); ob.location = (fx, fy, -1.05)
    stern = np.array([fx, fy]) - u * 3.7; boatman(stern[0], stern[1], -0.5, u, move=tuple(v))
    for j, k in enumerate(['samurai_kasa', 'woman_umbrella', 'merchant_grey', 'woman', 'traveller', 'monk', 'woman_bundle', 'farmer_mino']):
        q = np.array([fx, fy]) + u * (-2.6 + j * 0.72) + n * (0.35 if j % 2 else -0.35)
        crowd.spawn(k if k in crowd.POSES else 'merchant', 'kneel' if crowd.has(k, 'kneel') else 'stand', q[0], q[1], -0.62 if crowd.has(k, 'kneel') else -0.45, u * (1 if j % 3 else -1), 1.6, bpy.data.collections['Crowds'], move=tuple(v), rnd=rnd)
    # second boats low in the frame of the two river prints, as in the woodblock views: a cargo boat beside the ferry,
    # a small ferry with passengers passing under the camera of print_bridge
    for (bx, by, kind, sp, people) in ((166.0, -270.8, 'cargo_boat_0', 0.35, []), (-18.5, -228.7, 'ferry_0', 0.5, ['woman_umbrella', 'merchant', 'farmer_mino', 'woman'])):
        ang = math.atan2(-60, 280) if bx > 0 else 0.0; u = np.array([math.cos(ang), math.sin(ang)]); n_ = np.array([-u[1], u[0]]); v = u * sp
        ob = T.place(lib, kind, bx, by, ang, col, z=-1.05)
        ob.keyframe_insert('location', frame=1); ob.location = (bx + v[0] * T0, by + v[1] * T0, -1.05); ob.keyframe_insert('location', frame=T.NF); ob.location = (bx, by, -1.05)
        st = np.array([bx, by]) - u * 3.7; boatman(st[0], st[1], -0.5, u, move=tuple(v))
        for j, k in enumerate(people):
            q = np.array([bx, by]) + u * (-1.8 + j * 0.9) + n_ * (0.3 if j % 2 else -0.3)
            crowd.spawn(k if k in crowd.POSES else 'merchant', 'kneel' if crowd.has(k, 'kneel') else 'stand', q[0], q[1], -0.62 if crowd.has(k, 'kneel') else -0.45, u, 1.6, bpy.data.collections['Crowds'], move=tuple(v), rnd=rnd)
    # the harbour: coastal ships at anchor and under sail, small boats between them
    ns = 0
    for _ in range(400):
        if ns >= 14: break
        near = ns < 7  # half the fleet rides close in off the harbour quay, the rest further out
        x, y = (rnd.uniform(200, 470), rnd.uniform(-650, -770)) if near else (rnd.uniform(60, 760), rnd.uniform(-1000, -700))
        deep = -0.8 if near else -3.0
        if T.hz(x, y) > deep or T.hz(x + 20, y) > deep or T.hz(x - 20, y) > deep or T.hz(x, y + 20) > deep: continue
        if any(math.hypot(x - o.location[0], y - o.location[1]) < (38 if near else 55) for o in col.objects if o.name.startswith('bezaisen')): continue
        ob = T.place(lib, f'bezaisen_{ns % 3}', x, y, rnd.uniform(0, 6.283) if ns % 3 == 2 else rnd.uniform(-0.6, 0.6) + math.pi * rnd.choice((0, 1)), col, z=-0.9, scale=rnd.uniform(0.9, 1.15)); ns += 1
    print('waterfront piles', len(piles), 'steps', len(steps) // 5, 'boats', nb, 'ships', ns, flush=True)

QUAY = (200.0, 492.0, -600.0, -617.0)   # x0, x1, y land edge, y sea edge of the stone quay of the port
PIERS = (250.0, 330.0, 410.0)

def port(T, lib):
    """The port in front of the harbour warehouses: a stone quay with mooring posts and steps, wooden piers running out
    to the ships, cargo boats tied up along them, rice bales and barrels stacked on the quay, porters and sailors at work."""
    import crowd
    rnd = random.Random(53); m = M(); col = bpy.data.collections['Waterfront']; cams = T.cam_clear(); crw = bpy.data.collections['Crowds']
    x0, x1, yl, ys = QUAY; top = -0.02
    stone = ink('t_quay', (0.63, 0.62, 0.59), shade=0.4, grain='stone'); paving = ink('noline_t_quaytop', (0.70, 0.67, 0.60), shade=0.3, grain='stone')
    merged_boxes('quay_wall', [(((x0 + x1) / 2, ys + 1.0, -1.6), (x1 - x0, 2.0, 3.2), 0.0)] +
                 [((x, ys + 0.05, -1.0), (0.05, 0.06, 2.0), 0.0) for x in np.arange(x0 + 1.4, x1, 1.4)], stone)  # dressed block joints
    merged_boxes('noline_quay_top', [(((x0 + x1) / 2, (yl + ys) / 2, top - 0.6), (x1 - x0, yl - ys, 1.2), 0.0)], paving)
    posts, planks, piles, bales, steps = [], [], [], [], []
    for x in np.arange(x0 + 4, x1 - 2, 9.0):  # mooring posts along the edge
        posts.append(((x, ys + 0.5, top + 0.35), (0.3, 0.3, 0.7), 0.0))
    for x in (x0 + 30, x0 + 150, x0 + 270):  # stairs down to the water
        for st in range(5): steps.append(((x, ys - 0.25 - st * 0.45, top - 0.2 - st * 0.22), (3.4, 0.45, 0.25), 0.0))
    for px in PIERS:  # wooden piers on piles out into the anchorage
        L = 38.0; yy0 = ys; yy1 = ys - L
        planks.append(((px, (yy0 + yy1) / 2, top - 0.05), (3.2, L, 0.16), 0.0))
        for y in np.arange(yy0 - 1.5, yy1, -3.0):
            for sx in (-1, 1): piles.append(((px + sx * 1.45, y, -1.8), (0.24, 0.24, 3.6), rnd.uniform(-0.1, 0.1)))
        for y in np.arange(yy0 - 3.0, yy1 + 2, -4.0):  # cross planks so the deck reads as boards
            planks.append(((px, y, top + 0.04), (3.3, 0.08, 0.03), 0.0))
        for k, y in enumerate(np.arange(yy0 - 7, yy1 + 3, -8.5)):  # boats tied up on both sides
            for sx in (-1, 1):
                if rnd.random() < 0.75:
                    T.place(lib, rnd.choice(['cargo_boat_0', 'cargo_boat_1', 'cargo_boat_2', 'boat_0', 'boat_1']), px + sx * 3.6, y, math.pi / 2 + rnd.uniform(-0.08, 0.08), col, z=-1.05)
        for j in range(rnd.randint(4, 8)):  # porters carrying cargo along the pier, sailors standing about
            y = rnd.uniform(yy1 + 2, yy0 - 2); d = rnd.choice((-1, 1))
            if rnd.random() < 0.6:
                k = rnd.choice([c for c in ('porter_boxes', 'wood_porter', 'peddler', 'craftsman', 'woman_bundle') if c in crowd.POSES] or ['craftsman'])
                crowd.spawn(k, 'walk', px + rnd.uniform(-0.8, 0.8), y, top, (0, d), rnd.uniform(1.55, 1.66), crw, (0, d * crowd.SPEED), rnd)
            else:
                crowd.spawn(rnd.choice(['boatman', 'craftsman', 'merchant_grey']), 'stand', px + rnd.uniform(-0.8, 0.8), y, top, (rnd.choice((-1, 1)), 0), 1.62, crw, rnd=rnd)
    for x in np.arange(x0 + 8, x1 - 6, 16.0):  # cargo on the quay: stacked rice bales, barrels, crates
        if any(abs(x - px) < 6 for px in PIERS) or T.near_cam((x, (yl + ys) / 2), cams, 6): continue
        y = rnd.uniform(ys + 4, yl - 4); r_ = rnd.random()
        if r_ < 0.6:
            nx, ny, nz = rnd.randint(3, 5), 2, rnd.randint(2, 3)
            for iz in range(nz):
                for ix in range(nx - iz):
                    for iy in range(ny):
                        bales.append(((x + (ix + iz * 0.5 - nx / 2) * 0.95, y + iy * 0.62, top + 0.3 + iz * 0.55), (0.9, 0.58, 0.58), 0.0))
        else:
            T.place(lib, 'barrels', x, y, rnd.uniform(0, 6.28), col, z=top)
        for j in range(rnd.randint(1, 3)):  # someone tallying the cargo, a porter resting
            crowd.spawn(rnd.choice(['merchant', 'merchant_grey', 'craftsman', 'wood_porter', 'scribe']), 'stand', x + rnd.uniform(-3, 3), y + rnd.uniform(-2.5, -1.2), top, (rnd.uniform(-1, 1), rnd.uniform(-1, 1)), 1.62, crw, rnd=rnd)
    for _ in range(60):  # traffic along the quay
        x = rnd.uniform(x0 + 3, x1 - 3); y = rnd.uniform(ys + 1.5, yl - 1.0)
        if T.near_cam((x, y), cams, 2.5): continue
        k = crowd.pick(rnd, crowd.MIX['harbour'][0]); d = rnd.choice((-1, 1))
        if crowd.has(k, 'walk') and rnd.random() < 0.7: crowd.spawn(k, 'walk', x, y, top, (d, 0), crowd.height_of(k, rnd), crw, (d * crowd.SPEED, 0), rnd)
        else: crowd.spawn(k, 'stand', x, y, top, (d, 0), crowd.height_of(k, rnd), crw, rnd=rnd)
    for name, items, mat in (('quay_posts', posts, m['pile']), ('pier_deck', planks, m['wood'] if 'wood' in m else m['pile']), ('pier_piles', piles, m['pile']),
                             ('quay_bales', bales, m['straw']), ('quay_steps', steps, m['step'])):
        if items: merged_boxes(name, items, mat)
    # the fishing beach west of the port: boats drawn up on the sand, nets hung to dry on poles, fishermen mending them
    net = ink('noline_t_net', (0.30, 0.29, 0.27), shade=0.1, wash=0.2); racks = []
    for x in np.arange(-385, -215, 11.0):
        if rnd.random() < 0.5:
            y = rnd.uniform(-606, -611); T.place(lib, rnd.choice(['boat_0', 'boat_1']), x, y, math.pi / 2 + rnd.uniform(-0.3, 0.3), col, z=T.hz(x, y) + 0.25)
            crowd.spawn(rnd.choice(['boatman', 'craftsman', 'farmer']), rnd.choice(['stand', 'kneel']) if crowd.has('craftsman', 'kneel') else 'stand', x + 2.2, y + 1.0, T.hz(x + 2.2, y + 1.0), (-1, 0), 1.6, crw, rnd=rnd)
        else:
            y = rnd.uniform(-598, -603)
            for sx in (-1, 1): racks.append(((x + sx * 2.5, y, T.hz(x, y) + 1.1), (0.12, 0.12, 2.2), 0.0))
            racks.append(((x, y, T.hz(x, y) + 2.15), (5.0, 0.06, 0.06), 0.0)); merged_boxes(f'noline_net{int(x)}', [((x, y, T.hz(x, y) + 1.45), (4.8, 0.02, 1.35), 0.0)], net)
            if rnd.random() < 0.6: crowd.spawn(rnd.choice(['woman', 'woman_brown', 'old_man']), 'stand', x + rnd.uniform(-1.5, 1.5), y - 1.2, T.hz(x, y - 1.2), (0, 1), 1.55, crw, rnd=rnd)
    if racks: merged_boxes('net_racks', racks, m['pile'])
    print('port: piers', len(PIERS), 'bale stacks', len(bales), flush=True)
