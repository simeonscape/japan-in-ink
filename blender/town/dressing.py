"""Small things all over the island, from the prop library (blender/props/library.py): what makes a street look lived in.

- shop fronts on every town street and lane: tubs, buckets, rain barrels with their fire-bucket pyramids, crates, barrels,
  baskets, potted plants, sign stands, umbrellas drying, vegetable and fish displays, sacks of rice, brooms
- the temple and shrine streets: tea benches under red parasols, food tables, sign stands
- the squares at the bridge and the cherry park: food tables, tea benches, stalls
- the port: crates, barrel stacks, rice bales, nets, oars, anchors, loaded handcarts
- farm yards: firewood, straw bundles, laundry poles, tools, mortars, baskets, troughs
- temples and shrines: Jizo rows, stone foxes, offering boxes, incense burners, ema boards
- nature: rocks, shrubs, azaleas and hydrangeas, grass, wild flowers, ferns, stumps and logs along the roads, river banks,
  field edges and forest edges; reeds and irises at the water outside town

Everything is an instance of one copy per prop, in the collection 'Dressing'. Each placed thing takes its spot in the
town's 'taken' grid, so trees and people keep off it; the crowd pass (declutter.py) treats the hard ones as obstacles
that walkers step round (grass, flowers, reeds and stepping stones are 'soft': people may brush through them).
"""
import sys, os, math, random
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); PROPS_DIR = os.path.join(os.path.dirname(HERE), 'props')
if PROPS_DIR not in sys.path: sys.path.insert(0, PROPS_DIR)

SOFT = {'grass_tuft', 'grass_low', 'wildflowers', 'iris_clump', 'reeds', 'fern', 'stepping_stones'}

SHOP = ['bucket', 'water_jar', 'potted_plants', 'crate_stack', 'barrel_stack', 'basket_stack', 'rain_barrel', 'sign_stand',
        'umbrellas_drying', 'vegetable_stall', 'fish_display', 'sake_barrel', 'rice_bales', 'broom', 'crate', 'pickle_barrel',
        'wash_tub', 'handcart_loaded', 'basket', 'potted_plants', 'bucket', 'rain_barrel', 'water_trough']
MONZEN = ['tea_bench', 'food_table', 'sign_stand', 'potted_plants', 'tea_bench', 'water_jar', 'umbrellas_drying', 'basket_stack']
HARBOUR = ['crate_stack', 'barrel_stack', 'rice_bales', 'crate', 'sake_barrel', 'fishing_gear', 'anchor', 'oar', 'fish_display',
           'handcart_loaded', 'straw_bundles', 'crate_stack', 'rice_bales', 'basket_stack']
SQUARE = ['tea_bench', 'food_table', 'vegetable_stall', 'fish_display', 'sign_stand', 'food_table', 'potted_plants']
YARD = ['firewood_stack', 'straw_bundles', 'laundry_pole', 'basket_stack', 'back_basket', 'winnowing_basket', 'water_trough',
        'handcart_loaded', 'axe_block', 'millstone', 'mochi_mortar', 'plough', 'hoe', 'ladder', 'bucket', 'wash_tub',
        'pickle_barrel', 'vegetables', 'firewood_stack', 'straw_bundles']
SHRINE = ['stone_fox', 'offering_box', 'ema_rack', 'omikuji', 'sacred_rope']
TEMPLE = ['jizo', 'incense_burner', 'offering_box', 'jizo']
VERGE = ['grass_tuft', 'grass_low', 'wildflowers', 'rock_small', 'bush_round', 'grass_tuft', 'fern', 'wildflowers', 'stump',
         'rock_group', 'grass_low']
BANK_TOWN = ['grass_tuft', 'rock_small', 'bush_round', 'grass_low', 'rock_group']
BANK_WILD = ['reeds', 'iris_clump', 'reeds', 'grass_tuft', 'rock_small', 'reeds']
WOOD_EDGE = ['rock_large', 'stump', 'log_fallen', 'fern', 'rock_group', 'fern', 'bush_round', 'rock_small']
PARKS = ['bush_azalea', 'bush_hydrangea', 'rock_group', 'bush_round', 'stepping_stones', 'bush_azalea', 'rock_large']
GARDEN = ['bush_round', 'rock_group', 'bush_azalea', 'bamboo_fence', 'bush_hydrangea', 'potted_plants']


