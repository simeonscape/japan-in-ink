# Set 1: castle across the moat (blueprint: Higgsfield "castle" plate). Soldiers patrol the moat path, a samurai watches.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(3)
FOG[:] = [25, 260, 0.75]

BODY = r'''
ground = ink('ground', C['ground'], wash=0.07, shade=0.05)
grass = ink('grass', (0.80, 0.84, 0.74), wash=0.12, shade=0.05)
stoneM = ink('ishigaki', C['stone'], shade=0.4, grain='stone', wash=0.14)
stoneD = ink('ishigaki2', C['stone2'], shade=0.4, grain='stone', wash=0.14)
white = ink('castle_white', C['white'], shade=0.32, grain='plaster', wash=0.06)
tile = ink('ctile', (0.36, 0.40, 0.46), shade=0.3)
dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
water = ink('moat', (0.66, 0.74, 0.76), shade=0.0, wash=0.05, grain='water')

# near bank (path) and far bank
box('near_bank', (0, -10, -0.5), (160, 30, 1.0), ground)
box('water', (0, 11, -1.4), (160, 12, 0.1), water)
for i in range(60):  # stone edge of the near bank
    box(f'edge{i}', (-60 + i * 2.02, 5.1, -0.45), (2.0, 0.5, 0.9), stoneD)

def ishigaki(name, cx, cy, w, d, h, z0=0.0, batter=0.22, layers=10, mat=stoneM):
    """Curved battered stone base: wider at the bottom, the curve steepens toward the top."""
    vs, fs = [], []
    for k in range(layers + 1):
        t = k / layers; inset = batter * h * (1 - t) ** 1.6 - batter * h * 0.0
        hw, hd, z = w / 2 + inset, d / 2 + inset, z0 + h * t
        vs += [(cx - hw, cy - hd, z), (cx + hw, cy - hd, z), (cx + hw, cy + hd, z), (cx - hw, cy + hd, z)]
        if k:
            a, b = 4 * (k - 1), 4 * k
            for q in range(4): fs.append((a + q, a + (q + 1) % 4, b + (q + 1) % 4, b + q))
    fs.append((len(vs) - 4, len(vs) - 3, len(vs) - 2, len(vs) - 1))
    return poly(name, vs, fs, mat)

def windows(name, cx, cy, w, d, z, n, face='front', size=(0.55, 0.7)):
    for i in range(n):
        x = cx - w / 2 + w * (i + 0.5) / n
        box(f'{name}_w{i}', (x, cy - d / 2 - 0.02, z), (size[0], 0.06, size[1]), ink('winink', (0.22, 0.21, 0.21), shade=0.05))
        for q in range(3): box(f'{name}_wl{i}{q}', (x - size[0] / 3 + q * size[0] / 3, cy - d / 2 - 0.06, z), (0.05, 0.03, size[1]), white)

def chidori(name, cx, y_face, w, z0, rise):
    """Small triangular dormer gable on the front slope of a roof."""
    gable_roof(name, cx, y_face, w, 1.6, z0, rise, 0.25, tile, axis='y', ribs=False)
    poly(name + '_tri', [(cx - w / 2, y_face - 0.85, z0), (cx + w / 2, y_face - 0.85, z0), (cx, y_face - 0.85, z0 + rise - 0.1)], [(0, 1, 2)], white)
    box(name + '_gegyo', (cx, y_face - 0.9, z0 + rise - 0.5), (0.35, 0.05, 0.35), ink('gold', (0.80, 0.66, 0.36), shade=0.2))

def keep(cx, cy, base_h=8.0):
    ishigaki('keep_base', cx, cy, 19, 15, base_h, z0=5.0, batter=0.28, layers=14)
    tiers = [(16, 12, 4.2), (13, 10, 3.6), (10.5, 8, 3.2), (8, 6.2, 3.0), (6.4, 5.0, 2.8)]
    z = base_h + 5.0
    for k, (w, d, h) in enumerate(tiers):
        box(f'tier{k}', (cx, cy, z + h / 2), (w, d, h), white)
        box(f'tierband{k}', (cx, cy, z + 0.25), (w + 0.04, d + 0.04, 0.5), ink('lowwall', (0.48, 0.45, 0.42), shade=0.3, grain='wood'))
        windows(f'kw{k}', cx, cy, w * 0.8, d, z + h * 0.55, max(3, int(w / 2.2)))
        for sx in (-1, 1):
            for i in range(max(2, int(d / 2.4))):
                yy = cy - d * 0.4 + d * 0.8 * (i + 0.5) / max(2, int(d / 2.4))
                box(f'kws{k}{sx}{i}', (cx + sx * (w / 2 + 0.02), yy, z + h * 0.55), (0.06, 0.55, 0.7), ink('winink', (0.22, 0.21, 0.21), shade=0.05))
                for q in range(3): box(f'kwsl{k}{sx}{i}{q}', (cx + sx * (w / 2 + 0.06), yy - 0.18 + q * 0.18, z + h * 0.55), (0.03, 0.05, 0.7), white)
        hip_roof(f'kroof{k}', cx, cy, w, d, z + h, 2.0 + 0.15 * k, 1.4, tile, flare=0.55)
        if k in (0, 2): chidori(f'chid{k}', cx, cy - d / 2 + 0.2, w * 0.45, z + h + 0.2, 2.0)
        if k == 1:
            for sx in (-1, 1): chidori(f'chid1{sx}', cx + sx * w * 0.28, cy - d / 2 + 0.2, w * 0.28, z + h + 0.2, 1.5)
        z += h + 0.3
    # shachihoko: golden fish at the ridge ends
    for sx in (-1, 1):
        sphere(f'shachi{sx}', (cx + sx * 2.0, cy, z + 1.95), 0.32, ink('gold', (0.80, 0.66, 0.36), shade=0.2), scale=(0.6, 0.5, 1.3), sub=2)
        seg(f'shachit{sx}', (cx + sx * 2.0, cy, z + 2.3), (cx + sx * 1.7, cy, z + 2.9), 0.18, ink('gold', (0.80, 0.66, 0.36), shade=0.2), r2=0.04)

def wall(name, x0, x1, y, z0, h=2.4):
    box(name, ((x0 + x1) / 2, y, z0 + h / 2), (x1 - x0, 0.5, h), white)
    box(name + '_base', ((x0 + x1) / 2, y - 0.02, z0 + 0.35), (x1 - x0, 0.56, 0.7), ink('lowwall', (0.48, 0.45, 0.42), shade=0.3, grain='wood'))
    gable_roof(name + '_cope', (x0 + x1) / 2, y, x1 - x0, 0.5, z0 + h, 0.45, 0.35, tile, axis='x')
    for i in range(int((x1 - x0) / 3)):  # loopholes (sama): triangles and squares
        x = x0 + 1.5 + i * 3
        box(f'{name}_sama{i}', (x, y - 0.27, z0 + 1.3), (0.28, 0.02, 0.28) if i % 2 else (0.2, 0.02, 0.32), ink('winink', (0.22, 0.21, 0.21), shade=0.05), rot=(0, 0.785 if i % 2 else 0, 0))

def yagura(name, cx, cy, z0, w=7, d=6):
    box(name + '_1', (cx, cy, z0 + 1.8), (w, d, 3.6), white); windows(name + 'w1', cx, cy, w * 0.75, d, z0 + 2.0, 3)
    hip_roof(name + '_r1', cx, cy, w, d, z0 + 3.6, 1.0, 0.9, tile, flare=0.35)
    box(name + '_2', (cx, cy, z0 + 5.4), (w * 0.7, d * 0.7, 2.8), white); windows(name + 'w2', cx, cy, w * 0.5, d * 0.7, z0 + 5.5, 2)
    hip_roof(name + '_r2', cx, cy, w * 0.7, d * 0.7, z0 + 6.8, 1.3, 0.8, tile, flare=0.4)

# far bank: battered stone wall rising out of the moat, white wall with loopholes on top
ishigaki('outer_base', 0, 22, 140, 10, 6.5, z0=-1.5, batter=0.25, layers=10)
wall('outer_wall', -45, -6, 17.2, 5.0)
wall('outer_wall2', 12, 50, 17.2, 5.0)
yagura('ytr_l', -12, 20, 5.0)
yagura('ytr_r', 24, 21, 5.0, w=6, d=5)
# gate tower and bridge
box('gate_stone_l', (3.0, 17.5, 2.0), (2.5, 3.0, 7.0), stoneM); box('gate_stone_r', (9.0, 17.5, 2.0), (2.5, 3.0, 7.0), stoneM)
box('gate_body', (6.0, 17.5, 7.0), (9.0, 4.0, 3.2), white); windows('gatew', 6.0, 17.5, 7, 4, 7.2, 4)
hip_roof('gate_roof', 6.0, 17.5, 9, 4, 8.6, 1.4, 0.9, tile, flare=0.4)
box('gate_door', (6.0, 15.6, 2.2), (3.5, 0.2, 4.2), ink('gatewood', (0.30, 0.27, 0.25), shade=0.25, grain='wood'))
for i in range(6): sphere(f'gate_stud{i}', (4.7 + (i % 3) * 1.3, 15.45, 1.4 + (i // 3) * 1.6), 0.09, INK(), sub=1)
box('bridge', (6.0, 10.5, -0.25), (3.6, 10.5, 0.4), ink('bridge', (0.50, 0.44, 0.38), shade=0.3, grain='wood'))
for i in range(8):
    for sx in (-1, 1): seg(f'brp{i}{sx}', (6 + sx * 1.75, 5.6 + i * 1.4, -1.5), (6 + sx * 1.75, 5.6 + i * 1.4, 0.75), 0.08, dark)
for sx in (-1, 1): seg(f'brrail{sx}', (6 + sx * 1.75, 5.3, 0.75), (6 + sx * 1.75, 15.5, 0.75), 0.06, dark)
for k in range(5): seg(f'brleg{k}', (6, 6.5 + k * 2.2, -1.5), (6, 6.5 + k * 2.2, -0.45), 0.18, dark)

box('inner_ground', (0, 55, 2.5), (160, 66, 5.0), ink('innerground', (0.88, 0.86, 0.80), wash=0.08, shade=0.05))
keep(-2.0, 42.0)
# inner wall between the outer wall and the keep
wall('inner_wall', -20, 14, 28.2, 5.0, h=2.2)
for i, (x, y, s, k) in enumerate([(-26, 25, 1.5, 'pine'), (-6, 27, 1.2, 'pine'), (16, 28, 1.3, 'pine'), (30, 34, 1.6, 'pine'), (-34, 38, 1.7, 'pine'), (-18, 46, 1.4, 'leaf'), (18, 48, 1.5, 'leaf')]):
    tree(x, y, s, k, seed=200 + i, z=5.0)
# near bank: cherry trees, stone lantern, grass verge
for i, (x, y, s) in enumerate([(-9.5, -1.5, 1.25), (12.5, -2.5, 1.35)]): tree(x, y, s, 'sakura', seed=300 + i)
stone_lantern('slan', -6.2, 2.6, 1.0, rot=0.3)
box('verge', (0, -0.5, 0.01), (160, 1.2, 0.02), grass)
mountains(y=260, scale=1.0)

'''
def build():
    exec(BODY, globals())


