# Japan in Ink town map: one made-up Edo castle town with terrain, river, coast, roads, bridges, the 10 sets placed as
# districts joined to the streets, the walled castle hill, shop streets of real trades, back alleys, squares, temples,
# parks, riverside storehouses, trees, rice paddies, townspeople and named camera bookmarks (models: models.py, districts.py).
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
import districts
import crowd
import waterfront
import trees

OUT = os.path.join(BL, 'out', 'town')
FOGT = [30, 1400, 0.86]

# ------------------------------------------------------------------ layout (metres; x east, y north; the sea is south)
PLACES = {  # set: world position, turn (degrees), backdrop objects to drop, height
    'castle':  dict(pos=(0, 330), rot=0, drop=['mt_'], bbox_fix=(-160, 160, -100, 162), sink=(-82, 82, -26, 90), keepout=(-88, 88, -36, 97)),
    'street':  dict(pos=(0, -40), rot=0, drop=['hill', 'mt_']),
    'room':    dict(pos=(-170, 165), rot=0, drop=['mt_']),
    'temple':  dict(pos=(-300, -40), rot=0, drop=['mt_'], ground=((0, 16), (64, 64))),
    'shrine':  dict(pos=(250, 60), rot=0, drop=['ground', 'mt_']),
    'village': dict(pos=(-700, 420), rot=0, drop=['ground', 'near_grass', 'hills', 'mt_']),
    'camp':    dict(pos=(-760, -330), rot=0, drop=['ground', 'hills', 'rise', 'mt_']),
    'bamboo':  dict(pos=(620, 360), rot=0, drop=['ground', 'mt_']),
    'harbour': dict(pos=(-300, -620), rot=180, drop=['far', 'sea', 'foam'], bbox_fix=(-100, 100, -26, 6)),  # the town's own sea, not the set's
    'pass':    dict(pos=(1150, 820), rot=0, drop=['mt_'], hill=True),
}
RIVER = [(-1700, -140), (-1000, -150), (-600, -170), (-250, -205), (0, -230), (280, -290), (480, -400), (560, -560), (600, -760)]
RIVER_W = 18.0
MOAT = [(-150, 248), (150, 248), (150, 478), (-150, 478), (-150, 248)]   # outer moat ring round the castle hill
MOAT_W = 16.0
ROADS = [  # (name, points, width, kind)  kind: town / samurai / harbour / rural / none (no houses)
    ('avenue_south', [(0, -560), (0, -60)], 8.0, 'town'),
    ('avenue_north', [(0, 82), (0, 236)], 8.0, 'town'),
    ('castle_approach', [(0, 236), (0, 296)], 8.0, 'none'),
    ('east_west', [(-560, -110), (560, -110)], 7.0, 'town'),
    ('temple_lane', [(-300, -110), (-300, -55)], 6.0, 'monzen'),
    ('shrine_lane', [(250, -110), (250, 51)], 6.0, 'monzen'),
    ('south_lane_1', [(-350, -330), (350, -330)], 6.0, 'town'),
    ('south_lane_2', [(-300, -450), (300, -450)], 6.0, 'town'),
    ('cross_lane_w', [(-150, -265), (-150, -540)], 5.0, 'town'),
    ('cross_lane_e', [(150, -320), (150, -540)], 5.0, 'town'),
    ('north_lane_e', [(60, 150), (200, 150)], 5.0, 'town'),
    ('east_lane', [(120, -100), (120, 228)], 5.0, 'town'),
    ('samurai_row', [(-8, 230), (-450, 230)], 6.0, 'samurai'),
    ('samurai_lane', [(-170, -104), (-170, 150)], 6.0, 'samurai'),
    ('samurai_lane_w', [(-420, -104), (-420, 225)], 6.0, 'samurai'),
    ('harbour_road', [(0, -560), (190, -592)], 6.0, 'harbour'),
    ('west_road', [(-560, -110), (-720, -150), (-760, -268)], 5.0, 'rural'),
    ('village_road', [(-450, 230), (-700, 330), (-700, 405)], 5.0, 'rural'),
    ('highway', [(4, 233), (170, 233), (300, 280), (600, 335), (900, 600), (1150, 805)], 6.0, 'rural'),
    ('castle_west_road', [(-300, 233), (-300, 380), (-166, 380)], 6.0, 'samurai'),
    ('east_road', [(560, -110), (900, -90)], 5.0, 'rural'),
    ('bailey_s', [(-118, 290), (118, 290)], 6.0, 'bailey'),
    ('bailey_w', [(-92, 293), (-92, 446)], 6.0, 'bailey'),
    ('bailey_e', [(92, 293), (92, 446)], 6.0, 'bailey'),
    ('bailey_n', [(-89, 443), (89, 443)], 6.0, 'bailey'),
    ('bailey_west_gate', [(-136, 380), (-95, 380)], 6.0, 'none'),
    ('teramachi', [(-428, -300), (-470, -300), (-470, -545), (-428, -545)], 6.0, 'none'),
    ('harbour_quay', [(190, -592), (236, -596.5), (490, -596.5)], 7.0, 'harbour'),   # warehouses behind the stone quay of the port
    ('fishing_beach_road', [(-6, -560), (-300, -592)], 5.0, 'rural'),
    ('north_moat_road', [(-420, 506), (420, 506)], 7.0, 'samurai'),   # samurai quarter behind the castle
    ('north_avenue', [(0, 506), (0, 780)], 7.0, 'samurai'),
    ('north_lane', [(-420, 640), (420, 640)], 6.0, 'samurai'),
]
PLAZAS = [(-48, 48, -306, -262), (-38, 38, -205, -178)]   # open squares (hirokoji) at both ends of the main bridge
THEATRES = [(-63.5, -285, math.pi / 2), (63.5, -285, -math.pi / 2)]   # two theatres facing the south square
TERAMACHI = [(-502, y, math.pi / 2, 'temple_a' if k % 2 == 0 else 'temple_b') for k, y in enumerate((-328, -384, -440, -496))]
PARK = (430, 365, 72)   # cherry-blossom park (hanami): centre x, y, radius
RESERVED = PLAZAS + [(x - 17, x + 17, y - 14, y + 14) for x, y, _ in THEATRES] + [(-534, -470, y - 24, y + 24) for _, y, _, _ in TERAMACHI] + \
           [(PARK[0] - PARK[2], PARK[0] + PARK[2], PARK[1] - PARK[2], PARK[1] + PARK[2])]
LANE_AREAS = [  # back lanes that fill the quarters: (x0, x1, y0, y1, step along x, step along y, kind)
    (-420, 420, -545, -265, 120, 70, 'town'),    # merchant and craft quarter south of the river: 120 x 70 m blocks
    (-560, 560, -175, -150, 0, 25, 'town'),       # strip between the river and the east-west road
    (-140, -40, -95, 140, 50, 50, 'town'),        # west of the shop street
    (45, 230, -95, 290, 60, 50, 'town'),          # east of the shop street
    (-450, -60, 20, 225, 130, 60, 'samurai'),     # samurai quarter
    (270, 560, -95, 300, 100, 70, 'town'),        # east quarter
    (-400, 400, 540, 770, 130, 66, 'samurai'),    # samurai quarter north of the castle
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
    if len(P) == 1:   # one point (asked a million times while placing things): plain arithmetic is ten times faster than numpy
        x, y = float(P[0][0]), float(P[0][1]); best = 1e18
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; t = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy); t = 0.0 if t < 0 else 1.0 if t > 1 else t
            qx, qy = x - ax - t * dx, y - ay - t * dy; q = qx * qx + qy * qy
            if q < best: best = q
        return np.array([math.sqrt(best)])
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
    P = np.stack([X.ravel(), Y.ravel()], 1)
    for line, wd in ((RIVER, RIVER_W), (MOAT, MOAT_W)):
        d = poly_dist(P, line).reshape(X.shape)
        k = 1 - smooth(d, wd / 2 + 1, wd / 2 + 7); h = h * (1 - k) - 2.4 * k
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
        if 'sink' in pl:  # the castle's own moat and banks: sink the land under the castle plateau
            sx0, sx1, sy0, sy1 = pl['sink']
            target = np.where(np.minimum.reduce([lx - sx0, sx1 - lx, ly - sy0, sy1 - ly]) > 2, -2.8, target)
            h = np.where(np.minimum.reduce([lx - sx0, sx1 - lx, ly - sy0, sy1 - ly]) > 2, -2.8, h)
        if pl.get('hill'):  # the pass: road ledge at z, the valley side 12 m lower
            target = np.where(lx > 3.0, pl['z'] - 12.6, target)
        h = h * (1 - w) + target * w
    # the outer moat sits inside the castle's flattened box: carve it again after the flattening
    d = poly_dist(np.stack([X.ravel(), Y.ravel()], 1), MOAT).reshape(np.shape(X))
    k = 1 - smooth(d, MOAT_W / 2 + 1, MOAT_W / 2 + 4); h = h * (1 - k) - 2.4 * k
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
        if any(x0 - 4 < x < x1 + 4 and y0 - 4 < y < y1 + 4 for (x0, x1, y0, y1) in RESERVED): return False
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

