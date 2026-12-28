# Reusable town models for the Japan in Ink town map. Every model is built once at the origin (front facing -y, ground z=0)
# into its own collection that is not in the scene, and the town places it many times as a collection instance.
import math, random
import bpy
from mathutils import Vector
from inklib import ink, C, INK, box, cyl, sphere, poly, seg, gable_roof, hip_roof, lantern, Capture, srgb, COLL
import trees
from tidy import drop
from trees import at as tree
from houses import machiya, kura, dress, eave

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
    if mat.name.split('.')[0] in ('t_tile2', 't_tile', 't_shingle'): return eave(name, w, y0, z0, depth, drop, 'tile' in mat.name)
    hw = w / 2
    vs = [(-hw, y0, z0), (hw, y0, z0), (hw, y0 - depth, z0 - drop), (-hw, y0 - depth, z0 - drop)]
    vs += [(x, y, z - th) for x, y, z in vs]
    return poly(name, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)

def farmhouse(w=10.0, d=7.0, seed=0):
    m = mats(); r = random.Random(seed); H = 2.5; fy = -d / 2
    box('f_body', (0, 0, H / 2), (w, d, H), m['mud'])
    dress('f_frame', w, d, H, windows='bl')
    for i in range(int(w / 1.8) + 1): box('f_post', (-w / 2 + i * w / int(w / 1.8), fy - 0.04, H / 2), (0.16, 0.12, H), m['dark'])
    box('f_door', (r.uniform(-w / 4, w / 4), fy - 0.05, 0.95), (1.6, 0.04, 1.9), m['black'])
    box('f_engawa', (0, fy - 0.5, 0.42), (w * 0.6, 0.9, 0.08), m['wood2'])
    box('f_shoji', (w * 0.2, fy - 0.03, 1.3), (w * 0.35, 0.04, 1.6), m['shoji'])
    hip_roof('f_roof', 0, 0, w, d, H, 3.4, 0.9, m['thatch'], flare=0.05, ribs=False)
    r2 = random.Random(seed + 1); per = ink('t_persimmon', (0.88, 0.47, 0.20), shade=0.35); rad = ink('t_daikon', (0.95, 0.93, 0.85), shade=0.25)   # radishes and persimmons drying under the eaves
    for k in range(7): x = -w * 0.42 + k * 0.42; seg(f'f_dry{k}', (x, fy - 0.55, 2.35), (x, fy - 0.55, 1.75), 0.05, rad, segs=6, r2=0.02)
    for k in range(4):
        for q in range(5): sphere(f'f_per{k}{q}', (w * 0.36 + k * 0.28, fy - 0.55, 2.3 - q * 0.2), 0.075, per, sub=1)
    slats('f_bars', w * 0.03, w * 0.37, 0.55, 2.05, fy - 0.06, 0.38, 0.035, m['dark'])

def samurai_wall(L=22.0, gate=False, seed=0):
    m = mats(); r = random.Random(seed)
    xs = [(-L / 2, -2.4), (2.4, L / 2)] if gate else [(-L / 2, L / 2)]
    for a, b in xs:
        cx, lw = (a + b) / 2, b - a
        box('s_base', (cx, 0, 0.3), (lw, 0.8, 0.6), m['stone'])
        box('s_wall', (cx, 0, 1.6), (lw, 0.45, 2.0), m['plaster'])
        box('s_band', (cx, -0.24, 1.2), (lw, 0.02, 0.08), m['dark']); box('s_foot', (cx, -0.24, 0.72), (lw, 0.05, 0.28), m['dark'])
        for k in range(int(lw / 2.2) + 1): box(f's_wpost{a:.0f}{k}', (a + 0.1 + k * (lw - 0.2) / max(1, int(lw / 2.2)), -0.23, 1.6), (0.13, 0.06, 2.0), m['dark'])
        gable_roof('s_cap', cx, 0, lw, 0.5, 2.65, 0.3, 0.3, m['tile2'], axis='x', ribs=False)
    if gate:
        for sx in (-1, 1): box('s_gpost', (sx * 2.2, 0, 1.9), (0.35, 0.4, 3.8), m['dark'])
        box('s_gbeam', (0, 0, 3.65), (4.8, 0.45, 0.3), m['dark'])
        for sx in (-1, 1): box('s_gdoor', (sx * 0.95, 0.05, 1.6), (1.85, 0.12, 3.1), m['wood'])
        for sx in (-1, 1):
            for q in range(4): box(f's_grail{sx}{q}', (sx * 0.95, -0.03, 0.45 + q * 0.78), (1.8, 0.05, 0.13), m['dark'])
            for q in range(3): box(f's_gstile{sx}{q}', (sx * (0.12 + q * 0.83), -0.03, 1.6), (0.10, 0.05, 3.0), m['dark'])
        gable_roof('s_groof', 0, 0, 5.4, 2.2, 3.9, 0.9, 0.5, m['tile'], axis='x', ribs=True)
    # residence behind the wall
    hw, hd = r.uniform(11, 14), r.uniform(8, 10)
    r.uniform(-2, 2); box('s_house', (0, 8.5, 1.7), (hw, hd, 3.0), m['plaster'])
    dress('s_frame', hw, hd, 3.2, 0, 8.5, sides='fblr', windows='lr')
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

