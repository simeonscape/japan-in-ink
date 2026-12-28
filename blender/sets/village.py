# Set 3: rice-field village (blueprint: Higgsfield "field" + "village" plates): terraced paddies, thatched farmhouses,
# a turning water wheel, bamboo, a scarecrow. A farmer walks the dike with a child running after him.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(8)
FOG[:] = [14, 160, 0.85]

BODY = r'''
dike = ink('dike', (0.78, 0.80, 0.68), wash=0.18, shade=0.25)
earth = ink('earth', (0.80, 0.74, 0.64), wash=0.14, shade=0.2)
paddy = ink('paddy', (0.55, 0.71, 0.77), shade=0.0, wash=0.06, grain='water')
seedM = ink('seedling', (0.40, 0.62, 0.30), shade=0.2, wash=0.15)
thatch = ink('thatch', C['thatch'], shade=0.4, grain='thatch', wash=0.12)
thatch2 = ink('thatch2', (0.50, 0.44, 0.34), shade=0.4, grain='thatch', wash=0.12)
wood = ink('wood', C['wood'], shade=0.3, grain='wood'); dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
mud = ink('mudwall', (0.74, 0.66, 0.54), shade=0.3, grain='plaster')
bamb = ink('bamboo', (0.56, 0.66, 0.50), shade=0.3, wash=0.1); bambL = ink('bambooleaf', (0.42, 0.56, 0.44), shade=0.3, wash=0.2)

box('ground', (0, 40, -0.6), (240, 200, 1.0), earth)
box('near_grass', (0, -12, -0.12), (240, 18, 0.2), ink('grass', (0.78, 0.81, 0.68), wash=0.2, shade=0.05))
rg = random.Random(12)
leaves('noline_tufts', [(rg.uniform(-10, 22), rg.uniform(-6.5, -3.0), 0.05) for _ in range(60)], ink('tuft', (0.46, 0.58, 0.42), shade=0.2), n=7, L=0.45, W=0.03, seed=3)
# terraces: rows of paddies stepping up away from the camera, separated by grassy dikes
levels = [(-2.0, 9.0, 0.0), (9.5, 18.0, 0.7), (18.5, 26.0, 1.4), (26.5, 33.0, 2.1)]
for k, (y0, y1, z) in enumerate(levels):
    box(f'terr{k}', (0, (y0 + y1) / 2, z - 0.55), (120, y1 - y0, 1.0), earth)
    box(f'water{k}', (0, (y0 + y1) / 2, z - 0.02), (120, y1 - y0 - 0.2, 0.02), paddy)
    box(f'dike{k}', (0, y1 + 0.25, z + 0.18), (120, 0.75, 0.42 + 0.7), dike)
    for i in range(0, 120, 24): box(f'dikex{k}{i}', (-60 + i + 12, (y0 + y1) / 2, z + 0.12), (0.55, y1 - y0, 0.3), dike)  # cross dikes
# seedlings: one mesh per paddy, rows of tufts (drawn without outlines so they read as brush flicks)
def seedlings(name, x0, x1, y0, y1, z, step=0.45):
    vs, fs = [], []; r = random.Random(ord(name[-1]))
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            n = r.randint(5, 8); cx, cy = x + r.uniform(-.05, .05), y + r.uniform(-.05, .05)
            for b in range(n):   # a tuft of slim blades that bend over at the tip
                a = b * 6.283 / n + r.uniform(-.4, .4); h = r.uniform(.24, .40); out = r.uniform(.03, .15); w_ = r.uniform(.005, .008); ux, uy = math.cos(a), math.sin(a); i = len(vs)
                for t, q in ((0, 1), (.55, .9)): c_ = (cx + ux * (.012 + out * t * t), cy + uy * (.012 + out * t * t), z + h * (t - .12 * t * t)); vs += [(c_[0] - uy * w_ * q, c_[1] + ux * w_ * q, c_[2]), (c_[0] + uy * w_ * q, c_[1] - ux * w_ * q, c_[2])]
                vs.append((cx + ux * (.012 + out), cy + uy * (.012 + out), z + h * .88)); fs += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 4)]
            x += step
        y += step
    poly('noline_' + name, vs, fs, seedM)
seedlings('s0', -14, 14, 3.4, 8.6, 0.0)
seedlings('s1', -14, 14, 9.9, 17.6, 0.7, step=0.55)

# scarecrow
seg('kak_post', (3.6, 6.2, -0.2), (3.6, 6.2, 1.7), 0.04, wood); seg('kak_arm', (2.9, 6.2, 1.35), (4.3, 6.2, 1.35), 0.035, wood)
box('kak_robe', (3.6, 6.2, 1.12), (0.55, 0.1, 0.6), ink('kakrobe', (0.40, 0.48, 0.60), shade=0.3), rot=(0, 0.06, 0))
sphere('kak_head', (3.6, 6.2, 1.78), 0.14, ink('sack', (0.88, 0.84, 0.74), shade=0.2), sub=2)
cyl('kak_hat', (3.6, 6.2, 1.95), 0.42, 0.18, ink('straw', C['straw'], shade=0.3, grain='thatch'), seg=14, r2=0.03)

def minka(name, cx, cy, z, w=9.0, d=6.5, rot=0.0):
    """Farmhouse: mud and timber walls, lattice windows, a steep thick thatched hip roof with a ridge cap."""
    with Capture() as cp:
        box(name + '_plinth', (0, 0, z + 0.2), (w + 0.4, d + 0.4, 0.4), ink('stonebase', C['stone2'], shade=0.3, grain='stone'))
        box(name + '_walls', (0, 0, z + 1.6), (w, d, 2.4), mud)
        for i in range(6): box(f'{name}_post{i}', (-w / 2 + i * w / 5, -d / 2 - 0.02, z + 1.6), (0.16, 0.1, 2.4), dark)
        box(name + '_beam', (0, -d / 2 - 0.03, z + 2.65), (w, 0.12, 0.2), dark)
        box(name + '_door', (-w * 0.25, -d / 2 - 0.04, z + 1.35), (1.6, 0.06, 1.9), ink('doorgap', (0.26, 0.24, 0.23), shade=0.05))
        for q in range(9): box(f'{name}_lat{q}', (w * 0.15 + q * 0.16, -d / 2 - 0.07, z + 1.7), (0.05, 0.04, 1.0), wood)
        box(name + '_engawa', (0, -d / 2 - 0.55, z + 0.55), (w, 1.0, 0.1), wood)
        # thatch: a thick hip roof plus a small gable on top (irimoya), very steep
        hip_roof(name + '_th', 0, 0, w, d, z + 2.8, 3.6, 1.3, thatch, flare=0.0, ribs=False)
        box(name + '_ridgecap', (0, 0, z + 6.55), (w * 0.62, 0.9, 0.5), thatch2)
        for k in range(5): box(f'{name}_umanori{k}', (-w * 0.25 + k * w * 0.125, 0, z + 6.85), (0.12, 1.2, 0.18), dark)
        for sx in (-1, 1): poly(f'{name}_smoke{sx}', [(sx * w * 0.31, -0.4, z + 6.3), (sx * w * 0.31, 0.4, z + 6.3), (sx * w * 0.31, 0, z + 6.8)], [(0, 1, 2)], dark)
    return group(cp.objs, (cx, cy, 0), (0, 0, rot), name)
minka('house1', -9.0, 40.0, 2.1, rot=0.1)
minka('house2', 6.5, 43.0, 2.1, w=8, d=6, rot=-0.15)
minka('house3', 20.0, 52.0, 2.1, w=7, d=5.5, rot=0.25)
minka('house4', -22.0, 55.0, 2.1, w=8, d=6, rot=-0.3)
box('village_ground', (0, 55, 1.6), (200, 40, 1.0), earth)

# water wheel turning beside the first house, fed by a wooden flume
def waterwheel(cx, cy, z, R=1.9):
    with Capture() as cp:
        for sx in (-0.35, 0.35):
            for k in range(24):
                a0, a1 = k / 24 * 6.283, (k + 1) / 24 * 6.283
                seg(f'ww_rim{sx}{k}', (sx, math.cos(a0) * R, math.sin(a0) * R), (sx, math.cos(a1) * R, math.sin(a1) * R), 0.06, wood, segs=4)
            for k in range(8):
                a = k / 8 * 6.283; seg(f'ww_sp{sx}{k}', (sx, 0, 0), (sx, math.cos(a) * R, math.sin(a) * R), 0.05, wood, segs=4)
        for k in range(16):
            a = k / 16 * 6.283; box(f'ww_pad{k}', (0, math.cos(a) * (R + 0.05), math.sin(a) * (R + 0.05)), (0.75, 0.05, 0.38), dark, rot=(a, 0, 0))
        seg('ww_axle', (-0.7, 0, 0), (0.7, 0, 0), 0.12, dark)
    wheel = group(cp.objs, (cx, cy, z), (0, 0, 0), 'wheel')
    wheel.rotation_euler = (0, 0, 0.0); wheel.keyframe_insert('rotation_euler', frame=1)
    wheel.rotation_euler = (-math.radians(150), 0, 0); wheel.keyframe_insert('rotation_euler', frame=NF)
    try:
        for fc in wheel.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    except AttributeError: pass
    for sx in (-1, 1): box(f'ww_frame{sx}', (cx + sx * 0.8, cy, z - 0.4), (0.15, 0.2, 2.8), dark)
    box('flume', (cx, cy - R - 2.5, z + R + 0.25), (0.6, 5.0, 0.25), wood); box('flume_w', (cx, cy - R - 2.5, z + R + 0.35), (0.45, 5.0, 0.05), paddy)
    for k in range(3): seg(f'flume_leg{k}', (cx, cy - R - 4.5 + k * 1.5, 2.1), (cx, cy - R - 4.5 + k * 1.5, z + R + 0.15), 0.06, dark)
waterwheel(-3.2, 36.2, 3.9)

# bamboo grove on the left
rb = random.Random(4)
for i in range(46):
    x, y = rb.uniform(-26, -11), rb.uniform(14, 40); h = rb.uniform(9, 14); zb = 0.7 if y < 18 else (1.4 if y < 26 else 2.1)
    lean = Vector((rb.uniform(-0.05, 0.05), rb.uniform(-0.05, 0.05), 1)).normalized()
    p0 = Vector((x, y, zb)); p1 = p0 + lean * h
    seg(f'bam{i}', p0, p1, 0.09, bamb, segs=6)
    for k in range(1, int(h / 1.2)): cyl(f'bamn{i}_{k}', tuple(p0 + lean * k * 1.2), 0.105, 0.05, ink('bamnode', (0.40, 0.48, 0.36), shade=0.2), seg=6)
    leaves(f'baml{i}', [tuple(p1 - lean * rb.uniform(0, 4.0) + Vector((rb.uniform(-.8, .8), rb.uniform(-.8, .8), 0))) for k in range(5)], bambL, n=16, seed=i)
for i, (x, y, s, k) in enumerate([(14, 30, 1.4, 'leaf'), (27, 44, 1.6, 'pine'), (-3, 58, 1.5, 'leaf'), (34, 62, 1.8, 'pine'), (9, 9.5, 1.0, 'sakura')]):
    tree(x, y, s, k, seed=600 + i, z=[1.4, 2.1, 2.1, 2.1, 0.7][i])
mountains(y=200, scale=0.8)
ridge('hills', -150, 150, 110, 6, [(-60, 30, 16), (20, 25, 14), (80, 35, 18)], mtn_mat('hills', (0.52, 0.62, 0.55), 22, 0), 7)

box('near_path', (0, -1.6, -0.1), (120, 2.2, 0.4), dike)
'''
def build():
    exec(BODY, globals())

