# Set 10: mountain pass road (blueprint: Higgsfield "road" plate): a stone-edged road on a ledge with a rock cliff and cedars
# on one side and a drop to a misty valley on the other, a roadside tea stall with a red parasol, stone Jizo statues with red
# bibs, a waterfall falling into a pool and a plank bridge over the stream, cedars, mountains.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(10)
FOG[:] = [12, 150, 0.84]

def jizo(name, x, y, s=1.0, rot=0.0):
    st = ink('jizostone', (0.66, 0.66, 0.63), shade=0.4, grain='stone'); red = ink('bib', (0.80, 0.26, 0.19), shade=0.25, wash=0.15)
    with Capture() as cp:
        cyl(name + 'base', (0, 0, 0.08 * s), 0.26 * s, 0.16 * s, st, seg=8)
        cyl(name + 'lotus', (0, 0, 0.2 * s), 0.2 * s, 0.08 * s, st, seg=10, r2=0.24 * s)
        cyl(name + 'body', (0, 0, 0.45 * s), 0.17 * s, 0.42 * s, st, seg=12, r2=0.13 * s)
        sphere(name + 'head', (0, 0, 0.77 * s), 0.12 * s, st, scale=(1, 0.95, 1.05), sub=2)
        cyl(name + 'bib', (0, -0.02 * s, 0.56 * s), 0.16 * s, 0.14 * s, red, seg=12, r2=0.11 * s)
        cyl(name + 'hat', (0, 0, 0.9 * s), 0.0 * s + 0.2 * s, 0.07 * s, red, seg=12, r2=0.05 * s)
    group(cp.objs, (x, y, 0), (0, 0, rot), name)