def mansion(w=22.0, d=14.0, seed=0):
    """Senior retainer's residence in the outer bailey: stone plinth, veranda, sliding screens, big hip roof, gabled porch."""
    m = mats(); r = random.Random(seed); H = 3.4; fy = -d / 2
    box('x_plinth', (0, 0, 0.3), (w + 1.2, d + 1.2, 0.6), m['stone'])
    box('x_body', (0, 0, 0.6 + H / 2), (w, d, H), m['plaster'])
    dress('x_frame', w, d, H, 0, 0, 0.6)
    for i in range(int(w / 2.4) + 1):
        x = -w / 2 + i * w / int(w / 2.4); box('x_post', (x, fy - 1.0, 0.6 + H / 2), (0.2, 0.2, H), m['dark'])
    box('x_veranda', (0, fy - 0.55, 0.95), (w, 1.3, 0.1), m['wood2'])
    box('x_shoji', (0, fy - 0.03, 0.6 + 1.5), (w - 1.0, 0.04, 2.0), m['shoji'])
    slats('x_shoji_bars', -w / 2 + 0.5, w / 2 - 0.5, 1.1, 3.1, fy - 0.06, 0.45, 0.04, m['dark'])
    box('x_nageshi', (0, fy - 0.05, 0.6 + 2.6), (w, 0.08, 0.14), m['dark'])
    hip_roof('x_roof', 0, 0, w, d, 0.6 + H, 4.2, 1.6, m['tile'], flare=0.45, ribs=False)
    box('x_porch', (0, fy - 2.2, 1.9), (3.4, 2.6, 2.6), m['wood'])
    gable_roof('x_porch_roof', 0, fy - 2.2, 2.6, 4.0, 3.3, 1.3, 0.5, m['tile'], axis='y', ribs=True)

# ------------------------------------------------------------------ street props
def handcart():
    m = mats()
    box('c_bed', (0, 0, 0.75), (1.0, 2.6, 0.08), m['wood2'])
    for sx in (-1, 1):
        seg(f'c_shaft{sx}', (sx * 0.42, -1.3, 0.75), (sx * 0.42, -2.6, 0.6), 0.04, m['wood'], segs=6)
        w = cyl(f'c_wheel{sx}', (sx * 0.62, 0.3, 0.55), 0.55, 0.08, m['wood'], rot=(0, math.pi / 2, 0), seg=16)
        cyl(f'c_hub{sx}', (sx * 0.66, 0.3, 0.55), 0.1, 0.12, m['dark'], rot=(0, math.pi / 2, 0), seg=8)
    for k in range(3): cyl(f'c_bale{k}', (0, -0.6 + k * 0.7, 1.05), 0.28, 0.85, ink('t_bale', C['straw'], shade=0.35, grain='thatch'), rot=(0, math.pi / 2, 0), seg=12)

def water_tubs():
    """Fire buckets stacked in a pyramid on a big water tub (tenbo-oke), seen at every few houses in Edo."""
    m = mats(); wd = m['wood2']
    cyl('w_tub', (0, 0, 0.4), 0.45, 0.8, wd, seg=14)
    for dz in (0.15, 0.65): cyl(f'w_hoop{dz}', (0, 0, dz), 0.46, 0.04, m['black'], seg=14)
    k = 0
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            cyl(f'w_bucket{k}', ((i - (n - 1) / 2) * 0.32, 0, 0.92 + row * 0.26), 0.14, 0.26, ink('t_bucket', (0.62, 0.34, 0.24), shade=0.3), seg=10, r2=0.12); k += 1

