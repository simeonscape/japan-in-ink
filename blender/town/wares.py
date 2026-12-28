"""What the shops put out on the street and on their shelves: cloth, prints, umbrellas, pots, tools, sweets, bales, barrels.
Built from the prop library (blender/props), placed with districts.P(); every function draws round (x, y) with the street at -y."""
import math, os, random, sys
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'props'))
from inklib import ink, Capture
_L = {}
def lib():
    """The prop library, loaded the first time something is built (importing it earlier would draw materials too soon)."""
    if not _L: import library as L, library_v2 as L2, library_v3 as L3; _L.update(L=L, L2=L2, L3=L3)
    return _L['L'], _L['L2'], _L['L3']
def put(objs, x, y, z=0.0, rot=0.0, s=1.0, tilt=0.0):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(s, 4)
    for o in objs:
        if o.parent is None: o.matrix_basis = M @ o.matrix_basis
    return objs
def prop(name, x, y, z=0.0, rot=0.0, s=1.0):
    L = lib()[0]
    with Capture() as cp: L.PROPS[name][0]()
    return put(cp.objs, x, y, z, rot, s)
CLOTH = [(0.20, 0.30, 0.52), (0.74, 0.20, 0.18), (0.94, 0.89, 0.76), (0.36, 0.52, 0.38), (0.50, 0.28, 0.50), (0.88, 0.62, 0.22), (0.86, 0.50, 0.56)]
def cloth(i): i %= len(CLOTH); return ink(f't_silk{i}', CLOTH[i], shade=0.35, wash=0.2, hi=0.25)

def parasol(name, x, y, r=1.4, h=2.6, red=True):
    """Big paper parasol on a pole: forty ribs, a white ring."""
    L, L2, L3 = lib(); s = r / 0.52
    with Capture() as cp: L3.wagasa_at(name, (0, 0, 0), True, 'red' if red else 'indigo')
    put(cp.objs, x, y, h - 0.89 * s, 0.0, s); L.rod(f'{name}_pole', (x, y, 0), (x, y, h - 0.03 * s), 0.034, L.m('bamboo'), segs=14)
def umbrellas(x, y, w):
    """Paper umbrellas open on the ground to dry, and a tub of closed ones."""
    L, L2, L3 = lib()
    for i, (dx, dy, c, t, a) in enumerate(((0.55, 0.0, 'red', 1.12, -0.5), (1.75, 0.10, 'indigo', 1.02, 0.35), (1.18, -0.42, 'white', 1.18, 0.1))):
        with Capture() as cp: L3.wagasa_at(f'g_umb{i}', (0, 0, -0.80), True, c)
        put(cp.objs, x + dx, y + dy, 0.40, a, 1.1, t)
    with Capture() as cp: L.stave_bucket('g_umbtub', 0.22, 0.26, 0.42, L.m('wood'), hoops=(0.2, 0.8))
    put(cp.objs, x + 2.75, y + 0.2)
    for i, c in enumerate(('red', 'indigo', 'white', 'red', 'indigo')):
        with Capture() as cp: L3.wagasa_at(f'g_umbc{i}', (0, 0, 0), False, c)
        a = i * 1.26; put(cp.objs, x + 2.75 + 0.09 * math.cos(a), y + 0.2 + 0.09 * math.sin(a), 0.06, a + math.pi / 2, 1.0, -0.13)
def bales(x, y, wide=3):
    prop('rice_bales', x, y, 0, 0.0, 1.05)
    if wide > 2: prop('rice_bales', x + 1.45, y + 0.05, 0, 0.12, 0.9)
def barrels(x, y):
    """Sake casks in their straw jackets, three below and two above, labels to the street."""
    for i, (dx, z) in enumerate(((0, 0), (0.60, 0), (1.20, 0), (0.30, 0.60), (0.90, 0.60))): prop('sake_barrel', x + dx, y, z * 0.96, 0.0, 0.92)
