# Japan in Ink town map, Phase 1: one made-up Edo castle town with terrain, river, coast, roads, bridges, the 10 sets placed
# as districts, townhouses lining every road, trees, rice paddies, townspeople and named camera bookmarks.
#
#   python blender/town/town.py --save                         -> blender/out/town/town.blend
#   python blender/town/town.py --overview                     -> blender/out/town/overview_*.jpg (Freestyle lines)
#   python blender/town/town.py --bookmark town/main_avenue --still --frame 36 [--res 540]   -> EXR for ink_post.py
#   python blender/town/town.py --list                         -> prints every bookmark name
import sys, os, math, random, importlib, json
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.dirname(HERE)
sys.path[:0] = [BL, os.path.join(BL, 'sets'), HERE]
if '--frames' not in sys.argv: sys.argv += ['--frames', '72']
import inklib
from inklib import *
import numpy as np
import models

OUT = os.path.join(BL, 'out', 'town')
FOGT = [30, 1400, 0.86]

# ------------------------------------------------------------------ layout (metres; x east, y north; the sea is south)
PLACES = {  # set: world position, turn (degrees), backdrop objects to drop, height
    'castle':  dict(pos=(0, 330), rot=0, drop=['mt_'], bbox_fix=(-82, 82, -26, 90)),
    'street':  dict(pos=(0, -40), rot=0, drop=['hill', 'mt_']),
    'room':    dict(pos=(-170, 165), rot=0, drop=['mt_']),
    'temple':  dict(pos=(-300, -40), rot=0, drop=['mt_'], ground=((0, 16), (64, 64))),
    'shrine':  dict(pos=(250, 60), rot=0, drop=['ground', 'mt_']),
    'village': dict(pos=(-700, 420), rot=0, drop=['ground', 'near_grass', 'hills', 'mt_']),
    'camp':    dict(pos=(-760, -330), rot=0, drop=['ground', 'hills', 'rise', 'mt_']),
    'bamboo':  dict(pos=(620, 360), rot=0, drop=['ground', 'mt_']),
    'harbour': dict(pos=(300, -620), rot=180, drop=['far'], bbox_fix=(-100, 100, -26, 70)),
    'pass':    dict(pos=(1150, 820), rot=0, drop=['mt_'], hill=True),
}
RIVER = [(-1700, -140), (-1000, -150), (-600, -170), (-250, -205), (0, -230), (280, -290), (480, -400), (560, -560), (600, -760)]
RIVER_W = 18.0
ROADS = [  # (name, points, width, kind)  kind: town / samurai / harbour / rural / none (no houses)
    ('avenue_south', [(0, -560), (0, -60)], 8.0, 'town'),
    ('avenue_north', [(0, 82), (0, 298)], 8.0, 'town'),
    ('east_west', [(-560, -110), (560, -110)], 7.0, 'town'),
    ('temple_lane', [(-300, -110), (-300, -64)], 4.0, 'none'),
    ('shrine_lane', [(250, -110), (250, 40)], 5.0, 'town'),
    ('south_lane_1', [(-350, -330), (350, -330)], 6.0, 'town'),
    ('south_lane_2', [(-300, -450), (300, -450)], 6.0, 'town'),
    ('cross_lane_w', [(-150, -265), (-150, -540)], 5.0, 'town'),
    ('cross_lane_e', [(150, -320), (150, -540)], 5.0, 'town'),
    ('north_lane_e', [(60, 150), (200, 150)], 5.0, 'town'),
    ('east_lane', [(120, -100), (120, 250)], 5.0, 'town'),
    ('samurai_row', [(-8, 230), (-450, 230)], 6.0, 'samurai'),
    ('samurai_lane', [(-170, -104), (-170, 150)], 6.0, 'samurai'),
    ('samurai_lane_w', [(-420, -104), (-420, 225)], 6.0, 'samurai'),
    ('harbour_road', [(0, -560), (190, -592)], 6.0, 'harbour'),
    ('west_road', [(-560, -110), (-720, -150), (-760, -268)], 5.0, 'rural'),
    ('village_road', [(-450, 230), (-700, 330), (-700, 405)], 5.0, 'rural'),
    ('highway', [(4, 250), (300, 280), (600, 335), (900, 600), (1150, 805)], 6.0, 'rural'),
    ('east_road', [(560, -110), (900, -90)], 5.0, 'rural'),
]
LANE_AREAS = [  # back lanes that fill the quarters: (x0, x1, y0, y1, step along x, step along y, kind)
    (-420, 420, -545, -265, 60, 40, 'town'),     # merchant and craft quarter south of the river
    (-560, 560, -175, -150, 0, 25, 'town'),       # strip between the river and the east-west road
    (-140, -40, -95, 140, 50, 50, 'town'),        # west of the shop street
    (45, 230, -95, 290, 60, 50, 'town'),          # east of the shop street
    (-450, -60, 20, 225, 130, 60, 'samurai'),     # samurai quarter
    (270, 560, -95, 300, 90, 55, 'town'),         # east quarter
]
BRIDGES = [('bridge_main', (0, -252), (0, -208)), ('bridge_west', (-724, -186), (-718, -149))]

