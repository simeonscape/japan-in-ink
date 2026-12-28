# Set 2: shrine approach (blueprint: Higgsfield "shrine" plate): a tunnel of vermilion torii, stone lanterns, cedars, the hall up the steps.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(5)
FOG[:] = [10, 110, 0.85]

BODY = r'''
moss = ink('moss', (0.80, 0.83, 0.74), wash=0.16, shade=0.05)
gravel = ink('gravel', (0.88, 0.86, 0.80), wash=0.06, shade=0.05)
slab = ink('slab', (0.72, 0.71, 0.68), shade=0.3, wash=0.16)
verm = ink('vermilion', (0.80, 0.36, 0.25), shade=0.3, wash=0.14)
blk = ink('torii_black', (0.16, 0.15, 0.15), shade=0.15)
wood = ink('hallwood', (0.48, 0.40, 0.34), shade=0.3, grain='wood')
dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
bark = ink('roofbark', (0.40, 0.33, 0.29), shade=0.32, grain='thatch')  # hinoki bark roof
white = ink('castle_white', C['white'], shade=0.25, wash=0.04)
rope = ink('rope', (0.84, 0.76, 0.56), shade=0.3, grain='thatch')

box('ground', (0, 20, -0.05), (120, 140, 0.1), moss)
box('gravelpath', (0, 12, 0.005), (4.2, 40, 0.01), gravel)
rr = random.Random(2)
for i in range(40):  # stepping-stone slabs
    y = -6 + i * 0.85; box(f'slab{i}', (rr.uniform(-0.15, 0.15), y, 0.04), (1.6 + rr.uniform(-0.2, 0.2), 0.72, 0.08), slab, rot=(0, 0, rr.uniform(-0.05, 0.05)))

def torii(name, y, w=2.9, h=3.6, scale=1.0):
    w, h = w * scale, h * scale
    for sx in (-1, 1):
        cyl(f'{name}_p{sx}', (sx * w / 2, y, h / 2), 0.17 * scale, h, verm, seg=12, r2=0.14 * scale)
        cyl(f'{name}_b{sx}', (sx * w / 2, y, 0.2 * scale), 0.21 * scale, 0.4 * scale, blk, seg=12)  # black base (kamebara)
    box(f'{name}_nuki', (0, y, h * 0.78), (w + 0.7 * scale, 0.16 * scale, 0.2 * scale), verm)
    box(f'{name}_gaku', (0, y, h * 0.87), (0.2 * scale, 0.14 * scale, h * 0.16), verm)
    # kasagi: the top beam curves up at both ends (three pieces), black cap over vermilion shimaki
    L = (w + 1.4 * scale) / 2
    for k, (a, b) in enumerate([(-L, -L * 0.35), (-L * 0.35, L * 0.35), (L * 0.35, L)]):
        za = h + 0.02 + (0.22 * scale if k == 0 else 0); zb = h + 0.02 + (0.22 * scale if k == 2 else 0)
        seg(f'{name}_shim{k}', (a, y, za), (b, y, zb), 0.12 * scale, verm, segs=4)
        seg(f'{name}_kas{k}', (a * 1.04, y, za + 0.2 * scale), (b * 1.04, y, zb + 0.2 * scale), 0.12 * scale, blk, segs=4)

for i in range(8): torii(f'torii{i}', 1.0 + i * 2.15)
# stone lanterns outside the gates, cedars behind
for i in range(6):
    for sx in (-1, 1): stone_lantern(f'tl{i}{sx}', sx * 2.9, -3.5 + i * 5.2, 0.95, rot=0.0)
rt = random.Random(9)
for i in range(22):
    sx = -1 if i % 2 else 1; x = sx * rt.uniform(4.6, 13); y = rt.uniform(-8, 48)
    tree(x, y, rt.uniform(0.9, 1.25), 'sugi', seed=400 + i)
for i, (x, y) in enumerate([(-10.5, 1.0), (6.2, 9.5), (-6.4, 18)]): tree(x, y, 0.9, 'maple', seed=500 + i)

# steps up to the hall platform
for k in range(10): box(f'step{k}', (0, 27.2 + k * 0.42, 0.11 + k * 0.2), (5.2, 0.44, 0.22 + k * 0.4 * 0 + 0.0001 + 0.22), slab)
box('platform', (0, 37.5, 1.0), (22, 15, 2.0), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
for sx in (-1, 1): stone_lantern(f'big{sx}', sx * 3.6, 30.8, 1.25)
# hall (haiden): raised floor, pillars, lattice doors, deep hipped roof of cypress bark, shimenawa and bell
Z = 2.0
box('hall_floor', (0, 38, Z + 0.7), (12, 8, 0.3), wood)
for i in range(6):
    for j in range(2): cyl(f'hp{i}{j}', (-5.5 + i * 2.2, 34.2 + j * 7.6, Z + 2.2), 0.18, 3.6, verm, seg=10)
for i in range(5):  # lattice doors (shitomido)
    x = -4.4 + i * 2.2; box(f'door{i}', (x, 34.4, Z + 2.3), (2.0, 0.08, 2.9), ink('doorpanel', (0.62, 0.52, 0.44), shade=0.25, grain='wood'))
    for q in range(7): box(f'dl{i}{q}', (x - 0.9 + q * 0.3, 34.33, Z + 2.3), (0.05, 0.05, 2.9), dark)
    for q in range(9): box(f'dh{i}{q}', (x, 34.32, Z + 0.95 + q * 0.33), (2.0, 0.05, 0.05), dark)
box('hall_core', (0, 38.2, Z + 2.3), (11, 7.4, 3.0), ink('hallwall', (0.84, 0.80, 0.72), shade=0.3, grain='plaster'))
box('beam_f', (0, 34.2, Z + 4.05), (12.5, 0.3, 0.35), verm)
for i in range(14): box(f'bracket{i}', (-6 + i * 0.92, 34.0, Z + 4.35), (0.3, 0.5, 0.25), ink('bracket', (0.86, 0.80, 0.66), shade=0.3))
hip_roof('hall_roof', 0, 38, 12, 8, Z + 4.5, 3.6, 2.4, bark, flare=0.7, ribs=False)
# karahafu-ish front gable over the stairs
for k in range(8): box(f'hstep{k}', (0, 33.0 - k * 0.25, Z + 0.62 - k * 0.09), (3.6, 0.26, 0.1), wood)
# shimenawa: a thick sagging straw rope with zigzag paper streamers
pts = [Vector((-3.0 + 6.0 * t, 33.75, Z + 3.85 - 0.55 * math.sin(math.pi * t))) for t in [k / 10 for k in range(11)]]
for k in range(10): seg(f'shime{k}', pts[k], pts[k + 1], 0.16 + 0.1 * math.sin(math.pi * (k + 0.5) / 10), rope, segs=8)
for k, t in enumerate((0.2, 0.4, 0.6, 0.8)):
    p = pts[int(t * 10)]
    for z in range(4): box(f'shide{k}{z}', (p.x + (0.07 if z % 2 else -0.07), p.y - 0.12, p.z - 0.35 - z * 0.2), (0.16, 0.01, 0.2), white)
sphere('bell', (0, 33.6, Z + 3.45), 0.22, ink('brass', (0.72, 0.60, 0.36), shade=0.3), sub=2)
for k in range(3): seg(f'bellrope{k}', (-0.04 + k * 0.04, 33.6, Z + 3.25), (-0.04 + k * 0.04, 33.6, Z + 1.1), 0.03, ink('ropeR', (0.80, 0.28, 0.22), shade=0.2) if k != 1 else white, segs=4)
box('saisen', (0, 32.4, Z + 0.45), (2.2, 0.9, 0.9), dark)
for q in range(8): box(f'saisl{q}', (-0.95 + q * 0.27, 32.4, Z + 0.92), (0.06, 0.8, 0.05), wood)
mountains(y=260)

'''
def build():
    exec(BODY, globals())