def road_mat():
    """Trodden earth: two cart ruts, a lighter crown, scattered pebbles, mottled wear (object x = along, y = across in -1..1)."""
    m = ink('t_road_main', (0.86, 0.80, 0.68), wash=0.10, shade=0.05); nt = m.node_tree; N = nt.nodes; L = nt.links
    cm = next(nd for nd in N if nd.label == 'wash'); src = cm.inputs['B'].links[0].from_socket
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    def math_(op, a, b=None, v=None):
        n_ = N.new('ShaderNodeMath'); n_.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n_.inputs[i].default_value = x
            else: L.new(x, n_.inputs[i])
        return n_.outputs[0]
    ay = math_('ABSOLUTE', sep.outputs['Y'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    rut = math_('POWER', math_('DIVIDE', math_('SUBTRACT', ay, 0.36), 0.08), 2.0); rut = math_('EXPONENT', math_('MULTIPLY', rut, -1.0))
    rut = math_('MULTIPLY', rut, math_('MULTIPLY_ADD', nz.outputs['Fac'], 0.6, 0.0) if False else nz.outputs['Fac'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.2; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    peb = math_('LESS_THAN', vo.outputs['Distance'], 0.09)
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.08; n2.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], n2.inputs['Vector'])
    f = math_('SUBTRACT', 1.0, math_('MULTIPLY', rut, 0.30))
    f = math_('MULTIPLY', f, math_('SUBTRACT', 1.0, math_('MULTIPLY', peb, 0.22)))
    f = math_('MULTIPLY', f, math_('MULTIPLY_ADD', n2.outputs['Fac'], 0.26, 0.88))
    f = math_('MULTIPLY', f, math_('MULTIPLY_ADD', math_('SUBTRACT', 1.0, ay), 0.05, 0.97))
    L.new(math_('MULTIPLY', src, f), cm.inputs['B'])
    return m

def road_surfaces():
    """A worn earth surface on every town street (ruts, pebbles, wear) instead of bare paper-coloured ground."""
    mat = road_mat(); n = 0
    for name, pts, w, kind in ROADS:
        if kind not in ('town', 'monzen', 'harbour', 'samurai', 'bailey', 'rural'): continue
        for i in range(len(pts) - 1):
            a, b = np.array(pts[i], float), np.array(pts[i + 1], float); L = np.linalg.norm(b - a); u = (b - a) / L; ang = math.atan2(u[1], u[0])
            nn = max(1, int(L / 3.0)); vs, fs = [], []
            for k in range(nn + 1):
                s_ = L * k / nn
                for t in (-1.0, -0.5, 0.0, 0.5, 1.0):
                    p = a + u * s_ + np.array([-u[1], u[0]]) * t * (w / 2 - 0.4)
                    zz = hz(*p)
                    vs.append((s_, t, zz + 0.075 if zz > -0.5 else -10.0))
                if k:
                    for j in range(4): q = (k - 1) * 5 + j; fs.append((q, q + 1, q + 6, q + 5))
            ob = poly(f'noline_road_{name}_{i}', vs, fs, mat); ob.location = (a[0], a[1], 0); ob.rotation_euler = (0, 0, ang); ob.scale = (1, w / 2 - 0.4, 1); n += 1
    print('road surfaces', n, flush=True)

def ripples(name, pts, width, density, seed):
    """Short dark ink dashes on a water strip, along the flow, so water reads as water and not as a lawn."""
    rnd = random.Random(seed); vs, fs = [], []; cams = cam_clear()
    for (p, u) in road_points(pts, 1.0):
        if rnd.random() > density: continue
        nrm = np.array([-u[1], u[0]]); c = p + nrm * rnd.uniform(-width / 2, width / 2) + u * rnd.uniform(-0.5, 0.5)
        if near_cam(c, cams, 12.0): continue   # so close to the camera a dash reads as a floating plank
        L, w = rnd.uniform(0.8, 3.2), rnd.uniform(0.05, 0.12); a, b = c - u * L / 2, c + u * L / 2; i = len(vs)
        vs += [(*(a - nrm * w), -0.92), (*(b - nrm * w * 0.3), -0.92), (*(b + nrm * w * 0.3), -0.92), (*(a + nrm * w), -0.92)]; fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    me.materials.append(ink('t_ripple', (0.42, 0.56, 0.68), shade=0.0, wash=0.05))  # a darker blue of the water, not grey
    ob = bpy.data.objects.new('noline_' + name, me); link(ob, 'Land'); return ob

def castle_hill(lib):
    """Outer moat ring with battered stone walls, plastered walls on top, turrets, two gates and the outer-bailey mansions."""
    cm = sys.modules['castle']; m = models.mats()
    col = bpy.data.collections.new('Castle hill'); sc.collection.children.link(col)
    with Capture() as cp:
        water = ink('t_river', (0.52, 0.66, 0.76), shade=0.05, wash=0.08, grain='water')
        (x0, y0), (x1, y1) = MOAT[0], MOAT[2]
        for k, (a, b) in enumerate([((x0 - 11, y0), (x1 + 11, y0)), ((x1, y0 - 11), (x1, y1 + 11)), ((x1 + 11, y1), (x0 - 11, y1)), ((x0, y1 + 11), (x0, y0 - 11))]):
            strip(f'moat_water{k}', [a, b], MOAT_W + 6, -0.95, water, step=10)
        h, zb, top = 6.6, -2.4, 4.2
        # town side of the moat: a low stone revetment, open at the causeway and the west bridge
        oy0, oy1, ox0, ox1 = y0 - 11, y1 + 11, x0 - 11, x1 + 11
        for k, (a, b, y) in enumerate([(ox0 - 3, -7, oy0), (7, ox1 + 3, oy0), (ox0 - 3, ox1 + 3, oy1)]):
            cm.ishigaki(f'mrev_h{k}', (a + b) / 2, y, b - a, 6, 3.2, z0=zb, batter=0.2, layers=4)
        for k, (x, a, b) in enumerate([(ox0, oy0, 374), (ox0, 386, oy1), (ox1, oy0, oy1)]):
            cm.ishigaki(f'mrev_v{k}', x, (a + b) / 2, 6, b - a, 3.2, z0=zb, batter=0.2, layers=4)
        ix0, ix1, iy0, iy1 = x0 + MOAT_W / 2 + 3, x1 - MOAT_W / 2 - 3, y0 + MOAT_W / 2 + 3, y1 - MOAT_W / 2 - 3
        runs = [('s', (ix0, -7), iy0), ('s', (7, ix1), iy0), ('n', (ix0, ix1), iy1)]
        for k, (side, (a, b), y) in enumerate(runs):
            cm.ishigaki(f'ow_{side}{k}', (a + b) / 2, y, b - a, 6, h, z0=zb, batter=0.3, layers=9)
            dobei(f'owall_{side}{k}', (a, y + (-2.4 if side == 's' else 2.4)), (b, y + (-2.4 if side == 's' else 2.4)), top)
        for k, (x, (a, b)) in enumerate([(ix0, (iy0, 374)), (ix0, (386, iy1)), (ix1, (iy0, iy1))]):
            cm.ishigaki(f'ow_v{k}', x, (a + b) / 2, 6, b - a, h, z0=zb, batter=0.3, layers=9)
            dobei(f'owall_v{k}', (x - 2.4 * (1 if x < 0 else -1), a), (x - 2.4 * (1 if x < 0 else -1), b), top)
        for k, (x, y) in enumerate([(ix0, iy0), (ix1, iy0), (ix0, iy1), (ix1, iy1), (ix1, (iy0 + iy1) / 2), (-60, iy1), (70, iy1)]):
            cm.yagura(f'cturret{k}', x, y, top, w=8, d=7)
        # south gate: earth causeway and a two-storey gatehouse; west gate: wooden bridge and gatehouse
        ripples('moat_ripples', [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], MOAT_W - 2, 0.35, 7)
        box('causeway', (0, y0, -1.2), (12, MOAT_W + 6, 2.4), ink('t_causeway', (0.84, 0.80, 0.70), shade=0.1, grain='plaster'))
        for sx in (-1, 1): box(f'causeway_edge{sx}', (sx * 6.2, y0, -1.1), (0.5, MOAT_W + 6, 2.3), m['stone'])
        gatehouse('gate_south', 0, iy0, 0)
        models.bridge('bridge_castle_west', (x0 - 12, 380), (x0 + 12, 380), width=6, rise=1.0, z0=0.25)
        gatehouse('gate_west', ix0, 380, -90)
        # the keep platform: battered stone walls on its west, east and north sides, plastered walls and two corner turrets on top
        for k, (cx, cy, lx, ly) in enumerate([(-84, 386, 6, 70), (84, 386, 6, 70), (0, 422, 174, 6)]):
            cm.ishigaki(f'hon_wall{k}', cx, cy, lx, ly, 5.6, z0=-0.3, batter=0.25, layers=7)
        dobei('hon_dobei_w', (-84.5, 352), (-84.5, 420), 5.2); dobei('hon_dobei_e', (84.5, 352), (84.5, 420), 5.2); dobei('hon_dobei_n', (-84, 422.5), (84, 422.5), 5.2)
        for k, x in enumerate((-84, 84)): cm.yagura(f'hon_turret{k}', x, 422, 5.2, w=8, d=7)
    for o in cp.objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    # castle grounds: grass on the platform, raked gravel in the forecourt instead of the pale ground
    for o in bpy.data.objects:
        if o.name.startswith('inner_ground') and o.type == 'MESH': o.data.materials[0] = ink('t_bailey', (0.80, 0.82, 0.71), wash=0.16, shade=0.08)
        if o.name.startswith(('near_bank', 'ground')) and o.type == 'MESH' and any(c.name == 'Set: castle' for c in o.users_collection):
            o.data.materials[0] = ink('t_gravel', (0.86, 0.83, 0.75), wash=0.12, shade=0.05, grain='plaster')

def dobei(name, a, b, z0, h=2.0):
    """Plastered wall with a tile cap along a to b (2D), standing at height z0."""
    m = models.mats(); a, b = Vector((*a, 0)), Vector((*b, 0)); c = (a + b) / 2; L = (b - a).length; ang = math.atan2(b.y - a.y, b.x - a.x)
    with Capture() as cp:
        box(name + '_w', (0, 0, h / 2), (L, 0.5, h), m['plaster'])
        box(name + '_band', (0, 0, h * 0.45), (L + 0.02, 0.52, 0.12), m['dark'])
        for i in range(int(L / 3)): box(f'{name}_hole{i}', (-L / 2 + 1.5 + i * 3, 0, h * 0.7), (0.3, 0.54, 0.3 if i % 2 else 0.22), m['black'])
        gable_roof(name + '_cap', 0, 0, L, 0.5, h, 0.35, 0.35, m['tile2'], axis='x', ribs=False)
    group(cp.objs, (c.x, c.y, z0), (0, 0, ang), name)

def gatehouse(name, x, y, turn):
    """Two-storey gate (yagura-mon): heavy posts and doors below, a plastered storey with windows above, hip roof."""
    m = models.mats()
    with Capture() as cp:
        for sx in (-1, 1):
            box(f'{name}_tower{sx}', (sx * 7.5, 0, 2.1), (5, 8, 4.2), m['stone'])
            box(f'{name}_post{sx}', (sx * 3.2, -2.6, 2.6), (0.6, 0.6, 5.2), m['dark']); box(f'{name}_postb{sx}', (sx * 3.2, 2.6, 2.6), (0.6, 0.6, 5.2), m['dark'])
            box(f'{name}_door{sx}', (sx * 1.55, -2.6, 2.3), (3.0, 0.2, 4.4), m['wood'])
            for k in range(3): box(f'{name}_stud{sx}{k}', (sx * 1.55, -2.72, 1.2 + k * 1.3), (2.8, 0.06, 0.12), m['black'])
        box(f'{name}_beam', (0, -2.6, 5.3), (7.4, 0.7, 0.5), m['dark'])
        box(f'{name}_upper', (0, 0, 7.4), (21, 8.5, 3.8), m['plaster'])
        for k in range(5): box(f'{name}_win{k}', (-8 + k * 4, -4.28, 7.6), (1.4, 0.06, 1.0), m['black'])
        box(f'{name}_skirt', (0, 0, 5.75), (21.6, 9.1, 0.5), m['dark'])
        hip_roof(f'{name}_roof', 0, 0, 21, 8.5, 9.3, 3.4, 1.3, m['tile'], flare=0.5, ribs=False)
    group(cp.objs, (x, y, 0), (0, 0, math.radians(turn)), name)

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
    grass = np.array(srgb((0.80, 0.83, 0.71))); sand = np.array(srgb((0.88, 0.84, 0.72))); hill = np.array(srgb((0.42, 0.55, 0.41))); rock = np.array(srgb((0.56, 0.62, 0.58)))
    z = Z.ravel(); nz = (np.sin(X.ravel() * 0.05) * np.cos(Y.ravel() * 0.043) + np.sin(X.ravel() * 0.013 + 2) * 0.6) * 0.5 + 0.5
    col = grass * (1 - smooth(z, -0.6, -0.1))[:, None] * 0 + grass
    col = sand + (col - sand) * smooth(z, -1.0, -0.2)[:, None]
    col = col + (hill - col) * smooth(z, 4, 40)[:, None] * 0.95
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
    water = ink('t_river', (0.52, 0.66, 0.76), shade=0.05, wash=0.08, grain='water')
    strip('river', RIVER, RIVER_W + 6, -0.95, water, step=6.0)
    ripples('river_ripples', RIVER, RIVER_W - 2, 0.45, 3)
    poly('sea', [(-3500, -3500, -0.95), (3500, -3500, -0.95), (3500, -580, -0.95), (-3500, -580, -0.95)], [(0, 1, 2, 3)], ink('t_sea', (0.50, 0.64, 0.75), shade=0.05, wash=0.1, grain='water'))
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
    road = ink('t_road', (0.86, 0.80, 0.68), wash=0.10, shade=0.05)
    for name, pts, w, kind in ROADS: strip('road_' + name, pts, w, 0.06 if kind == 'none' else 0.02, road)
    road_surfaces(); gutters()
    # mountains all round: a snowy cone and two ranges in the north, wooded ranges east and west, islands in the sea
    far_range('mt_v2_fuji', -4200, 3600, 4200, lambda x: fuji(x, -560.0, 830.0), range_mat('v2_fuji', (0.46, 0.57, 0.70), MIST, 140, 620, snow=(560, 330)))
    hump = lambda x, *ps: sum(h * np.exp(-((x - c) / w) ** 2) for c, w, h in ps)
    far = range_mat('v2_far', (0.52, 0.65, 0.76), MIST, 40, 300); mid = range_mat('v2_mid', (0.38, 0.54, 0.58), MIST, 20, 175)
    far_range('mt_v2_far', -4200, 4200, 3300, lambda x: 150 + hump(x, (980, 520, 210), (-1500, 500, 120)) + inklib._fbm(len(x), 5, 7, 9) * 48, far)
    far_range('mt_v2_mid', -3600, 3600, 2500, lambda x: 96 + hump(x, (620, 260, 95), (-640, 300, 60)) + inklib._fbm(len(x), 9, 8, 14) * 26, mid)
    for k, (sx, ang) in enumerate([(-1, 90), (1, -90)]):
        for nm, dist, base, amp, ps, mt, sd in (('far', 3300, 170, 52, ((-900, 480, 190), (900, 420, 150)), far, 15), ('mid', 2450, 90, 28, ((300, 300, 90), (-1500, 320, 80), (1700, 260, 60)), mid, 19)):
            ob = far_range(f'mt_v2_side_{nm}{k}', -3300, 3300, 0, lambda x: base + hump(x, *ps) + inklib._fbm(len(x), sd + k, 8, 12) * amp, mt); ob.rotation_euler = (0, 0, math.radians(ang)); ob.location = (sx * dist, 0, 0)
    for k, (x, w, h) in enumerate([(-900, 160, 70), (700, 220, 90), (1600, 140, 55), (-2000, 300, 120)]):
        far_range(f'isle_{k}', x - w, x + w, -1500 - k * 250, lambda q: h * np.clip(1 - ((q - x) / w) ** 2, 0, 1) ** .8 * (0.75 + 0.25 * np.exp(-((q - x) / (w * .4)) ** 2)) + inklib._fbm(len(q), 20 + k, 7, 10) * h * .07 * (np.abs(q - x) < w * .96), range_mat(f't_isle{k}', (0.33, 0.49, 0.50), MIST, -2, h * .8, k=5), n=400, z0=-3)

def gutters():
    """Stone gutters and kerbs along both edges of every shop street: a dark channel with slabs on both sides, open at crossings."""
    r = random.Random(4); tones = [ink(f't_slab{i}', c, shade=0.3, wash=0.16) for i, c in enumerate([(0.74, 0.73, 0.69), (0.66, 0.66, 0.64), (0.80, 0.77, 0.70), (0.60, 0.62, 0.62)])]; dark = ink('t_gutter', (0.29, 0.32, 0.33), shade=0.2, wash=0.25); nr = ns = 0
    for name, pts, w, kind in ROADS:
        if kind not in ('town', 'monzen', 'harbour'): continue
        P = [(p, u) for p, u in road_points(pts, 1.0)]
        if not P: continue
        XY = np.array([p for p, _ in P]); near = np.zeros(len(P), bool)
        for n2, p2, w2, _ in ROADS:
            if n2 != name: near |= poly_dist(XY, p2) < w2 / 2 + 1.0
        for x0, x1, y0, y1 in PLAZAS: near |= (XY[:, 0] > x0 - 1) & (XY[:, 0] < x1 + 1) & (XY[:, 1] > y0 - 1) & (XY[:, 1] < y1 + 1)
        near |= poly_dist(XY, RIVER) < RIVER_W / 2 + 5; Z = height(XY[:, 0], XY[:, 1]); near |= Z < -0.5
        with Capture() as cp:
            b = MB(f't_kerb_{name}')
            for s_ in (-1, 1):
                for (p, u), bad, z in zip(P, near, Z):
                    if bad: continue
                    nn = np.array([-u[1], u[0]]) * s_; an = math.atan2(u[1], u[0]); h = r.uniform(-.012, .012); at = lambda o, zz: (*(p + nn * (w / 2 + o)), z + zz)
                    b.box(r.choice(tones), at(0.36, 0.03 + h), (r.uniform(.93, .985), 0.56, 0.24), turn=an); b.box(tones[1], at(-0.46, 0.0 + h), (0.985, 0.15, 0.24), turn=an); b.quads(dark, [Vector(at(o, 0.078)) + Vector((u[0], u[1], 0)) * e for o, e in ((-0.40, -.5), (-0.40, .5), (0.10, .5), (0.10, -.5))], [(0, 1, 2, 3)]); ns += 2
            b.finish('Land'); nr += 1
    print('gutters on', nr, 'streets,', ns, 'slabs', flush=True)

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
        x0, x1, y0, y1 = pl.get('keepout') or pl['bbox']; a = math.radians(-pl['rot'])
        mg, rr = (1.0, min(r, 5.0)) if 'keepout' in pl else (margin, r)  # the keep's walls are exact: houses may stand close
        lx = (x - pl['pos'][0]) * math.cos(a) - (y - pl['pos'][1]) * math.sin(a); ly = (x - pl['pos'][0]) * math.sin(a) + (y - pl['pos'][1]) * math.cos(a)
        if x0 - mg - rr < lx < x1 + mg + rr and y0 - mg - rr < ly < y1 + mg + rr: return True
    for (x0, x1, y0, y1) in PLAZAS:
        if x0 - r < x < x1 + r and y0 - r < y < y1 + r: return True
    P = np.array([[x, y]])
    if poly_dist(P, RIVER)[0] < RIVER_W / 2 + 4 + r: return True
    if poly_dist(P, MOAT)[0] < MOAT_W / 2 + 6 + min(r, 6.0): return True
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

ALLV = {**models.VARIANTS, **districts.BUILDINGS}

def line_houses(lib, taken):
    col = bpy.data.collections.new('Houses'); sc.collection.children.link(col)
    rnd = random.Random(31); count = 0
    shops = [k for k in districts.BUILDINGS if k.startswith('shop_')]
    homes = ['machiya_a', 'machiya_b', 'machiya_c', 'machiya2_a', 'machiya2_b', 'machiya2_c']
    special = ['sento', 'terakoya', 'teahouse_a', 'physician', 'inn', 'teahouse_b', 'terakoya', 'kura']; ns = [0]
    def pick(kind):
        if kind == 'town':
            if rnd.random() < 0.045: ns[0] += 1; return special[ns[0] % len(special)]
            return rnd.choice(shops) if rnd.random() < 0.72 else rnd.choice(homes + ['kura'])
        if kind == 'monzen':  # shops and teahouses lining a temple or shrine approach
            return rnd.choice(['teahouse_a', 'teahouse_b', 'shop_dango', 'shop_sweets', 'shop_tea', 'shop_soba', 'shop_prints', 'shop_books', 'shop_tobacco', 'shop_umbrella'])
        return rnd.choice({'harbour': ['kura', 'kura', 'shed', 'machiya2_a', 'kura', 'shop_fish', 'shop_rice_b', 'shop_sake', 'machiya_c'],
                           'samurai': ['samurai_wall', 'samurai_wall', 'samurai_gate'], 'bailey': ['mansion', 'samurai_gate', 'samurai_wall', 'samurai_gate'],
                           'rural': ['farmhouse_a', 'farmhouse_b', 'shed']}[kind])
    for name, pts, w, kind in ROADS:
        if kind == 'none': continue
        for side in (-1, 1):
            i = 0; segs = road_points(pts, 1.0); k = 0.0
            while i < len(segs):
                v = pick(kind); _, _, vw, vd = ALLV[v]
                gap = rnd.uniform(0.2, 0.8) if kind in ('town', 'monzen') else rnd.uniform(4, 14) if kind != 'rural' else rnd.uniform(20, 60)
                if kind in ('samurai', 'bailey'): gap = rnd.uniform(0.5, 1.5)
                j = int(i + vw / 2)
                if j >= len(segs): break
                p, u = segs[j]; n = np.array([-u[1], u[0]]) * side
                c = p + n * (w / 2 + vd / 2 + 0.6)
                r = math.hypot(vw, vd) / 2
                circ = [(*(c + n * vd / 4), vw / 2), (*(c - n * vd / 4), vw / 2)]
                if kind == 'rural' and rnd.random() < 0.35: i = j + int(gap); continue
                back = c + n * vd / 2
                if float(height(np.array([back[0]]), np.array([back[1]]))[0]) < -0.3: i = j + int(gap); continue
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
    # garden trees behind the houses in town
    for _ in range(1600):
        x, y = rnd.uniform(-650, 650), rnd.uniform(-560, 320)
        put(['pine_0', 'pine_1', 'pine_2', 'pine_3', 'maple_0', 'maple_1', 'sakura_0', 'leaf_0', 'ume_0', 'ume_1', 'bamboo_0', 'keyaki_1'], x, y, r=3.5)
    for _ in range(2600):  # gardens of the samurai quarter behind the castle: every compound full of old trees
        put(['pine_0', 'pine_1', 'pine_3', 'pine_0', 'maple_0', 'keyaki_0', 'keyaki_1', 'ume_0', 'bamboo_1', 'sakura_2', 'sugi_1', 'maple_1'], rnd.uniform(-420, 420), rnd.uniform(515, 790), r=2.6, smin=1.0, smax=1.7)
    for _ in range(900):  # and the older samurai quarter west of the castle
        put(['pine_0', 'pine_1', 'pine_3', 'maple_0', 'keyaki_0', 'ume_0', 'sakura_2', 'maple_1'], rnd.uniform(-450, -170), rnd.uniform(-60, 225), r=2.6, smin=1.0, smax=1.6)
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


def offset_pts(pts, off):
    out = []
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], float), np.array(pts[i + 1], float); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]) * off
        out += [tuple(a + n), tuple(b + n)]
    return out