def stall():
    """Market stall with an awning, baskets of goods and a low bench."""
    m = mats(); r = random.Random(3)
    for sx in (-1, 1):
        for sy in (-1, 1): seg(f'st_post{sx}{sy}', (sx * 1.2, sy * 0.8, 0), (sx * 1.2, sy * 0.8, 2.1 + 0.3 * (sy < 0)), 0.04, m['wood'], segs=6)
    pent('st_awning', 2.8, 0.9, 2.45, 2.0, 0.5, ink('t_awning', (0.86, 0.82, 0.70), shade=0.25, grain='thatch'))
    box('st_table', (0, 0, 0.7), (2.3, 1.4, 0.08), m['wood2'])
    goods = [ink('t_g1', (0.86, 0.55, 0.30), shade=0.3), ink('t_g2', (0.50, 0.62, 0.40), shade=0.3), ink('t_g3', (0.82, 0.78, 0.60), shade=0.3)]
    for i in range(5):
        x = -0.9 + i * 0.45
        cyl(f'st_basket{i}', (x, -0.2, 0.82), 0.2, 0.16, ink('t_basket', (0.70, 0.60, 0.42), shade=0.3, grain='thatch'), seg=12, r2=0.16)
        for j in range(4): sphere(f'st_good{i}{j}', (x + r.uniform(-.08, .08), -0.2 + r.uniform(-.08, .08), 0.94 + j * 0.02), 0.07, goods[i % 3], sub=1)

def well():
    m = mats()
    cyl('wl_ring', (0, 0, 0.4), 0.7, 0.8, m['stone'], seg=16)
    cyl('wl_water', (0, 0, 0.7), 0.55, 0.02, ink('t_wellwater', (0.30, 0.36, 0.40), shade=0.0), seg=16)
    for sx in (-1, 1): seg(f'wl_post{sx}', (sx * 0.8, 0, 0), (sx * 0.8, 0, 2.4), 0.06, m['dark'], segs=6)
    seg('wl_beam', (-0.9, 0, 2.3), (0.9, 0, 2.3), 0.05, m['dark'], segs=6)
    cyl('wl_pulley', (0, 0, 2.15), 0.12, 0.06, m['wood'], rot=(math.pi / 2, 0, 0), seg=12)
    seg('wl_rope', (0, 0, 2.1), (0, 0, 0.9), 0.012, ink('t_rope', (0.84, 0.76, 0.56), shade=0.3), segs=4)
    gable_roof('wl_roof', 0, 0, 2.0, 1.6, 2.45, 0.45, 0.25, m['shingle'], axis='x', ribs=False)
    cyl('wl_bucket', (0.45, -0.5, 0.15), 0.15, 0.3, m['wood2'], seg=10)

def fire_tower():
    """Fire-watch ladder tower (hinomi yagura) with an alarm bell, at street crossings."""
    m = mats()
    for sx in (-1, 1):
        for sy in (-1, 1): seg(f'ft_leg{sx}{sy}', (sx * 1.2, sy * 1.2, 0), (sx * 0.6, sy * 0.6, 9.0), 0.08, m['dark'], segs=6)
    for k in range(1, 9):
        z = k * 1.0; s_ = 1.2 - 0.6 * z / 9
        for (a, b) in [((-s_, -s_), (s_, -s_)), ((s_, -s_), (s_, s_)), ((s_, s_), (-s_, s_)), ((-s_, s_), (-s_, -s_))]:
            seg(f'ft_rung{k}{a}{b}', (a[0], a[1], z), (b[0], b[1], z), 0.03, m['wood'], segs=4)
    box('ft_deck', (0, 0, 9.0), (1.6, 1.6, 0.1), m['wood2'])
    slats('ft_rail', -0.75, 0.75, 9.05, 9.9, -0.78, 0.2, 0.04, m['dark'])
    for sx in (-1, 1): seg(f'ft_roofpost{sx}', (sx * 0.7, 0.7, 9.0), (sx * 0.7, 0.7, 10.6), 0.04, m['dark'], segs=4)
    hip_roof('ft_roof', 0, 0, 1.6, 1.6, 10.6, 0.8, 0.35, m['shingle'], flare=0.1, ribs=False)
    cyl('ft_bell', (0, 0, 10.0), 0.22, 0.45, ink('t_bronze', (0.42, 0.46, 0.40), shade=0.35), seg=12, r2=0.18)

