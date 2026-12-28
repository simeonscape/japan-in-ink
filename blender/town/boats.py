"""The boats of river and harbour, plank by plank: cargo boats, ferries, small river boats and the big coastal ship.
All point their bow to +x and float with the bottom at z = 0; decks lie where waterfront.py stands the boatmen."""
import math, random
from inklib import ink, C, box, cyl, poly, seg, Capture
import wares

def M():
    return dict(hull=ink('t_hull', (0.63, 0.47, 0.32), shade=0.3, grain='wood'), trim=ink('t_hull2', (0.30, 0.23, 0.20), shade=0.25, grain='wood'), deck=ink('t_deck', (0.76, 0.61, 0.43), shade=0.25, grain='wood'),
                seam=ink('t_hullseam', (0.33, 0.24, 0.19), shade=0.1), copper=ink('t_copper', (0.30, 0.47, 0.42), shade=0.3), black=ink('t_stemcap', (0.14, 0.13, 0.15), shade=0.2, hi=0.3),
                sail=ink('t_sail', (0.94, 0.91, 0.84), shade=0.25, wash=0.12), sailseam=ink('t_seam', (0.62, 0.57, 0.50), shade=0.1), mat=ink('t_rushmat', (0.74, 0.63, 0.41), shade=0.35, grain='thatch'),
                straw=ink('t_bale', (0.85, 0.72, 0.44), shade=0.35, grain='thatch'), rope=ink('t_boatrope', (0.55, 0.43, 0.27), shade=0.3), bamboo=ink('t_boatpole', (0.72, 0.65, 0.38), shade=0.3))

def shell(name, L, W, H, bow=0.6, stern=0.12, deck=None, beams=4, z=0.0, n=20):
    """A Japanese plank hull (wasen): flat bottom, two strakes a side, raking stem with a cap, square stern, beams through the sides."""
    m = M(); xs = [-L / 2 + L * i / n for i in range(n + 1)]
    def sec(x, t=0.0):   # half section at x: bottom edge, chine, gunwale; t: planks' thickness, for the inner side
        u = 2 * x / L; f = max(0.0, u); k = (1 - f ** 3.0) ** 0.75 if f < 1 else 0.0; hw = W / 2 * (k * (1 - 0.20 * max(0.0, -u) ** 2) * 0.96 + 0.04)
        zt = H + bow * f ** 2.8 + stern * max(0.0, -u) ** 2.5; zb = bow * 0.92 * f ** 4.5 + stern * 0.3 * max(0.0, -u) ** 3
        return [(max(.02, hw * 0.60 - t), zb + t), (max(.02, hw * 0.86 - t), zb + (zt - zb) * 0.46), (max(.02, hw - t), zt)]
    def skin(nm, t, mt, flip):
        vs, fs = [], []
        for x in xs: s = sec(x, t); vs += [(x, -y, z + h) for y, h in reversed(s)] + [(x, y, z + h) for y, h in s]
        for i in range(n):
            for j in range(5): q = (6 * i + j, 6 * i + 6 + j, 6 * i + 7 + j, 6 * i + 1 + j); fs.append(q[::-1] if flip else q)
        return poly(nm, vs, fs, mt)
    skin(f'{name}_out', 0.0, m['hull'], False); skin(f'{name}_in', 0.05, m['hull'], True)
    for s in (-1, 1):
        vs, fs = [], []   # the gunwale: a dark rail standing a little proud
        for i, x in enumerate(xs):
            (_, _), (_, _), (y, h) = sec(x); vs += [(x, s * (y + .035), z + h - .07), (x, s * (y + .035), z + h + .035), (x, s * max(0.0, y - .075), z + h + .035), (x, s * max(0.0, y - .075), z + h - .07)]
            if i: a, b = 4 * i - 4, 4 * i; fs += [(a + q, b + q, b + (q + 1) % 4, a + (q + 1) % 4) for q in range(4)]
        poly(f'{name}_rail{s}', vs, fs, m['trim'])
        for k, off in ((1, 0.006),):
            for i in range(n): a, b = sec(xs[i])[k], sec(xs[i + 1])[k]; seg(f'noline_{name}_sm{s}{k}{i}', (xs[i], s * (a[0] + off), z + a[1]), (xs[i + 1], s * (b[0] + off), z + b[1]), 0.012, m['seam'], segs=4)
    a = sec(-L / 2); poly(f'{name}_transom', [(-L / 2 + .02, -a[2][0], z + a[2][1]), (-L / 2 + .02, a[2][0], z + a[2][1]), (-L / 2 + .02, a[1][0], z + a[1][1]), (-L / 2 + .02, a[0][0], z + a[0][1]), (-L / 2 + .02, -a[0][0], z + a[0][1]), (-L / 2 + .02, -a[1][0], z + a[1][1])], [(0, 1, 2, 3, 4, 5)], m['trim'])
    b = sec(L / 2); k = 0.05 + W * 0.018; seg(f'{name}_stem', (L / 2 - L * .05, 0, z + b[0][1] - bow * .34), (L / 2 + bow * .22, 0, z + b[2][1] + bow * .22), k, m['trim'], segs=8); seg(f'{name}_stemcap', (L / 2 + bow * .13, 0, z + b[2][1] + bow * .13), (L / 2 + bow * .26, 0, z + b[2][1] + bow * .27), k * 1.25, m['copper'], segs=8)
    if deck:
        vs, fs = [], []; D = [x for x in xs if -L * .47 <= x <= L * .36]
        for i, x in enumerate(D):
            s = sec(x, .05); t = min(1, max(0, (deck - s[0][1]) / max(.01, s[2][1] - s[0][1]))); y = s[0][0] + (s[2][0] - s[0][0]) * t; vs += [(x, -y, z + deck), (x, y, z + deck)]
            if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1)); seg(f'noline_{name}_dk{i}', (x, -y, z + deck + .004), (x, y, z + deck + .004), .010, m['seam'], segs=3)
        poly(f'{name}_deck', vs, fs, m['deck'])
    for i in range(beams):   # beams (funabari) that pass through the sides
        x = -L * .40 + i * L * .70 / max(1, beams - 1); y, h = sec(x)[2]; box(f'{name}_beam{i}', (x, 0, z + h - .05), (.13, 2 * y + .22, .10), m['trim'])
    return sec