def hz(x, y): return float(height(np.array([x]), np.array([y]))[0])

def place(lib, name, x, y, ang, col, taken=None, circles=None, z=None, scale=1.0):
    ob = models.instance(lib, name, (x, y, hz(x, y) + 0.08 if z is None else z), ang, scale, coll=col)
    for (qx, qy, qr) in (circles or []): take(taken, qx, qy, qr)
    return ob

def front_ang(f):
    """Rotation that turns a model's front (-y) to face direction f (2D)."""
    return math.atan2(f[0], -f[1])

def footprint(x, y, ang, w, d):
    """Two circles covering a w x d footprint turned by ang (for the 'taken' grid)."""
    ax = np.array([math.cos(ang), math.sin(ang)]); ay = np.array([-math.sin(ang), math.cos(ang)])
    if w >= d: return [(*(np.array([x, y]) + ax * s * w / 4), max(d, w / 2) / 2 + 0.5) for s in (-1, 1)]
    return [(*(np.array([x, y]) + ay * s * d / 4), max(w, d / 2) / 2 + 0.5) for s in (-1, 1)]

def compound_wall(name, x0, x1, y0, y1, gap=(-4, 4), mat=None):
    """Temple wall (tsuiji) round a rectangle, open on the south side between gap (x offsets from the centre)."""
    m = models.mats(); wall = mat or ink('t_tsuiji', (0.88, 0.80, 0.62), shade=0.3, grain='plaster'); cx = (x0 + x1) / 2
    runs = [((x0, y0), (cx + gap[0], y0)), ((cx + gap[1], y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for k, (a, b) in enumerate(runs):
        a, b = Vector((*a, 0)), Vector((*b, 0)); c = (a + b) / 2; L = (b - a).length; ang = math.atan2(b.y - a.y, b.x - a.x)
        with Capture() as cp:
            box(f'{name}{k}_w', (0, 0, 1.25), (L, 0.7, 2.5), wall)
            for j in range(3): box(f'{name}{k}_l{j}', (0, 0, 1.4 + j * 0.3), (L + 0.02, 0.72, 0.05), m['plaster'])
            gable_roof(f'{name}{k}_cap', 0, 0, L, 0.7, 2.5, 0.35, 0.3, m['tile2'], axis='x', ribs=False)
        group(cp.objs, (c.x, c.y, hz(c.x, c.y)), (0, 0, ang), f'{name}{k}')

def landmarks(lib, taken):
    """The places a real castle town had: the magistrate's office, riding ground and garden in the castle bailey, theatres and
    stalls on the squares at the bridge, a row of temples (teramachi), the temple and shrine approaches, ward gates on the lanes."""
    col = bpy.data.collections.new('Landmarks'); sc.collection.children.link(col); rnd = random.Random(21)
    # castle bailey
    place(lib, 'bugyosho', -55, 274.5, math.pi, col, taken, footprint(-55, 274.5, 0, 34, 22))
    with Capture() as cp:  # riding ground (baba): sand track with a rail fence
        box('baba_sand', (62, 274, 0.02), (72, 9, 0.06), ink('t_sand', (0.90, 0.86, 0.74), wash=0.12, shade=0.05, grain='plaster'))
        for sy in (-1, 1):
            for k in range(25): box(f'baba_post{sy}{k}', (26 + k * 3, 274 + sy * 4.8, 0.6), (0.14, 0.14, 1.2), models.mats()['dark'])
            box(f'baba_rail{sy}', (62, 274 + sy * 4.8, 1.05), (72, 0.08, 0.1), models.mats()['wood'])
    for o in cp.objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    for k in range(4): take(taken, 30 + k * 20, 274, 9)
    place(lib, 'pond_garden', 116, 418, math.pi / 2, col, taken, [(116, 406, 13), (116, 430, 13)])
    place(lib, 'inari', -118, 455, -math.pi / 2, col, taken, [(-118, 455, 4)])
    # squares at the bridge ends: theatres, stalls, teahouse benches, banners, lanterns
    for (x, y, a) in THEATRES: place(lib, 'theatre', x, y, a, col, taken, footprint(x, y, a + math.pi / 2, 30, 24))
    road = ink('t_road', (0.86, 0.80, 0.68), wash=0.10, shade=0.05)
    cams = cam_clear()
    for (x0, x1, y0, y1) in PLAZAS:
        ob = box(f'plaza_{x0}', ((x0 + x1) / 2, (y0 + y1) / 2, 0.035), (x1 - x0, y1 - y0, 0.07), road)
        for c in list(ob.users_collection): c.objects.unlink(ob)
        col.objects.link(ob)
        for x in np.arange(x0 + 6, x1 - 4, 9.0):
            if abs(x) < 8: continue
            for y in (y0 + 5, y1 - 5):
                v = rnd.choice(['stall', 'stall', 'teabench', 'barrels', 'stall'])
                if near_cam((x, y), cams, 7.5): continue
                place(lib, v, x + rnd.uniform(-1, 1), y, 0.0 if y > (y0 + y1) / 2 else math.pi, col)
        for k, x in enumerate((x0 + 3, x1 - 3)):
            place(lib, 'nobori_hono', x, (y0 + y1) / 2, math.pi / 2, col); place(lib, 'willow_0' if k else 'willow_1', x, y1 - 2, 0, col)
        place(lib, 'lantern_row', (x0 + x1) / 2 - 18, (y0 + y1) / 2, 0, col); place(lib, 'lantern_row', (x0 + x1) / 2 + 18, (y0 + y1) / 2, 0, col)
    # teramachi: four temples on the west edge of the merchant quarter
    for (x, y, a, v) in TERAMACHI: place(lib, v, x, y, a, col, taken, footprint(x, y, a + math.pi / 2, 56, 44))
    for y in np.arange(-306, -540, -9.0):  # cedars and pines along the temple row, on the town side of the road
        place(lib, rnd.choice(['sugi_0', 'sugi_1', 'pine_1', 'sugi_2']), -463 + rnd.uniform(-1, 1), y, rnd.uniform(0, 6.28), col, taken, [(-463, y, 2.5)], scale=rnd.uniform(0.9, 1.2))
    # the big temple: a wall round its ground, a graveyard behind, lanterns along its approach
    compound_wall('temple_wall', -333, -267, -56, 9, gap=(-4.5, 4.5))
    with Capture() as cp: districts.gravestones('temple_graves', -326, 13.5, 35, 3, 9)
    for o in cp.objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    take(taken, -300, 16, 26)
    for y in (-98, -86, -74, -62): place(lib, 'stone_lanterns', -300, y, 0, col)
    # the shrine approach (sando): a red gate at the road, stone lanterns, a stone gate before the shrine, banners
    place(lib, 'torii_red', 250, -103, 0, col)
    for y in np.arange(-88, 36, 12.5): place(lib, 'stone_lanterns', 250, y, 0, col)
    place(lib, 'torii_stone', 250, 44, 0, col); place(lib, 'nobori_hono', 250, 38, 0, col)
    # ward gates (kido) with their guard huts at the lane mouths
    n = 0
    for name, pts, w, kind in list(ROADS):
        if not name.startswith('lane_') or kind != 'town': continue
        a, b = np.array(pts[0], float), np.array(pts[-1], float); u = (b - a) / np.linalg.norm(b - a)
        for end, dirn in ((a, u), (b, -u)):
            if rnd.random() < 0.45: continue
            p = end + dirn * 3.5; ang = math.atan2(dirn[0], -dirn[1])  # local x across the lane
            hut = p + np.array([math.cos(ang), math.sin(ang)]) * 4.6
            if blocked(hut, 1.5, taken, margin=1, r_road=-w / 2 + 1.0): continue
            place(lib, 'kido', p[0], p[1], ang, col, taken, [(hut[0], hut[1], 2.4)]); n += 1
    print('landmarks, ward gates', n, flush=True)

def river_life(lib, taken):
    """Cherry trees and benches on the north bank, willows, storehouses and boats on the south bank, boats on the water."""
    col = bpy.data.collections.new('Riverside'); sc.collection.children.link(col); rnd = random.Random(8); nk = 0
    def free_bank(c, r):
        P = np.array([c])
        if any(poly_dist(P, pts)[0] < w / 2 + r for _, pts, w, _ in ROADS): return False
        if any(x0 - r < c[0] < x1 + r and y0 - r < c[1] < y1 + r for (x0, x1, y0, y1) in PLAZAS): return False
        cell = (int(c[0] // 20), int(c[1] // 20))
        return not any((q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 < (q[2] + r) ** 2
                       for i in (-1, 0, 1) for j in (-1, 0, 1) for q in taken.get((cell[0] + i, cell[1] + j), []))
    for k, (p, u) in enumerate(road_points(RIVER, 13.0)):
        if abs(p[0]) > 760: continue
        nrm = np.array([-u[1], u[0]])
        c = p + nrm * (RIVER_W / 2 + 6.5)
        if free_bank(c, 2.5) and abs(hz(*c)) < 0.4:
            place(lib, rnd.choice(['sakura_0', 'sakura_1']), c[0], c[1], rnd.uniform(0, 6.28), col, taken, [(c[0], c[1], 2.5)], z=hz(*c), scale=rnd.uniform(1.0, 1.3))
            if k % 5 == 2:
                cb = c + nrm * 3.0
                if free_bank(cb, 1.5): place(lib, 'teabench', cb[0], cb[1], front_ang(-nrm), col, taken, [(cb[0], cb[1], 1.5)])
        c = p - nrm * (RIVER_W / 2 + 5.5)
        if free_bank(c, 2.5) and abs(hz(*c)) < 0.4:
            place(lib, rnd.choice(['willow_0', 'willow_1']), c[0], c[1], rnd.uniform(0, 6.28), col, taken, [(c[0], c[1], 2.5)], z=hz(*c))
        if abs(p[0]) > 70 and abs(p[0]) < 520:  # riverside storehouses (kura) facing the water, in twos and threes
            for j in range(2):
                q = p + u * (j - 0.5) * 6.5 - nrm * (RIVER_W / 2 + 13.5)
                if free_bank(q, 3.6) and abs(hz(*q)) < 0.4:
                    place(lib, 'kura', q[0], q[1], front_ang(nrm), col, taken, [(q[0], q[1], 3.6)]); nk += 1
        if False:  # boats on the river now come from waterfront.build (moving, with boatmen)
            b = p + nrm * rnd.uniform(-RIVER_W / 2 + 2.5, RIVER_W / 2 - 2.5)
            if not any(abs(b[0] - bx) < 8 and abs(b[1] - (by0 + by1) / 2) < 30 for _, (bx, by0), (_, by1) in BRIDGES):
                place(lib, rnd.choice(['boat_0', 'boat_1']), b[0], b[1], math.atan2(u[1], u[0]) + rnd.uniform(-0.15, 0.15), col, z=-1.05)
    print('riverside kura', nk, flush=True)

ALLEYS = []
def interiors(lib, taken):
    """Back alleys inside the blocks: pairs of row houses facing a narrow lane with a drain board, a shared well and privy,
    laundry, potted plants and now and then a little Inari shrine, as behind every Edo shop street."""
    col = bpy.data.collections.new('Back alleys'); sc.collection.children.link(col); rnd = random.Random(19); n = 0
    earth = ink('t_alley', (0.80, 0.75, 0.64), wash=0.14, shade=0.05, grain='plaster')
    for (X0, X1, Y0, Y1, _, _, kind) in LANE_AREAS:
        if kind != 'town': continue
        for y in np.arange(Y0 + 8, Y1 - 8, 13.5):
            x = X0 + 6
            while x < X1 - 6:
                done = False
                for v, L in (('nagaya8', 22.0), ('nagaya6', 16.5), ('nagaya4', 11.0)):
                    cx = x + L / 2; rows = [(cx, y, math.pi), (cx, y + 7.5, 0.0)]
                    circ = [(cx + s_ * L / 4, yy, max(L / 4, 2.6) + 0.4) for (_, yy, _) in rows for s_ in (-1, 1)]
                    if any(blocked((cx, yy), 2.6, taken, margin=2, r_road=13.0, circles=[c_ for c_ in circ if c_[1] == yy]) for (_, yy, _) in rows): continue
                    for (rx, ry, a) in rows: place(lib, v, rx, ry, a, col, taken, [c_ for c_ in circ if c_[1] == ry])
                    ob = box(f'alley{n}', (cx, y + 3.75, hz(cx, y + 3.75) + 0.08), (L + 3, 3.0, 0.04), earth)
                    for c_ in list(ob.users_collection): c_.objects.unlink(ob)
                    col.objects.link(ob)
                    end = (cx + L / 2 + 2.4, y + 3.75)
                    r_ = rnd.random()
                    if r_ < 0.45 and not blocked(end, 1.8, taken, margin=1, r_road=4): place(lib, 'well_privy', end[0], end[1], -math.pi / 2, col, taken, [(end[0], end[1], 2.4)])
                    elif r_ < 0.6 and not blocked(end, 2.0, taken, margin=1, r_road=4): place(lib, 'inari', end[0], end[1] + 0.5, -math.pi / 2, col, taken, [(end[0], end[1], 2.6)])
                    ALLEYS.append((cx, y + 3.75, L))
                    n += 1; x += L + 6; done = True; break
                if not done: x += 6
    print('back alleys', n, flush=True)

def hanami_park(lib, taken):
    """Cherry-blossom park: cherry trees in groves round a pond garden, paths, red-felt benches and parasols, banners."""
    col = bpy.data.collections.new('Cherry park'); sc.collection.children.link(col); rnd = random.Random(3)
    cx, cy, R = PARK
    place(lib, 'pond_garden', cx, cy, 0, col, taken, [(cx, cy, 20)])
    path = ink('t_road', (0.86, 0.80, 0.68), wash=0.10, shade=0.05)
    ring = [(cx + math.cos(a) * 34, cy + math.sin(a) * 28) for a in np.linspace(0, 6.283, 33)]
    strip('park_path', ring, 3.0, 0.05, path, step=6.0)
    strip('park_path_in', [(cx, cy - R), (cx, cy - 28)], 3.0, 0.05, path, step=6.0)
    for k in range(10):
        a = k / 10 * 6.283 + 0.2; p = (cx + math.cos(a) * 38, cy + math.sin(a) * 32)
        place(lib, 'teabench', p[0], p[1], front_ang((cx - p[0], cy - p[1])), col, taken, [(p[0], p[1], 1.6)])
    for k in range(4): a = k * 1.57 + 0.8; place(lib, 'nobori_hono', cx + math.cos(a) * 31, cy + math.sin(a) * 25, a, col)
    n = 0
    for _ in range(400):
        a = rnd.uniform(0, 6.283); rr = R * math.sqrt(rnd.uniform(0.05, 1.0)); x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        if abs(math.hypot((x - cx) / 34, (y - cy) / 28) - 1) < 0.1 or (abs(x - cx) < 3 and y < cy - 20): continue
        if blocked((x, y), 3.0, taken, margin=2): continue
        place(lib, rnd.choice(['sakura_0', 'sakura_1', 'sakura_0', 'pine_1']), x, y, rnd.uniform(0, 6.28), col, taken, [(x, y, 3.0)], z=hz(x, y), scale=rnd.uniform(1.0, 1.4)); n += 1
    print('park trees', n, flush=True)

def cam_clear():
    """Points along every town bookmark's camera move: props and people keep out of them, so no view starts inside a stall."""
    pts = []
    for keys in town_bookmarks({}).values():
        a, b = np.array(keys[0][1][:2]), np.array(keys[-1][1][:2])
        pts += [a + (b - a) * t for t in np.linspace(0, 1, 5)]
    return np.array(pts)

def near_cam(c, cams, r=7.0):
    return bool(np.min(np.hypot(cams[:, 0] - c[0], cams[:, 1] - c[1])) < r)

def street_props(lib, taken):
    """Carts, fire-bucket tubs, barrels and stalls along the town streets; fire towers, wells and notice boards at crossings."""
    col = bpy.data.collections.new('Street props'); sc.collection.children.link(col)
    rnd = random.Random(55); n = 0
    cams = cam_clear()
    def put(name, c, ang, r):
        nonlocal n
        z = float(height(np.array([c[0]]), np.array([c[1]]))[0]) + 0.08
        models.instance(lib, name, (c[0], c[1], z), ang, coll=col); take(taken, c[0], c[1], r); n += 1
    for name, pts, w, kind in ROADS:
        if kind not in ('town', 'harbour'): continue
        for (p, u) in road_points(pts, 9.0):
            if rnd.random() > 0.45: continue
            side = rnd.choice((-1, 1)); nrm = np.array([-u[1], u[0]]) * side
            opts = ['water_tubs', 'barrels', 'handcart', 'water_tubs'] + (['stall', 'stall'] if w >= 7 else [])
            v = rnd.choice(opts); _, _, pw, pd = models.PROPS[v]
            c = p + nrm * (w / 2 - pd / 2 - 0.3) + u * rnd.uniform(-2, 2)
            if abs(height(np.array([c[0]]), np.array([c[1]]))[0] + 0.08) > 0.3: continue
            if blocked(c, 0.5, {}, margin=2, r_road=-w / 2 + 0.2) or near_cam(c, cams): continue
            put(v, c, math.atan2(-nrm[0], nrm[1]) + (math.pi / 2 if v == 'handcart' else 0), 0.1)
    for (x, y) in [(0, -110), (0, -330), (0, -450), (-150, -330), (150, -450), (250, -110), (120, -110), (-150, -450), (150, -330)]:
        for (dx, dy, v) in [(1, 1, 'fire_tower'), (-1, -1, 'well'), (-1, 1, 'noticeboard')]:
            c = np.array([x + dx * 7.5, y + dy * 7.5])
            if blocked(c, 1.5, taken, margin=2, r_road=1.0) or near_cam(c, cams): continue
            put(v, c, math.atan2(-dx, dy) if v != 'fire_tower' else 0.0, 2.0)
    print('props', n, flush=True)

HAMLET_SPOTS = []   # (x, y): yards of the farm hamlets, filled with farm folk once the crowd library exists
def countryside(lib, taken):
    """Farm hamlets in the open country round the town: thatched farmhouses round a yard, a shed or storehouse, a well,
    rice drying racks and straw stacks, a bamboo windbreak and old trees, vegetable plots in rows, a footpath to the road."""
    col = bpy.data.collections.new('Countryside'); sc.collection.children.link(col)
    rnd = random.Random(404); nh = nb = 0
    soil = ink('t_hatake_soil', (0.71, 0.62, 0.49), shade=0.0, wash=0.14)
    greens = [ink('t_hatake_g%d' % i, c, shade=0.2, wash=0.12) for i, c in enumerate([(0.53, 0.60, 0.43), (0.60, 0.65, 0.46), (0.49, 0.56, 0.44)])]
    path = ink('t_footpath', (0.83, 0.77, 0.64), shade=0.0, wash=0.10)
    def flat(x, y, r):
        zz = [hz(x + dx, y + dy) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))]
        return min(zz) > -0.25 and max(zz) - min(zz) < 1.2 and max(zz) < 14
    def lane_area(x, y):
        return any(x0 - 20 < x < x1 + 20 and y0 - 20 < y < y1 + 20 for (x0, x1, y0, y1, *_ ) in LANE_AREAS)
    cams = cam_clear()
    def put(v, x, y, ang, r, scale=1.0):
        if blocked((x, y), r, taken, margin=2.0) or not flat(x, y, r) or near_cam((x, y), cams, r + 4.0): return False
        models.instance(lib, v, (x, y, hz(x, y) + 0.05), ang, scale, coll=col); take(taken, x, y, r); return True
    cands = [(x + rnd.uniform(-40, 40), y + rnd.uniform(-40, 40)) for x in range(-1100, 1101, 150) for y in range(-520, 901, 150)]
    rnd.shuffle(cands)
    for cx, cy in cands:
        r0 = math.hypot(cx, cy - 100)
        if not (560 < r0 < 1050) or lane_area(cx, cy) or blocked((cx, cy), 30, taken, margin=8) or not flat(cx, cy, 25): continue
        houses = 0; face = rnd.uniform(-0.35, 0.35)   # houses open to the south, round a shared yard
        for k in range(rnd.randint(3, 6)):
            for _ in range(14):
                a = rnd.uniform(0, 6.283); d = rnd.uniform(14, 30); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
                v = rnd.choice(['farmhouse_a', 'farmhouse_b', 'farmhouse_a'])
                ang = math.atan2(-(cx - x), (cy - y)) if rnd.random() < 0.5 else face + rnd.uniform(-0.2, 0.2)
                if put(v, x, y, ang, 7.5):
                    houses += 1
                    if rnd.random() < 0.6:
                        sx, sy = x + math.cos(ang) * 9 * rnd.choice((-1, 1)), y + math.sin(ang) * 9
                        put(rnd.choice(['shed', 'shed', 'kura']), sx, sy, ang, 3.6)
                    break
        if houses < 2: continue
        nh += 1; HAMLET_SPOTS.append((cx, cy))
        put('well', cx + rnd.uniform(-4, 4), cy + rnd.uniform(-4, 4), rnd.uniform(0, 6.28), 1.6)
        for _ in range(rnd.randint(1, 3)):
            a = rnd.uniform(0, 6.283); put('hasa', cx + math.cos(a) * rnd.uniform(8, 16), cy + math.sin(a) * rnd.uniform(8, 16), rnd.uniform(0, 3.14), 4.8)
        for _ in range(rnd.randint(2, 5)):
            a = rnd.uniform(0, 6.283); put('haystack', cx + math.cos(a) * rnd.uniform(6, 18), cy + math.sin(a) * rnd.uniform(6, 18), 0, 1.4, rnd.uniform(0.8, 1.2))
        bx, by = cx + rnd.uniform(-15, 15), cy + rnd.uniform(34, 44)   # bamboo windbreak behind the houses (north)
        for _ in range(rnd.randint(10, 18)):
            put(rnd.choice(['bamboo_0', 'bamboo_1']), bx + rnd.gauss(0, 9), by + rnd.gauss(0, 4), rnd.uniform(0, 6.28), 2.2, rnd.uniform(0.9, 1.3))
        for _ in range(rnd.randint(5, 10)):   # persimmon, zelkova and pine round the yard
            a = rnd.uniform(0, 6.283); dd = rnd.uniform(18, 38)
            put(rnd.choice(['leaf_0', 'keyaki_0', 'keyaki_1', 'pine_0', 'pine_3', 'ume_0', 'sakura_2', 'maple_0']), cx + math.cos(a) * dd, cy + math.sin(a) * dd, rnd.uniform(0, 6.28), 3.0, rnd.uniform(0.9, 1.4))
        for _ in range(rnd.randint(3, 6)):   # vegetable plots: green ridges on dark soil
            a = rnd.uniform(0, 6.283); dd = rnd.uniform(40, 70); px, py = cx + math.cos(a) * dd, cy + math.sin(a) * dd
            pw, ph = rnd.uniform(10, 20), rnd.uniform(8, 16)
            if blocked((px, py), max(pw, ph) / 2, taken, margin=2) or not flat(px, py, max(pw, ph) / 2): continue
            z = hz(px, py) + 0.03; ang = rnd.uniform(-0.3, 0.3); ca, sa = math.cos(ang), math.sin(ang)
            def P(u, v): return (px + u * ca - v * sa, py + u * sa + v * ca)
            vs = [(*P(-pw / 2, -ph / 2), z), (*P(pw / 2, -ph / 2), z), (*P(pw / 2, ph / 2), z), (*P(-pw / 2, ph / 2), z)]
            poly('noline_hatake_soil', vs, [(0, 1, 2, 3)], soil)
            g = rnd.choice(greens); rv, rf = [], []
            v = -ph / 2 + 0.6
            while v < ph / 2 - 0.6:
                k = len(rv); rv += [(*P(-pw / 2 + 0.5, v), z + 0.12), (*P(pw / 2 - 0.5, v), z + 0.12), (*P(pw / 2 - 0.5, v + 0.4), z + 0.12), (*P(-pw / 2 + 0.5, v + 0.4), z + 0.12)]
                rf.append((k, k + 1, k + 2, k + 3)); v += 0.95
            poly('noline_hatake_rows', rv, rf, g)
            for f_ in (-0.32, 0.0, 0.32): take(taken, *P(f_ * pw if pw > ph else 0, f_ * ph if ph >= pw else 0), min(pw, ph) / 2)
            if rnd.random() < 0.35: put('scarecrow', px + rnd.uniform(-2, 2), py + rnd.uniform(-2, 2), rnd.uniform(-0.4, 0.4), 0.6)
        best = None   # a footpath from the yard to the nearest road
        for name, pts, w, kind in ROADS:
            if kind in ('none', 'bailey'): continue
            for i in range(len(pts) - 1):
                A, B = np.array(pts[i], float), np.array(pts[i + 1], float); dv = B - A; t = np.clip(((np.array([cx, cy]) - A) @ dv) / (dv @ dv), 0, 1); q = A + t * dv
                dist = math.hypot(q[0] - cx, q[1] - cy)
                if best is None or dist < best[0]: best = (dist, q)
        if best and best[0] < 260:
            q = best[1]; mid = ((cx + q[0]) / 2 + rnd.uniform(-12, 12), (cy + q[1]) / 2 + rnd.uniform(-12, 12))
            fp = [(cx, cy), mid, (float(q[0]), float(q[1]))]
            if min(poly_dist(np.array([p_ for p_, _ in road_points(fp, 3.0)]), L_)[0:].min() for L_ in (RIVER, MOAT)) < RIVER_W / 2 + 3: continue
            strip('noline_footpath', fp, 2.2, 0.03, path, step=3.0); nb += 1
            for p_, _ in road_points(fp, 5.0): take(taken, p_[0], p_[1], 1.6)
    print('hamlets', nh, 'footpaths', nb, flush=True)

def hamlet_folk(T):
    """Farm families in the hamlet yards: talking, working, children and dogs."""
    col = bpy.data.collections.get('Crowds'); rnd = random.Random(808); n = 0; cams = cam_clear()
    for cx, cy in HAMLET_SPOTS:
        for _ in range(rnd.randint(5, 10)):
            x, y = cx + rnd.uniform(-10, 10), cy + rnd.uniform(-10, 10)
            if near_cam((x, y), cams, 2.0): continue
            k = rnd.choice(['farmer', 'farmer', 'farmer_mino', 'woman_brown', 'woman_bundle', 'old_man', 'child_red', 'child_blue', 'wood_porter'])
            pose = rnd.choice(['stand', 'talk', 'bow', 'talk']) if crowd.has(k, 'talk') else 'stand'
            a = rnd.uniform(0, 6.283); h = 1.2 if k.startswith('child') else rnd.uniform(1.55, 1.68)
            crowd.spawn(k, pose, x, y, hz(x, y), (math.cos(a), math.sin(a)), h, col, rnd=rnd); n += 1
        if rnd.random() < 0.6:
            x, y = cx + rnd.uniform(-10, 10), cy + rnd.uniform(-10, 10); a = rnd.uniform(0, 6.283)
            crowd.spawn(rnd.choice(['dog_brown', 'dog_white', 'dog_black']), 'stand', x, y, hz(x, y), (math.cos(a), math.sin(a)), 1.0, col, rnd=rnd); n += 1
    print('hamlet folk', n, flush=True)


PADDIES = []
def paddies(taken):
    water = ink('t_paddy', (0.57, 0.72, 0.77), shade=0.0, wash=0.06, grain='water'); rnd = random.Random(5)
    vs, fs, later = [], [], []
    for (X0, X1, Y0, Y1) in [(-1150, -380, 250, 760), (380, 1000, -60, 260), (-700, -250, -560, -230), (500, 950, -560, -150),
                             (-950, -460, -135, 245), (-950, -700, -560, -190), (560, 950, 260, 700), (-450, 450, 790, 1000)]:
        y = Y0
        while y < Y1:
            x = X0; ph = rnd.uniform(16, 22)
            while x < X1:
                pw = rnd.uniform(22, 34); c = (x + pw / 2, y + ph / 2)
                if not blocked(c, max(pw, ph) / 2, taken, margin=4):
                    z = float(height(np.array([c[0]]), np.array([c[1]]))[0])
                    if abs(z + 0.08) < 0.3:
                        k = len(vs); vs += [(x, y, 0.02), (x + pw, y, 0.02), (x + pw, y + ph, 0.02), (x, y + ph, 0.02)]; fs.append((k, k + 1, k + 2, k + 3)); PADDIES.append((x, y, pw, ph))
                        for f_ in (-0.32, 0.0, 0.32):   # no garden tree standing in a flooded paddy (taken after the loop: paddies may touch)
                            later.append((c[0] + (f_ * pw if pw > ph else 0), c[1] + (f_ * ph if ph >= pw else 0), min(pw, ph) / 2))
                x += pw + 2.5
            y += ph + 2.5
    for q in later: take(taken, *q)
    link_coll(poly('paddies', vs, fs, water), 'Land')
    print('paddies', len(fs), flush=True)

def link_coll(ob, name):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    link(ob, name); return ob

POSES = {'samurai': ['stand', 'bow', 'point'], 'woman': ['stand', 'bow'], 'farmer': ['stand', 'bow', 'point'], 'merchant': ['stand'],
         'lord': ['stand'], 'monk': ['stand'], 'child': ['stand'], 'soldier': ['stand']}
TOWNFOLK = ['merchant', 'woman', 'farmer', 'monk', 'samurai', 'child', 'woman', 'merchant', 'woman', 'farmer']

def festival_lanterns(x=250.0, y0=-96.0, y1=46.0, step=7.0):
    """Strings of paper lanterns across the shrine lane for the festival, red and white in turn."""
    rope = ink('fest_rope', (0.24, 0.20, 0.16), shade=0.2); n = 0
    for k, y in enumerate(np.arange(y0, y1, step)):
        z = float(height(np.array([x]), np.array([y]))[0]) + 4.5
        seg(f'noline_fest_rope{k}', (x - 3.6, y, z + 0.15), (x + 3.6, y, z + 0.15), 0.015, rope, segs=4)
        for j in range(5):
            lantern(x - 2.4 + j * 1.2, y, z - 0.45 - 0.12 * (1 - abs(j - 2) / 2), red=(j + k) % 2 == 0, hang=True, s=0.75); n += 1
    print('festival lanterns', n, flush=True)

def town_bookmarks(shots):
    def g(x, y, dz): return (x, y, float(height(np.array([x]), np.array([y]))[0]) + dz)
    B = {
        'town/aerial_south': [(0, (260, -980, 300), (0, 120, 0), 24), (1, (200, -940, 290), (0, 130, 0), 24)],
        'town/aerial_castle': [(0, (-160, 700, 200), (40, -200, 0), 24), (1, (-120, 690, 195), (40, -200, 0), 24)],
        'town/aerial_west': [(0, (-1100, -100, 260), (0, -50, 0), 24), (1, (-1080, -60, 255), (0, -40, 0), 24)],
        'town/main_avenue': [(0, g(0.6, 92, 2.4), (0, 320, 4), 38), (1, g(0.6, 100, 2.4), (0, 320, 4), 38)],
        'town/merchant_south': [(0, g(0.6, -548, 2.3), (0, -260, 2.5), 36), (1, g(0.6, -540, 2.3), (0, -260, 2.5), 36)],
        'town/river_bridge': [(0, g(-34, -212, 2.0), (0, -232, 2.5), 28), (1, g(-32, -214, 2.0), (0, -232, 2.5), 28)],
        'town/east_west_road': [(0, g(-480, -111.5, 1.7), (0, -110, 3), 26), (1, g(-472, -111.5, 1.7), (0, -110, 3), 26)],
        'town/samurai_row': [(0, g(-430, 231.0, 2.2), (0, 230, 2.0), 34), (1, g(-422, 231.0, 2.2), (0, 230, 2.0), 34)],
        'town/hamlet': [(0, g(-626, 172, 5.5), (-660, 214, 2.4), 30), (1, g(-629, 176, 5.3), (-661, 216, 2.4), 30)],
        'town/rice_fields': [(0, g(-870, 290, 16), (-720, 420, 0), 28), (1, g(-866, 294, 16), (-716, 424, 0), 28)],
        'town/print_paddies': [(0, g(-843, 333, 1.6), (-780, 352, 0.3), 30), (1, g(-840, 334, 1.6), (-777, 353, 0.3), 30)],
        'town/highway_hills': [(0, g(760, 450, 3), (1150, 820, 20), 26), (1, g(766, 456, 3), (1150, 820, 20), 26)],
        'town/coast': [(0, (330, -652, 3.2), (300, -560, 2.2), 32), (1, (330, -648, 3.2), (300, -560, 2.2), 32)],
        'town/castle_gate': [(0, g(0.5, 212, 1.7), (0, 300, 14), 24), (1, g(0.5, 218, 1.7), (0, 300, 14), 24)],
        'town/castle_moat': [(0, (128, 247, 1.6), (-60, 253, 4.5), 24), (1, (120, 247, 1.6), (-60, 253, 4.5), 24)],
        'town/river_walk': [(0, g(-150, -197, 1.6), (-400, -184, 2), 26), (1, g(-156, -197, 1.6), (-400, -184, 2), 26)],
        'town/plaza_south': [(0, g(3, -259, 2.6), (-8, -300, 1.8), 30), (1, g(1, -261, 2.6), (-8, -300, 1.8), 30)],
        'town/plaza_north': [(0, g(14, -178, 2.2), (-10, -204, 1.8), 30), (1, g(12, -179, 2.2), (-10, -204, 1.8), 30)],
        'town/temple_approach': [(0, g(-300.4, -107, 2.0), (-300, -40, 4.5), 30), (1, g(-300.4, -100, 2.0), (-300, -40, 4.5), 30)],
        'town/shrine_approach': [(0, g(250.4, -99, 2.2), (250, 60, 3.5), 34), (1, g(250.4, -92, 2.2), (250, 60, 3.5), 34)],
        'town/teramachi': [(0, g(-468, -303, 2.0), (-492, -480, 3), 30), (1, g(-468, -310, 2.0), (-492, -480, 3), 30)],
        'town/castle_bailey': [(0, g(-92.5, 297, 1.7), (-92, 446, 4), 24), (1, g(-92.5, 304, 1.7), (-92, 446, 4), 24)],
        'town/bailey_garden': [(0, g(97, 396, 2.6), (116, 420, 0.5), 22), (1, g(98, 399, 2.6), (116, 420, 0.5), 22)],
        'town/bugyosho': [(0, g(-38, 297, 1.7), (-55, 276, 3), 24), (1, g(-41, 297, 1.7), (-55, 276, 3), 24)],
        'town/hanami_park': [(0, g(430.5, 296, 2.2), (430, 365, 2.4), 28), (1, g(430.5, 302, 2.2), (430, 365, 2.4), 28)],
        'town/riverside': [(0, (150, -262, 1.2), (-60, -226, 1.2), 32), (1, (144, -260, 1.2), (-60, -226, 1.2), 32)],
    }
    B.update({  # views composed like the woodblock prints
        'town/print_nihonbashi': [(0, g(0.5, -196, 2.4), (0, -262, 2.0), 34), (1, g(0.5, -199, 2.4), (0, -262, 2.0), 34)],
        'town/print_ferry': [(0, (161.0, -257.6, 1.8), (177, -271.6, -0.2), 30), (1, (163.0, -258.4, 1.8), (179, -272.4, -0.2), 30)],
        'town/print_procession': [(0, (-88, -111.8, 2.4), (-50, -109.6, 1.0), 30), (1, (-90, -111.8, 2.4), (-52, -109.6, 1.0), 30)],
        'town/print_harbour': [(0, (470, -609, 10), (340, -618, 0), 30), (1, (466, -609, 10), (336, -618, 0), 30)],
        'town/matsuri': [(0, (248.6, -66, 5.6), (250.4, -22, 0.6), 34), (1, (248.6, -62.5, 5.5), (250.4, -20, 0.6), 34)],
        'town/print_bridge': [(0, (-30, -226.5, 1.4), (0, -229, 1.0), 34), (1, (-27, -226.8, 1.4), (0, -229, 1.0), 34)],
    })
    if ALLEYS:  # a back alley, looking down its length
        x, y, L = ALLEYS[min(5, len(ALLEYS) - 1)]
        B['town/back_alley'] = [(0, g(x - L / 2 - 1.0, y, 1.8), (x + L / 2 + 4, y, 1.1), 26), (1, g(x - L / 2 + 1.5, y, 1.8), (x + L / 2 + 4, y, 1.1), 26)]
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
    for c in {c.name: c for c in lib.values()}.values(): libroot.children.link(c)
    districts.library(lib)
    waterfront.library(lib)
    for c in lib.values():
        if c.name not in [x.name for x in libroot.children]: libroot.children.link(c)
    build_water_and_land()
    castle_hill(lib)
    taken = {}
    landmarks(lib, taken)
    river_life(lib, taken)
    hanami_park(lib, taken)
    line_houses(lib, taken)
    interiors(lib, taken)
    street_props(lib, taken)
    countryside(lib, taken)
    paddies(taken)
    if '--no-dressing' not in ARGS:   # buckets, crates, food tables, rocks, shrubs, reeds: the small things everywhere
        import dressing; dressing.scatter(sys.modules[__name__], taken)
    scatter(lib, taken)
    croot = bpy.data.collections.new('Library (crowd)'); libroot.children.link(croot); crowd.library(croot)
    T = sys.modules[__name__]
    cams = cam_clear(); nt = 0  # no tree right in front of a bookmark camera
    for nm, keys in town_bookmarks({}).items():  # open country views: keep the first 40 m of the line of sight clear too
        if 'paddies' in nm or 'rice' in nm or 'hamlet' in nm:
            a, t = np.array(keys[0][1][:2]), np.array(keys[0][2][:2]); u = (t - a) / np.linalg.norm(t - a)
            cams = np.vstack([cams, [a + u * k for k in np.arange(0, 40, 3.0)]])
    for o in list(bpy.data.objects):
        if o.instance_type == 'COLLECTION' and o.instance_collection and o.instance_collection.name.startswith(('lib_sakura', 'lib_pine', 'lib_sugi', 'lib_keyaki', 'lib_maple', 'lib_leaf', 'lib_willow', 'lib_bamboo', 'lib_ume')) and near_cam(o.location[:2], cams, 7.5 + (6.0 if o.instance_collection.name.startswith(('lib_sakura', 'lib_keyaki', 'lib_leaf')) else 0.0) * o.scale[0]):
            bpy.data.objects.remove(o); nt += 1
    print('trees cleared from camera paths', nt, flush=True)
    crowd.populate(T)
    hamlet_folk(T)
    n0 = crowd.COUNT['n']
    crowd.procession(T, -70, -110, d=-1)
    gone = 0   # the road ahead of the daimyo train is cleared: townspeople kneel at the sides, nobody walks in its way
    for o in [o for o in bpy.data.objects if o.name.startswith('crowd') and o.name[5:].isdigit() and int(o.name[5:]) < n0]:
        if -125 < o.location.x < 0 and abs(o.location.y + 110) < 2.9 and o.location.z > -0.5:
            bpy.data.objects.remove(o); gone += 1
    print('procession road cleared of', gone, flush=True)
    crowd.festival(T, 250, -22, d=-1)
    festival_lanterns()
    crowd.procession(T, 420, -596.5, d=-1, rnd=random.Random(9))  # a second train along the harbour shore, as at Hyogo
    waterfront.build(T, lib)
    waterfront.port(T, lib)
    for k, sx in enumerate((-1, 1)):  # gate guards at the south gate of the castle hill
        crowd.spawn('soldier', 'stand', sx * 4.6, MOAT[0][1] + 6.5, 0.0, (-sx, 0), 1.66, bpy.data.collections['Crowds'])
    print('people', crowd.COUNT['n'], flush=True)
    if '--no-declutter' not in ARGS:  # personal space: thin packed spots, walkers steer round people, no one walks through anyone
        import declutter; declutter.resolve(bpy.context.scene, cap=int(arg('--cap', 7)), density=float(arg('--density', 0.6)), nf=NF)
    for o in bpy.data.objects:  # the town is seen from every side: turn people about their vertical axis only, never tip them over
        if o.constraints and o.constraints[0].type == 'DAMPED_TRACK':
            t = o.constraints[0].target; o.constraints.remove(o.constraints[0])
            k = o.constraints.new('LOCKED_TRACK'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Y'; k.lock_axis = 'LOCK_Z'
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
    chars = {o.name for c in bpy.data.collections if c.name.startswith('Chars') for o in c.objects}
    for i, ob in enumerate([o for o in bpy.data.objects if o.type == 'MESH']):
        nol = ob.name in chars or ob.name.startswith(('petal', 'noline'))
        ob.pass_index = (20000 + i % 10000) if nol else (1 + i % 19000)
    ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'

def finish_settings():
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 48; sc.render.fps = FPS; sc.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('paper'); sc.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(PAPER), 1)

if __name__ == '__main__': main()
