"""Art test v2: more detailed townhouses with the SAME names and footprints as blender/town/models.py + districts.py, so they can
be swapped into the saved town (blender/town/shops_swap.py style). Nothing in the daily pipeline uses this folder.

    python labs/art-v2/houses_v2.py OUT.blend shop_eel,shop_rice,machiya_a,kura
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'blender')
sys.path.insert(0, BL); sys.path.insert(0, os.path.join(BL, 'town'))
import inklib
from inklib import *
import models, districts

def I(name, rgb, **kw): kw.setdefault('shade', 0.3); return ink('v2_' + name, rgb, **kw)
def pal():
    return dict(
        white=I('white', (0.965, 0.945, 0.885), grain='plaster'), ochre=I('ochre', (0.87, 0.74, 0.52), grain='plaster'), grey=I('greywall', (0.74, 0.76, 0.76), grain='plaster'),
        black=I('blackwall', (0.23, 0.24, 0.27), grain='plaster'), wood=I('wood', (0.50, 0.36, 0.25), grain='wood'), red=I('bengara', (0.55, 0.28, 0.20), grain='wood'),
        light=I('lightwood', (0.72, 0.56, 0.38), grain='wood'), dark=I('dark', (0.235, 0.19, 0.17), shade=0.2, grain='wood'), board=I('boards', (0.36, 0.29, 0.25), grain='wood'),
        tile=I('tile', (0.33, 0.40, 0.49)), tile_l=I('tile_l', (0.47, 0.54, 0.62)), ridge=I('ridge', (0.25, 0.30, 0.38)), mortar=I('mortar', (0.95, 0.93, 0.88)),
        shoji=I('shoji', (0.98, 0.94, 0.82), shade=0.12), sudare=I('sudare', (0.74, 0.66, 0.42), grain='thatch'), hole=I('hole', (0.13, 0.115, 0.11), shade=0.1),
        stone=I('stone', (0.70, 0.70, 0.67), grain='stone'), shingle=I('shingle', (0.55, 0.46, 0.37), grain='wood'), indigo=I('indigo', (0.13, 0.24, 0.42), shade=0.22, wash=0.18),
        cwhite=I('cwhite', (0.96, 0.93, 0.86), shade=0.2), crimson=I('crimson', (0.74, 0.20, 0.15), shade=0.22, wash=0.15), brown=I('cbrown', (0.48, 0.29, 0.18), shade=0.2, wash=0.15),
        green=I('cgreen', (0.27, 0.42, 0.34), shade=0.2, wash=0.15), brass=I('brass', (0.80, 0.60, 0.28), shade=0.3))

class MB:
    """Collects boxes, quads and round bars per material and writes one mesh per material (light files, fast to append)."""
    def __init__(s, name): s.name = name; s.g = {}; s.P = pal()
    def _b(s, mat): return s.g.setdefault(mat, ([], []))
    def quads(s, mat, vs, fs): V, F = s._b(mat); k = len(V); V += [tuple(v) for v in vs]; F += [tuple(i + k for i in f) for f in fs]
    def box(s, mat, c, d, tilt=0.0):
        """c centre, d size, tilt = turn round the x axis (rad)."""
        ct, st = math.cos(tilt), math.sin(tilt); vs = []
        for sx in (-.5, .5):
            for sy in (-.5, .5):
                for sz in (-.5, .5):
                    x, y, z = sx * d[0], sy * d[1], sz * d[2]; vs.append((c[0] + x, c[1] + y * ct - z * st, c[2] + y * st + z * ct))
        s.quads(mat, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def bar(s, mat, a, b, r, n=6, r2=None):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2; vs = []
        for p, rr in ((a, r), (b, r2)):
            for k in range(n): t = k * 6.2832 / n; vs.append(p + u * math.cos(t) * rr + w * math.sin(t) * rr)
        s.quads(mat, vs, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))])
    def slats(s, mat, x0, x1, z0, z1, y, step, wd):
        n = max(1, round((x1 - x0) / step))
        for i in range(n + 1): s.box(mat, (x0 + (x1 - x0) * i / n, y, (z0 + z1) / 2), (wd, wd, z1 - z0))
    def roof(s, x0, x1, ya, za, yb, zb, mat='tile', courses=None, sag=0.0, caps=True, pitch=0.30):
        """One slope of round-tile roof from the ridge line (ya, za) down to the eave (yb, zb): stepped flat courses, round
        tile rows, eave discs. sag: how far the middle of the slope hangs under the straight line (a soft concave curve)."""
        L = math.hypot(yb - ya, zb - za); nc = courses or max(3, int(L / 0.34))
        def pt(t): return ya + (yb - ya) * t, za + (zb - za) * t - sag * 4 * t * (1 - t)
        for i in range(nc):   # every course lies a little proud of the one below it, so its lower edge draws a line
            (y0, z0), (y1, z1) = pt(i / nc), pt((i + 1) / nc); e = 0.045
            s.quads(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1 + e), (x0, y1, z1 + e), (x1, y1, z1 - 0.02), (x0, y1, z1 - 0.02)], [(0, 1, 2, 3), (3, 2, 4, 5)])
        n = max(2, round((x1 - x0) / pitch)); sg = 4
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for j in range(sg): a, b = pt(j / sg), pt((j + 1) / sg); s.bar(mat, (x, a[0], a[1] + 0.05), (x, b[0], b[1] + 0.05), 0.062, 5)
            if caps:
                sy = 1 if yb > ya else -1; s.bar('ridge', (x, yb - sy * 0.02, zb + 0.05), (x, yb + sy * 0.05, zb + 0.05), 0.085, 8)
        s.quads('dark', [(x0, ya, za - 0.10), (x1, ya, za - 0.10), (x1, yb, zb - 0.10), (x0, yb, zb - 0.10)], [(0, 3, 2, 1)])
        s.box('dark', ((x0 + x1) / 2, yb, zb - 0.07), (x1 - x0, 0.05, 0.12))   # eave board
    def finish(s):
        for mat, (V, F) in s.g.items(): poly(f'{s.name}_{mat}', V, F, s.P[mat])

def awning(b, x0, x1, y, z, col, key):
    """Hiyoke-noren: a big shop curtain tied out to the street as a sunshade, with the shop's crest."""
    dy, z1 = 0.85, 0.62; n = 8; vs = []
    for j in range(5):
        t = j / 4; yy = y - dy * t; zz = z + (z1 - z) * t + 0.10 * math.sin(t * math.pi)
        for i in range(n + 1): u = i / n; vs.append((x0 + (x1 - x0) * u, yy - 0.05 * math.sin(u * math.pi * 4) * t, zz))
    b.quads(col, vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(4) for i in range(n)])
    b.bar('light', (x0 - 0.08, y, z), (x1 + 0.08, y, z), 0.03); b.bar('light', (x0 - 0.08, y - dy, z1), (x1 + 0.08, y - dy, z1), 0.03)
    def P(u, t, up=0.03): return (x0 + (x1 - x0) * u, y - dy * t - 0.03 - 0.05 * math.sin(u * math.pi * 4) * t, z + (z1 - z) * t + 0.10 * math.sin(t * math.pi) + up)
    b.quads('cwhite', [P(i / 12, t) for t in (0.86, 0.92) for i in range(13)], [(i, i + 1, i + 14, i + 13) for i in range(12)])   # a white band along the hem
    asp = (x1 - x0) / (z - z1)   # and a round crest: a disc with a ring round it
    for r0, r1 in ((0.0, 0.10), (0.135, 0.17)):
        b.quads('cwhite', [P(0.5 + math.cos(a * .2618) * r / asp * 1.15, 0.42 + math.sin(a * .2618) * r) for a in range(24) for r in (r0, r1)], [(2 * i, 2 * ((i + 1) % 24), 2 * ((i + 1) % 24) + 1, 2 * i + 1) for i in range(24)])

