# Set 8: war camp on a grass plain (blueprint: Higgsfield "battlefield" plate): a jinmaku curtain enclosure with crests,
# nobori banners, a commander's table and stools, war drum, spear racks, armour chest, iron fire baskets, smoke columns,
# an abatis of sharpened stakes, rough plank huts, a lone pine on the hill.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(21)
FOG[:] = [14, 170, 0.86]

def maku(name, a, b, z0, h, cols, crest_col, crest_side):
    """Hanging camp curtain from 2D point a to b: horizontal bands (cols bottom->top) with soft vertical folds and a crest
    on the middle band every ~3 m.  crest_side: +1/-1 which side of the a->b line the crest faces."""
    ax, ay = a; bx, by = b; L_ = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L_, (by - ay) / L_; nx, ny = -uy, ux
    n = max(8, int(L_ * 6)); hs = [0.24, 0.16, 0.44, 0.16, 0.24]; hs = [x * h / sum(hs) for x in hs]
    z = z0
    for k, (hh, col) in enumerate(zip(hs, cols)):
        vs, fs = [], []
        for i in range(n + 1):
            t = i / n; fold = 0.05 * math.sin(t * L_ * 5.3) + 0.02 * math.sin(t * L_ * 13.1)
            sag = 0.06 * math.sin(math.pi * ((t * L_) % 3.0) / 3.0)  # cloth sags between poles
            x, y = ax + ux * t * L_ + nx * fold, ay + uy * t * L_ + ny * fold
            vs += [(x, y, z - sag * (k == 4) * 0), (x, y, z + hh - sag * (k == 4))]
            if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
        poly(f'{name}_band{k}', vs, fs, col)
        z += hh
    zc = z0 + hs[0] + hs[1] + hs[2] / 2
    m = 0
    while m * 3.0 + 1.5 < L_:
        t = m * 3.0 + 1.5; cx, cy = ax + ux * t + nx * 0.09 * crest_side, ay + uy * t + ny * 0.09 * crest_side
        ang = math.atan2(ny, nx)
        cyl(f'{name}_crest{m}', (cx, cy, zc), hs[2] * 0.36, 0.02, crest_col, rot=(0, math.pi / 2, ang), seg=24)
        cyl(f'{name}_crestin{m}', (cx + nx * 0.012 * crest_side, cy + ny * 0.012 * crest_side, zc), hs[2] * 0.22, 0.02, cols[2], rot=(0, math.pi / 2, ang), seg=24)
        for j in range(3):  # three-comma (tomoe-like) dots
            a2 = j * 2.094; r2 = hs[2] * 0.1
            sphere(f'{name}_crd{m}{j}', (cx + nx * 0.02 * crest_side + ux * r2 * math.cos(a2), cy + ny * 0.02 * crest_side + uy * r2 * math.cos(a2), zc + r2 * math.sin(a2)), hs[2] * 0.055, crest_col, sub=1)
        m += 1
    # poles at 3 m with a top rope
    k = 0
    while k * 3.0 <= L_ + 0.01:
        t = min(k * 3.0, L_); cyl(f'{name}_pole{k}', (ax + ux * t, ay + uy * t, (z0 + h + 0.25) / 2), 0.04, z0 + h + 0.25, ink('darkwood', C['darkwood'], shade=0.2, grain='wood'), seg=6)
        k += 1
    seg(f'{name}_rope', (ax, ay, z0 + h + 0.02), (bx, by, z0 + h + 0.02), 0.012, INK(), segs=3)