# ------------------------------------------------------------------ helpers
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg_dist(P, A, B):
    """Distance from points P (N,2) to segment AB, and the parameter t."""
    A, B = np.array(A, float), np.array(B, float); d = B - A; t = np.clip(((P - A) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - (A + t[:, None] * d), axis=1)
def poly_dist(P, pts):
    return np.min([seg_dist(P, pts[i], pts[i + 1]) for i in range(len(pts) - 1)], axis=0)
def rot2(v, deg):
    a = math.radians(deg); return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))
def to_world(place, p):
    x, y = rot2(p[:2], place['rot']); return (x + place['pos'][0], y + place['pos'][1], (p[2] if len(p) > 2 else 0) + place.get('z', 0))

_rng = np.random.RandomState(4)
_waves = [(_rng.uniform(0.002, 0.008), _rng.uniform(0, 6.3), _rng.uniform(0, 6.3), _rng.uniform(0.4, 1.0)) for _ in range(7)]
def base_height(X, Y):
    """Flat town, hills rising past ~850 m from the centre, coast dropping into the sea in the south, the river bed."""
    r = np.hypot(X, Y - 100)
    wav = sum(a * np.sin(X * f + p) * np.cos(Y * f * 1.3 + q) for f, p, q, a in _waves) / 3.0 + 0.6
    h = -0.08 + smooth(r, 850, 1550) * (40 + 110 * wav)
    c = smooth(-Y, 595, 650); h = h * (1 - c) - 3.0 * c
    P = np.stack([X.ravel(), Y.ravel()], 1); d = poly_dist(P, RIVER).reshape(X.shape)
    k = 1 - smooth(d, RIVER_W / 2 + 1, RIVER_W / 2 + 7); h = h * (1 - k) - 2.4 * k
    return h

def height(X, Y):
    h = base_height(X, Y)
    for name, pl in PLACES.items():
        if 'bbox' not in pl: continue
        x0, x1, y0, y1 = pl['bbox']
        a = math.radians(-pl['rot']); lx = (X - pl['pos'][0]) * math.cos(a) - (Y - pl['pos'][1]) * math.sin(a); ly = (X - pl['pos'][0]) * math.sin(a) + (Y - pl['pos'][1]) * math.cos(a)
        inside = np.minimum.reduce([lx - x0, x1 - lx, ly - y0, y1 - ly])
        w = smooth(inside, -30, 0)
        target = pl.get('z', 0) - 0.08
        if name == 'castle':  # the moat and banks are the castle's own: sink the land under the whole castle plateau
            target = np.where((inside > 2), -2.8, target)
        if pl.get('hill'):  # the pass: road ledge at z, the valley side 12 m lower
            target = np.where(lx > 3.0, pl['z'] - 12.6, target)
        h = h * (1 - w) + target * w
    return h