def hanging_board(name, x, y, z_top, key):
    """Tsuri-kanban: a shop board hung across the pavement, so people walking along the street read it. Lettered on both sides."""
    f = districts.S('board_' + key); im = bpy.data.images.load(f, check_existing=True); w = 0.62; h = min(1.55, w * im.size[1] / im.size[0]); z0 = z_top - h; m = pal()
    box(f'{name}_core', (x, y, z0 + h / 2), (0.07, w + 0.1, h + 0.1), m['dark'])
    for s_ in (-1, 1):
        c = [(x + s_ * 0.045, y + s_ * w / 2, z0), (x + s_ * 0.045, y - s_ * w / 2, z0)]; c = c if s_ < 0 else c
        a, b = (y + w / 2, y - w / 2) if s_ < 0 else (y - w / 2, y + w / 2)
        picture(f'noline_{name}_f{s_}', f, [(x + s_ * 0.045, a, z0), (x + s_ * 0.045, b, z0), (x + s_ * 0.045, b, z0 + h), (x + s_ * 0.045, a, z0 + h)])
    gable_roof_small(f'{name}_cap', x, y, z_top + 0.05, w + 0.3)
def gable_roof_small(name, x, y, z, L):
    m = pal(); poly(name, [(x, y - L / 2, z + 0.16), (x, y + L / 2, z + 0.16), (x - 0.22, y - L / 2, z), (x - 0.22, y + L / 2, z), (x + 0.22, y - L / 2, z), (x + 0.22, y + L / 2, z)], [(0, 1, 3, 2), (1, 0, 4, 5), (2, 3, 5, 4), (0, 2, 4), (1, 5, 3)], m['ridge'])