def banner(name, x, y, col, h=4.6, crest=None, face=0.0, sway=0):
    """Nobori: pole with an L-shaped top bar, cloth facing -y (rotated by face), crest stamped near the top."""
    with Capture() as cp:
        cyl(name + 'p', (0, 0, h / 2), 0.035, h, ink('darkwood', C['darkwood'], shade=0.2), seg=6)
        box(name + 't', (0.3, 0, h - 0.12), (0.62, 0.035, 0.035), ink('darkwood', C['darkwood']))
        sphere(name + 'k', (0, 0, h + 0.04), 0.05, INK(), sub=1)
        cl = ink('nob_' + str(col), col, shade=0.18, wash=0.2)
        vs, fs = [], []; nn = 10
        for i in range(nn + 1):  # cloth with a little wind ripple
            zz = h - 0.14 - i * (h * 0.62) / nn; dy = 0.035 * math.sin(i * 1.3)
            vs += [(0.04, dy, zz), (0.6, dy + 0.02, zz)]
            if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        poly(name + 'c', vs, fs, cl)
        if crest: cyl(name + 'cr', (0.32, -0.03, h - 0.6), 0.16, 0.01, ink('nobcrest' + str(crest), crest, shade=0.1), rot=(math.pi / 2, 0, 0), seg=20)
        seg(name + 'tie', (0.6, 0.0, h - 0.14), (0.04, 0, h * 0.25), 0.006, INK(), segs=2)
    g = group(cp.objs, (x, y, 0), (0, 0, face), name)
    if sway:
        for f, a in ((1, face - 0.04), (40, face + 0.05), (80, face - 0.04)):
            g.rotation_euler = (0, 0, a); g.keyframe_insert('rotation_euler', frame=f)
        try:
            for fc in curves(g): fc.modifiers.new('CYCLES')
        except AttributeError: pass
    return g

def fire_basket(name, x, y, s=1.0):
    """Kagaribi: iron basket on a tripod, flickering flames (no outlines) and a rising smoke column."""
    iron = ink('iron', (0.22, 0.21, 0.21), shade=0.25)
    for k in range(3):
        a = k * 2.094; seg(f'{name}_leg{k}', (x + 0.45 * s * math.cos(a), y + 0.45 * s * math.sin(a), 0), (x + 0.12 * s * math.cos(a + 3.14), y + 0.12 * s * math.sin(a + 3.14), 1.45 * s), 0.025 * s, iron, segs=2)
    for k in range(3): cyl(f'{name}_ring{k}', (x, y, (1.45 + k * 0.17) * s), (0.26 + k * 0.05) * s, 0.025 * s, iron, seg=14, caps=False)
    for k in range(8):
        a = k * 0.785; seg(f'{name}_bar{k}', (x + 0.26 * s * math.cos(a), y + 0.26 * s * math.sin(a), 1.45 * s), (x + 0.36 * s * math.cos(a), y + 0.36 * s * math.sin(a), 1.8 * s), 0.012 * s, iron, segs=2)
    fl = [ink('flame1', (0.95, 0.46, 0.14), shade=0.0, wash=0.1), ink('flame2', (1.0, 0.80, 0.34), shade=0.0, wash=0.05)]
    for k in range(7):   # tongues of flame: orange ones round the rim, yellow ones in the heart, each bent its own way
        heart = k > 4; a = k * 1.26; r = (0.0 if k == 5 else 0.05 if heart else 0.13) * s; h = (0.62 if heart else 0.86 - 0.10 * (k % 3)) * s; w_ = (0.10 if heart else 0.13) * s; vs, fs = [], []
        for t in range(9):
            q = t / 8; rr = w_ * (math.sin(math.pi * min(1, q * 1.05 + 0.16)) ** 1.2) * (1 - q ** 3); ox = (0.10 if k % 2 else -0.09) * s * math.sin(q * 4.2) * q; oy = 0.05 * s * math.sin(q * 5 + k) * q
            vs += [(ox + rr * math.cos(c * 0.785), oy + rr * math.sin(c * 0.785), q * h) for c in range(8)]
            if t: fs += [(8 * t - 8 + c, 8 * t - 8 + (c + 1) % 8, 8 * t + (c + 1) % 8, 8 * t + c) for c in range(8)]
        ob = poly(f'noline_flame{name}{k}', vs, fs, fl[1 if heart else 0], smooth=True); ob.location = (x + r * math.cos(a), y + r * math.sin(a) - (0.16 * s if heart else 0), 1.62 * s)
        for f, sc_ in ((1, 1.0), (5 + k, 1.35), (11 + k, 0.8), (17 + 2 * k, 1.0)):
            ob.scale = (0.9 + 0.1 * sc_, 0.9 + 0.1 * sc_, 0.55 + 0.45 * sc_); ob.keyframe_insert('scale', frame=f)
        try:
            for fc in curves(ob): fc.modifiers.new('CYCLES')
        except AttributeError: pass
    smoke(name, x, y, 2.5 * s, 9, 0.78)