def build():
    road = ink('roadearth', (0.84, 0.79, 0.68), wash=0.15, shade=0.06, grain='plaster')
    grass = ink('slopegrass', (0.74, 0.78, 0.66), wash=0.2, shade=0.08)
    rock = ink('cliffrock', (0.60, 0.60, 0.58), shade=0.45, grain='stone'); rockD = ink('cliffrockD', (0.48, 0.49, 0.48), shade=0.45, grain='stone')
    wd = ink('wood', C['wood'], shade=0.3, grain='wood'); dk = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    rs = random.Random(5)
    # road ledge (x -3..2.6) with the valley drop on the right (+x)
    box('ledge', (-20, 20, -0.05), (46, 120, 0.1), grass)
    box('road', (-0.3, 20, -0.03), (3.4, 120, 0.08), road)
    for i in range(60):
        y = -12 + i * 1.6; box(f'curb{i}', (2.35, y, 0.12), (0.4, 1.4, 0.28), rock if i % 2 else rockD, rot=(0, 0, rs.uniform(-.05, .05)))
    box('retaining', (2.5, 20, -6.2), (0.6, 120, 12.4), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
    box('valley', (60, 60, -12.1), (120, 200, 0.2), ink('valley', (0.74, 0.79, 0.70), wash=0.2, shade=0.05))
    vs, fs = [], []
    for i in range(41):  # river winding through the valley
        t = i / 40; y = -20 + t * 200; x = 30 + 14 * math.sin(t * 6.0); w = 2.5 + 2 * t
        vs += [(x - w, y, -11.95), (x + w, y, -11.95)]
        if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    poly('river', vs, fs, ink('river', (0.70, 0.78, 0.82), shade=0.0, grain='water'))
    for k, (x, y, h, w) in enumerate([(55, 95, 10, 25), (85, 70, 16, 35), (30, 140, 22, 50), (100, 130, 30, 45)]):
        ridge(f'vhill{k}', x - w, x + w, y, 0, [(x, w * 0.5, h)], mtn_mat(f'vhill{k}', (0.60, 0.66, 0.62) if k < 2 else (0.66, 0.70, 0.72), h, -12), 50 + k, n=50, z0=-13)
    # cliff on the left: piled rock masses rising away from the road, cedars on top
    for i in range(46):
        y = -14 + i * 2.2 + rs.uniform(-0.5, 0.5)
        for j in range(3):
            x = -3.6 - j * 2.2 - rs.uniform(0, 0.8); h = 2.2 + j * 2.8 + rs.uniform(0, 1.8)
            sphere(f'cliff{i}_{j}', (x, y, h * 0.45), 1.5 + j * 0.4, rock if (i + j) % 3 else rockD, scale=(0.9, 1.1, h / 3.0), sub=2)
    for i in range(16):
        tree(-9.5 - rs.uniform(0, 4), -10 + i * 4.5, rs.uniform(1.1, 1.5), 'sugi', seed=300 + i, z=7.5)
    for i, y in enumerate([-6, 1.5, 12, 18, 40, 47]): tree(rs.choice((-3.2, -3.5)), y + rs.uniform(-1, 1), rs.uniform(0.9, 1.15), 'sugi', seed=330 + i)
    leaves('noline_grass', [(rs.uniform(-3.4, -2.0), rs.uniform(-12, 60), 0.02) for _ in range(140)], ink('tuft', (0.48, 0.60, 0.44), shade=0.2), n=6, L=0.4, W=0.03, seed=7)
    # waterfall at y 30: a tall cliff face, falling water with streaks, pool, stream under a plank bridge
    for k, (x, y, z, r_, sc_) in enumerate([(-7.6, 31, 5.2, 3.6, (1, 1.15, 1.9)), (-7.0, 27.4, 4.0, 2.5, (1, 1.0, 1.9)), (-7.0, 34.6, 4.4, 2.6, (1, 1.0, 1.9)), (-6.2, 28.6, 1.4, 1.7, (1, 1, 1.2)), (-6.1, 33.5, 1.3, 1.6, (1, 1, 1.2)), (-8.4, 31, 10.6, 2.6, (1.2, 1.6, .8))]): crag(f'fall_cliff{k}', (x, y, z), r_, rockD if k % 2 else rock, scale=sc_, sub=3)
    for i in range(9): sphere(f'fallrock{i}', (-4.3 + rs.uniform(-0.5, 0.4), (29.2 - rs.uniform(0, .6) if i % 2 else 32.8 + rs.uniform(0, .6)), rs.uniform(0.1, 1.0)), rs.uniform(0.45, 0.8), rock, scale=(1, 1, 0.9), sub=2)
    water = ink('fallwater', (0.90, 0.945, 0.965), shade=0.10, wash=0.06, grain='fall')
    def curtain(name, y0, w0, w1, z1, z0, x0, out, ph):      # one fall: leaves the lip, bows out, frays towards the pool
        nu, nv = 13, 40; vs = []; fs = []
        for i in range(nv):
            t = i / (nv - 1); z = z1 + (z0 - z1) * t; w = w0 + (w1 - w0) * t; w *= 1 + 0.10 * math.sin(t * 17 + ph) + 0.06 * math.sin(t * 41 + ph * 2)
            for j in range(nu): u = j / (nu - 1) - 0.5; vs.append((x0 + out * (1 - (1 - t) ** 2.2) + 0.10 * math.cos(u * 3.1) + 0.045 * math.sin(u * 23 + ph + t * 3), y0 + u * w + 0.05 * math.sin(t * 9 + ph), z))
            if i: fs += [((i - 1) * nu + j, (i - 1) * nu + j + 1, i * nu + j + 1, i * nu + j) for j in range(nu - 1)]
        poly(name, vs, fs, water, smooth=True)
    curtain('noline_fall', 31, 0.95, 1.55, 11.2, 0.05, -5.9, 1.75, 0.3); curtain('noline_fallb', 30.1, 0.30, 0.46, 8.2, 0.1, -5.35, 0.95, 1.9); curtain('noline_fallc', 32.1, 0.22, 0.40, 6.6, 0.1, -5.25, 0.80, 4.0)
    wm = ink('streak', (0.97, 0.98, 0.98), shade=0.0)
    for k in range(14):
        ob = box(f'noline_streak{k}', (-4.4, 30.35 + k * 0.1, 10), (0.02, 0.035, 1.6), wm)
        f0 = 1 + (k * 7) % 24
        for f, z in ((f0, 10.5), (f0 + 24, -0.5)): ob.location = (-4.38, 30.35 + k * 0.095, z); ob.keyframe_insert('location', frame=f)
        try:
            for fc in curves(ob):
                fc.modifiers.new('CYCLES')
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except AttributeError: pass
    cyl('pool', (-3.6, 31, 0.0), 1.8, 0.04, ink('pool', (0.72, 0.80, 0.84), shade=0.0, grain='water'), seg=20)
    for k in range(9): sphere(f'noline_spray{k}', (-3.9 + 0.16 * (k % 4), 30.0 + 0.25 * k, 0.32 + 0.12 * (k % 3)), 0.55, puff_mat('spray', (0.95, 0.97, 0.98), 0.75), scale=(1, 1, 0.6), sub=2)
    box('stream', (0.5, 31, -0.04), (8.0, 1.6, 0.06), ink('stream', (0.72, 0.80, 0.84), shade=0.0, grain='water'))
    box('bridge', (-0.3, 31, 0.18), (3.0, 2.6, 0.12), wd)
    for k in range(8): box(f'plank{k}', (-0.3, 29.85 + k * 0.33, 0.25), (3.0, 0.02, 0.02), dk)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(f'bpost{sx}{sy}', (-0.3 + sx * 1.45, 31 + sy * 1.2, 0.5), 0.07, 0.8, dk, seg=8)
        seg(f'brail{sx}', (-0.3 + sx * 1.45, 29.8, 0.85), (-0.3 + sx * 1.45, 32.2, 0.85), 0.04, wd, segs=2)
    # roadside tea stall on a widened ledge (x 2.4..7) at y 14
    box('stall_deck', (4.9, 14, 0.0), (5.0, 5.0, 0.24), wd)
    for k in range(4): cyl(f'deckpost{k}', (2.8 + k * 1.4, 11.7, -5.5), 0.12, 11, dk, seg=8)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'stall_p{sx}{sy}', (4.9 + sx * 2.1, 14 + sy * 1.9, 1.3), (0.12, 0.12, 2.6), dk)
    box('stall_back', (4.9, 15.9, 1.3), (4.3, 0.06, 2.6), ink('reedscreen', (0.70, 0.62, 0.48), shade=0.3, grain='thatch'))
    gable_roof('stall_roof', 4.9, 14, 4.6, 4.2, 2.6, 0.9, 0.5, ink('shingle', (0.45, 0.42, 0.38), shade=0.35, grain='wood'), axis='x')
    for k in range(3): box(f'noren{k}', (3.4 + k * 0.6, 12.0, 2.25), (0.55, 0.02, 0.6), ink('noren', (0.30, 0.38, 0.55), shade=0.2))
    red = ink('mosen', (0.80, 0.26, 0.19), shade=0.25, wash=0.12)
    for i, (x, y) in enumerate([(3.6, 12.9), (5.9, 13.2)]):
        box(f'bench{i}', (x, y, 0.55), (1.6, 0.6, 0.06), wd); box(f'benchcloth{i}', (x, y, 0.59), (1.5, 0.62, 0.02), red)
        for sx in (-1, 1): box(f'benchleg{i}{sx}', (x + sx * 0.7, y, 0.38), (0.06, 0.5, 0.34), dk)
    px, py, pr = 1.45, 12.9, 1.05   # parasol at the roadside corner, clear of the roof and of the view of the benches
    seg('para_pole', (px, py, 0.1), (px, py, 2.62), 0.03, dk, segs=2)
    cyl('parasol', (px, py, 2.45), pr, 0.34, ink('parasol', (0.82, 0.28, 0.20), shade=0.3), seg=24, r2=0.06, caps=False)
    for k in range(24): seg(f'para_rib{k}', (px, py, 2.61), (px + pr * math.cos(k * 0.2618), py + pr * math.sin(k * 0.2618), 2.27), 0.008, dk, segs=2)
    cyl('stove', (6.4, 15.2, 0.45), 0.3, 0.5, ink('clay', (0.66, 0.56, 0.46), shade=0.3), seg=10)
    sphere('kettle', (6.4, 15.2, 0.85), 0.2, INK(), scale=(1, 1, 0.8), sub=2)
    for k in range(4):
        sm = sphere(f'noline_steam{k}', (6.4, 15.2, 1.0), 0.12, puff_mat('steam', (0.94, 0.94, 0.94), 0.5), sub=2)
        f0 = 1 + k * 12
        for f, z, sc_, al in ((f0 - 48, 1.0, 0.5, 1.0), (f0, 2.2, 2.0, 0.0)):
            sm.color = (1, 1, 1, al); sm.keyframe_insert('color', frame=f)
            sm.location = (6.4 + 0.1 * k, 15.2, z); sm.scale = (sc_, sc_, sc_); sm.keyframe_insert('location', frame=f); sm.keyframe_insert('scale', frame=f)
        try:
            for fc in curves(sm): fc.modifiers.new('CYCLES')
        except AttributeError: pass
    box('sign', (2.6, 12.2, 1.9), (0.05, 0.4, 1.0), ink('signboard', (0.80, 0.72, 0.58), shade=0.2, grain='wood'))
    for k in range(3): box(f'signch{k}', (2.57, 12.2, 2.2 - k * 0.28), (0.01, 0.16, 0.16), INK())
    # Jizo statues and a stone road marker
    for i, (x, y) in enumerate([(-2.3, 5.8), (-2.55, 6.5), (-2.25, 7.2)]): jizo(f'jizo{i}', x, y, 0.95 - 0.05 * i, 0.3)
    box('marker', (-2.5, 9.0, 0.7), (0.3, 0.3, 1.4), ink('markerstone', (0.70, 0.70, 0.67), shade=0.35, grain='stone'))
    for k in range(4): box(f'markerch{k}', (-2.34, 9.0, 1.1 - k * 0.22), (0.01, 0.12, 0.14), INK())
    sphere('noline_offering', (-2.0, 6.4, 0.05), 0.08, ink('offer', (0.95, 0.85, 0.55), shade=0.1), sub=1)
    mountains(y=210, scale=1.0)
    rv = random.Random(77)
    for i in range(22): tree(rv.uniform(12, 60), rv.uniform(30, 100), rv.uniform(1.2, 2.0), rv.choice(('sugi', 'pine', 'leaf')), seed=500 + i, z=-12)
    pad = ink('valleypaddy', (0.78, 0.84, 0.82), shade=0.0, grain='water')
    for i in range(14): box(f'vpaddy{i}', (rv.uniform(14, 50), rv.uniform(25, 90), -11.97), (rv.uniform(3, 6), rv.uniform(2, 4), 0.02), pad)
    for i in range(5):
        x, y = rv.uniform(18, 45), rv.uniform(40, 85); box(f'vhouse{i}', (x, y, -11.2), (2.2, 1.6, 1.6), ink('mudwall', (0.74, 0.66, 0.54), shade=0.3))
        gable_roof(f'vhroof{i}', x, y, 2.2, 1.6, -10.4, 1.0, 0.3, ink('thatch', C['thatch'], shade=0.4, grain='thatch'))