def cast(shot):
    walk('farmer', 'farmer', -3.8, -1.4, 1, NF, height=1.62, phase=0)
    sprite('child', 'child', [(1, (-6.0, -1.0)), (NF, (-6.0 + 1.85 * NF / FPS, -1.0))], anim='run', height=1.15, phase=4)
    sprite('woman_k', 'woman', [(1, (-6.5, 34.2, 2.1))], anim='kneel', height=1.55)
    walk('merchant', 'merchant', 9.0, 31.0, 1, NF, dirn=-1, height=1.62, phase=6)
    sprite('farmer2', 'farmer', [(1, (1.5, 13.4, 0.7))], anim='bow', height=1.62)
    petals(30, region=(-8, 10, -4, 12, 3, 7), seed=41)

SHOTS = {
    'terraces':  [(0, (-4.2, -11.0, 3.4), (-3.0, 40, 2.4)), (1, (-1.0, -10.8, 3.6), (0.0, 40, 2.4))],
    'dike_walk': [(0, (-3.0, -6.0, 1.2), (-2.0, 30, 2.0)), (1, (0.5, -6.0, 1.2), (1.5, 30, 2.0))],
    'paddy_low': [(0, (2.0, 3.2, 0.35), (1.0, 30, 2.0)), (1, (2.4, 4.2, 0.4), (1.0, 30, 2.4))],
    'waterwheel': [(0, (3.0, 29.0, 3.2), (-8.0, 40, 4.2)), (1, (1.5, 30.0, 3.2), (-8.0, 40, 4.4))],
    'bamboo':    [(0, (-16.0, 8.5, 1.6), (-19, 30, 6.0)), (1, (-15.0, 9.5, 1.7), (-19, 30, 7.0))],
    'aerial':    [(0, (12, -18, 22), (-2, 30, 2)), (1, (4, -20, 20), (-2, 30, 2))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'village'))