def bale(name, x, z, L=1.9, r=0.33, y=0.0):
    """A straw rice bale across the boat: three ropes, twisted ends."""
    m = M(); La = wares.lib()[0]
    La.lathe(name, [(0, -L / 2 + .02), (r * .55, -L / 2), (r * .90, -L / 2 + .06), (r, -L * .30), (r * .97, 0), (r, L * .30), (r * .90, L / 2 - .06), (r * .55, L / 2), (0, L / 2 - .02)], m['straw'], loc=(x, y, z), rot=(math.pi / 2, 0, 0), seg=16)
    for k in (-1, 0, 1): La.ring(f'noline_{name}_r{k}', r + .004, .018, m['rope'], loc=(x, y + k * L * .27, z), rot=(math.pi / 2, 0, 0), seg=18, seg2=5)

def cargo_boat(seed=0):
    """Long river cargo boat (takasebune) piled with straw rice bales, or casks of sake and soy."""
    m = M(); r = random.Random(seed); shell('cb', 11.0, 2.4, 0.78, bow=1.0, stern=0.25, deck=0.56, beams=5)
    if seed % 3 != 2:
        k = 0
        for j, n in enumerate((6, 5, 4, 2) if seed % 2 == 0 else (6, 5, 3)):
            for i in range(n): bale(f'cb_bale{k}', (i - (n - 1) / 2) * 0.68 - 0.5 + r.uniform(-.015, .015), 0.96 + j * 0.56, y=r.uniform(-.05, .05)); k += 1
        for x in (-1.9, 0.9): seg(f'cb_lash{x}', (x, -1.12, .85), (x + .25, -.93, 1.5), .018, m['rope'], segs=6); seg(f'cb_lashb{x}', (x, 1.12, .85), (x + .25, .93, 1.5), .018, m['rope'], segs=6)
    else:
        for i in range(5):
            for j in (-1, 1): wares.prop('sake_barrel', -2.6 + i * 0.72, j * 0.42, 0.63, r.uniform(-.2, .2), 1.05)
        for i in range(4): wares.prop('sake_barrel', -2.24 + i * 0.72, r.uniform(-.08, .08), 1.32, r.uniform(-.2, .2), 1.05)
    seg('cb_pole', (-4.4, 0.98, 0.95), (3.6, 1.02, 1.0), 0.03, m['bamboo'], segs=8)
    La = wares.lib()[0]; [La.ring(f'cb_coil{k}', .20 - k * .03, .028, m['rope'], loc=(3.0, -.1, .66 + k * .045), seg=22, seg2=6) for k in range(4)]