SHOTS = {
    'road':      [(0, (0.4, -9.0, 1.7), (-0.5, 40, 3.0), 26), (1, (0.3, -6.5, 1.7), (-0.5, 40, 3.2), 26)],
    'tea_stall': [(0, (-1.9, 6.4, 1.5), (5.0, 14.5, 1.3), 28), (1, (-1.7, 7.2, 1.5), (5.0, 14.8, 1.3), 28)],
    'waterfall': [(0, (1.8, 23.5, 1.0), (-4.5, 31, 5.0), 24), (1, (1.6, 24.6, 1.0), (-4.5, 31, 5.4), 24)],
    'bridge':    [(0, (2.0, 25.5, 0.9), (-1.0, 31, 0.8), 26), (1, (1.6, 26.3, 0.9), (-1.0, 31.2, 0.8), 26)],
    'jizo':      [(0, (0.8, 3.6, 0.55), (-2.4, 6.6, 0.5), 34), (1, (0.6, 4.2, 0.55), (-2.4, 6.8, 0.5), 34)],
    'vista':     [(0, (1.6, 17.5, 1.7), (30, 70, -10.0), 26), (1, (1.4, 19.0, 1.8), (32, 74, -10.0), 26)],
}

def cast(shot):
    sprite('traveller', 'merchant', [(1, (3.7, 12.6, 0.12))], anim='kneel', height=1.6)
    sprite('server', 'woman', [(1, (5.9, 14.6, 0.12))], anim='stand', height=1.55, mirror=True)
    walk('walker', 'samurai', -2.6, 11.3, 1, NF, height=1.66)
    sprite('pilgrim', 'monk', [(1, (-1.0, 6.6))], anim='stand', height=1.62, mirror=True)
    sprite('porter', 'farmer', [(1, (-1.6, 31.0, 0.24)), (NF, (-1.6 + SPEED * NF / FPS, 31.0, 0.24))], anim='walk', height=1.6, phase=6)
    petals(40, region=(-4, 6, 0, 34, 3, 8), col=(0.85, 0.55, 0.30), seed=44, size=0.07)

if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'pass'))