def strip(name, pts, width, z_off, mat, step=4.0):
    """A ribbon following a 2D polyline, draped on the terrain."""
    P = []
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], float), np.array(pts[i + 1], float); L = np.linalg.norm(b - a); n = max(1, int(L / step))
        P += [a + (b - a) * k / n for k in range(n)]
    P.append(np.array(pts[-1], float)); P = np.array(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    L_ = P + Nn * width / 2; R_ = P - Nn * width / 2
    zL = height(L_[:, 0], L_[:, 1]); zR = height(R_[:, 0], R_[:, 1]); zC = height(P[:, 0], P[:, 1])
    vs, fs = [], []
    for i in range(len(P)):
        z = max(zL[i], zR[i], zC[i]) + z_off if z_off > 0 else z_off
        vs += [(L_[i, 0], L_[i, 1], z), (R_[i, 0], R_[i, 1], z)]
        if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    return poly(name, vs, fs, mat)

# ------------------------------------------------------------------ build
def add_lanes():
    """Cut the lane grid into runs that avoid the sets, the river and the main roads, and add them to ROADS."""
    main = [(pts, w) for _, pts, w, _ in ROADS]; n0 = len(ROADS)
    def free(x, y):
        P = np.array([[x, y]])
        if poly_dist(P, RIVER)[0] < RIVER_W / 2 + 6: return False
        for name, pl in PLACES.items():
            x0, x1, y0, y1 = pl['bbox']; a = math.radians(-pl['rot'])
            lx = (x - pl['pos'][0]) * math.cos(a) - (y - pl['pos'][1]) * math.sin(a); ly = (x - pl['pos'][0]) * math.sin(a) + (y - pl['pos'][1]) * math.cos(a)
            if x0 - 10 < lx < x1 + 10 and y0 - 10 < ly < y1 + 10: return False
        return True
    def runs(a, b, kind, tag):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; cur = []
        for k in np.arange(0, L + 0.01, 2.0):
            p = a + u * k
            near_parallel = any(poly_dist(p[None], pts)[0] < 12 and abs(np.dot(u, (np.array(pts[-1]) - np.array(pts[0])) / np.linalg.norm(np.array(pts[-1]) - np.array(pts[0])))) > 0.9 for pts, w in main)
            if free(*p) and not near_parallel: cur.append(tuple(p))
            else:
                if len(cur) > 12: ROADS.append((f'{tag}_{len(ROADS)}', [cur[0], cur[-1]], 4.5, kind))
                cur = []
        if len(cur) > 12: ROADS.append((f'{tag}_{len(ROADS)}', [cur[0], cur[-1]], 4.5, kind))
    for (x0, x1, y0, y1, dx, dy, kind) in LANE_AREAS:
        if dy:
            for y in np.arange(y0, y1 + 0.1, dy): runs((x0, y), (x1, y), kind, 'lane')
        if dx:
            for x in np.arange(x0, x1 + 0.1, dx): runs((x, y0), (x, y1), kind, 'lane')
    print('lanes', len(ROADS) - n0, flush=True)

def place_sets():
    shots = {}
    for name, pl in PLACES.items():
        mod = importlib.import_module(name)
        FOG[:] = FOGT
        with Capture() as cp:
            mod.build()
            if getattr(mod, 'cast', None): mod.cast(list(mod.SHOTS)[0])
        keep = []
        for o in cp.objs:
            if any(o.name.startswith(p) for p in pl['drop']) and o.type == 'MESH': bpy.data.objects.remove(o); continue
            keep.append(o)
        if 'ground' in pl:
            for o in keep:
                if o.name.startswith('ground') and o.type == 'MESH':
                    (cx, cy), (gw, gd) = pl['ground']; o.location = (cx, cy, o.location.z); o.scale = (gw / max(o.dimensions.x, 1e-3), gd / max(o.dimensions.y, 1e-3), 1)
        bpy.context.view_layer.update()
        xs, ys = [], []
        for o in keep:
            if o.type != 'MESH' or max(o.dimensions) > 150 or o.name.startswith(('petal', 'isle', 'noline_beach')): continue
            if any(c.name.startswith('Chars') for c in o.users_collection): continue
            for v in o.bound_box:
                w = o.matrix_world @ Vector(v); xs.append(w.x); ys.append(w.y)
        pl['bbox'] = pl.get('bbox_fix') or (min(xs), max(xs), min(ys), max(ys))
        if pl.get('hill'): pl['z'] = float(base_height(np.array([pl['pos'][0]]), np.array([pl['pos'][1]]))[0]) + 4.0
        g = group(keep, (pl['pos'][0], pl['pos'][1], pl.get('z', 0)), (0, 0, math.radians(pl['rot'])), name='SET_' + name)
        col = bpy.data.collections.new('Set: ' + name); sc.collection.children.link(col)
        for o in keep + [g]:
            for c in list(o.users_collection):
                if not c.name.startswith('Chars'): c.objects.unlink(o)
            if not any(c.name.startswith('Chars') for c in o.users_collection): col.objects.link(o)
        for sh, keys in mod.SHOTS.items():
            shots[f'{name}/{sh}'] = [(k[0], to_world(pl, k[1]), to_world(pl, k[2]), k[3] if len(k) > 3 else 26) for k in keys]
        print('placed', name, [round(v) for v in pl['bbox']], flush=True)
    return shots

def build_terrain():
    S, step = 1700, 5.0
    xs = np.arange(-S, S + 0.1, step); X, Y = np.meshgrid(xs, xs); Z = height(X, Y)
    n = len(xs); me = bpy.data.meshes.new('terrain')
    co = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    i = np.arange(n - 1); I, J = np.meshgrid(i, i); a = (J * n + I).ravel()
    quads = np.stack([a, a + 1, a + n + 1, a + n], 1)
    me.from_pydata(co.tolist(), [], quads.tolist()); me.update()
    # colour per vertex: sand by the sea and river, meadow in town, darker green-grey on the hills, mottled
    grass = np.array(srgb((0.80, 0.83, 0.71))); sand = np.array(srgb((0.88, 0.84, 0.72))); hill = np.array(srgb((0.58, 0.66, 0.60))); rock = np.array(srgb((0.66, 0.67, 0.66)))
    z = Z.ravel(); nz = (np.sin(X.ravel() * 0.05) * np.cos(Y.ravel() * 0.043) + np.sin(X.ravel() * 0.013 + 2) * 0.6) * 0.5 + 0.5
    col = grass * (1 - smooth(z, -0.6, -0.1))[:, None] * 0 + grass
    col = sand + (col - sand) * smooth(z, -1.0, -0.2)[:, None]
    col = col + (hill - col) * smooth(z, 8, 60)[:, None] * 0.9
    col = col + (rock - col) * smooth(z, 90, 160)[:, None]
    col = col * (0.94 + 0.08 * nz)[:, None]
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
    m = ink('terrain', (1, 1, 1), wash=0.12, shade=0.3)
    nt = m.node_tree; rgb = [nd for nd in nt.nodes if nd.type == 'RGB'][0]; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    for l in list(rgb.outputs[0].links): nt.links.new(at.outputs['Color'], l.to_socket)
    me.materials.append(m)
    ob = bpy.data.objects.new('terrain', me); link(ob, 'Land')
    return ob

def build_water_and_land():
    build_terrain()
    water = ink('t_river', (0.68, 0.76, 0.80), shade=0.05, wash=0.08, grain='water')
    strip('river', RIVER, RIVER_W + 6, -0.95, water, step=6.0)
    poly('sea', [(-3500, -3500, -0.95), (3500, -3500, -0.95), (3500, -580, -0.95), (-3500, -580, -0.95)], [(0, 1, 2, 3)], ink('t_sea', (0.66, 0.76, 0.80), shade=0.05, wash=0.1, grain='water'))
    # stone embankments where the river runs through town
    stn = ink('t_embank', (0.62, 0.62, 0.60), shade=0.35, grain='stone')
    for i in range(len(RIVER) - 1):
        a, b = np.array(RIVER[i], float), np.array(RIVER[i + 1], float)
        if max(abs(a[0]), abs(b[0])) > 700: continue
        d = b - a; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]])
        for s in (-1, 1):
            k = 0
            while k < L:
                c = a + u * (k + 3); p = c + n * s * (RIVER_W / 2 + 0.3)
                if abs(p[0]) < 5 and -260 < p[1] < -200: k += 6; continue
                box(f'embank{i}_{s}_{int(k)}', (p[0], p[1], -1.0), (0.6, 6.05, 2.1), stn, rot=(0, 0, math.atan2(u[1], u[0]) + math.pi / 2))
                k += 6
    for name, p0, p1 in BRIDGES: models.bridge(name, p0, p1, width=7 if name == 'bridge_main' else 5, rise=2.0 if name == 'bridge_main' else 1.2, z0=0.25)
    road = ink('t_road', (0.86, 0.82, 0.71), wash=0.14, shade=0.05, grain='plaster')
    for name, pts, w, kind in ROADS: strip('road_' + name, pts, w, 0.06, road)
    # mountain cards all round, islands in the sea
    mtn = mtn_mat('t_mtn', (0.60, 0.64, 0.68), 520, 40); mtn2 = mtn_mat('t_mtn2', (0.72, 0.75, 0.78), 800, 60)
    ridge('mt_north', -4000, 4000, 2700, 60, [(-1800, 500, 520), (-300, 380, 430), (900, 600, 640), (2400, 500, 480)], mtn, 3, z0=-20)
    ridge('mt_north_far', -5000, 5000, 3900, 90, [(-2600, 700, 820), (300, 900, 760), (2800, 700, 700)], mtn2, 4, z0=-20)
    for k, (sx, ang) in enumerate([(-1, 90), (1, -90)]):
        ob = ridge(f'mt_side{k}', -3500, 2500, 0, 50, [(-1500, 400, 300), (200, 500, 420), (1700, 400, 380)], mtn, 5 + k, z0=-20)
        ob.rotation_euler = (0, 0, math.radians(ang)); ob.location = (sx * 2600, 0, 0)
    for k, (x, w, h) in enumerate([(-900, 160, 70), (700, 220, 90), (1600, 140, 55), (-2000, 300, 120)]):
        ridge(f'isle_{k}', x - w, x + w, -1500 - k * 250, 0, [(x, w * 0.45, h)], mtn_mat(f't_isle{k}', (0.56, 0.62, 0.62), h, -1), 20 + k, n=50, z0=-2)