def build_library(names, root):
    """One copy of every prop needed, each in its own collection 'dress_<name>' (kept out of the scene, under root).
    Returns {name: (collection, radius, depth)} with the ground footprint of each."""
    import library as PL
    from inklib import Capture
    from models import to_collection, placed, sweep
    out = {}
    for n in sorted(set(names)):
        with Capture() as cp: PL.PROPS[n][0]()
        xs, ys = [], []
        for o in cp.objs:
            if o.type != 'MESH': continue
            M = placed(o)
            for b in o.bound_box:
                v = M @ Vector(b); xs.append(v.x); ys.append(v.y)
        col = to_collection('dress_' + n, cp.objs); root.children.link(col)
        col['soft'] = n in SOFT
        w, d = (max(xs) - min(xs), max(ys) - min(ys)) if xs else (0.4, 0.4)
        out[n] = (col, 0.5 * math.hypot(w, d) * 0.8, d)
    sweep(); return out


def scatter(T, taken):
    """Place the dressing. T is the town module (helpers, roads, places)."""
    names = SHOP + MONZEN + HARBOUR + SQUARE + YARD + SHRINE + TEMPLE + VERGE + BANK_TOWN + BANK_WILD + WOOD_EDGE + PARKS + GARDEN
    root = bpy.data.collections.get('Library (models)') or bpy.data.collections.new('Library (models)')
    LIB = build_library(names, root)
    col = bpy.data.collections.new('Dressing'); T.sc.collection.children.link(col)
    rnd = random.Random(2024); cams = T.cam_clear(); count = {}
    mine = {}   # our own grid: dressing must not pile up, but may stand right against a house front (the town grid would refuse)
    for o in bpy.data.collections['Street props'].objects:
        T.take(mine, o.location.x, o.location.y, 1.0)

    def clear(x, y, r, grid):
        gx, gy = int(x // 20), int(y // 20)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for (qx, qy, qr) in grid.get((gx + i, gy + j), []):
                    if (qx - x) ** 2 + (qy - y) ** 2 < (qr + r) ** 2: return False
        return True

    def put(n, x, y, ang, scale=1.0, cam_r=3.0, flat=0.35):
        if n not in LIB: return False
        c, r, _ = LIB[n]; r *= scale
        if not clear(x, y, r + 0.15, mine) or T.near_cam((x, y), cams, cam_r + r): return False
        zz = [T.hz(x + dx, y + dy) for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))]
        if max(zz) - min(zz) > flat + r * 0.3: return False   # no table hanging over an embankment
        ob = bpy.data.objects.new(f'dress_{n}@{x:.0f},{y:.0f}', None)
        ob.instance_type = 'COLLECTION'; ob.instance_collection = c
        ob.location = (x, y, min(zz) + 0.01); ob.rotation_euler = (0, 0, ang); ob.scale = (scale,) * 3
        col.objects.link(ob)
        T.take(mine, x, y, r); T.take(taken, x, y, max(0.3, r * 0.8)); count[n] = count.get(n, 0) + 1
        return True

    def road_free(c, r, own):
        """Not on another road (crossings stay open)."""
        P = np.array([c])
        for name, pts, w, kind in T.ROADS:
            if name == own: continue
            if T.poly_dist(P, pts)[0] < w / 2 + r + 0.6: return False
        return True

    # 1. shop fronts, monzen streets, the port: at the edge of the street, facing it
    for name, pts, w, kind in T.ROADS:
        if kind not in ('town', 'monzen', 'harbour'): continue
        pool = {'town': SHOP, 'monzen': MONZEN, 'harbour': HARBOUR}[kind]
        p_put = {'town': 0.30 if w < 6 else 0.24, 'monzen': 0.45, 'harbour': 0.5}[kind]
        for (p, u) in T.road_points(pts, 3.2):
            for side in (-1, 1):
                if rnd.random() > p_put: continue
                n = rnd.choice(pool); c_, r, d = LIB[n]
                nrm = np.array([-u[1], u[0]]) * side
                c = p + nrm * (w / 2 - min(d, 1.2) / 2 - 0.1) + u * rnd.uniform(-0.8, 0.8)
                if T.blocked(c, 0.3, {}, margin=1.5, r_road=-w / 2 + 0.2): continue
                if not road_free(c, r, name): continue
                f = -nrm
                put(n, c[0], c[1], T.front_ang(f) + rnd.uniform(-0.12, 0.12))
    # 2. the squares at the bridge: a ring of stalls and benches just inside the edge
    for (x0, x1, y0, y1) in T.PLAZAS:
        for k in range(int((x1 - x0) / 5)):
            if abs(x0 + 3 + k * 5) < 8: continue   # the way onto the bridge stays open
            for yy, f in ((y0 + 1.6, (0, 1)), (y1 - 1.6, (0, -1))):
                if rnd.random() < 0.55 and clear(x0 + 3 + k * 5, yy, 1.5, taken): put(rnd.choice(SQUARE), x0 + 3 + k * 5 + rnd.uniform(-1, 1), yy, T.front_ang(f))
    # 3. the cherry park: shrubs, rocks and garden stones under the trees, benches and a few food tables at the paths
    px, py, pr = T.PARK
    for _ in range(420):
        a = rnd.uniform(0, 6.283); rr = pr * math.sqrt(rnd.random()); x, y = px + math.cos(a) * rr, py + math.sin(a) * rr
        n = rnd.choice(PARKS + ['tea_bench', 'grass_tuft', 'wildflowers'])
        if T.blocked((x, y), 0.4, {}, margin=1.5, r_road=1.0) or not clear(x, y, 0.8, taken): continue
        put(n, x, y, rnd.uniform(0, 6.283), rnd.uniform(0.85, 1.2) if n.startswith(('bush', 'rock')) else 1.0)
    # 4. temples and shrines
    for (tx, ty, ang, kind) in T.TERAMACHI:   # Jizo rows and incense across the temple street
        x = tx + 37.5
        if not clear(x, ty, 4.0, taken): continue
        for k in range(rnd.randint(3, 6)): put('jizo', x, ty - 6 + k * 0.75, T.front_ang((-1, 0)), cam_r=2.0)
        put('incense_burner', x - 0.5, ty + 3, 0.0, cam_r=2.0); put(rnd.choice(['offering_box', 'bush_round', 'rock_group']), x, ty + 6, T.front_ang((-1, 0)))
    for pname in ('shrine', 'temple'):
        if pname not in T.PLACES: continue
        pl = T.PLACES[pname]; x0, x1, y0, y1 = pl['bbox']; a0 = math.radians(pl['rot'])
        pool = SHRINE if pname == 'shrine' else TEMPLE
        for _ in range(90):
            lx, ly = rnd.uniform(x0 - 8, x1 + 8), rnd.uniform(y0 - 8, y1 + 8)
            if x0 - 2 < lx < x1 + 2 and y0 - 2 < ly < y1 + 2: continue
            x = pl['pos'][0] + lx * math.cos(a0) - ly * math.sin(a0); y = pl['pos'][1] + lx * math.sin(a0) + ly * math.cos(a0)
            if T.blocked((x, y), 0.6, taken, margin=1.0, r_road=0.8): continue
            put(rnd.choice(pool + GARDEN), x, y, rnd.uniform(0, 6.283))
    # 5. farm yards: work things round the yard, a garden corner, a fence
    for (cx, cy) in T.HAMLET_SPOTS:
        for _ in range(rnd.randint(7, 12)):
            x, y = cx + rnd.uniform(-12, 12), cy + rnd.uniform(-12, 12)
            if T.blocked((x, y), 0.6, taken, margin=1.0, r_road=0.8): continue
            put(rnd.choice(YARD), x, y, rnd.uniform(0, 6.283), flat=0.5)
        for _ in range(10):
            a = rnd.uniform(0, 6.283); rr = rnd.uniform(14, 30); x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            if T.blocked((x, y), 0.6, taken, margin=1.0, r_road=0.8): continue
            put(rnd.choice(VERGE + ['bamboo_fence', 'rock_large', 'stump']), x, y, rnd.uniform(0, 6.283), rnd.uniform(0.8, 1.3), flat=0.6)
    # 6. road verges outside town, samurai lanes get a clipped shrub or a rock by the gate now and then
    for name, pts, w, kind in T.ROADS:
        if kind not in ('rural', 'samurai', 'none'): continue
        p_put = {'rural': 0.55, 'samurai': 0.10, 'none': 0.2}[kind]
        for (p, u) in T.road_points(pts, 2.6):
            for side in (-1, 1):
                if rnd.random() > p_put: continue
                pool = VERGE if kind == 'rural' else GARDEN[:3] + ['grass_tuft']
                n = rnd.choice(pool); nrm = np.array([-u[1], u[0]]) * side
                c = p + nrm * (w / 2 + rnd.uniform(0.5, 2.8)) + u * rnd.uniform(-1, 1)
                if T.blocked(c, 0.4, taken, margin=1.5, r_road=0.3): continue
                put(n, c[0], c[1], rnd.uniform(0, 6.283), rnd.uniform(0.8, 1.3), flat=0.6)
    # 7. river banks: grass and stones in town, reeds and irises at the water's edge outside it
    for (p, u) in T.road_points(T.RIVER, 3.0):
        wild = abs(p[0]) > 600 or p[1] < -560
        for side in (-1, 1):
            if rnd.random() > (0.7 if wild else 0.25): continue
            nrm = np.array([-u[1], u[0]]) * side
            c = p + nrm * (T.RIVER_W / 2 + (rnd.uniform(-0.5, 1.5) if wild else rnd.uniform(3.0, 5.0))) + u * rnd.uniform(-1.2, 1.2)
            if any(math.hypot(c[0] - (a[0] + b[0]) / 2, c[1] - (a[1] + b[1]) / 2) < 30 for _, a, b in T.BRIDGES): continue
            if not road_free(c, 0.6, None) or not clear(c[0], c[1], 0.5, taken): continue
            if T.hz(*c) < -0.9: continue
            put(rnd.choice(BANK_WILD if wild else BANK_TOWN), c[0], c[1], rnd.uniform(0, 6.283), rnd.uniform(0.8, 1.3), flat=1.0)
    # 8. paddy bunds: a tuft or flowers here and there
    for (x, y, pw, ph) in T.PADDIES[::3]:
        for _ in range(2):
            c = (x - 1.25, y + rnd.uniform(0, ph)) if rnd.random() < 0.5 else (x + rnd.uniform(0, pw), y - 1.25)
            if T.blocked(c, 0.3, {}, margin=1.0, r_road=0.3): continue
            put(rnd.choice(['grass_tuft', 'wildflowers', 'grass_low', 'grass_tuft']), c[0], c[1], rnd.uniform(0, 6.283), flat=0.5)
    # 9. forest edges and the open hills: big rocks, stumps, fallen logs, ferns
    for _ in range(2600):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(650, 950); x, y = math.cos(a) * rr, 100 + math.sin(a) * rr
        if y < -540 or T.blocked((x, y), 1.0, taken, margin=2.0, r_road=0.8): continue
        z = T.hz(x, y)
        if z < -0.2: continue
        n = rnd.choice(WOOD_EDGE); put(n, x, y, rnd.uniform(0, 6.283), rnd.uniform(0.8, 1.6) if n.startswith('rock') else 1.0, flat=1.5)
    print('dressing', sum(count.values()), dict(sorted(count.items(), key=lambda kv: -kv[1])), flush=True)
    return count