def bolt(name, x, y, z, i, L_=0.36, r=0.055):
    """A roll of kimono cloth lying with its end to the street: a spiral of folds, a paper band."""
    L, L2, L3 = lib(); L.rod(name, (x, y - L_ / 2, z + r), (x, y + L_ / 2, z + r), r, cloth(i), segs=20); L.rod('noline_' + name + '_b', (x, y - 0.035, z + r), (x, y + 0.035, z + r), r + 0.002, L.m('paper'), segs=20)
    L.tube('noline_' + name + '_s', [(x + math.cos(t * 0.5) * r * (0.12 + 0.86 * t / 40), y - L_ / 2 - 0.001, z + r + math.sin(t * 0.5) * r * (0.12 + 0.86 * t / 40)) for t in range(41)], 0.0022, cloth(i + 2 if i % 7 == 0 else i + 3), seg=4)
def folded(name, x, y, z, i, w=0.40, d=0.32, n=3):
    """Folded cloth in a pile, soft edges, each a little askew."""
    L = lib()[0]; r = random.Random(i * 7 + n)
    for k in range(n): L.bx(f'{name}_{k}', (x + r.uniform(-.012, .012), y + r.uniform(-.012, .012), z + 0.024 + k * 0.046), (w, d, 0.044), cloth(i + k), rot=(0, 0, r.uniform(-.05, .05)), bevel=0.018)
def drapery(x, y, w):
    """The draper's step: rolls in a pyramid, folded silks, one length thrown open over the edge."""
    L, L2, L3 = lib(); W = w * 0.62
    L.bx('g_dais', (x, y, 0.20), (W, 0.84, 0.40), L.m('wood')); L.bx('g_daistop', (x, y, 0.415), (W + 0.06, 0.90, 0.035), L.m('wood_light')); L.bx('g_daisfelt', (x, y, 0.437), (W - 0.06, 0.80, 0.012), L.m('red'))
    x0 = x - W / 2 + 0.25; k = 0
    for row in range(3):
        for i in range(6 - row): bolt(f'g_roll{k}', x0 + 0.06 + i * 0.115 + row * 0.0575, y - 0.16, 0.445 + row * 0.098, k * 3 + row); k += 1
    n = max(2, int((W - 1.5) / 0.52))
    for i in range(n): folded(f'g_fold{i}', x0 + 1.05 + i * 0.50, y + 0.20, 0.445, i + 1, n=4 + i % 3); folded(f'g_foldb{i}', x0 + 1.05 + i * 0.50, y - 0.20, 0.445, i + 4, n=2 + i % 2)
    a, b = x + W / 2 - 0.62, x + W / 2 - 0.14   # one length of hemp-leaf cloth poured over the front edge
    f = lambda u, v: (a + (b - a) * u, y + 0.30 - 0.80 * min(1, v / 0.55), 0.452 + 0.012 * math.sin(v * 22) * (v < 0.55)) if v < 0.55 else (a + (b - a) * u + 0.01 * math.sin(v * 9), y - 0.505 - 0.02 * math.sin(u * 14) * (v - 0.55), 0.452 - (v - 0.55) / 0.45 * 0.40)
    L3.sheet('g_length', f, 16, 40, 'asanoha', (0, 0, 0.7, 2.2))
def kimono_stand(x, y, z, pic='asanoha', i=1):
    """A kimono spread on its lacquered stand (iko), sleeves on the bar."""
    L, L2, L3 = lib(); top = z + 1.52; mt = None if pic else cloth(i)
    for s in (-1, 1): L.rod(f'g_iko{s}', (x + s * 0.80, y, z), (x + s * 0.80, y, top + 0.10), 0.018, L.m('lacquer'), segs=10); L.bx(f'g_ikof{s}', (x + s * 0.80, y, z + 0.02), (0.06, 0.40, 0.04), L.m('lacquer'))
    L.rod('g_ikob', (x - 0.90, y, top), (x + 0.90, y, top), 0.018, L.m('lacquer'), segs=10)
    with Capture() as cp:
        for s in (-1, 1): L3.cloth_on(f'g_ks{s}', s * 0.50 - 0.20, s * 0.50 + 0.20, -0.72, 0.022, mt, -0.012, 2, 0.02, pic, (0, 0, 0.6, 0.9), s)
        L3.cloth_on('g_kb', -0.36, 0.36, -1.36, 0.024, mt, -0.026, 3, 0.03, pic, (0, 0, 1.05, 1.9), 1)
        L.poly('g_kc', [(-.11, -.046, .024), (0, -.052, -.30), (.11, -.046, .024), (.075, -.050, .024), (0, -.056, -.22), (-.075, -.050, .024)], [(0, 1, 4, 5), (1, 2, 3, 4)], L.m('white')); L.bx('g_kh', (0, -.045, -1.33), (0.70, 0.02, 0.05), L.m('red'))
    put(cp.objs, x, y, top)