BOARDS = ['cha', 'hon', 'kami', 'kasa', 'kashi', 'kome', 'kusuri', 'sake', 'soba', 'sumi', 'tabako', 'tenugui', 'geta', 'gofuku']
def machiya2(w, d, two=False, shop=True, noren='n_indigo', roof='tile', udatsu=False, lantern_=False, balcony=False, seed=0, open_d=0.0):
    """Same call as models.machiya: an Edo merchant house with timber frame, tiled roofs, lattices, blinds, awnings and boards."""
    b = MB(f'v2h{seed}'); r = random.Random(seed * 13 + 5); door = random.Random(seed).uniform(-w / 4, w / 4)
    H = 5.75 if two else 3.55; fy, by = -d / 2, d / 2; hw = w / 2
    wall = r.choice(['white', 'white', 'ochre', 'black', 'grey'] if two else ['white', 'ochre', 'ochre', 'grey']); tim = r.choice(['dark', 'dark', 'red', 'wood'])
    # shell: plaster box over a plinth, dark boards with battens on the lower side walls, posts and rails of the frame
    if open_d:
        b.box(wall, (0, (fy + open_d + by) / 2, 1.35), (w - 0.06, by - fy - open_d, 2.7)); b.box(wall, (0, 0, (2.7 + H) / 2), (w - 0.06, d - 0.06, H - 2.7))
    else: b.box(wall, (0, 0, H / 2), (w - 0.06, d - 0.06, H))
    b.box('stone', (0, 0, 0.12), (w + 0.08, d + 0.08, 0.24))
    y0 = fy + (open_d if open_d else 0)
    for sx in (-1, 1):
        x = sx * hw
        b.box('board', (x - sx * 0.01, (y0 + by) / 2, 1.25), (0.05, by - y0, 2.0))
        for k in range(int((by - y0) / 0.45) + 1): b.box('dark', (x + sx * 0.015, y0 + 0.05 + k * 0.45, 1.25), (0.05, 0.05, 2.0))
        b.box('dark', (x + sx * 0.02, 0, 2.62), (0.10, d, 0.16))
        ny = 5
        for k in range(ny + 1): b.box('dark', (x, fy + 0.08 + k * (d - 0.16) / ny, H / 2), (0.15, 0.16, H))
        if two: b.box('dark', (x + sx * 0.01, 0, 4.35), (0.08, d, 0.11)); b.box('dark', (x + sx * 0.01, 0, H - 0.1), (0.12, d, 0.18))
        # a small barred window high on the side wall
        zc = 4.95 if two else 3.0; yy = fy + d * 0.30
        if two: b.box('hole', (x + sx * 0.005, yy, zc), (0.06, 0.9, 0.6)); [b.box('dark', (x + sx * 0.03, yy - 0.36 + q * 0.18, zc), (0.05, 0.05, 0.62)) for q in range(5)]
    # ground floor front
    if not open_d:
        b.box('board', (0, fy - 0.02, 1.4), (w - 0.2, 0.05, 2.35)); b.box('hole', (door, fy - 0.045, 1.15), (1.45, 0.04, 2.0))
        b.box('light', (door - 0.42, fy - 0.075, 1.15), (0.55, 0.04, 1.95))
        for q in range(4): b.box('dark', (door - 0.42, fy - 0.10, 0.45 + q * 0.45), (0.55, 0.02, 0.03))
        for (a, c) in ((-hw + 0.25, door - 0.85), (door + 0.85, hw - 0.25)):
            if c - a < 0.4: continue
            b.box('shoji', ((a + c) / 2, fy - 0.05, 1.55), (c - a, 0.03, 1.55)); b.slats(tim, a, c, 0.62, 2.40, fy - 0.16, 0.10, 0.04)
            for zz in (0.62, 1.5, 2.40): b.box(tim, ((a + c) / 2, fy - 0.17, zz), (c - a + 0.1, 0.10, 0.08))
            b.box('stone', ((a + c) / 2, fy - 0.12, 0.36), (c - a, 0.22, 0.26))
            for q in range(int((c - a) / 0.22)):   # inu-yarai: a curved bamboo skirt against splashes and dogs
                pass
    b.box('dark', (0, fy - 0.07, 2.60), (w + 0.05, 0.18, 0.24))
    # tiled lower eave on rafters and brackets
    e = 1.15; ez, ed = 3.10, 0.42
    b.roof(-hw - 0.12, hw + 0.12, fy + 0.02, ez, fy - e, ez - ed, mat='tile' if roof == 'tile' else 'shingle', caps=roof == 'tile', courses=4)
    b.box('ridge', (0, fy - 0.03, ez + 0.10), (w + 0.24, 0.16, 0.14)); b.box('mortar', (0, fy - 0.03, ez + 0.19), (w + 0.24, 0.12, 0.05))
    for k in range(int(w / 0.5) + 1): x = -hw + 0.1 + k * (w - 0.2) / int(w / 0.5); b.box('wood', (x, fy - e / 2, ez - ed / 2 - 0.17), (0.07, e, 0.09), tilt=math.atan2(ed, e))
    for sx in (-1, 1): b.bar('dark', (sx * (hw - 0.1), fy - 0.05, 2.15), (sx * (hw - 0.1), fy - 0.80, 2.60), 0.05)
    b.bar('light', (hw - 0.02, fy - e - 0.03, 2.66), (hw - 0.02, fy - e - 0.03, 0.1), 0.045)   # bamboo downpipe
    b.bar('light', (-hw - 0.1, fy - e - 0.04, 2.68), (hw + 0.1, fy - e - 0.04, 2.66), 0.055)   # and gutter
    if two:   # upper storey: a barred clay window, a full lattice, or sliding screens with blinds behind a rail
        kind = 'rail' if balcony else r.choice(['mushiko', 'lattice', 'lattice', 'rail'])
        zc0, zc1 = 3.62, 5.05
        if kind == 'mushiko':
            for (a, c) in ((-hw * 0.82, -0.25), (0.25, hw * 0.82)):
                b.box('hole', ((a + c) / 2, fy + 0.0, 4.4), (c - a, 0.10, 0.95)); b.slats(wall, a, c, 3.95, 4.88, fy - 0.05, 0.24, 0.11)
                for zz in (3.90, 4.90): b.box(wall, ((a + c) / 2, fy - 0.06, zz), (c - a + 0.2, 0.14, 0.12))
        else:
            b.box('shoji', (0, fy - 0.01, (zc0 + zc1) / 2), (w - 0.7, 0.06, zc1 - zc0))
            np_ = max(3, round((w - 0.7) / 0.95))
            for k in range(np_ + 1): b.box('dark', (-(w - 0.7) / 2 + k * (w - 0.7) / np_, fy - 0.06, (zc0 + zc1) / 2), (0.07, 0.08, zc1 - zc0))
            for zz in (zc0, zc0 + 0.48, zc0 + 0.96, zc1): b.box('dark', (0, fy - 0.05, zz), (w - 0.6, 0.06, 0.035 if zc0 < zz < zc1 else 0.12))
            if kind == 'lattice':
                b.slats(tim, -(w - 0.7) / 2, (w - 0.7) / 2, zc0, zc1, fy - 0.20, 0.13, 0.05)
                for zz in (zc0 - 0.03, (zc0 + zc1) / 2, zc1 + 0.03): b.box(tim, (0, fy - 0.20, zz), (w - 0.55, 0.12, 0.09))
            else:
                b.box('wood', (0, fy - 0.38, 3.50), (w - 0.3, 0.75, 0.08)); b.slats(tim, -hw + 0.2, hw - 0.2, 3.52, 4.12, fy - 0.72, 0.16, 0.04)
                for zz in (3.62, 3.90, 4.16): b.box(tim, (0, fy - 0.72, zz), (w - 0.3, 0.07, 0.06))
                for k in range(np_):
                    if r.random() < 0.6: x = -(w - 0.7) / 2 + (k + 0.5) * (w - 0.7) / np_; hh = r.uniform(0.55, 1.15); b.box('sudare', (x, fy - 0.30, zc1 + 0.02 - hh / 2), (0.86, 0.03, hh)); b.bar('light', (x - 0.45, fy - 0.31, zc1 + 0.02 - hh), (x + 0.45, fy - 0.31, zc1 + 0.02 - hh), 0.03)
        if udatsu:
            for sx in (-1, 1):
                x = sx * (hw - 0.12); b.box('white', (x, fy - 0.24, 4.30), (0.24, 0.52, 1.5)); b.box('black', (x, fy - 0.25, 3.68), (0.27, 0.56, 0.30)); b.roof(x - 0.24, x + 0.24, fy + 0.05, 5.26, fy - 0.62, 5.06, courses=2, pitch=0.24)
    else: b.box(wall, (0, fy - 0.02, 3.25), (w - 0.1, 0.05, 0.35))
    # main roof: soft curve, stacked ridge with a white mortar line, end tiles, bargeboards on the gables
    rise, ov = d * 0.215, 0.62; rm = 'tile' if roof == 'tile' else 'shingle'
    for sy in (-1, 1): b.roof(-hw - 0.22, hw + 0.22, 0, H + rise, sy * (d / 2 + ov), H - 0.08, mat=rm, sag=0.10, caps=roof == 'tile')
    b.box('ridge', (0, 0, H + rise + 0.10), (w + 0.5, 0.36, 0.16)); b.box('mortar', (0, 0, H + rise + 0.21), (w + 0.5, 0.30, 0.06)); b.box('ridge', (0, 0, H + rise + 0.31), (w + 0.5, 0.26, 0.14)); b.bar('ridge', (-hw - 0.3, 0, H + rise + 0.42), (hw + 0.3, 0, H + rise + 0.42), 0.10, 8)
    for sx in (-1, 1):
        x = sx * (hw + 0.30); b.quads('ridge', [(x, -0.32, H + rise + 0.02), (x, 0.32, H + rise + 0.02), (x, 0.24, H + rise + 0.50), (x, 0, H + rise + 0.78), (x, -0.24, H + rise + 0.50)], [(0, 1, 2, 3, 4)])
        b.quads(wall, [(sx * (hw - 0.03), -d / 2, H - 0.05), (sx * (hw - 0.03), d / 2, H - 0.05), (sx * (hw - 0.03), 0, H + rise - 0.1)], [(0, 1, 2) if sx > 0 else (0, 2, 1)])
        for sy in (-1, 1):
            a, c = Vector((sx * (hw + 0.19), 0, H + rise - 0.12)), Vector((sx * (hw + 0.19), sy * (d / 2 + ov), H - 0.24)); n = 6
            for q in range(n):
                p0, p1 = a.lerp(c, q / n), a.lerp(c, (q + 1) / n); s0, s1 = 0.4 * (q / n) * (1 - q / n), 0.4 * ((q + 1) / n) * (1 - (q + 1) / n)
                b.quads('dark', [p0 - Vector((0, 0, s0)), p1 - Vector((0, 0, s1)), p1 - Vector((0, 0, s1 + 0.24)), p0 - Vector((0, 0, s0 + 0.24))], [(0, 1, 2, 3)])
        b.box('dark', (sx * (hw + 0.0), 0, H + rise * 0.40), (0.07, d * 0.55, 0.13)); b.box('dark', (sx * hw, 0, H + rise * 0.45), (0.07, 0.14, rise * 0.9))
    if shop or open_d:   # street dressing that hangs out over the pavement
        col = {'n_indigo': 'indigo', 'n_white': 'cwhite', 'n_brown': 'brown', 'n_red': 'crimson'}.get(noren, 'indigo') if shop else r.choice(['indigo', 'indigo', 'indigo', 'brown', 'crimson', 'green'])
        side = -1 if door > 0 else 1
        if r.random() < 0.55: awning(b, *sorted((side * (hw - 0.35), side * (hw - 0.35) - side * min(2.2, w * 0.3))), fy - e + 0.05, 2.62, col if col != 'cwhite' else 'indigo', None)
        if shop and not open_d:
            for k in range(4): b.box(col, (door - 0.54 + k * 0.36, fy - 0.24, 2.08), (0.34, 0.02, 0.80))
            b.bar('light', (door - 0.85, fy - 0.24, 2.50), (door + 0.85, fy - 0.24, 2.50), 0.03)
        kd = BOARDS[seed % len(BOARDS)]
        hanging_board(f'v2k{seed}', -side * (hw - 0.55), fy - 0.72, 2.52, kd)
        n = r.choice([0, 2, 3])
        for k in range(n): lantern(door + (k - (n - 1) / 2) * 0.62, fy - e + 0.02, 2.22, red=(seed % 3 == 1), hang=True, s=0.72)
    b.finish()