def road_points(pts, step):
    out = []
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], float), np.array(pts[i + 1], float); L = np.linalg.norm(b - a); u = (b - a) / L
        k = step / 2
        while k < L - step / 2:
            out.append((a + u * k, u)); k += step
    return out

def blocked(p, r, taken, margin=6.0, r_road=None, circles=None):
    x, y = p
    for name, pl in PLACES.items():
        x0, x1, y0, y1 = pl['bbox']; a = math.radians(-pl['rot'])
        lx = (x - pl['pos'][0]) * math.cos(a) - (y - pl['pos'][1]) * math.sin(a); ly = (x - pl['pos'][0]) * math.sin(a) + (y - pl['pos'][1]) * math.cos(a)
        if x0 - margin - r < lx < x1 + margin + r and y0 - margin - r < ly < y1 + margin + r: return True
    P = np.array([[x, y]])
    if poly_dist(P, RIVER)[0] < RIVER_W / 2 + 4 + r: return True
    for name, pts, w, kind in ROADS:
        if poly_dist(P, pts)[0] < w / 2 + (r if r_road is None else r_road): return True
    for (x, y, r) in (circles or [(x, y, r)]):
        gx, gy = int(x // 20), int(y // 20)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for (qx, qy, qr) in taken.get((gx + i, gy + j), []):
                    if (qx - x) ** 2 + (qy - y) ** 2 < (qr + r) ** 2 * 0.8: return True
    return False

def take(taken, x, y, r): taken.setdefault((int(x // 20), int(y // 20)), []).append((x, y, r))

def line_houses(lib, taken):
    col = bpy.data.collections.new('Houses'); sc.collection.children.link(col)
    rnd = random.Random(31); count = 0
    pick = {
        'town': ['machiya_a', 'machiya_b', 'machiya_c', 'machiya2_a', 'machiya2_b', 'machiya2_c', 'machiya2_a', 'machiya2_b', 'kura', 'inn'],
        'harbour': ['shed', 'machiya_c', 'shed', 'kura', 'machiya_a'],
        'samurai': ['samurai_wall', 'samurai_wall', 'samurai_gate'],
        'rural': ['farmhouse_a', 'farmhouse_b', 'shed'],
    }
    for name, pts, w, kind in ROADS:
        if kind == 'none': continue
        for side in (-1, 1):
            i = 0; segs = road_points(pts, 1.0); k = 0.0
            while i < len(segs):
                v = rnd.choice(pick[kind]); _, _, vw, vd = models.VARIANTS[v]
                gap = rnd.uniform(0.2, 0.8) if kind == 'town' else rnd.uniform(4, 14) if kind != 'rural' else rnd.uniform(20, 60)
                if kind == 'samurai': gap = rnd.uniform(0.5, 1.5)
                j = int(i + vw / 2)
                if j >= len(segs): break
                p, u = segs[j]; n = np.array([-u[1], u[0]]) * side
                c = p + n * (w / 2 + vd / 2 + 0.6)
                r = math.hypot(vw, vd) / 2
                circ = [(*(c + n * vd / 4), vw / 2), (*(c - n * vd / 4), vw / 2)]
                if kind == 'rural' and rnd.random() < 0.35: i = j + int(gap); continue
                if not blocked(c, r, taken, r_road=vd / 2 * 0.9, circles=circ):
                    ang = math.atan2(-n[0], n[1])  # turns the model's front (-y) toward the road
                    z = float(height(np.array([c[0]]), np.array([c[1]]))[0]) + 0.08
                    models.instance(lib, v, (c[0], c[1], z), ang, coll=col); count += 1
                    for (qx, qy, qr) in circ: take(taken, qx, qy, qr)
                i = j + int(vw / 2 + gap)
    print('houses', count, flush=True)

def scatter(lib, taken):
    col = bpy.data.collections.new('Trees'); sc.collection.children.link(col)
    rnd = random.Random(77); n = 0
    def put(kind_list, x, y, r=3.0, smin=0.8, smax=1.4):
        nonlocal n
        if blocked((x, y), r, taken, margin=3): return
        z = float(height(np.array([x]), np.array([y]))[0])
        if z < -0.3: return
        models.instance(lib, rnd.choice(kind_list), (x, y, z), rnd.uniform(0, 6.28), rnd.uniform(smin, smax), coll=col); take(taken, x, y, r); n += 1
    # willows and cherries along the river banks
    for (p, u) in road_points(RIVER, 22):
        if abs(p[0]) > 900: continue
        nrm = np.array([-u[1], u[0]])
        for s in (-1, 1): put(['leaf_0', 'leaf_1', 'sakura_0', 'sakura_1', 'leaf_2'], *(p + nrm * s * (RIVER_W / 2 + 8 + rnd.uniform(0, 5))), r=3)
    # garden trees behind the houses in town
    for _ in range(1600):
        x, y = rnd.uniform(-650, 650), rnd.uniform(-560, 320)
        put(['pine_0', 'pine_1', 'pine_2', 'maple_0', 'maple_1', 'sakura_0', 'leaf_0'], x, y, r=3.5)
    # temple and shrine groves
    for name in ('temple', 'shrine', 'room', 'castle'):
        pl = PLACES[name]; x0, x1, y0, y1 = pl['bbox']
        for _ in range(120):
            a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.5, 0.8) * max(x1 - x0, y1 - y0) + 12
            put(['sugi_0', 'sugi_1', 'sugi_2', 'maple_0', 'pine_1'], pl['pos'][0] + math.cos(a) * rr, pl['pos'][1] + math.sin(a) * rr + (y0 + y1) / 2, r=3.5)
    # forests on the hills and around the outskirts
    for _ in range(int(arg('--forest', 4000, int))):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(800, 1650); x, y = math.cos(a) * rr, 100 + math.sin(a) * rr
        if y < -560: continue
        put(['sugi_0', 'sugi_1', 'sugi_2', 'pine_0', 'pine_2', 'sugi_1'], x, y, r=4, smin=1.0, smax=1.7)
    print('trees', n, flush=True)

def paddies(taken):
    water = ink('t_paddy', (0.74, 0.81, 0.80), shade=0.0, wash=0.06, grain='water'); rnd = random.Random(5)
    vs, fs = [], []
    for (X0, X1, Y0, Y1) in [(-1150, -380, 250, 760), (380, 1000, -60, 260), (-700, -250, -560, -230), (500, 950, -560, -150)]:
        y = Y0
        while y < Y1:
            x = X0; ph = rnd.uniform(16, 22)
            while x < X1:
                pw = rnd.uniform(22, 34); c = (x + pw / 2, y + ph / 2)
                if not blocked(c, max(pw, ph) / 2, taken, margin=4):
                    z = float(height(np.array([c[0]]), np.array([c[1]]))[0])
                    if abs(z + 0.08) < 0.3:
                        k = len(vs); vs += [(x, y, 0.02), (x + pw, y, 0.02), (x + pw, y + ph, 0.02), (x, y + ph, 0.02)]; fs.append((k, k + 1, k + 2, k + 3))
                x += pw + 2.5
            y += ph + 2.5
    link_coll(poly('paddies', vs, fs, water), 'Land')
    print('paddies', len(fs), flush=True)

def link_coll(ob, name):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    link(ob, name); return ob

def people():
    rnd = random.Random(9)
    for i in range(36):  # walkers on the east-west roads (side views read best)
        road = rnd.choice([('east_west', -110), ('south_lane_1', -330), ('south_lane_2', -450), ('samurai_row', 230)])
        typ = rnd.choice(['merchant', 'woman', 'farmer', 'samurai', 'monk', 'child'] if road[0] != 'samurai_row' else ['samurai', 'samurai', 'lord', 'scribe'])
        dirn = rnd.choice((-1, 1)); x0 = rnd.uniform(-300, 300)
        walk(f'walker{i}', typ, x0, road[1] + dirn * rnd.uniform(0.8, 2.2), 1, NF, dirn=dirn, height=1.15 if typ == 'child' else rnd.uniform(1.55, 1.68), phase=rnd.randint(0, 23))
    for i in range(40):  # people standing at shop fronts along the avenue and lanes
        y = rnd.uniform(-540, -270) if rnd.random() < 0.5 else rnd.uniform(-100, -62)
        x = rnd.choice((-1, 1)) * rnd.uniform(3.0, 4.0)
        typ = rnd.choice(['merchant', 'woman', 'farmer', 'monk', 'samurai', 'child']); pose = 'stand'
        sprite(f'stander{i}', typ, [(1, (x, y))], anim=pose, height=1.15 if typ == 'child' else rnd.uniform(1.55, 1.66), mirror=rnd.random() < 0.5)

def town_bookmarks(shots):
    def g(x, y, dz): return (x, y, float(height(np.array([x]), np.array([y]))[0]) + dz)
    B = {
        'town/aerial_south': [(0, (260, -980, 300), (0, 120, 0), 24), (1, (200, -940, 290), (0, 130, 0), 24)],
        'town/aerial_castle': [(0, (-160, 700, 200), (40, -200, 0), 24), (1, (-120, 690, 195), (40, -200, 0), 24)],
        'town/aerial_west': [(0, (-1100, -100, 260), (0, -50, 0), 24), (1, (-1080, -60, 255), (0, -40, 0), 24)],
        'town/main_avenue': [(0, g(0.6, 92, 1.7), (0, 320, 12), 26), (1, g(0.6, 100, 1.7), (0, 320, 12), 26)],
        'town/merchant_south': [(0, g(0.6, -548, 1.7), (0, -260, 4), 26), (1, g(0.6, -540, 1.7), (0, -260, 4), 26)],
        'town/river_bridge': [(0, g(-34, -212, 2.0), (0, -232, 2.5), 28), (1, g(-32, -214, 2.0), (0, -232, 2.5), 28)],
        'town/east_west_road': [(0, g(-480, -111.5, 1.7), (0, -110, 3), 26), (1, g(-472, -111.5, 1.7), (0, -110, 3), 26)],
        'town/samurai_row': [(0, g(-430, 231.0, 1.7), (0, 230, 3), 26), (1, g(-422, 231.0, 1.7), (0, 230, 3), 26)],
        'town/rice_fields': [(0, g(-980, 300, 7), (-700, 460, 0), 26), (1, g(-975, 306, 7), (-700, 460, 0), 26)],
        'town/highway_hills': [(0, g(760, 450, 3), (1150, 820, 20), 26), (1, g(766, 456, 3), (1150, 820, 20), 26)],
        'town/coast': [(0, g(-120, -575, 2.5), (300, -660, 0), 26), (1, g(-114, -577, 2.5), (300, -660, 0), 26)],
        'town/river_walk': [(0, g(-150, -197, 1.6), (-400, -184, 2), 26), (1, g(-156, -197, 1.6), (-400, -184, 2), 26)],
    }
    shots.update(B); return shots

def set_bookmark(keys):
    for k in keys:
        t, loc, tgt, lens = k; key_cam(1 + round(t * (NF - 1)), loc, tgt, lens)

def bookmark_cameras(shots):
    col = bpy.data.collections.new('Bookmarks'); sc.collection.children.link(col)
    for name, keys in shots.items():
        cd = bpy.data.cameras.new('BM ' + name); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = inklib.cam_data.sensor_height; cd.clip_end = 8000
        co = bpy.data.objects.new('BM ' + name, cd); col.objects.link(co)
        for k in keys:
            t, loc, tgt, lens = k; f = 1 + round(t * (NF - 1))
            co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
            cd.lens = lens; cd.keyframe_insert('lens', frame=f)

def main():
    shots = place_sets()
    add_lanes()
    FOG[:] = FOGT
    lib = models.library()
    libroot = bpy.data.collections.new('Library (models)')
    for c in lib.values(): libroot.children.link(c)
    build_water_and_land()
    taken = {}
    line_houses(lib, taken)
    paddies(taken)
    scatter(lib, taken)
    people()
    town_bookmarks(shots)
    json.dump({k: v for k, v in shots.items()}, open(os.path.join(HERE, 'bookmarks.json'), 'w'), indent=0)
    inklib.cam_data.clip_end = 8000
    if '--list' in ARGS:
        print('\n'.join(sorted(shots))); return
    if '--stills' in ARGS:  # several bookmarks from one build: EXR + ink pass each
        import ink_post
        for bm in arg('--stills', '').split(','):
            inklib.cam.animation_data_clear(); inklib.cam_data.animation_data_clear(); set_bookmark(shots[bm])
            o = os.path.join(arg('--out', OUT), bm.replace('/', '_')); finish(o)
            f = int(arg('--frame', '36').split(',')[0]); ink_post.ink(f'{o}/still_{f:04d}.exr', f'{o}.jpg', f); print('still', bm, flush=True)
        return
    bm = arg('--bookmark', 'town/aerial_south'); set_bookmark(shots[bm])
    if '--save' in ARGS:
        bookmark_cameras(shots); sc.collection.children.link(libroot)
        lc = sc.view_layers[0].layer_collection.children[libroot.name]; lc.exclude = True
    if '--overview' in ARGS:
        overview(shots); return
    finish(os.path.join(arg('--out', OUT), bm.replace('/', '_')))

def overview(shots):
    """Landscape stills from the aerial bookmarks: EXR passes, then the ink-line pass with depth scaled for far cameras."""
    import ink_post
    finish_settings()
    sc.render.resolution_x, sc.render.resolution_y = arg('--w', 1920, int), arg('--h', 1080, int); inklib.cam_data.sensor_fit = 'HORIZONTAL'; inklib.cam_data.sensor_width = 36
    passes()
    for m in bpy.data.materials:  # aerials see kilometres: push the distance fog back
        if not m.node_tree: continue
        for nd in m.node_tree.nodes:
            if nd.type == 'MAP_RANGE' and nd.inputs['Value'].is_linked and nd.inputs['Value'].links[0].from_node.type == 'CAMERA':
                nd.inputs['From Min'].default_value += 250; nd.inputs['From Max'].default_value += 2600
    os.makedirs(OUT, exist_ok=True)
    for name in arg('--views', 'town/aerial_south,town/aerial_castle,town/aerial_west').split(','):
        for k in shots[name]:
            t, loc, tgt, lens = k; key_cam(1 + round(t * (NF - 1)), loc, tgt, lens)
        sc.frame_set(1); ex = os.path.join(OUT, 'ov_' + name.split('/')[1] + '.exr'); sc.render.filepath = ex
        bpy.ops.render.render(write_still=True)
        ink_post.ink(ex, os.path.join(OUT, 'overview_' + name.split('/')[1] + '.jpg'), 1, zscale=arg('--zscale', 14.0, float)); print('overview', name, flush=True)

def passes():
    vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
    for i, ob in enumerate([o for o in bpy.data.objects if o.type == 'MESH']):
        nol = any(c.name.startswith('Chars') for c in ob.users_collection) or ob.name.startswith(('petal', 'noline'))
        ob.pass_index = (20000 + i % 10000) if nol else (1 + i % 19000)
    ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'

def finish_settings():
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 8; sc.render.fps = FPS; sc.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('paper'); sc.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(PAPER), 1)

if __name__ == '__main__': main()