def cast(shot):
    walk('sold1', 'soldier', -4.2, -9.5, 1, NF, height=1.66, phase=0)
    walk('sold2', 'soldier', -6.0, -9.2, 1, NF, height=1.64, phase=12)
    walk('sold3', 'soldier', 9.0, -3.0, 1, NF, dirn=-1, height=1.64, phase=5)
    sprite('sam', 'samurai', [(1, (-2.35, -15.0))], anim='stand', height=1.70)
    for i, x in enumerate((4.0, 8.0)): sprite(f'guard{i}', 'soldier', [(1, (x, 15.0, 0.05))], anim='stand', height=1.66, mirror=bool(i))
    sprite('lord', 'lord', [(1, (-27.5, 33.2, 5.0))], anim='stand', height=1.66)
    walk('sold4', 'soldier', -24, 30.2, 1, NF, height=1.64, phase=7)
    petals(46, region=(-10, 14, -6, 4, 3, 7), seed=21)

KEEP = (-2.0, 42.0, 20.0)
SHOTS = {
    'wide':      [(0, (-1.4, -21.5, 1.9), (-1.0, 40, 9.5)), (1, (0.4, -17.5, 4.6), (-1.5, 42, 17.5))],
    'moat_low':  [(0, (-22, 3.6, 0.35), (4, 22, 5.5)), (1, (-19, 3.4, 0.45), (6, 22, 6.5))],
    'bridge':    [(0, (6.0, 3.0, 1.55), (6.0, 30, 3.8)), (1, (6.0, 7.5, 1.55), (6.0, 30, 4.2))],
    'keep_hero': [(0, (-34, 30.0, 9.5), (-2.0, 42, 18), 24), (1, (-31, 31.5, 9.0), (-2.0, 42, 19), 24)],
    'rampart':   [(0, (-40, 14.5, 9.5), (-2.0, 40, 14)), (1, (-33, 13.0, 9.0), (-2.0, 40, 15))],
    'aerial':    [(0, (-30, -30, 34), (-2.0, 38, 8)), (1, (-14, -34, 30), (-2.0, 38, 9))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'castle'))