PRINTS = ('fan', 'byobu', 'scroll', 'banner', 'asanoha', 'byobu')
def prints(x, y):
    """Woodblock prints clipped to a slanting rack, and more in piles below."""
    L, L2, L3 = lib()
    for s in (-1, 1): L.bx(f'g_fr{s}', (x + s * 0.92, y, 0.95), (0.05, 0.05, 1.90), L.m('wood_dark')); L.bx(f'g_ff{s}', (x + s * 0.92, y, 0.03), (0.07, 0.55, 0.06), L.m('wood_dark'))
    for j, z in enumerate((1.86, 1.16)):
        L.rod(f'g_fb{j}', (x - 0.95, y, z), (x + 0.95, y, z), 0.014, L.m('bamboo'), segs=10)
        for i in range(4):
            u = (i * 0.17 + j * 0.3) % 0.6; px = x - 0.66 + i * 0.44; pic = PRINTS[(i + j * 3) % 6]; L3.pic_quad(f'g_pp{j}{i}', (px, y - 0.020, z - 0.30), 0.35, 0.52, pic, uv=(u, 0.0 if pic != 'byobu' else 0.05, u + 0.36, 1.0)); L.poly(f'g_pw{j}{i}', [(px + a * 0.19, y - 0.014, z - 0.30 + b * 0.28) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], L.m('paper'))
            for s in (-1, 1): L.bx(f'g_pc{j}{i}{s}', (px + s * 0.12, y - 0.028, z - 0.015), (0.014, 0.014, 0.05), L.m('bamboo'))
    L.bx('g_pt', (x, y - 0.42, 0.34), (1.7, 0.50, 0.03), L.m('wood_light')); [L.bx(f'g_ptl{a}{b}', (x + a * 0.78, y - 0.42 + b * 0.2, 0.165), (0.05, 0.05, 0.33), L.m('wood')) for a in (-1, 1) for b in (-1, 1)]
    for i in range(5):
        for k in range(3 + i % 3): L.bx(f'g_bk{i}{k}', (x - 0.66 + i * 0.33 + 0.006 * (k % 2), y - 0.42, 0.366 + k * 0.022), (0.21, 0.29, 0.020), L.m(('indigo', 'red', 'paper', 'green_cloth', 'purple')[(i + k) % 5]), bevel=0.002)
def trays(x, y, w):
    """Low table of sweets: skewers of dango, stacked buns, lacquer trays."""
    L, L2, L3 = lib(); W = w * 0.52; L.bx('g_table', (x, y, 0.55), (W, 0.80, 0.035), L.m('wood_light')); [L.bx(f'g_tl{a}{b}', (x + a * (W / 2 - 0.08), y + b * 0.32, 0.27), (0.06, 0.06, 0.54), L.m('wood')) for a in (-1, 1) for b in (-1, 1)]; L.bx('g_tr', (x, y - 0.36, 0.49), (W - 0.1, 0.03, 0.09), L.m('wood'))
    n = int(W / 0.52); col = [('p3_bunw', (.97, .94, .88)), ('p3_bunp', (.97, .74, .76)), ('p3_bung', (.66, .76, .46)), ('p3_bunb', (.62, .40, .24))]
    for i in range(n):
        cx = x - W / 2 + 0.30 + i * (W - 0.6) / max(1, n - 1); L.lathe(f'g_tray{i}', [(0, 0), (.18, 0), (.20, .024), (.188, .024), (.176, .008), (0, .008)], L.m('lacquer_red' if i % 2 else 'lacquer'), loc=(cx, y - 0.02, 0.568), seg=36)
        c = col[(i * 3 + 1) % 4]; mt = ink(c[0], c[1], shade=.4, hi=.5, tight=.94)
        for k, (q, zz) in enumerate([(q, 0) for q in range(7)] + [(q, 1) for q in range(3)]): a = q * 1.047 if zz == 0 else q * 2.094 + .5; R = (0 if q == 6 else .105) if zz == 0 else .058; L.sphere(f'g_bun{i}{k}', (cx + math.cos(a) * R, y - 0.02 + math.sin(a) * R, .600 + zz * .062), .050, mt, scale=(1, 1, .76), sub=2)
    prop('dango', x - W / 2 + 0.55, y - 0.26, 0.568, 0.2, 0.9); prop('teapot', x + W / 2 - 0.35, y + 0.26, 0.568, 0.0, 0.9)