def bale_stack(seed=0):
    """Rice bales waiting on the quay, piled in a pyramid with a few planks underneath."""
    m = M(); r = random.Random(seed + 40); n = 4 + seed % 2; k = 0
    for y in (-.4, .4): box(f'bs_plank{y}', (0, y, .04), (n * .62 + .3, .16, .08), m['deck'])
    for j in range(n - 1 - seed % 2):
        for i in range(n - j): bale(f'bs_bale{k}', (i - (n - j - 1) / 2) * .62 + r.uniform(-.015, .015), .37 + j * .51, L=1.5, r=.30, y=r.uniform(-.05, .05)); k += 1

def ferry(seed=0):
    """Open passenger ferry (watashi-bune): long, low and broad, thwarts across; passengers are added as people."""
    shell('fy', 9.0, 2.1, 0.74, bow=0.7, stern=0.2, deck=0.52, beams=5); m = M()
    for i in range(4): box(f'fy_thwart{i}', (-2.6 + i * 1.6, 0, 0.66), (0.24, 1.90, 0.05), m['deck'])
    seg('fy_oar', (-4.9, .5, 1.05), (-2.0, .25, .72), .035, m['bamboo'], segs=8)

def small_boat(seed=0):
    """Small river boat (choki-bune): slim, a pole lying ready, on some an arched mat roof, on others a few bales."""
    m = M(); shell('bt', 7.0, 1.55, 0.70, bow=0.75, stern=0.15, deck=0.54, beams=4); seg('bt_pole', (-2.9, .62, .84), (2.8, .60, .88), .028, m['bamboo'], segs=8)
    if seed % 2:   # rush mats bent over hoops
        N = 12; X = (-1.9, .7); P = [(math.cos(math.pi * i / N) * .72, .70 + math.sin(math.pi * i / N) * 1.0) for i in range(N + 1)]
        for t, nm in ((0, 'out'), (-.035, 'in')): poly(f'bt_mat_{nm}', [(x, y * (1 + t), .70 + (z - .70) * (1 + t)) for x in X for y, z in P], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], m['mat'], smooth=True)
        for k in range(5):
            x = X[0] + k * (X[1] - X[0]) / 4
            for i in range(N): seg(f'bt_hoop{k}_{i}', (x, P[i][0] * 1.015, P[i][1] + .008), (x, P[i + 1][0] * 1.015, P[i + 1][1] + .008), .020, m['bamboo'], segs=6)
    else:
        for i, x in enumerate((-1.3, -.62, .06)): bale(f'bt_bale{i}', x, .85, L=1.1, r=.31)
        bale('bt_bale3', -.96, 1.37, L=1.1, r=.31); bale('bt_bale4', -.28, 1.37, L=1.1, r=.31)