def noticeboard():
    m = mats()
    box('nb_base', (0, 0, 0.3), (3.4, 1.0, 0.6), m['stone'])
    for sx in (-1, 1): box(f'nb_post{sx}', (sx * 1.5, 0, 1.6), (0.18, 0.18, 2.6), m['dark'])
    box('nb_board', (0, -0.05, 1.9), (3.0, 0.08, 1.2), m['sign'])
    for k in range(4): box(f'nb_text{k}', (-1.1 + k * 0.7, -0.1, 1.9), (0.45, 0.01, 0.9), ink('t_paper', (0.94, 0.92, 0.86), shade=0.1))
    gable_roof('nb_roof', 0, 0, 3.6, 1.2, 2.9, 0.45, 0.3, m['tile2'], axis='x', ribs=False)

def barrels():
    m = mats(); r = random.Random(5)
    for i, (x, y, z) in enumerate([(0, 0, 0), (0.62, 0.05, 0), (0.31, 0.0, 0.62), (-0.6, 0.1, 0)]):
        cyl(f'b_barrel{i}', (x, y, z + 0.31), 0.3, 0.62, m['wood2'], seg=14)
        for dz in (0.1, 0.52): cyl(f'b_hoop{i}{dz}', (x, y, z + dz), 0.31, 0.035, m['black'], seg=14)
    box('b_crate', (1.3, 0.2, 0.3), (0.7, 0.6, 0.6), m['wood'])

def hasa(L=9.0):
    """Rice drying rack (hasa): posts in a row, three rails hung with straw sheaves."""
    m = mats(); straw = ink('t_sheaf', (0.80, 0.70, 0.45), shade=0.35, grain='thatch', wash=0.12); r = random.Random(3)
    n = int(L / 1.8)
    for i in range(n + 1):
        x = -L / 2 + i * L / n; seg(f'hs_post{i}', (x, 0, 0), (x, 0, 2.5), 0.05, m['wood'], segs=6)
    for k, z in enumerate((0.9, 1.5, 2.1)):
        seg(f'hs_rail{k}', (-L / 2 - 0.2, 0, z), (L / 2 + 0.2, 0, z), 0.03, m['wood'], segs=5)
        box(f'hs_sheaf{k}', (0, 0, z - 0.25 + r.uniform(-0.03, 0.03)), (L - 0.3, 0.34, 0.55), straw)

def haystack(s=1.0):
    """Conical straw stack (nio) with a little cap."""
    straw = ink('t_stack', (0.78, 0.68, 0.46), shade=0.4, grain='thatch', wash=0.12)
    cyl('hy_body', (0, 0, 0.8 * s), 0.9 * s, 1.6 * s, straw, seg=14, r2=0.75 * s)
    cyl('hy_cap', (0, 0, 2.0 * s), 0.95 * s, 0.8 * s, straw, seg=14, r2=0.05)

def scarecrow():
    """Kakashi: a post, a cross-arm with an old robe, a straw hat."""
    m = mats(); robe = ink('t_kakashi', (0.36, 0.42, 0.55), shade=0.3, wash=0.15); straw = ink('t_khat', (0.82, 0.72, 0.48), shade=0.35, grain='thatch')
    seg('kk_post', (0, 0, 0), (0, 0, 1.9), 0.04, m['wood'], segs=6); seg('kk_arm', (-0.8, 0, 1.45), (0.8, 0, 1.45), 0.035, m['wood'], segs=6)
    box('kk_robe', (0, 0, 1.15), (0.55, 0.18, 0.7), robe); sphere('kk_head', (0, 0, 1.72), 0.15, ink('t_khead', (0.90, 0.86, 0.76), shade=0.3))
    cyl('kk_hat', (0, 0, 1.86), 0.42, 0.16, straw, seg=14, r2=0.04)

PROPS = {'handcart': (handcart, dict(), 1.2, 3.0), 'water_tubs': (water_tubs, dict(), 1.0, 1.0), 'stall': (stall, dict(), 2.6, 1.8),
         'well': (well, dict(), 2.0, 1.8), 'fire_tower': (fire_tower, dict(), 2.6, 2.6), 'noticeboard': (noticeboard, dict(), 3.6, 1.2),
         'barrels': (barrels, dict(), 2.4, 1.0), 'hasa': (hasa, dict(), 9.0, 0.6), 'haystack': (haystack, dict(), 1.8, 1.8),
         'scarecrow': (scarecrow, dict(), 1.6, 0.4)}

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
    'mansion': (mansion, dict(seed=12), 22.0, 14.0),
}

_KIND = {'FLOAT': ('value', 1, 'f'), 'INT': ('value', 1, 'i'), 'BOOLEAN': ('value', 1, '?'), 'FLOAT_VECTOR': ('vector', 3, 'f'), 'FLOAT2': ('vector', 2, 'f'), 'FLOAT_COLOR': ('color', 4, 'f'), 'BYTE_COLOR': ('color', 4, 'f')}
_OWN = {'position', 'material_index'}
_OLD = []
def sweep():
    """Throws away the parts that were merged."""
    drop(_OLD); _OLD.clear()