def kura2(w=5.0, d=6.5):
    """Fireproof storehouse: thick white plaster, black skirt with raised white diagonal joints (namako), heavy shutters."""
    b = MB('v2kura'); H = 6.2; fy = -d / 2
    b.box('white', (0, 0, H / 2), (w, d, H)); b.box('black', (0, 0, 0.85), (w + 0.10, d + 0.10, 1.7)); b.box('stone', (0, 0, 0.12), (w + 0.2, d + 0.2, 0.3))
    for (ax, half, off) in (('x', w / 2, fy - 0.07), ('y', d / 2, w / 2 + 0.07), ('y', d / 2, -w / 2 - 0.07)):
        n = int(half * 2 / 0.55)
        for k in range(-3, n):
            for sg in (1, -1):
                u0 = -half + k * 0.55; pts = [(u0 + t * 1.45, 0.25 + (t if sg > 0 else 1 - t) * 1.45) for t in (0, 1)]
                (ua, za), (ub, zb) = pts
                def cl(u, z, u2, z2, lim): t = (lim - u) / (u2 - u); return lim, z + (z2 - z) * t
                if ub < -half or ua > half: continue
                if ua < -half: ua, za = cl(ua, za, ub, zb, -half)
                if ub > half: ub, zb = cl(ua, za, ub, zb, half)
                b.bar('white', (ua, off, za) if ax == 'x' else (off, ua, za), (ub, off, zb) if ax == 'x' else (off, ub, zb), 0.035, 4)
    b.box('hole', (0, fy - 0.10, 1.35), (1.35, 0.1, 2.2)); b.box('board', (0, fy - 0.13, 1.30), (1.2, 0.06, 2.05))
    for sx in (-1, 1): b.box('white', (sx * 1.02, fy - 0.35, 1.35), (0.14, 0.7, 2.3)); b.box('white', (sx * 0.80, fy - 0.24, 4.5), (0.12, 0.5, 1.05))
    b.box('hole', (0, fy - 0.03, 4.5), (1.1, 0.1, 0.95)); b.slats('dark', -0.45, 0.45, 4.05, 4.95, fy - 0.10, 0.15, 0.05)
    b.roof(-1.3, 1.3, fy, 3.05, fy - 0.95, 2.72, courses=3); b.box('white', (0, fy - 0.04, 3.75), (w + 0.1, 0.16, 0.14)); b.box('white', (0, 0, H - 0.12), (w + 0.30, d + 0.30, 0.28))
    rise = 1.75
    c = Capture(); c.__enter__(); rb = MB('v2kuraroof')
    for sy in (-1, 1): rb.roof(-d / 2 - 0.55, d / 2 + 0.55, 0, H + rise, sy * (w / 2 + 0.6), H - 0.02, sag=0.06)
    rb.box('ridge', (0, 0, H + rise + 0.12), (d + 1.2, 0.34, 0.2)); rb.box('mortar', (0, 0, H + rise + 0.24), (d + 1.2, 0.28, 0.06)); rb.bar('ridge', (-d / 2 - 0.65, 0, H + rise + 0.36), (d / 2 + 0.65, 0, H + rise + 0.36), 0.12, 8)
    rb.finish(); c.__exit__()
    for o in c.objs: o.rotation_euler = (0, 0, math.pi / 2)
    b.quads('white', [(-w / 2, fy, H), (w / 2, fy, H), (0, fy, H + rise - 0.05), (-w / 2, -fy, H), (w / 2, -fy, H), (0, -fy, H + rise - 0.05)], [(0, 1, 2), (4, 3, 5)])
    b.bar('black', (0, fy - 0.06, H + 0.55), (0, fy - 0.01, H + 0.55), 0.42, 18); b.bar('white', (0, fy - 0.08, H + 0.55), (0, fy - 0.03, H + 0.55), 0.30, 18)
    b.finish()