def tools(x, y, geta=False):
    """Two shelves: sandals and clogs in rows, or pots, kettles, hoes and saws."""
    L, L2, L3 = lib()
    for s in (-1, 1): L.bx(f'g_rk{s}', (x + s * 0.86, y, 0.62), (0.05, 0.42, 1.24), L.m('wood_dark'))
    for j, z in enumerate((0.22, 0.66, 1.10)): L.bx(f'g_rs{j}', (x, y, z), (1.70, 0.42, 0.028), L.m('wood'), rot=(0.12, 0, 0))
    if geta:
        for j, z in enumerate((0.22, 0.66, 1.10)):
            for i in range(6):
                for q in (-1, 1): gx = x - 0.70 + i * 0.28 + q * 0.048; mt = L.m(('cypress', 'lacquer', 'wood_light')[(i + j) % 3]); L.bx(f'g_ge{j}{i}{q}', (gx, y - 0.02, z + 0.072), (0.080, 0.215, 0.018), mt, rot=(0.12, 0, 0), bevel=0.008); [L.bx(f'g_gt{j}{i}{q}{t}', (gx, y - 0.02 + t * 0.055, z + 0.042 + t * 0.006), (0.078, 0.016, 0.045), mt) for t in (-1, 1)]; L.tube(f'noline_g_gs{j}{i}{q}', [(gx - 0.034, y + 0.035, z + 0.088), (gx - 0.012, y - 0.045, z + 0.106), (gx, y - 0.075, z + 0.075), (gx + 0.012, y - 0.045, z + 0.106), (gx + 0.034, y + 0.035, z + 0.088)], 0.0055, L.m(('red', 'indigo', 'purple')[(i + j) % 3]), seg=6)
    else:
        for i in range(5): L.lathe(f'g_kt{i}', [(0, 0), (.055, .004), (.082, .04), (.078, .085), (.045, .108), (.040, .116), (.008, .122), (.010, .136), (0, .14)], L.m('iron'), loc=(x - 0.66 + i * 0.33, y - 0.02, 1.125), seg=26); L.tube(f'g_kh{i}', [(x - 0.66 + i * 0.33 + math.cos(a) * 0.07, y - 0.02, 1.215 + math.sin(a) * 0.085) for a in [math.pi * k / 10 for k in range(11)]], .005, L.m('iron'), seg=6)
        for i in range(4): L.lathe(f'g_pn{i}', [(0, 0), (.09, .002), (.125, .035), (.135, .075), (.128, .075), (.115, .038), (0, .010)], L.m('iron'), loc=(x - 0.60 + i * 0.40, y - 0.02, 0.685), seg=30)
        for i in range(7): L.bx(f'g_kn{i}', (x - 0.69 + i * 0.23, y - 0.05, 0.255), (0.045, 0.20, 0.006), L.m('steel'), rot=(0.12, 0, 0)); L.rod(f'g_kq{i}', (x - 0.69 + i * 0.23, y + 0.05, 0.268), (x - 0.69 + i * 0.23, y + 0.17, 0.285), 0.013, L.m('wood_light'), segs=8)
        prop('carpenter_box', x + 1.45, y, 0.0, 0.2, 1.0)