def bezaisen(seed=0):
    """Coastal cargo ship (bezaisen): deep hull, high stern, latticed bulwarks, one mast with a huge sail of cloth strips."""
    m = M(); L, W = 24.0, 6.5; sec = shell('bz', L, W, 3.9, bow=3.0, stern=1.7, deck=3.6, beams=6, z=-1.4)
    for s in (-1, 1):   # latticed bulwarks amidships
        for i in range(27):
            x = -7.8 + i * .5; y, h = sec(x)[2]; box(f'bz_post{s}{i}', (x, s * y, h - 1.4 + .55), (.09, .09, 1.1), m['deck'])
        for q in (.35, .72, 1.1):
            for i in range(0, 26, 2): a, b = sec(-7.8 + i * .5)[2], sec(-6.8 + i * .5)[2]; seg(f'bz_bar{s}{q}{i}', (-7.8 + i * .5, s * a[0], a[1] - 1.4 + q), (-6.8 + i * .5, s * b[0], b[1] - 1.4 + q), .05, m['deck'], segs=6)
    box('bz_house', (-8.6, 0, 3.6), (4.2, 4.5, 2.2), m['deck']); box('bz_roof', (-8.6, 0, 4.78), (4.9, 5.1, .16), m['trim'])
    for i in range(5): box(f'bz_win{i}', (-8.6, -1.8 + i * .9, 3.8), (4.24, .5, .8), ink('t_shoji', (0.95, 0.91, 0.82), shade=0.1))
    for i in range(4): box(f'bz_side{i}', (-10.1 + i * 1.0, 0, 3.8), (.6, 4.54, .8), ink('t_shoji', (0.95, 0.91, 0.82), shade=0.1))
    poly('bz_rudder', [(-12.0, 0, 3.6), (-12.7, 0, 3.4), (-14.3, 0, -1.1), (-12.4, 0, -1.1)], [(0, 1, 2, 3), (3, 2, 1, 0)], m['trim']); seg('bz_rpost', (-11.6, 0, 4.6), (-12.7, 0, -1.2), .20, m['trim'], segs=10); seg('bz_tiller', (-11.7, 0, 4.4), (-9.0, 0, 5.2), .09, m['trim'], segs=8)
    for k in range(9): a = k * .7; seg(f'noline_bz_tassel{k}', (12.55, .04 * math.cos(a), 5.1), (12.7 + .10 * math.sin(a), .22 * math.cos(a), 3.4), .06, m['black'], segs=5)   # black tassel on the stem
    n = 0
    for j, c in enumerate((7, 6, 4)):
        for i in range(c): bale(f'bz_bale{n}', (i - (c - 1) / 2) * .78 + 4.4, 2.6 + j * .64, L=3.4, r=.38); n += 1
    H = 19.0; seg('bz_mast', (1.0, 0, 2.0), (1.0, 0, 2.5 + H), .30, m['trim'], segs=12, r2=.19)
    if seed % 3 == 2:   # at anchor: sail lowered and rolled on its yard
        cyl('bz_furled', (1.45, 0, 5.4), .48, 13.0, m['sail'], rot=(math.pi / 2, 0, 0), seg=16); [cyl(f'bz_tie{k}', (1.45, -5.6 + k * 1.6, 5.4), .50, .10, m['rope'], rot=(math.pi / 2, 0, 0), seg=16) for k in range(8)]
    else:
        sw, sh, top = 13.0, 14.0, 2.5 + H - 1.0; nx, nz = 24, 14; f = lambda u, v, d=0.0: (1.4 + d + 1.5 * math.sin(math.pi * u) ** .8 * math.sin(math.pi * (.12 + .80 * v)) + .10 * math.sin(u * 40) * v, (u - .5) * sw * (1 - .05 * math.sin(math.pi * v)), top - v * sh + .35 * math.sin(math.pi * u) * v)
        cyl('bz_yard', (1.35, 0, top + .15), .18, sw + 1.2, m['trim'], rot=(math.pi / 2, 0, 0), seg=10)
        poly('bz_sail', [f(i / nx, j / nz) for j in range(nz + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], m['sail'], smooth=True)
        for i in range(1, 12):   # laced seams between the strips of cloth, on both faces
            for d in (-.03, .03):
                for j in range(nz): seg(f'noline_bz_seam{i}_{j}_{d}', f(i / 12, j / nz, d), f(i / 12, (j + 1) / nz, d), .03, m['sailseam'], segs=3)
        for s in (-1, 1):
            for v in (1.0, .7): seg(f'bz_sheet{s}{v}', f((s + 1) / 2, v), (-7.5, s * 2.6, 3.7), .03, m['rope'], segs=5)
    seg('bz_stay', (1.0, 0, 2.4 + H), (12.6, 0, 5.4), .05, m['rope'], segs=6); [seg(f'bz_back{s}', (1.0, 0, 2.2 + H), (-10.5, s * 1.9, 4.8), .04, m['rope'], segs=5) for s in (-1, 1)]