if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2].split(','); inklib.FOG[:] = [30, 1400, 0.86]
    districts.machiya = machiya2; models.machiya = machiya2
    root = bpy.data.collections.new('ShopLib'); sc.collection.children.link(root)
    for n in names:
        with Capture() as cp:
            if n == 'kura': kura2()
            elif n in models.VARIANTS: machiya2(**models.VARIANTS[n][1])
            else: f, kw = districts.BUILDINGS[n][:2]; f(**kw)
        bpy.context.view_layer.update(); bymat = {}; objs = cp.objs
        keep = [o for o in objs if o.type == 'MESH' and (not o.data.materials or o.name.startswith('noline'))]
        for o in objs:
            if o.type == 'MESH' and o not in keep: bymat.setdefault(o.data.materials[0].name, []).append(o)
        for mn, group in bymat.items():
            bpy.ops.object.select_all(action='DESELECT')
            for o in group:
                if o.parent: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
                o.select_set(True)
            bpy.context.view_layer.objects.active = group[0]
            if len(group) > 1: bpy.ops.object.join()
            group[0].name = f'{n}_{mn}'; keep.append(group[0])
        root.children.link(models.to_collection('lib_' + n, keep))
    for i, o in enumerate(o for o in bpy.data.objects if o.type == 'MESH'): o.pass_index = (20000 + i % 10000) if o.name.startswith(('noline', 'petal')) else (1 + (i * 37) % 19000)
    bpy.ops.wm.save_as_mainfile(filepath=out); print('v2 models', len(names), 'objects', len(bpy.data.objects))