def smoke(name, x, y, z, n, col, rise=6.0, grow=2.2, r=0.35, drift=1.6):
    sm_m = puff_mat('smoke' + str(col), (col, col, col * 0.98), 0.36)
    for k in range(n):
        sm = sphere(f'noline_smoke{name}{k}', (x, y, z), r, sm_m, scale=(1, 1, 1.0), sub=3)
        f0 = 1 + k * 96 // n
        for f, zz, sc_, dx, al in ((f0 - 96, z, 0.5, 0.0, 1.0), (f0, z + rise, grow, drift, 0.0)):
            sm.color = (1, 1, 1, al); sm.keyframe_insert('color', frame=f)
            sm.location = (x + dx + 0.2 * math.sin(k * 2.1), y, zz); sm.scale = (sc_, sc_, sc_ * 0.8); sm.keyframe_insert('location', frame=f); sm.keyframe_insert('scale', frame=f)
        try:
            for fc in curves(sm):
                fc.modifiers.new('CYCLES')
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except AttributeError: pass

def stool(name, x, y, rot=0.0):
    wd = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    with Capture() as cp:
        for sx in (-1, 1):
            seg(name + f'l{sx}a', (sx * 0.2, -0.18, 0), (sx * 0.2, 0.18, 0.42), 0.018, wd, segs=2)
            seg(name + f'l{sx}b', (sx * 0.2, 0.18, 0), (sx * 0.2, -0.18, 0.42), 0.018, wd, segs=2)
        box(name + 's', (0, 0, 0.43), (0.44, 0.34, 0.02), ink('leather', (0.36, 0.28, 0.22), shade=0.25))
    group(cp.objs, (x, y, 0), (0, 0, rot), name)

def spear_rack(name, x, y, n=7, rot=0.0):
    wd = ink('wood', C['wood'], shade=0.3, grain='wood'); dk = ink('darkwood', C['darkwood'], shade=0.2); steel = ink('steel', (0.70, 0.72, 0.74), shade=0.4)
    with Capture() as cp:
        for sx in (-1, 1): seg(name + f'p{sx}', (sx * 1.1, 0, 0), (sx * 1.1, 0, 1.5), 0.05, wd, segs=2)
        for zz in (0.5, 1.4): seg(name + f'b{zz}', (-1.2, 0, zz), (1.2, 0, zz), 0.035, wd, segs=2)
        for i in range(n):
            px = -0.95 + i * 1.9 / (n - 1)
            seg(name + f's{i}', (px, -0.25, 0.0), (px, 0.12, 3.6), 0.02, dk, segs=2)
            cyl(name + f'h{i}', (px, 0.123, 3.75), 0.03, 0.28, steel, seg=6, r2=0.003, rot=(-0.1, 0, 0))
    group(cp.objs, (x, y, 0), (0, 0, rot), name)

def drum(name, x, y, rot=0.0):
    wd = ink('wood', C['wood'], shade=0.3, grain='wood'); red = ink('drumbody', (0.58, 0.30, 0.22), shade=0.35, grain='wood')
    hide = ink('drumhead', (0.90, 0.86, 0.76), shade=0.25)
    with Capture() as cp:
        cyl(name + 'b', (0, 0, 1.25), 0.62, 0.8, red, rot=(0, math.pi / 2, 0), seg=24, r2=0.62)
        sphere(name + 'bulge', (0, 0, 1.25), 0.66, red, scale=(0.55, 1, 1), sub=2)
        for sx in (-1, 1):
            cyl(name + f'h{sx}', (sx * 0.4, 0, 1.25), 0.6, 0.02, hide, rot=(0, math.pi / 2, 0), seg=24)
            for j in range(16):
                a = j * math.pi / 8; sphere(name + f'tack{sx}{j}', (sx * 0.38, 0.62 * math.cos(a), 1.25 + 0.62 * math.sin(a)), 0.03, INK(), sub=1)
            seg(name + f'leg{sx}a', (sx * 0.3, -0.55, 0), (sx * 0.3, 0.0, 0.75), 0.04, wd, segs=2)
            seg(name + f'leg{sx}b', (sx * 0.3, 0.55, 0), (sx * 0.3, 0.0, 0.75), 0.04, wd, segs=2)
        seg(name + 'stick1', (0.55, -0.3, 1.0), (0.75, -0.2, 0.5), 0.02, wd, segs=2)
    group(cp.objs, (x, y, 0), (0, 0, rot), name)