def crocks(x, y, rows=2):
    """Pottery: big glazed jars behind, tea bowls and sake flasks in front on a straw mat."""
    L, L2, L3 = lib(); G = ('glaze_brown', 'celadon', 'glaze_blue', 'glaze_white')
    for i in range(4): s = (1.0, .82, .92, .72)[i]; L.lathe(f'g_pot{i}', [(0, 0), (.13 * s, 0), (.21 * s, .14 * s), (.235 * s, .30 * s), (.19 * s, .46 * s), (.12 * s, .52 * s), (.135 * s, .56 * s), (.115 * s, .56 * s), (.10 * s, .50 * s), (0, .3 * s)], L.m(G[i]), loc=(x + i * 0.52, y + 0.18, 0), seg=36); L.lathe(f'noline_g_drip{i}', [(.2362 * s, .30 * s), (.2125 * s, .40 * s), (.191 * s, .462 * s)], L.m(G[(i + 1) % 4]), loc=(x + i * 0.52, y + 0.18, 0), seg=36)
    if rows > 1:
        L.bx('g_mat', (x + 0.78, y - 0.36, 0.012), (2.0, 0.56, 0.02), L.m('tatami'))
        for i in range(6): [L.lathe(f'g_bw{i}{k}', [(0, .008), (.030, .008), (.031, 0), (.036, 0), (.038, .010), (.062, .030), (.072, .060), (.068, .060), (.056, .030), (0, .020)], L.m(G[(i + 1) % 4]), loc=(x - 0.02 + i * 0.30, y - 0.46, 0.022 + k * 0.019), seg=28) for k in range(1 + i % 4)]
        for i in range(5): L.lathe(f'g_fl{i}', [(0, 0), (.040, 0), (.052, .05), (.044, .11), (.018, .145), (.017, .165), (.028, .185), (.020, .185), (0, .15)], L.m(G[(i + 3) % 4]), loc=(x + 0.10 + i * 0.30, y - 0.22, 0.022), seg=26)
def jars(x, y):
    """Tea and medicine jars with paper covers tied down, and a chest."""
    L, L2, L3 = lib()
    for i in range(4): z = 0.0; c = (x + i * 0.50, y + 0.10, 0); L.lathe(f'g_jar{i}', [(0, 0), (.12, 0), (.19, .10), (.215, .26), (.18, .42), (.12, .47), (.12, .50), (0, .50)], L.m(('glaze_brown', 'celadon', 'glaze_brown', 'glaze_white')[i]), loc=c, seg=34); L.lathe(f'g_jc{i}', [(0, .515), (.10, .512), (.128, .495), (.150, .445), (.140, .447), (0, .47)], L.m('paper'), loc=c, seg=34); L.ring(f'g_jr{i}', .127, .008, L.m('red'), loc=(c[0], c[1], .482), seg=30, seg2=6)
    prop('balance_scale', x + 2.0, y + 0.05, 0.0, 0.0, 1.0)
def charcoal(x, y):
    """Charcoal in straw bags, twigs tied over the ends, and an open basket of sticks."""
    L, L2, L3 = lib(); r = random.Random(4)
    for i, (dx, z) in enumerate(((0, 0), (.52, 0), (1.04, 0), (.26, .44), (.78, .44))):
        L.lathe(f'g_sumi{i}', [(0, -.36), (.17, -.355), (.215, -.30), (.23, 0), (.215, .30), (.17, .355), (0, .36)], L.m('straw'), loc=(x + dx, y, z + .23), rot=(math.pi / 2, 0, 0), seg=26); [L.ring(f'g_sumr{i}{k}', .2315, .010, L.m('rope'), loc=(x + dx, y + k * .17, z + .23), rot=(math.pi / 2, 0, 0), seg=30, seg2=6) for k in (-1, 0, 1)]
        for k in range(16): a = r.uniform(0, 6.28); q = r.uniform(.02, .14); L.rod(f'noline_g_tw{i}{k}', (x + dx + math.cos(a) * q, y - .355, z + .23 + math.sin(a) * q), (x + dx + math.cos(a) * q * 1.5, y - .355 - r.uniform(.02, .06), z + .23 + math.sin(a) * q * 1.5), .006, L.m('wood_dark'), segs=5)
    with Capture() as cp: L3.woven('g_sbk', [(.15, 0), (.19, .05), (.21, .26)], 26, wall=[(0, .01), (.145, .01), (.185, .05), (.203, .25)])
    put(cp.objs, x + 1.75, y); [L.rod(f'g_st{k}', (x + 1.75 + math.cos(k * 1.1) * .10 * (k % 3) / 2, y + math.sin(k * 1.1) * .10 * (k % 3) / 2, .06), (x + 1.75 + math.cos(k * 1.1) * .16 * (k % 3) / 2, y + math.sin(k * 1.1) * .16 * (k % 3) / 2, .42 + .02 * (k % 4)), .020, L.m('iron'), segs=8) for k in range(11)]
