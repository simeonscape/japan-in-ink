"""The prop library, rebuilt for the new look (Dec 2026). Loaded at the end of library.py.

New models for everything that grows or was only roughly shaped, and finish(): a pass over every prop that turns wood grain and
straw along each piece (a plank, a pole, a sheaf) and leaves thin blades and leaves without a computed outline ('noline_')."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from inklib import ink, box, cyl, sphere, poly, crag, Capture, link
from inklib import seg as rod
import library as L
from library import m, prop, lathe, ring, prism, tube, bx, cy, pivot, PROPS
import foliage
from foliage import leaf_mat, dabs, on_clumps, core

# ------------------------------------------------------------------ finishing
_AX = {}
def finish(objs):
    """Grain along the piece: each wooden or straw part gets the version of its material that runs along its longest side."""
    for o in objs:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            mt = sl.material
            if not mt or not mt.name.startswith(('p_wood', 'p_hinoki', 'p_straw', 'p_bamboo', 'p_rope')) or mt.name.split('.')[0][-2:] in ('_x', '_y', '_z'): continue
            bb = [Vector(c) for c in o.bound_box]; d = [max(c[i] for c in bb) - min(c[i] for c in bb) for i in range(3)]; ax = 'xyz'[d.index(max(d))]; key = (mt.name, ax)
            if key not in _AX:
                src = next(((k, v) for k, v in _keys() if v == mt), None)
                if not src: continue
                (nm, rgb, wash, shade, _g, fog, hi), _ = src; _AX[key] = ink(f"{nm}_{ax}", rgb, wash=wash, shade=shade, grain=('fibre' if nm.startswith(('p_straw', 'p_rope')) else 'wood') + ax, fog=fog, hi=0.25 if 'bamboo' in nm else hi)
            sl.material = _AX[key]
def _keys():
    from inklib import MATS
    return list(MATS.items())

# ------------------------------------------------------------------ things that grow
def green(k): return {'dark': leaf_mat('p2_leaf_d', (0.20, 0.33, 0.24)), 'mid': leaf_mat('p2_leaf_m', (0.33, 0.47, 0.27)), 'light': leaf_mat('p2_leaf_l', (0.52, 0.62, 0.32)), 'core': ink('p2_leaf_core', (0.13, 0.21, 0.16), shade=0.3), 'moss': leaf_mat('p2_moss', (0.42, 0.52, 0.27)), 'dry': leaf_mat('p2_dry', (0.72, 0.62, 0.38))}[k]
def flower(k): return {'pink': leaf_mat('p2_pink', (0.93, 0.52, 0.62), vary=0.12), 'white': leaf_mat('p2_white', (0.97, 0.95, 0.90), vary=0.05), 'blue': leaf_mat('p2_blue', (0.42, 0.52, 0.82), vary=0.16), 'violet': leaf_mat('p2_violet', (0.48, 0.33, 0.66), vary=0.16), 'orange': leaf_mat('p2_orange', (0.94, 0.55, 0.22), vary=0.12), 'yellow': leaf_mat('p2_yellow', (0.97, 0.82, 0.32), vary=0.08)}[k]
def blades(name, spec, mat):
    """Grass: (x, y, heading, height, lean, width) each a bent, tapering blade."""
    vs, fs = [], []
    for x, y, a, h, ln, w in spec:
        k = len(vs); c, s = math.cos(a), math.sin(a); n = 5
        for i in range(n):
            t = i / n; ww = w * (1 - t) ** 0.6 * (0.7 + 0.6 * math.sin(math.pi * min(1, t * 1.4 + .15))) / 2; r = ln * t ** 1.9; z = h * (t - 0.16 * t * t * min(1, ln / h * 1.6)); px, py = x + c * r, y + s * r; vs += [(px - s * ww, py + c * ww, z), (px + s * ww, py - c * ww, z)]
        vs.append((x + c * ln, y + s * ln, h * (1 - 0.16 * min(1, ln / h * 1.6)))); fs += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(n - 1)] + [(k + 2 * n - 2, k + 2 * n - 1, k + 2 * n)]
    return poly('noline_' + name, vs, fs, mat)
def tuft(name, n, R, h, w, seed, mats=('mid', 'light', 'dark'), lean=(0.25, 0.7), at=(0, 0)):
    r = random.Random(seed); g = {k: [] for k in mats}
    for i in range(n): a = r.uniform(0, 6.283); q = R * math.sqrt(r.random()); H = r.uniform(*h); b = a + r.uniform(-.6, .6); g[mats[i % len(mats)]].append((at[0] + math.cos(a) * q, at[1] + math.sin(a) * q, b, H, H * r.uniform(*lean), w * r.uniform(.7, 1.3)))
    for k, sp in g.items(): blades(f'{name}_{k}', sp, green(k))
def moss_on(name, spots, seed): dabs('noline_' + name, spots, green('moss'), 'leaf', 0.045, 0.03, seed)
def stone(name, loc, r, scale=(1, 1, 1), dark=False): return crag(name, loc, r, ink('rock_p2' if not dark else 'rock_p2d', (0.64, 0.635, 0.62) if not dark else (0.50, 0.505, 0.51), shade=0.38, grain='stone'), scale=scale, sub=3)
def mossy(name, c, R, s, seed, n=260):      # a cap of moss on the top of a rock
    r = random.Random(seed); out = []
    for _ in range(n): a, q = r.uniform(0, 6.283), math.sqrt(r.random()); d = Vector((math.cos(a) * q * .75, math.sin(a) * q * .75, 1)).normalized(); out.append((Vector(c) + Vector((d.x * s[0], d.y * s[1], d.z * s[2])) * R * r.uniform(.86, .97), d))
    moss_on(name, out, seed)
@prop('nature', 'river rock, grey granite, grass at its foot')
def rock_small(): stone('rs', (0, 0, 0.10), 0.30, (1.1, 0.85, 0.72)); tuft('rs_g', 16, 0.10, (0.08, 0.2), 0.012, 2, at=(0.27, -0.12))
@prop('nature', 'big boulder with moss on top and a smaller stone at its foot')
def rock_large(): stone('rl', (0, 0, 0.36), 0.86, (1.1, 0.85, 0.80)); mossy('rl_moss', (0, 0, 0.30), 0.84, (1.0, 0.8, 0.74), 4, 420); stone('rl_b', (0.95, -0.42, 0.08), 0.28, (1.1, 0.9, 0.8), True); tuft('rl_g', 40, 0.22, (0.12, 0.32), 0.014, 5, at=(-0.62, -0.62)); tuft('rl_g2', 24, 0.16, (0.1, 0.26), 0.014, 6, at=(0.66, -0.74))
@prop('nature', 'a cluster of three rocks as set in a garden, with moss between')
def rock_group():
    stone('rg0', (0, 0, 0.30), 0.50, (0.9, 0.75, 1.15)); stone('rg1', (0.62, 0.18, 0.12), 0.34, (1.2, 0.9, 0.75), True); stone('rg2', (-0.52, 0.22, 0.08), 0.26, (1.2, 1, 0.7)); r = random.Random(3); moss_on('rg_moss', [(Vector((r.gauss(0.05, .42), r.gauss(0.05, .26), r.uniform(0, .03))), Vector((0, 0, 1))) for _ in range(700)], 24); tuft('rg_g', 26, 0.14, (0.1, 0.24), 0.012, 9, at=(0.28, -0.32))
def bush(name, clumps, seed, per=520, L_=0.075, kinds=('dark', 'mid', 'light')):
    r = random.Random(seed); core('noline_' + name + '_core', clumps, green('core'), 0.88); sp = on_clumps(clumps, per, r); r.shuffle(sp); hi = [q for q in sp if q[1].z > 0.35]; lo = [q for q in sp if q[1].z <= 0.35]
    dabs('noline_' + name + '_a', lo + hi[::3], green(kinds[0]), 'leaf', L_, L_ * .55, seed); dabs('noline_' + name + '_b', hi[1::3] + lo[::4], green(kinds[1]), 'leaf', L_, L_ * .55, seed + 1); dabs('noline_' + name + '_c', hi[2::3], green(kinds[2]), 'leaf', L_ * .9, L_ * .5, seed + 2); return sp
@prop('nature', 'clipped round shrub (tamamono), dark evergreen')
def bush_round(): bush('br', [((0, 0, 0.34), 0.62, (1.0, 0.92, 0.78)), ((0.34, 0.18, 0.28), 0.40, (1, 1, .85)), ((-0.36, 0.1, 0.26), 0.38, (1, 1, .85))], 3, 620, 0.06)
@prop('nature', 'azalea bush in flower, pink-red')
def bush_azalea():
    cl = [((0, 0, 0.30), 0.56, (1.15, 0.85, 0.75)), ((0.46, -0.06, 0.24), 0.38, (1, 1, .85)), ((-0.46, 0.08, 0.24), 0.38, (1, 1, .85))]; bush('ba', cl, 5, 480, 0.06); r = random.Random(6); sp = [q for q in on_clumps(cl, 190, r) if q[1].z > -0.1]
    dabs('noline_ba_fl', [(p + d * .03, d) for p, d in sp], flower('pink'), 'blossom', 0.085, 0.085, 7); dabs('noline_ba_fw', [(p + d * .035, d) for p, d in sp[::7]], flower('white'), 'blossom', 0.06, 0.06, 8)
@prop('nature', 'hydrangea bush with big blue flower heads')
def bush_hydrangea():
    bush('bh', [((0, 0, 0.36), 0.56, (1.05, 0.9, 0.85)), ((0.32, 0, 0.32), 0.40, (1, 1, .9)), ((-0.32, 0.05, 0.3), 0.40, (1, 1, .9))], 7, 330, 0.12); r = random.Random(8)
    for k in range(13):
        a, e = k * 2.4, 0.25 + 1.15 * (k / 13); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); c = Vector((0, 0, .36)) + Vector((d.x * .74, d.y * .60, d.z * .52)); kd = ('blue', 'violet', 'blue', 'pink')[k % 4]; core(f'noline_bh_c{k}', [(c, 0.10, (1, 1, .8))], ink('p2_hyd', (0.34, 0.38, 0.62), shade=0.25), 0.9)
        dabs(f'noline_bh_h{k}', on_clumps([(c, 0.115, (1, 1, .82))], 900, r, low=-1), flower(kd), 'blossom', 0.042, 0.042, 40 + k)
@prop('nature', 'tuft of tall grass (susuki pampas) with feathery heads')
def grass_tuft():
    tuft('gt', 70, 0.10, (0.45, 1.0), 0.016, 9, lean=(0.25, 0.65)); r = random.Random(10); hd, st = [], []
    for k in range(9):
        a = r.uniform(0, 6.283); h = r.uniform(0.95, 1.25); ln = h * r.uniform(.15, .35); st.append((0.03 * math.cos(a), 0.03 * math.sin(a), a, h, ln, 0.008))
        for j in range(46): t = j / 46; p = Vector((math.cos(a) * (ln * (.84 + .3 * t)), math.sin(a) * (ln * (.84 + .3 * t)), h * (.88 + .16 * t) - .10 * t * t)); hd.append((p + Vector((r.gauss(0, .012), r.gauss(0, .012), r.gauss(0, .012))), Vector((math.cos(a) * .9, math.sin(a) * .9, .5)).normalized()))
    blades('gt_st', st, green('dry')); dabs('noline_gt_hd', hd, leaf_mat('p2_susuki', (0.90, 0.83, 0.68), vary=.1), 'needle', 0.075, 0.012, 11, flat=0.8)
@prop('nature', 'low grass clump for verges and yards')
def grass_low(): tuft('gl', 90, 0.22, (0.10, 0.32), 0.013, 10)
@prop('nature', 'wild flowers: a patch of cosmos and bellflowers among grass')
def wildflowers():
    tuft('wf_g', 90, 0.46, (0.10, 0.34), 0.012, 12); r = random.Random(11); g = {}
    for k in range(34):
        a = r.uniform(0, 6.28); q = 0.45 * math.sqrt(r.random()); h = r.uniform(0.2, 0.55); x, y = math.cos(a) * q, math.sin(a) * q; ln = h * .15; b = r.uniform(0, 6.28); c = ('pink', 'white', 'violet', 'orange', 'pink')[k % 5]; g.setdefault('st', []).append((x, y, b, h, ln, 0.007)); p = Vector((x + math.cos(b) * ln, y + math.sin(b) * ln, h * .985)); g.setdefault(c, []).append((p, Vector((r.gauss(0, .35), r.gauss(-.3, .35), 1)).normalized()))
    blades('wf_st', g.pop('st'), green('mid'))
    for c, sp in g.items(): dabs(f'noline_wf_{c}', sp, flower(c), 'blossom', 0.085, 0.085, 13); dabs(f'noline_wf_y{c}', [(p + d * .006, d) for p, d in sp], flower('yellow'), 'blossom', 0.022, 0.022, 14)
@prop('nature', "irises in flower at the water's edge (hanashobu)")
def iris_clump():
    r = random.Random(12); lv = [], []; st = []; vs, fs, ys = [], [], []
    for k in range(46): a = r.uniform(0, 6.28); q = .26 * math.sqrt(r.random()); h = r.uniform(.4, .72); lv[k % 2].append((math.cos(a) * q, math.sin(a) * q, a, h, h * r.uniform(.08, .3), .026))
    blades('ir_a', lv[0], green('mid')); blades('ir_b', lv[1], green('light'))
    for k in range(8):
        a = r.uniform(0, 6.28); q = .24 * math.sqrt(r.random()); h = r.uniform(.62, .86); x, y = math.cos(a) * q, math.sin(a) * q; st.append((x, y, a, h, .02, .012)); o = Vector((x + math.cos(a) * .02, y + math.sin(a) * .02, h * .98))
        for j in range(6):    # three broad falling petals, three small standing ones
            b = j * 1.047 + k; u = Vector((math.cos(b), math.sin(b), 0)); w = Vector((-u.y, u.x, 0)); fall = j % 2 == 0; i0 = len(vs); prof = ((0, .010, 0), (.035, .030, .012), (.075, .036, -.004), (.105, .022, -.040), (.112, .004, -.055)) if fall else ((0, .006, 0), (.012, .014, .03), (.022, .016, .055), (.030, .010, .072), (.034, .002, .078))
            for d, hw, z in prof: vs += [tuple(o + u * d + w * hw + Vector((0, 0, z))), tuple(o + u * d - w * hw + Vector((0, 0, z)))]
            fs += [(i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(4)]
            if fall: ys.append((o + u * .035 + Vector((0, 0, .018)), (u * .5 + Vector((0, 0, 1))).normalized()))
    blades('ir_st', st, green('mid')); poly('noline_ir_pet', vs, fs, flower('violet')); dabs('noline_ir_y', ys, flower('yellow'), 'leaf', .035, .014, 15)
@prop('nature', 'reeds and rushes for river banks and ponds')
def reeds():
    tuft('rd', 80, 0.42, (0.7, 1.55), 0.020, 13, mats=('mid', 'light', 'dry'), lean=(0.08, 0.35)); r = random.Random(14); st = []
    for k in range(9): a = r.uniform(0, 6.28); q = .36 * math.sqrt(r.random()); h = r.uniform(1.2, 1.75); x, y = math.cos(a) * q, math.sin(a) * q; st.append((x, y, a, h, .06, .011)); ox, oy = x + math.cos(a) * .045, y + math.sin(a) * .045; lathe(f'rd_head{k}', [(0, 0), (.014, .006), (.017, .03), (.017, .13), (.012, .155), (.002, .165), (0, .20)], ink('p2_cattail', (0.42, 0.27, 0.17), shade=.3), loc=(ox, oy, h - .22), seg=10)
    blades('rd_st', st, green('dry'))
@prop('nature', 'fern clump for shady ground under trees')
def fern():
    r = random.Random(14); la, lb, st = [], [], []
    for k in range(13):
        a = k * 2.4 + r.uniform(-.2, .2); L_ = r.uniform(.38, .62); up = r.uniform(.22, .40); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); pt = lambda t: u * L_ * t + Vector((0, 0, up * math.sin(math.pi * t * .78) * 1.05)); i0 = len(st)
        for j in range(1, 17):
            t = j / 17; p = pt(t); hw = .13 * math.sin(math.pi * (t * .86 + .10)) ** .8; d = (pt(t + .03) - p).normalized()
            for s in (-1, 1):
                v = (w * s + d * .55).normalized(); n = d.cross(v).normalized(); q = p + v * hw - Vector((0, 0, .02)); mid = p + v * hw * .5; (la if k % 2 else lb).append((p, mid + d * .013, q, mid - d * .013))
        blades(f'fn_s{k}', [(0, 0, a, up * .9, L_ * .35, .010)], green('mid'))
    for nm, ls, g in (('a', la, 'mid'), ('b', lb, 'light')): poly(f'noline_fn_{nm}', [tuple(v) for q in ls for v in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(ls))], green(g))
def trunk(name, pts, rad, mat, seed=0, n=36, ridge=.10, caps=None):
    """Bark: a tube with deep ridges along it; caps = material of the sawn ends."""
    pts = [Vector(p) for p in pts]; r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]; vs, fs = [], []; M = len(pts)
    up = (pts[1] - pts[0]).orthogonal().normalized()
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, M - 1)] - pts[max(i - 1, 0)]).normalized(); u = (up - t * up.dot(t)).normalized(); v = t.cross(u); up = u
        for k in range(n): a = 6.28318 * k / n; q = 1 + ridge * (.55 * math.sin(a * 9 + ph[0] + i * .35) + .35 * math.sin(a * 14 + ph[1] - i * .5) + .5 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, i * .4 + seed)))); vs.append(tuple(p + (u * math.cos(a) + v * math.sin(a)) * rad[i] * q))
    for i in range(M - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    o = poly(name, vs, fs, mat, smooth=False)
    if caps:
        for e, i in ((0, 0), (1, M - 1)): poly(f'{name}_cap{e}', vs[i * n:(i + 1) * n], [tuple(range(n))[::1 if e else -1]], caps)
    return o
BARK = lambda: ink('p2_bark', (0.40, 0.30, 0.235), shade=0.35, wash=0.2)
CUT = lambda: ink('p2_cut', (0.80, 0.66, 0.46), shade=0.2)
@prop('nature', 'old tree stump with a cut top, roots and a mushroom cluster')
def stump():
    trunk('st', [(0, 0, -.04), (0, 0, .05), (0, 0, .13), (0, 0, .24), (0, .0, .36), (.005, 0, .46)], [.40, .33, .275, .245, .235, .23], BARK(), 3, caps=CUT())
    for k in range(5): ring(f'st_ring{k}', .035 + k * .038, .0028, ink('p2_cutline', (0.55, 0.40, 0.27)), loc=(.005 + .004 * k, 0, .461), seg=26, seg2=3)
    for k in range(6): a = k * 1.05 + .2; q = 1 + .25 * math.sin(k * 2.7); trunk(f'st_root{k}', [(math.cos(a) * .16, math.sin(a) * .16, .20), (math.cos(a) * .33, math.sin(a) * .33, .09), (math.cos(a + .15) * .50 * q, math.sin(a + .15) * .50 * q, .015), (math.cos(a + .1) * .68 * q, math.sin(a + .1) * .68 * q, -.04)], [.11, .085, .05, .02], BARK(), 10 + k, n=16, ridge=.14)
    for k, (x, y, h, r) in enumerate([(.30, -.22, .09, .045), (.36, -.17, .06, .033), (.25, -.28, .055, .030), (.33, -.27, .035, .02)]): lathe(f'st_mu{k}', [(0, 0), (r * .22, 0), (r * .18, h * .8), (r * .95, h * .78), (r, h * .88), (r * .7, h * 1.12), (0, h * 1.22)], ink('p2_mush', (0.86, 0.60, 0.36), shade=.3), loc=(x, y, .0), seg=14)
    moss_on('st_moss', [(Vector((math.cos(a) * .29, math.sin(a) * .29, .02 + .12 * ((i * 7) % 10) / 10)), Vector((math.cos(a), math.sin(a), .6)).normalized()) for i in range(150) for a in [2.2 + 1.5 * ((i * 13) % 50) / 50]], 5); tuft('st_g', 26, .1, (.1, .24), .012, 7, at=(-.36, -.24))
@prop('nature', 'fallen log, bark and a broken end, ferns at its side')
def log_fallen():
    trunk('lf', [(-.95 + .19 * k, .02 * math.sin(k), .17 + .008 * math.sin(k * 1.7)) for k in range(11)], [.185, .18, .172, .175, .168, .165, .168, .16, .158, .152, .15], BARK(), 5, caps=CUT())
    for s, r0 in ((-1, .15), (1, .12)): [ring(f'lf_r{s}{k}', r0 * (.25 + .24 * k), .0028, ink('p2_cutline', (0.55, 0.40, 0.27)), loc=(s * .951, 0, .17), rot=(0, math.pi / 2, 0), seg=22, seg2=3) for k in range(4)]
    trunk('lf_br', [(.25, -.10, .24), (.31, -.2, .36), (.33, -.24, .44)], [.05, .035, .028], BARK(), 6, n=12, caps=CUT()); r = random.Random(4); moss_on('lf_moss', [(Vector((r.gauss(-.25, .3), r.gauss(0, .055), .33 + r.uniform(-.01, .01))), Vector((0, 0, 1))) for _ in range(420)], 33); tuft('lf_g', 40, .2, (.1, .3), .012, 8, at=(-.5, -.24)); tuft('lf_g2', 26, .14, (.1, .26), .012, 9, at=(.7, -.2))
@prop('nature', 'stepping stones across moss, as in a temple garden')
def stepping_stones():
    r = random.Random(51)
    for k in range(6): stone(f'ss{k}', (k * .55 - 1.4, .15 * math.sin(k * 1.3), .0), .23, (1.05, .9, .26), k % 2 == 1)
    moss_on('ss_moss', [(Vector((r.uniform(-1.75, 1.75), r.gauss(0, .28), r.uniform(0, .02))), Vector((0, 0, 1))) for _ in range(1700)], 59); tuft('ss_g', 30, .15, (.06, .18), .011, 3, at=(.3, .38)); tuft('ss_g2', 30, .15, (.06, .18), .011, 4, at=(-1.0, -.36))
@prop('nature', 'potted bonsai pine on a stand, and morning glories climbing a bamboo frame (an Edo craze)')
def potted_plants():
    bx('pp_shelf', (0, 0, .35), (1.15, .38, .04), m('wood')); [bx(f'pp_leg{s}', (s * .5, 0, .17), (.045, .32, .34), m('wood')) for s in (-1, 1)]; bx('pp_rail', (0, 0, .10), (1.0, .03, .04), m('wood_dark'))
    bx('pp_pot', (-.27, 0, .425), (.34, .23, .10), m('glaze_blue')); bx('pp_rim', (-.27, 0, .475), (.37, .26, .018), m('glaze_blue')); bx('pp_soil', (-.27, 0, .482), (.32, .21, .012), ink('p2_soil', (.30, .24, .20)), bevel=0); trunk('pp_trunk', [(-.27, 0, .47), (-.22, .01, .55), (-.31, 0, .63), (-.22, -.01, .71), (-.17, 0, .79)], [.030, .024, .021, .015, .010], BARK(), 8, n=14)
    cl = [((-.36, 0, .67), .10, (1.25, 1, .42)), ((-.13, 0, .74), .10, (1.2, 1, .42)), ((-.18, 0, .84), .09, (1.2, 1, .5)), ((-.27, .06, .77), .07, (1.2, 1, .45))]; core('noline_pp_c', cl, green('core'), .8); r = random.Random(60); sp = on_clumps(cl, 5200, r); dabs('noline_pp_n', sp[::2], leaf_mat('t_pineA', (0.175, 0.285, 0.245)), 'needle', .038, .005, 61, flat=.75); dabs('noline_pp_n2', sp[1::2], leaf_mat('t_pineB', (0.315, 0.43, 0.32)), 'needle', .038, .005, 62, flat=.75)
    lathe('pp_pot2', [(0, .37), (.085, .37), (.115, .50), (.125, .505), (.125, .525), (.108, .525), (.10, .50), (0, .50)], m('clay'), loc=(.28, 0, 0), seg=20)
    for k in range(3): a = k * 2.094 + .5; rod(f'pp_cane{k}', (.28 + math.cos(a) * .085, math.sin(a) * .085, .48), (.28 + math.cos(a) * .10, math.sin(a) * .10, 1.18), .006, m('bamboo'), segs=6)
    for z in (.72, .92, 1.12): ring(f'pp_hoop{z}', .098, .004, m('bamboo'), loc=(.28, 0, z), seg=24, seg2=4)
    lv, fl = [], []
    for k in range(120): t = k / 120; a = t * 17; p = Vector((.28 + math.cos(a) * .105, math.sin(a) * .105, .52 + t * .66)); d = Vector((math.cos(a), math.sin(a), .35)).normalized(); lv.append((p + Vector((r.gauss(0, .015), r.gauss(0, .015), r.gauss(0, .015))), d)); fl += [(p + d * .035, d)] if k % 7 == 3 else []
    tube('pp_vine', [(.28 + math.cos(t * 17) * .103, math.sin(t * 17) * .103, .52 + t * .66) for t in [i / 60 for i in range(61)]], .003, green('mid'), seg=4); dabs('noline_pp_lv', lv, green('mid'), 'leaf', .062, .055, 63)
    for k, (p, d) in enumerate(fl): o = lathe(f'noline_pp_mg{k}', [(.003, -.03), (.008, -.012), (.022, .0), (.034, .004)], flower(('blue', 'violet', 'pink')[k % 3]), seg=16); o.location = p; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

# ------------------------------------------------------------------ swords, armour, carved stone
def arc(name, prof, a0, a1, mat, loc=(0, 0, 0), n=40, sy=1.0, wave=0.0, waves=9, thick=0.0, smooth=True):
    """A curved sheet: the profile [(r, z)] swept from angle a0 to a1 (0 = front, -y). wave: folds in the cloth, growing downwards."""
    vs, fs = [], []; M = len(prof)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for j, (r, z) in enumerate(prof): q = r + wave * math.sin(a * waves) * j / max(1, M - 1); vs.append((loc[0] + math.sin(a) * q, loc[1] - math.cos(a) * q * sy, loc[2] + z))
    for i in range(n): fs += [(i * M + j, i * M + j + 1, (i + 1) * M + j + 1, (i + 1) * M + j) for j in range(M - 1)]
    o = poly(name, vs, fs, mat, smooth=smooth)
    if thick: md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    return o
def _sword(name, blade, hilt, curve, saya=True, loc=(0, 0, 0), rot=(0, 0, 0), tsuba_r=0.04, saya_mat='lacquer', drawn_out=0.0):
    """A sword along +x with the guard at 0, edge up: lacquered scabbard with collar, cord and end cap, or the bare blade with its
    ridge and temper line; the hilt is ray skin wrapped crosswise in braid, so pale diamonds show."""
    k = curve * 4 / blade ** 2; z = lambda x: k * (x - blade * .1) ** 2 - k * (blade * .1) ** 2; r = max(.0125, .0165 * min(1, blade / .6)); braid = ink('p2_braid', (0.12, 0.12, 0.17), shade=.3); ray = ink('p2_ray', (0.93, 0.90, 0.82), shade=.2)
    def path(x0, x1, rad, n, m_, ex=.74, ez=1.08):
        vs, fs = [], []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; q = rad(x) if callable(rad) else rad
            for j in range(m_): a = 6.28318 * j / m_; vs.append((x, math.cos(a) * q * ex, z(x) + math.sin(a) * q * ez))
        fs = [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n) for j in range(m_)] + [tuple(range(m_))[::-1], tuple(range(n * m_, (n + 1) * m_))]; return vs, fs
    with Capture() as cp:
        # hilt: braid with diamonds left open
        n, q = max(40, int(hilt / .0016)), 32; vs, fs = path(-hilt + .012, -.010, lambda x: r * (.92 + .11 * abs(2 * x / hilt + 1) ** 2), n, q); A, B = [], []
        for f in fs[:-2]:
            c = sum((Vector(vs[i]) for i in f), Vector()) / 4; u = c.x / .027; w = (math.atan2(c.z - z(c.x), c.y) / 6.28318) * 4; d = abs((u + w) % 1 - .5) + abs((u - w) % 1 - .5); (A if d < .27 else B).append(f)
        poly(name + '_wrap', vs, B + fs[-2:], braid, smooth=True); poly(name + '_ray', vs, A, ray, smooth=True)
        for x0, x1, k_, mt in ((-hilt, -hilt + .015, 1.16, 'gold'), (-.012, -.002, 1.12, 'gold')): poly(f'{name}_f{x0:.2f}', *path(x0, x1, r * k_, 2, 24), m(mt), smooth=True)
        for x, s in ((-hilt * .42, -1), (-hilt * .62, 1)): o = sphere(f'{name}_menuki{s}', (x, s * r * .78, z(x)), .0075, m('gold'), scale=(2.0, .5, .8), sub=2)
        ts = lathe(name + '_tsuba', [(0, -.0028), (tsuba_r * .9, -.0028), (tsuba_r, -.0014), (tsuba_r, .0014), (tsuba_r * .9, .0028), (0, .0028)], m('bronze'), rot=(0, math.pi / 2, 0), seg=28); ring(name + '_tsubar', tsuba_r * .97, .0032, m('gold'), rot=(0, math.pi / 2, 0), seg=32, seg2=6)
        if saya:
            poly(name + '_saya', *path(.004, blade + .02, lambda x: r * (1.12 - .22 * x / blade), 40, 24), m(saya_mat), smooth=True); poly(name + '_koi', *path(.003, .017, r * 1.17, 2, 24), m('gold'), smooth=True); poly(name + '_koj', *path(blade - .015, blade + .024, r * .97, 3, 24), m('gold'), smooth=True)
            x = blade * .13; ring(name + '_kuri', r * 1.16, .004, m('gold'), loc=(x, 0, z(x)), rot=(0, math.pi / 2, 0), seg=22, seg2=6)
            for i in range(4): ring(f'{name}_sageo{i}', r * 1.16, .0036, m('indigo'), loc=(x + .012 + i * .0075, 0, z(x)), rot=(0, math.pi / 2, 0), seg=20, seg2=5)
            tube(name + '_cord', [(x + .02, -r, z(x)), (x + .05, -r * 2.2, z(x) - r), (x + .10, -r * 2.8, z(x) - r * 1.2), (x + .15, -r * 2.1, z(x) - r * 1.2), (x + .19, -r * 2.6, z(x) - r * 1.2)], .0034, m('indigo'), seg=6)
        else:
            n = 46; h = .0150 * min(1, .55 + blade); bv, bf, hv, hf = [], [], [], []
            for i in range(n + 1):
                x = blade * i / n; t = i / n; tip = min(1, (1 - t) * blade / .045) ** .55 if (1 - t) * blade < .045 else 1; e = z(x) + h * (.95 - .12 * t); b = z(x) - h * (.85 - .15 * t); e = b + (e - b) * tip; mz = b + (e - b) * .42; w = .0036 * (1 - .35 * t) * max(.1, tip)
                bv += [(x, 0, e), (x, -w, mz), (x, -w * .5, b), (x, w * .5, b), (x, w, mz)]; wl = e - (e - b) * (.20 + .055 * math.sin(x * 95) + .03 * math.sin(x * 211)); g = (e - wl) / max(1e-6, e - mz); hv += [(x, 0, e + .0002), (x, -w * g - .0002, wl), (x, w * g + .0002, wl)]
                if i: a, c = 5 * i - 5, 5 * i; bf += [(a + j, a + (j + 1) % 5, c + (j + 1) % 5, c + j) for j in range(5)]; a, c = 3 * i - 3, 3 * i; hf += [(a, a + 1, c + 1, c), (a + 2, a, c, c + 2)]
            poly(name + '_blade', bv, bf, m('steel')); poly('noline_' + name + '_hamon', hv, hf, ink('p2_hamon', (0.95, 0.96, 0.97), shade=.15)); poly(name + '_habaki', *path(.0, .028, h * .98, 2, 16, .42, 1.0), m('gold'), smooth=True)
    return pivot(name, cp.objs, loc, rot)
L._sword = _sword
@prop('weapons', 'katana in its black lacquer scabbard (lying flat, edge up as it is worn)')
def katana(): _sword('ka', .75, .27, .025, loc=(-.24, 0, .022), rot=(math.pi / 2, 0, 0))
@prop('weapons', 'katana drawn: bare blade with temper line (hamon), ridge line and gold collar, the scabbard beside it')
def katana_drawn(): _sword('kd', .71, .26, .022, saya=False, loc=(-.22, 0, .02), rot=(math.pi / 2 - .5, 0, 0)); o = _sword('kds', .71, .01, .022, loc=(-.20, .10, .02), rot=(math.pi / 2, 0, .06)); [bpy.data.objects.remove(c) for c in list(bpy.data.objects) if c.name.startswith(('kds_wrap', 'kds_ray', 'kds_f', 'kds_menuki', 'kds_tsuba'))]
@prop('weapons', 'wakizashi (short sword) in red lacquer')
def wakizashi(): _sword('wk', .5, .18, .014, loc=(-.15, 0, .02), rot=(math.pi / 2, 0, 0), tsuba_r=.034, saya_mat='lacquer_red')
@prop('weapons', 'tanto dagger')
def tanto(): _sword('tn', .26, .11, .004, loc=(-.08, 0, .016), rot=(math.pi / 2, 0, 0), tsuba_r=.022)

def lames(name, rows, a0, a1, mat='lacquer', cord='indigo', sy=1.0, loc=(0, 0, 0), per=.030, n=36):
    """Rows of lacquered plates [(r_top, z_top, r_bottom, z_bottom)], each hung from the one above by silk lacing."""
    cv, cf = [], []
    for i, (r0, z0, r1, z1) in enumerate(rows):
        arc(f'{name}_l{i}', [(r0 - .003, z0), (r0 + .002, z0 - .1 * (z0 - z1)), (r1 + .002, z1 + .1 * (z0 - z1)), (r1 - .002, z1)], a0, a1, m(mat), loc, n, sy, thick=.004); c = max(3, int((a1 - a0) * r1 / per))
        for j in range(c + 1):
            a = a0 + (a1 - a0) * (j + .0) / c * .97 + (a1 - a0) * .015; da = .0052 / r1
            k = len(cv); cv += [(loc[0] + math.sin(b) * (r + .0062), loc[1] - math.cos(b) * (r + .0062) * sy, loc[2] + z) for r, z in ((r0, z0 + .004), (r1, z0 + (z1 - z0) * .60)) for b in (a - da, a + da)]; cf.append((k, k + 1, k + 3, k + 2))
    return poly(f'{name}_cord', cv, cf, ink('p2_cord_' + cord, {'indigo': (0.24, 0.36, 0.58), 'red': (0.78, 0.22, 0.17), 'white': (0.92, 0.90, 0.84)}[cord], shade=.25))
def kabuto_at(name, loc, *a, **kw):
    """Helmet: ribbed iron bowl, brim, laced neck guard flaring out, turned-back wings, gilt horns and a silk chin cord."""
    x, y, z = loc; R = .112; n, M = 96, 14; vs, fs = [], []
    for j in range(M + 1):
        e = j / M * math.pi / 2; r = R * math.cos(e) ** .8; h = .125 * math.sin(e)
        for i in range(n): b = i / n * 6.28318; q = r * (1 + .022 * (abs(math.sin(b * 12)) ** .4 - 1) * math.cos(e)); vs.append((x + math.cos(b) * q, y + math.sin(b) * q * 1.1, z + h))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(M) for i in range(n)]; poly(f'{name}_bowl', vs, fs, m('lacquer'), smooth=True)
    lathe(f'{name}_tehen', [(0, .020), (.008, .018), (.013, .010), (.024, .006), (.027, 0), (0, 0)], m('gold'), loc=(x, y, z + .122), seg=24); ring(f'{name}_rim', R * 1.005, .0045, m('gold'), loc=(x, y, z + .002), seg=48, seg2=6, sy=1.1)
    arc(f'{name}_brim', [(R * .97, .010), (R * 1.18, -.010), (R * 1.34, -.030)], -1.05, 1.05, m('lacquer'), (x, y, z), 30, 1.1, thick=.004); arc(f'{name}_brimg', [(R * 1.335, -.027), (R * 1.355, -.033)], -1.05, 1.05, m('gold'), (x, y, z), 30, 1.1, thick=.004)
    lames(f'{name}_shik', [(R + .004 + i * .021, -.004 - i * .024, R + .026 + i * .021, -.032 - i * .024) for i in range(5)], 1.12, 2 * math.pi - 1.12, loc=(x, y, z), sy=1.08, n=60)
    for s in (-1, 1):
        o = prism(f'{name}_fuki{s}', [(0, 0), (.052, .012), (.060, .052), (.034, .072), (0, .060)], .006, m('lacquer_red'), plane='xz'); o.location = (x + s * .098, y - .078, z - .036); o.rotation_euler = (0, 0, 0 if s > 0 else math.pi); o.rotation_euler.z += -s * .35
        ring(f'{name}_fukc{s}', .013, .0028, m('gold'), loc=(x + s * .126, y - .092, z - .002), rot=(math.pi / 2, 0, -s * .35), seg=18, seg2=5)
        out = [(.010, 0), (.030, .004), (.058, .045), (.070, .100), (.064, .165), (.075, .195), (.052, .180), (.047, .110), (.037, .062), (.016, .030)]; o = prism(f'{name}_horn{s}', [(s * u, v) for u, v in out][::s], .0035, m('gold'), plane='xz'); o.location = (x, y - R * 1.16, z + .030); o.rotation_euler = (.10, 0, 0)
        tube(f'{name}_chin{s}', [(x + s * R * .95, y - .03, z - .02), (x + s * .075, y - .10, z - .085), (x + s * .012, y - .125, z - .115)], .0048, m('red'), seg=8)
    lathe(f'{name}_mae', [(0, .006), (.018, .005), (.024, 0), (0, 0)], m('gold'), loc=(x, y - R * 1.17, z + .038), rot=(math.pi / 2, 0, 0), seg=26); sphere(f'{name}_knot', (x, y - .127, z - .118), .011, m('red'), sub=2); [tube(f'{name}_tas{s}', [(x, y - .127, z - .118), (x + s * .010, y - .132, z - .150), (x + s * .014, y - .130, z - .180)], .0045, m('red'), seg=7) for s in (-1, 1)]
L.kabuto_at = kabuto_at
@prop('weapons', 'kabuto helmet with gilt horns')
def kabuto(): lathe('kb_stand', [(0, 0), (.10, 0), (.10, .012), (.03, .02), (.025, .10), (.06, .115), (0, .12)], m('wood_dark'), seg=24); kabuto_at('kb', (0, 0, .165))
@prop('weapons', 'suit of armour set up on its chest, laced in indigo silk')
def armour_stand():
    bx('ay_box', (0, 0, .19), (.60, .46, .38), m('lacquer')); bx('ay_lid', (0, 0, .375), (.63, .49, .035), m('lacquer')); [bx(f'ay_c{a}{b}', (a * .285, -.225, b), (.05, .03, .05), m('gold')) for a in (-1, 1) for b in (.04, .35)]; ring('ay_mon', .055, .007, m('gold'), loc=(0, -.232, .19), rot=(math.pi / 2, 0, 0), seg=36, seg2=6); [sphere(f'ay_mc{k}', (math.sin(k * 2.094) * .024, -.232, .19 + math.cos(k * 2.094) * .024), .016, m('gold'), scale=(1, .25, 1), sub=2) for k in range(3)]
    rod('ay_post', (0, 0, .36), (0, 0, 1.22), .022, m('wood_dark')); P = 2 * math.pi
    lames('ay_do', [(.170 + .012 * math.sin(i / 7 * 3.0), 1.10 - i * .052, .176 + .012 * math.sin(i / 7 * 3.0), 1.045 - i * .052) for i in range(8)], 0, P, sy=.74, n=60); lathe('ay_mune', [(.13, 1.16), (.172, 1.11), (.172, 1.085)], m('lacquer_red'), seg=36, sy=.74); ring('ay_mr', .13, .006, m('gold'), loc=(0, 0, 1.16), seg=36, seg2=6, sy=.74)
    for k in range(5): a = (k - 2) * .62; lames(f'ay_ku{k}', [(.190 + i * .018, .665 - i * .050, .204 + i * .018, .612 - i * .050) for i in range(5)], a - .27, a + .27, sy=.80, n=10)
    tube('ay_obi', [(math.sin(a) * .190, -math.cos(a) * .190 * .76, .69) for a in [k / 40 * P for k in range(41)]], .013, m('white'), seg=8); sphere('ay_obk', (0, -.155, .69), .022, m('white')); [tube(f'ay_obt{s}', [(0, -.158, .69), (s * .025, -.18, .62), (s * .04, -.195, .53)], .010, m('white'), seg=8, r1=.007) for s in (-1, 1)]
    for s in (-1, 1):
        with Capture() as cp: lames(f'ay_so{s}', [(.20 + i * .004, .0 - i * .045, .206 + i * .004, -.048 - i * .045) for i in range(7)], -.42, .42, n=10); arc(f'ay_sot{s}', [(.196, .022), (.203, -.002)], -.44, .44, m('gold'), n=12, thick=.005)
        pivot(f'ay_sode{s}', cp.objs, (s * .085, .0, 1.115), (0, -s * .20, s * math.pi / 2))
        lathe(f'ay_arm{s}', [(.050, 0), (.046, -.12), (.040, -.24), (.034, -.33)], m('indigo_dark'), loc=(s * .235, .0, 1.05), seg=18)
        for q in range(4): bx(f'ay_kote{s}{q}', (s * .235 + s * .032, -.012 + (q % 2) * .024, .90 - q * .045), (.010, .018, .075), m('iron'))
    kabuto_at('ay_kb', (0, .005, 1.315)); lathe('ay_men', [(.0, .0), (.040, .004), (.066, .030), (.078, .070), (.080, .108), (.072, .125)], m('lacquer_red'), loc=(0, -.022, 1.175), seg=30, sy=1.05); prism('ay_nose', [(-.013, 0), (.013, 0), (.006, .036), (-.006, .036)], .030, m('lacquer_red'), loc=(0, -.108, 1.262)); arc('ay_teeth', [(.0745, .062), (.0755, .074)], -.55, .55, m('gold'), (0, -.026, 1.175), 14, 1.05, thick=.004); [arc(f'ay_must{s}', [(.080, .086), (.081, .076)], *sorted((s * .10, s * .75)), m('white'), (0, -.027, 1.175), 8, 1.05, thick=.006) for s in (-1, 1)]

_BN = [0]
def blob(name, balls, mat, res=.012):
    """Carved stone or clay: soft balls (centre, radius, (sx, sy, sz), turn) melted into one skin."""
    _BN[0] += 1; mb = bpy.data.metaballs.new(f'mb{chr(97 + _BN[0] % 26)}{_BN[0]}q'); mb.resolution = mb.render_resolution = res; mb.threshold = .5; ob = bpy.data.objects.new(mb.name, mb)
    clay = bpy.data.scenes.get('clay') or bpy.data.scenes.new('clay'); clay.collection.objects.link(ob)   # a scene of its own: in the full town every update of the main one takes seconds
    for q in balls: c, r, s, t = (*q, (1, 1, 1), (0, 0, 0))[:4] if len(q) == 2 else (*q, (0, 0, 0))[:4]; e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r * 1.55; e.size_x, e.size_y, e.size_z = s; from_e = Matrix.Rotation(t[2], 3, 'Z') @ Matrix.Rotation(t[1], 3, 'Y') @ Matrix.Rotation(t[0], 3, 'X'); e.rotation = from_e.to_quaternion()
    vl = clay.view_layers[0]; vl.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(vl.depsgraph)); vs = [tuple(v.co) for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.metaballs.remove(mb); return poly(name, vs, fs, mat, smooth=True)
def cut_line(name, pts, r=.0025): return tube(name, pts, r, ink('p2_carved', (.27, .26, .26), shade=.1), seg=5)
def lotus(name, z, R, mat, n=14):
    lathe(name, [(0, z), (R * .72, z), (R * .80, z + R * .10), (R * .92, z + R * .34), (R * .80, z + R * .40), (0, z + R * .40)], mat, seg=30)
    for row, (rr, zz, tl) in enumerate(((.88, .16, .5), (.94, .26, .25))):
        for k in range(n): a = 6.28318 * (k + .5 * row) / n; o = sphere(f'{name}_p{row}{k}', (math.cos(a) * R * rr, math.sin(a) * R * rr, z + R * zz), R * .185, mat, scale=(.42, 1.0, .95), sub=2); o.rotation_euler = (0, tl, a)
@prop('shrine', 'jizo: small stone guardian of travellers and children, with red cap and bib and offerings')
def jizo():
    st = m('stone'); lathe('jz_base', [(0, 0), (.23, 0), (.235, .02), (.235, .09), (.215, .11), (0, .11)], st, seg=8); lotus('jz_lotus', .11, .19, st)
    vs, fs = [], []; n, prof = 60, [(.125, .175), (.128, .24), (.122, .34), (.118, .44), (.115, .52), (.098, .575), (.062, .615), (.045, .635)]
    for j, (r, z) in enumerate(prof):
        for i in range(n): a = 6.28318 * i / n; q = r * (1 + .045 * math.sin(a * 10 + z * 14) * max(0, 1 - z / .5)); vs.append((math.cos(a) * q, math.sin(a) * q * .82, z))
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; poly('jz_robe', vs, fs, st, smooth=True)
    blob('jz_head', [((0, 0, .735), .088, (.95, .95, 1.08)), ((0, -.018, .700), .062, (1.05, 1, .8)), ((.088, .004, .715), .024, (.45, .8, 1.5)), ((-.088, .004, .715), .024, (.45, .8, 1.5)), ((0, -.088, .712), .012, (.8, .9, 1.4))], st)
    for s in (-1, 1): cut_line(f'jz_eye{s}', [(s * (.018 + .036 * t), -.087 + .020 * t * t, .731 - .008 * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]], .0026); cut_line(f'jz_brow{s}', [(s * (.012 + .045 * t), -.088 + .022 * t * t, .757 + .008 * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]], .002)
    cut_line('jz_mouth', [(.022 * t, -.084 + .012 * t * t, .682 + .005 * t * t) for t in [i / 5 - 1 for i in range(11)]], .0026)
    for s in (-1, 1): blob(f'jz_sl{s}', [((s * .108, -.03, .50), .050, (.8, .9, 1.2)), ((s * .098, -.075, .435), .046, (.8, 1, 1.0)), ((s * .055, -.105, .425), .040, (1.2, .8, .9))], st)
    blob('jz_hands', [((.016, -.128, .435), .022, (.8, .8, 1.2)), ((-.016, -.128, .435), .022, (.8, .8, 1.2))], st); lathe('jz_jewel', [(0, 0), (.018, .004), (.026, .020), (.020, .036), (.006, .050), (0, .056)], st, loc=(0, -.138, .452), seg=20)
    arc('jz_bib', [(.075, .632), (.108, .588), (.133, .53), (.142, .470), (.147, .415)], -1.25, 1.25, m('red'), sy=.94, wave=.006, waves=11, thick=.004, n=44); arc('jz_bibt', [(.147, .425), (.149, .405)], -1.25, 1.25, m('white'), sy=.94, wave=.006, waves=11, thick=.005, n=44); ring('jz_bibn', .072, .008, m('red'), loc=(0, .004, .632), seg=30, seg2=7, sy=.9)
    lathe('jz_cap', [(.0905, .762), (.096, .775), (.092, .81), (.070, .842), (.036, .860), (0, .866)], m('red'), seg=32); [ring(f'jz_capk{k}', r, .0055, m('red'), loc=(0, 0, z), seg=32, seg2=6) for k, (r, z) in enumerate(((.094, .768), (.095, .780), (.0945, .792)))]; sphere('jz_pom', (0, 0, .872), .014, m('red'), sub=2)
    rod('jz_staff', (.165, -.09, .12), (.165, -.09, .90), .008, m('bronze'), segs=8); ring('jz_sr', .034, .0055, m('bronze'), loc=(.165, -.09, .945), rot=(math.pi / 2, 0, 0), seg=24, seg2=6); [ring(f'jz_sr{s}', .015, .003, m('bronze'), loc=(.165 + s * .032, -.09, .925), rot=(math.pi / 2, .3 * s, 0), seg=14, seg2=5) for s in (-1, 1)]
    for k in range(3): blob(f'jz_on{k}', [((-.13 + k * .052, -.178 + abs(k - 1) * .008, .128), .021, (1, .7, 1.05))], m('rice'), .007); bx(f'jz_no{k}', (-.13 + k * .052, -.199 + abs(k - 1) * .008, .122), (.017, .003, .02), m('nori'), bevel=0)
    lathe('jz_cup', [(0, 0), (.022, 0), (.028, .035), (.025, .035), (.018, .006), (0, .006)], m('glaze_white'), loc=(.09, -.185, .11), seg=20); lathe('jz_vase', [(0, 0), (.022, 0), (.026, .03), (.014, .06), (.018, .075), (0, .07)], m('celadon'), loc=(-.185, -.10, .11), seg=20)
    fl = [(Vector((-.185 + (k - 1.5) * .022, -.10, .27 + .025 * (k % 2))), Vector(((k - 1.5) * .2, -.7, .6)).normalized()) for k in range(4)]; blades('jz_st', [(-.185, -.10, 0 if k > 1 else 3.14, .0, .0, .0) for k in range(0)], green('mid')) if 0 else None; [tube(f'jz_s{k}', [(-.185, -.10, .17), p], .0028, green('mid'), seg=4) for k, (p, d) in enumerate(fl)]; dabs('noline_jz_f', fl, flower('yellow'), 'blossom', .045, .045, 3); dabs('noline_jz_f2', [(p + d * .006, d) for p, d in fl], flower('white'), 'blossom', .03, .03, 4)
    moss_on('jz_moss', [(Vector((math.cos(a) * .232, math.sin(a) * .232, .02 + .05 * ((i * 7) % 9) / 9)), Vector((math.cos(a), math.sin(a), .5)).normalized()) for i in range(110) for a in [2.6 + 1.6 * ((i * 17) % 60) / 60]], 6)
@prop('shrine', 'inari fox in stone with a red bib, a scroll key in its mouth')
def stone_fox():
    st = m('stone'); bx('sf_b0', (0, 0, .06), (.52, .46, .12), st); bx('sf_b1', (0, 0, .24), (.42, .36, .26), st); bx('sf_b2', (0, 0, .39), (.48, .42, .045), st); [bx(f'sf_pn{s}', (s * .0, -.182, .24), (.30, .006, .17), st) for s in (0,)]; [bx(f'sf_ch{k}', (0, -.187, .285 - k * .045), (.05 if k % 2 else .07, .004, .010), ink('p2_carved', (.27, .26, .26), shade=.1), bevel=0) for k in range(3)]
    z = .412; blob('sf_body', [((0, .075, z + .085), .092, (1.0, 1.05, .95)), ((.062, .055, z + .070), .068, (.75, 1.15, 1.0)), ((-.062, .055, z + .070), .068, (.75, 1.15, 1.0)), ((0, .020, z + .175), .078, (.95, .95, 1.15)), ((0, -.012, z + .245), .066, (.98, .9, 1.1)), ((0, -.022, z + .310), .046, (.95, .95, 1.2)),
        ((.036, -.062, z + .15), .030, (.85, .9, 2.0)), ((-.036, -.062, z + .15), .030, (.85, .9, 2.0)), ((.036, -.070, z + .06), .025, (.85, .9, 2.2)), ((-.036, -.070, z + .06), .025, (.85, .9, 2.2)), ((.036, -.088, z + .016), .026, (.9, 1.35, .6)), ((-.036, -.088, z + .016), .026, (.9, 1.35, .6)), ((.075, -.02, z + .018), .028, (.8, 1.8, .6)), ((-.075, -.02, z + .018), .028, (.8, 1.8, .6))], st)
    blob('sf_head', [((0, -.045, z + .385), .058, (1.05, 1.0, .92)), ((.030, -.058, z + .370), .034, (1, 1, .9)), ((-.030, -.058, z + .370), .034, (1, 1, .9)), ((0, -.105, z + .362), .030, (.80, 1.4, .75)), ((0, -.145, z + .356), .019, (.8, 1.3, .8))], st, .009)
    for s in (-1, 1):
        o = prism(f'sf_ear{s}', [(-.026, 0), (.026, 0), (.012, .055), (.0, .088), (-.010, .055)], .018, st, plane='xz'); o.location = (s * .036, -.030, z + .418); o.rotation_euler = (-.10, s * .16, 0); prism(f'sf_eari{s}', [(-.013, .006), (.013, .006), (0, .060)], .003, ink('p2_carved', (.27, .26, .26), shade=.1), loc=(s * .038, -.043, z + .420), rot=(-.10, s * .16, 0))
        cut_line(f'sf_eye{s}', [(s * (.018 + .030 * t), -.100 + .030 * t, z + .388 + .010 * t + .005 * math.sin(math.pi * t)) for t in [i / 6 for i in range(7)]], .003); cut_line(f'sf_mth{s}', [(s * .005, -.160, z + .347), (s * .016, -.140, z + .342), (s * .026, -.108, z + .346)], .0022); [cut_line(f'sf_to{s}{q}', [(s * .036 + (q - .5) * .014, -.122, z + .022), (s * .036 + (q - .5) * .012, -.110, z + .034)], .0018) for q in range(2)]
    sphere('sf_nose', (0, -.170, z + .362), .008, ink('p2_carved', (.27, .26, .26), shade=.1), sub=2)
    blob('sf_tail', [((0, .165, z + .070), .040, (1, 1, 1.1)), ((0, .205, z + .150), .052, (.9, .95, 1.3)), ((0, .215, z + .250), .060, (.85, .9, 1.4)), ((0, .200, z + .350), .050, (.8, .85, 1.5)), ((0, .175, z + .430), .030, (.8, .8, 1.7))], st); [cut_line(f'sf_tl{k}', [(.052 * math.cos(k), .21 + .05 * math.sin(k * 1.0 + 1.57) * 0 + (.0 if k else -.055), z + .16 + .03 * k), (.050 * math.cos(k), .205 - (0 if k else .055), z + .30 + .02 * k)], .002) for k in (0, 3)]
    arc('sf_bib', [(.052, .322), (.082, .280), (.098, .225), (.104, .170)], -1.2, 1.2, m('red'), (0, -.018, z), 36, .95, wave=.005, waves=10, thick=.004); ring('sf_bibn', .053, .007, m('red'), loc=(0, -.020, z + .322), seg=28, seg2=7); tube('sf_bow', [(0, .035, z + .322), (.03, .06, z + .330), (.035, .06, z + .305), (0, .036, z + .318), (-.03, .06, z + .330), (-.035, .06, z + .305), (0, .036, z + .318)], .006, m('red'), seg=7)
    lathe('sf_key', [(0, -.055), (.011, -.055), (.013, -.050), (.009, -.044), (.009, .044), (.013, .050), (.011, .055), (0, .055)], m('gold'), loc=(0, -.138, z + .343), rot=(0, math.pi / 2, 0), seg=16)

import library_v3  # noqa: painted things, baskets, food, shoes, temple instruments

# ------------------------------------------------------------------ every prop goes through finish()
def _wrap(fn):
    def go():
        with Capture() as cp: fn()
        finish(cp.objs)
    return go
for _n, (_f, _c, _t) in list(PROPS.items()): PROPS[_n] = (_wrap(_f), _c, _t)