Z = 2.0
def cast(shot):
    walk('monk', 'monk', -3.8, 12.3, 1, NF, height=1.62, phase=3)
    sprite('wom_bow', 'woman', [(1, (1.5, 31.3, Z))], anim='bow', height=1.55)
    walk('farmer', 'farmer', 4.0, 21.0, 1, NF, dirn=-1, height=1.62, phase=9)
    sprite('priest', 'scribe', [(1, (-1.6, 31.2, Z))], anim='kneel', height=1.6)
    walk('child', 'child', -6.0, 2.4, 1, NF, height=1.1, phase=2, speed=1.0)
    petals(60, region=(-4, 4, -6, 24, 3, 6.5), col=(0.86, 0.45, 0.30), seed=31, size=0.09)

SHOTS = {
    'approach':  [(0, (0.0, -9.0, 1.55), (0.0, 40, 3.6)), (1, (0.05, -4.0, 1.7), (0.0, 40, 4.0))],
    'tunnel':    [(0, (0.0, 4.0, 1.6), (0.0, 40, 3.2)), (1, (0.1, 9.0, 1.8), (0.0, 40, 3.8))],
    'hall':      [(0, (0.15, 13.0, 2.1), (0.0, 40, 5.0)), (1, (0.15, 16.5, 2.4), (0.0, 40, 5.4))],
    'lanterns':  [(0, (-4.2, -6.0, 0.9), (0.0, 14, 2.2)), (1, (-4.0, -3.0, 1.0), (0.5, 16, 2.4))],
    'side':      [(0, (-6.5, 5.0, 1.3), (0.5, 12, 2.4)), (1, (-6.5, 8.0, 1.35), (0.5, 15, 2.4))],
    'looking_back': [(0, (0.6, 29.5, 4.2), (0.0, -10, 1.0)), (1, (0.4, 28.5, 4.0), (0.0, -10, 1.0))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'shrine'))