def armour(name, x, y, rot=0.0):
    """Armour on its stand: lacquered chest box, stacked lames, a helmet with a gold crescent."""
    lac = ink('lacquer', (0.20, 0.19, 0.20), shade=0.3); lace = ink('lace', (0.32, 0.40, 0.58), shade=0.3); gold = ink('gold', (0.82, 0.68, 0.36), shade=0.3)
    with Capture() as cp:
        box(name + 'box', (0, 0, 0.3), (0.8, 0.5, 0.6), lac)
        cyl(name + 'post', (0, 0, 0.95), 0.03, 0.7, lac, seg=6)
        for k in range(5): cyl(name + f'do{k}', (0, 0, 0.95 + k * 0.1), 0.28 - k * 0.012, 0.09, lace if k % 2 else lac, seg=12)
        for sx in (-1, 1):
            for k in range(4): box(name + f'sode{sx}{k}', (sx * 0.38, 0, 1.38 - k * 0.1), (0.05, 0.36, 0.09), lace if k % 2 else lac, rot=(0, sx * 0.25, 0))
        sphere(name + 'kabuto', (0, 0, 1.58), 0.2, lac, scale=(1, 1, 0.8), sub=2)
        cyl(name + 'shikoro', (0, 0, 1.5), 0.27, 0.1, lace, seg=16, r2=0.2)
        poly(name + 'kuwagata', [(-0.22, -0.2, 1.62), (0, -0.2, 1.68), (0.22, -0.2, 1.62), (0.3, -0.2, 2.0), (0.12, -0.2, 1.74), (0, -0.2, 1.72), (-0.12, -0.2, 1.74), (-0.3, -0.2, 2.0)],
             [(0, 1, 6, 7), (1, 2, 3, 4, 5)], gold)
    group(cp.objs, (x, y, 0), (0, 0, rot), name)

def hut(name, x, y, w, d, h, rot=0.0):
    plank = ink('plank', (0.62, 0.55, 0.46), shade=0.35, grain='wood'); roofm = ink('boardroof', (0.50, 0.46, 0.42), shade=0.4, grain='wood')
    with Capture() as cp:
        box(name + 'b', (0, 0, h / 2), (w, d, h), plank)
        box(name + 'door', (0, -d / 2 - 0.01, h * 0.38), (w * 0.3, 0.02, h * 0.76), ink('doorshadow', (0.30, 0.28, 0.27), shade=0.1))
        for i in range(int(w / 0.5)): box(name + f'bat{i}', (-w / 2 + 0.25 + i * 0.5, -d / 2 - 0.02, h / 2), (0.04, 0.02, h), ink('darkwood', C['darkwood']))
    group(cp.objs, (x, y, 0), (0, 0, rot), name)
    gable_roof(name + 'r', x, y, w, d, h, h * 0.45, 0.35, roofm)
    for k in range(4): box(name + f'stone{k}', (x - w / 2 + (k + 0.5) * w / 4, y, h + h * 0.45 * 0.5), (0.18, d * 0.9, 0.12), ink('stone', C['stone'], shade=0.3))