def tofu(x, y):
    """Tofu tubs: white blocks lying in cold water, a ladle, a tray of cut blocks."""
    L, L2, L3 = lib(); wt = ink('p3_tofu', (.985, .97, .92), shade=.3)
    for i in range(2):
        with Capture() as cp: L.stave_bucket(f'g_tub{i}', .40, .42, .46, L.m('cypress'), hoops=(.15, .82), seg=30)
        put(cp.objs, x + i * 0.98, y); L.lathe(f'g_tw{i}', [(0, .38), (.385, .38)], L.m('water'), loc=(x + i * 0.98, y, 0), seg=36); [L.bx(f'g_tf{i}{k}', (x + i * 0.98 + (k % 2 - .5) * .26, y + (k // 2 - .5) * .24, .375), (.20, .15, .07), wt, rot=(0, 0, .1 * k), bevel=.008) for k in range(4)]
    L.bx('g_tb', (x + 1.95, y, .42), (.72, .46, .03), L.m('wood_light')); [L.bx(f'g_tbl{a}{b}', (x + 1.95 + a * .30, y + b * .18, .205), (.05, .05, .41), L.m('wood')) for a in (-1, 1) for b in (-1, 1)]; [L.bx(f'g_tc{k}', (x + 1.75 + (k % 3) * .20, y - .10 + (k // 3) * .20, .475), (.16, .13, .08), wt, bevel=.008) for k in range(6)]
def cedar_ball(x, y, z, R=0.42):
    """Sugidama: a ball of clipped cedar sprigs over a sake brewer's door."""
    L, L2, L3 = lib(); L.rod('g_sgr', (x, y, z + R * .9), (x, y, z + R + .45), .012, L.m('rope'), segs=8); L.sphere('g_sg', (x, y, z), R * .93, L2.green('dark'), sub=3); r = random.Random(3); P = []
    for k in range(900): c = 1 - 2 * (k + .5) / 900; a = k * 2.39996; q = math.sqrt(1 - c * c); n = Vector((q * math.cos(a), q * math.sin(a), c)); P.append((Vector((x, y, z)) + n * R * r.uniform(.94, 1.03), (n + Vector((r.gauss(0, .35), r.gauss(0, .35), r.gauss(0, .35)))).normalized()))
    L2.dabs('noline_g_sgl', P[::2], L2.green('mid'), 'leaf', .075, .022, 1); L2.dabs('noline_g_sgm', P[1::2], L2.green('dark'), 'leaf', .070, .020, 2)
def pot(name, x, y, z, i):
    """One jar, bottle or bowl for a shelf."""
    L = lib()[0]; g = ('glaze_brown', 'celadon', 'glaze_blue', 'glaze_white')
    prof = ([(0, 0), (.055, 0), (.095, .07), (.10, .14), (.07, .21), (.045, .235), (.052, .255), (0, .25)], [(0, 0), (.05, 0), (.062, .06), (.055, .15), (.024, .20), (.022, .25), (.034, .275), (0, .265)], [(0, 0), (.045, 0), (.05, .015), (.10, .07), (.112, .12), (0, .10)], [(0, 0), (.075, 0), (.088, .03), (.088, .19), (.078, .21), (.080, .235), (.012, .25), (.010, .27), (0, .27)])[i % 4]
    L.lathe(name, prof, L.m(g[(i * 5 + 1) % 4]), loc=(x, y, z), seg=22)