def placed(o):
    """World matrix from the parents, without asking the whole scene to update."""
    return placed(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis if o.parent else o.matrix_basis.copy()
def merge(name, objs):
    """One mesh out of many of the same material (bpy.ops.object.join, but seconds instead of minutes in a full town)."""
    import numpy as np
    co, cv, tot, at, nv = [], [], [], {}, 0
    for o in objs:
        me = o.data; a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', a); M = np.array(placed(o)); co.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        c = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', c); t = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', t)
        cv.append(c + nv); tot.append(t); nv += len(me.vertices)
    cv, tot = np.concatenate(cv), np.concatenate(tot); new = bpy.data.meshes.new(name); new.vertices.add(nv); new.vertices.foreach_set('co', np.concatenate(co).astype('f').ravel()); new.loops.add(len(cv)); new.loops.foreach_set('vertex_index', cv)
    new.polygons.add(len(tot)); new.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype('i')); new.polygons.foreach_set('loop_total', tot); new.update(calc_edges=True)
    kinds = {(a.name, a.data_type, a.domain) for o in objs for a in o.data.attributes if a.name not in _OWN and a.name[0] != '.' and a.data_type in _KIND and a.domain != 'EDGE'}
    for nm, ty, dom in sorted(kinds):   # paintings' uv, tints, smooth faces
        key, w, dt = _KIND[ty]; out = []
        for o in objs:
            me = o.data; n = {'POINT': len(me.vertices), 'CORNER': len(me.loops), 'FACE': len(me.polygons)}[dom]; v = np.zeros(n * w, dt); a = me.attributes.get(nm)
            if a is not None and a.data_type == ty and a.domain == dom and n: a.data.foreach_get(key, v)
            out.append(v)
        a = new.attributes.get(nm) or (new.uv_layers.new(name=nm) and new.attributes[nm] if (ty, dom) == ('FLOAT2', 'CORNER') else new.attributes.new(nm, ty, dom)); a.data.foreach_set(key, np.concatenate(out))
    new.materials.append(objs[0].data.materials[0]); ob = bpy.data.objects.new(name, new); ob.pass_index = objs[0].pass_index
    _OLD.extend(objs)
    return ob
def by_material(objs, name, which):
    """Merge the meshes that which(o) picks, one per material; the rest stay as they are."""
    groups, keep, parents = {}, [], {o.parent for o in objs}
    for o in objs:
        ok = o.type == 'MESH' and len(o.data.materials) == 1 and o.data.materials[0] and not o.modifiers and not o.constraints and not o.animation_data and o not in parents and not o.data.shape_keys and which(o) and placed(o).determinant() > 0
        (groups.setdefault(o.data.materials[0].name, []) if ok else keep).append(o)
    for mn, g in groups.items(): keep += g if len(g) < 2 else [merge(('noline_' if g[0].name.startswith('noline') else '') + f'{name}_{mn}', g)]
    return keep
def to_collection(name, objs):
    objs = by_material(objs, name, lambda o: o.name.startswith('noline'))   # parts without a line of their own need not be separate
    col = bpy.data.collections.new(name)
    homes = [*COLL.values(), bpy.context.scene.collection]   # where inklib puts new parts (o.users_collection would search every collection for every part)
    for o in objs:
        for c in homes:
            try: c.objects.unlink(o)
            except RuntimeError: pass   # not in this one
        col.objects.link(o)
    if len(_OLD) > 1200: sweep()   # every new part costs more the more there are, so the leftovers go soon
    return col

def library():
    """Build every variant once; returns {name: collection}. The collections are kept under one hidden 'Library' collection."""
    lib = {}
    for name, (fn, kw, _, _) in VARIANTS.items():
        with Capture() as cp: fn(**kw)
        lib[name] = to_collection('lib_' + name, cp.objs)
    for name, (fn, kw, _, _) in PROPS.items():
        with Capture() as cp: fn(**kw)
        lib[name] = to_collection('lib_' + name, cp.objs)
    for i, (name, (kind, s)) in enumerate(trees.TREES.items()):
        with Capture() as cp: trees.build(kind, s, seed=8000 + i * 7)
        lib[name] = to_collection('lib_' + name, cp.objs)
    for a, b in trees.ALIAS.items(): lib[a] = lib[b]
    sweep(); return lib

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