def build():
    grass = ink('campgrass', (0.82, 0.85, 0.75), wash=0.16, shade=0.06)
    trod = ink('trodden', (0.86, 0.82, 0.72), wash=0.16, shade=0.05, grain='plaster')
    box('ground', (0, 60, -0.05), (400, 300, 0.1), grass)
    box('camp_floor', (0, 22, -0.025), (17, 17, 0.08), trod)
    box('camp_path', (0, 0, -0.035), (4, 27, 0.08), trod)
    rg = random.Random(4)
    leaves('noline_tufts', [(rg.uniform(-30, 30), rg.uniform(-14, 60), 0.02) for _ in range(260) if True], ink('tuft', (0.52, 0.62, 0.48), shade=0.2), n=6, L=0.35, W=0.03, seed=8)
    white = ink('makuwhite', (0.93, 0.91, 0.86), shade=0.22, wash=0.12); indi = ink('makuindigo', (0.26, 0.32, 0.46), shade=0.25, wash=0.15)
    cols = [white, indi, white, indi, white]
    # enclosure x -8..8, y 14..30, entrance gap in the front (x -1.8..1.8)
    maku('mk_front_l', (-8, 14), (-1.8, 14), 0.3, 1.9, cols, indi, -1)
    maku('mk_front_r', (1.8, 14), (8, 14), 0.3, 1.9, cols, indi, -1)
    maku('mk_left', (-8, 30), (-8, 14), 0.3, 1.9, cols, indi, -1)
    maku('mk_right', (8, 14), (8, 30), 0.3, 1.9, cols, indi, -1)
    maku('mk_back', (8, 30), (-8, 30), 0.3, 1.9, cols, indi, -1)
    # inside: command table, stools, drum, armour, spear rack, fire baskets, a map on the table
    wd = ink('wood', C['wood'], shade=0.3, grain='wood')
    box('table', (0.4, 24.5, 0.38), (1.8, 0.8, 0.06), wd)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'table_l{sx}{sy}', (0.4 + sx * 0.8, 24.5 + sy * 0.32, 0.18), (0.06, 0.06, 0.36), wd)
    box('map', (0.3, 24.45, 0.42), (0.9, 0.55, 0.005), ink('mappaper', (0.93, 0.89, 0.76), shade=0.1))
    for k in range(4): box(f'map_ink{k}', (0.05 + k * 0.17, 24.4 + 0.08 * math.sin(k * 2), 0.426), (0.12, 0.02, 0.002), INK())
    box('inkstone', (1.0, 24.4, 0.43), (0.18, 0.12, 0.04), INK())
    stool('stool_lord', 0.4, 25.6); stool('stool_a', -1.7, 23.2, 1.57); stool('stool_b', 2.6, 23.2, 1.57); stool('stool_c', -1.7, 21.8, 1.57); stool('stool_d', 2.6, 21.8, 1.57)
    drum('drum', -5.6, 25.5, 0.4)
    armour('armour', 5.6, 27.6, -0.3)
    spear_rack('rack_in', 5.8, 20.5, rot=1.57)
    spear_rack('rack_out', -11.5, 12.5, n=8)
    fire_basket('fbA', -2.6, 15.0); fire_basket('fbB', 2.6, 15.0); fire_basket('fbC', -6.5, 28.6, 0.9)
    banner('lordbanner', -0.9, 28.8, (0.93, 0.91, 0.86), h=5.0, crest=(0.26, 0.32, 0.46))
    for i, (x, y) in enumerate([(-6.0, 29.2), (6.0, 29.2)]): banner(f'inb{i}', x, y, (0.30, 0.40, 0.62), h=4.6, crest=(0.93, 0.91, 0.86))
    # banners outside on the rise, like the blueprint: blue and grey
    blue, grey = (0.30, 0.40, 0.62), (0.68, 0.69, 0.70)
    for i, (x, y, c, h) in enumerate([(10.5, 18, blue, 4.8), (12.6, 23, grey, 4.4), (14.2, 16.5, blue, 5.0), (16.5, 21.5, grey, 4.6), (18.4, 26, blue, 4.9),
                                      (-10.5, 20, grey, 4.4), (-12.8, 25, blue, 4.8), (-15.5, 19, grey, 4.6), (21, 17.5, grey, 4.4), (23.5, 22.5, blue, 5.0)]):
        banner(f'outb{i}', x, y, c, h=h, sway=1 if i % 3 == 0 else 0, face=0.1 * math.sin(i))
    # abatis (sakamogi): crossed sharpened stakes in front of the camp, gap at the path
    stake = ink('stake', (0.55, 0.47, 0.38), shade=0.3, grain='wood')
    for i in range(18):
        x = -22 + i * 1.3
        if abs(x) < 2.6: continue
        for s_ in (-1, 1): seg(f'sk{i}{s_}', (x - 0.45 * s_, 5.6, 0), (x + 0.45 * s_, 4.6, 1.3), 0.055, stake, segs=2, r2=0.01)
        seg(f'skb{i}', (x - 0.65, 5.1, 0.55), (x + 0.65, 5.1, 0.55), 0.04, stake, segs=2)
    # huts and stacked supplies behind the curtain
    hut('hutA', -3.5, 37, 4.0, 3.0, 2.2); hut('hutB', 4.5, 38, 5.0, 3.2, 2.4); hut('hutC', 13.5, 34, 3.6, 2.8, 2.1, 0.2)
    for i, (x, y) in enumerate([(9.4, 12.2), (9.9, 12.6), (10.4, 12.1), (9.9, 11.7)]): barrel(x, y, 0.3, 0.62)
    rice = ink('ricebale', C['straw'], shade=0.35, grain='thatch')
    for i in range(5): cyl(f'bale{i}', (-10.2 + (i % 3) * 0.75 + (i // 3) * 0.37, 9.0, 0.3 + (i // 3) * 0.55), 0.3, 0.8, rice, rot=(math.pi / 2, 0, 0), seg=12)
    # rocks, the lone pine on the hill (blueprint), hills and distant smoke columns of other camps
    stn = ink('rock', (0.62, 0.62, 0.60), shade=0.4, grain='stone')
    for i in range(14): sphere(f'rock{i}', (rg.uniform(-26, -12), rg.uniform(30, 44), 0), rg.uniform(0.25, 0.6), stn, scale=(1.3, 1, 0.6), sub=1)
    tree(-20, 40, 1.9, 'pine', seed=31, lean=0.15); tree(-31, 52, 1.5, 'pine', seed=33); tree(26, 46, 1.3, 'pine', seed=35, lean=-0.1)
    ridge('rise', -150, 150, 70, 1.0, [(-40, 30, 7), (40, 40, 6)], mtn_mat('rise', (0.66, 0.72, 0.64), 8, 0), 12)
    ridge('hills', -200, 200, 120, 4, [(-80, 40, 20), (30, 50, 26), (120, 40, 18)], mtn_mat('hills', (0.58, 0.62, 0.62), 26, 0), 13)
    mountains(y=230, scale=0.9)
    for i, (x, y) in enumerate([(30, 90), (48, 105), (-40, 100)]): smoke(f'far{i}', x, y, 2, 6, 0.70, rise=26, grow=9, r=0.8, drift=6)

SHOTS = {
    'plain':       [(0, (-6.0, -3.0, 2.2), (3.0, 24, 2.0), 24), (1, (-5.0, -1.5, 2.2), (3.0, 24, 2.1), 24)],
    'gate':        [(0, (0.0, 6.5, 1.55), (0.0, 22, 1.9), 26), (1, (0.0, 8.5, 1.55), (0.0, 22, 1.9), 26)],
    'command':     [(0, (5.0, 17.2, 1.5), (-0.5, 26, 1.4), 30), (1, (4.6, 17.9, 1.5), (-0.4, 26, 1.45), 30)],
    'banners_low': [(0, (11.8, 9.0, 0.35), (16, 22, 4.8), 20), (1, (12.4, 9.8, 0.35), (16, 22, 5.0), 20)],
    'drum':        [(0, (-2.6, 20.6, 1.3), (-6.0, 26.2, 1.3), 30), (1, (-3.0, 21.2, 1.3), (-6.0, 26.4, 1.35), 30)],
    'aerial':      [(0, (16.0, -4.0, 15.0), (0.0, 22, 0.0), 24), (1, (14.0, -2.0, 13.5), (0.0, 22, 0.0), 24)],
}

def cast(shot):
    sprite('lord', 'lord', [(1, (0.4, 25.9))], anim='stand', height=1.68)
    sprite('retainer', 'samurai', [(1, (-1.5, 22.6))], anim='kneel', height=1.66)
    sprite('pointer', 'samurai', [(1, (2.5, 22.5))], anim='point', height=1.66, mirror=True)
    sprite('guardL', 'soldier', [(1, (-2.3, 13.2))], anim='stand', height=1.62)
    sprite('guardR', 'soldier', [(1, (2.3, 13.2))], anim='stand', height=1.62, mirror=True)
    walk('patrol', 'soldier', -11.0, 9.6, 1, NF, height=1.62)
    walk('patrol2', 'soldier', -12.4, 10.3, 1, NF, height=1.62, phase=9)
    sprite('runner', 'samurai', [(1, (10.0, 8.2)), (NF, (10.0 - 4.2 * NF / FPS, 8.2))], anim='run', height=1.66, mirror=True, phase=5)
    sprite('drummer', 'soldier', [(1, (-4.4, 26.9))], anim='stand', height=1.62, mirror=True)
    petals(40, region=(-4, 4, 13, 17, 1.8, 3.5), col=(0.95, 0.55, 0.25), seed=12, size=0.04)

if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'camp'))
