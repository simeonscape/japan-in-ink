# Set 9: bamboo grove path to a tea house (blueprint: Higgsfield "bamboo" plate): a stone path between brushwood fences
# through tall bamboo, then a moss garden with stepping stones, a stone water basin with a bamboo spout, a stone lantern,
# a waiting bench and a small thatched tea house with a crawl-in door and a round window. Bamboo leaves drift down.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(9)
FOG[:] = [8, 120, 0.86]

def build():
    moss = ink('moss', (0.70, 0.76, 0.62), wash=0.2, shade=0.06)
    earth = ink('pathearth', (0.84, 0.80, 0.70), wash=0.14, shade=0.05, grain='plaster')
    slab = ink('slab', (0.70, 0.70, 0.67), shade=0.35, grain='stone')
    bamb = ink('bamboo', (0.56, 0.66, 0.50), shade=0.3, wash=0.1); bambD = ink('bambooD', (0.46, 0.56, 0.42), shade=0.3, wash=0.1)
    bambL = ink('bambooleaf', (0.42, 0.56, 0.44), shade=0.3, wash=0.2); node = ink('bamnode', (0.38, 0.46, 0.34), shade=0.2)
    brush = ink('brushwood', (0.55, 0.48, 0.38), shade=0.35, grain='thatch')
    box('ground', (0, 30, -0.05), (200, 200, 0.1), moss)
    box('path', (0, 10, -0.04), (2.6, 42, 0.1), earth)
    rs = random.Random(3)
    for i in range(34):  # irregular stone slabs set in the path
        y = -10 + i * 1.2 + rs.uniform(-0.1, 0.1)
        cyl(f'pslab{i}', (rs.uniform(-0.35, 0.35), y, 0.03), rs.uniform(0.42, 0.55), 0.08, slab, seg=7, rot=(0, 0, rs.uniform(0, 1)))
    # brushwood fences (bundled twigs between posts) both sides of the path
    for sx in (-1, 1):
        x = sx * 1.7
        for k in range(14):
            y0 = -10 + k * 3.0
            cyl(f'fpost{sx}{k}', (x, y0, 0.65), 0.06, 1.3, ink('darkwood', C['darkwood'], shade=0.2, grain='wood'), seg=8)
        vs, fs = [], []
        for j in range(160):  # twigs
            y = -10 + j * 0.25 + rs.uniform(-0.05, 0.05); a = rs.uniform(-0.12, 0.12)
            i = len(vs); vs += [(x - 0.03, y, 0.05), (x + 0.03, y, 0.05), (x + 0.03, y + a, 1.2 + rs.uniform(-0.05, 0.06)), (x - 0.03, y + a, 1.2)]; fs.append((i, i + 1, i + 2, i + 3))
        poly(f'fence{sx}', vs, fs, brush)
        for zz in (0.35, 0.85): seg(f'frail{sx}{zz}', (x - sx * 0.06, -10, zz), (x - sx * 0.06, 29, zz), 0.03, ink('bamboo', (0.56, 0.66, 0.50)), segs=4)
        for k in range(26):  # black twine ties on the rails
            for zz in (0.35, 0.85): box(f'tie{sx}{k}{zz}', (x - sx * 0.07, -9.5 + k * 1.5, zz), (0.02, 0.06, 0.07), INK())
    # dense bamboo on both sides, thinning at the clearing
    rb = random.Random(4)
    stalks = []
    for i in range(150):
        sx = rb.choice((-1, 1)); x = sx * rb.uniform(2.2, 16); y = rb.uniform(-14, 30)
        if y > 26 and abs(x) < 9: continue
        stalks.append((x, y))
    for i, (x, y) in enumerate([(-10, 46), (-7, 50), (-4, 52), (6, 50), (9, 47), (12, 44), (-12, 41), (14, 38), (-1, 54), (3, 55)]): stalks.append((x, y))
    for i, (x, y) in enumerate(stalks):
        h = rb.uniform(11, 17); r = rb.uniform(0.07, 0.12)
        lean = Vector((rb.uniform(-0.06, 0.06) - 0.02 * (x > 0) + 0.02 * (x < 0), rb.uniform(-0.04, 0.04), 1)).normalized()
        p0 = Vector((x, y, 0)); p1 = p0 + lean * h
        seg(f'bam{i}', p0, p1, r, bamb if i % 3 else bambD, segs=6)
        for k in range(1, int(h / 1.1)): cyl(f'bamn{i}_{k}', tuple(p0 + lean * k * 1.1), r * 1.15, 0.04, node, seg=6)
        leaves(f'baml{i}', [tuple(p1 - lean * rb.uniform(0, 5.0) + Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), 0))) for k in range(6)], bambL, n=14, seed=i, L=0.6, W=0.06)
    # clearing: stepping stones to the tea house, water basin with spout, lantern, waiting bench
    for i, (x, y) in enumerate([(0.2, 29.6), (0.6, 30.6), (0.3, 31.7), (0.9, 32.8), (1.4, 33.9), (1.8, 35.0), (2.1, 36.1)]):
        cyl(f'step{i}', (x, y, 0.07), rs.uniform(0.32, 0.4), 0.14, slab, seg=9, rot=(0, 0, i))
    stoneB = ink('basin', (0.60, 0.61, 0.60), shade=0.4, grain='stone')
    cyl('tsukubai', (-1.6, 33.8, 0.3), 0.42, 0.6, stoneB, seg=14, r2=0.36)
    cyl('tsukubai_w', (-1.6, 33.8, 0.6), 0.3, 0.02, ink('basinwater', (0.62, 0.70, 0.74), shade=0.0, grain='water'), seg=14)
    for i, (x, y, r) in enumerate([(-0.95, 33.4, 0.22), (-2.2, 33.3, 0.28), (-1.4, 33.0, 0.16)]): sphere(f'tsrock{i}', (x, y, 0.05), r, stoneB, scale=(1.3, 1, 0.6), sub=1)
    seg('kakei_post', (-2.5, 34.5, 0), (-2.5, 34.5, 1.0), 0.06, bamb, segs=2)
    seg('kakei', (-2.6, 34.6, 0.95), (-1.7, 33.9, 0.85), 0.04, bamb, segs=4)
    hishaku = seg('hishaku', (-1.85, 33.6, 0.63), (-1.25, 34.1, 0.66), 0.012, bamb, segs=2)
    cyl('hishaku_cup', (-1.25, 34.1, 0.68), 0.05, 0.07, bamb, seg=10)
    drop = sphere('noline_drop', (-1.68, 33.92, 0.8), 0.025, ink('drop', (0.70, 0.78, 0.84), shade=0.0), sub=1)
    for f, z in ((1, 0.82), (12, 0.6), (13, 0.82), (24, 0.6)):
        drop.location = (-1.68, 33.92, z); drop.keyframe_insert('location', frame=f)
    try:
        for fc in drop.animation_data.action.fcurves: fc.modifiers.new('CYCLES')
    except AttributeError: pass
    stone_lantern('lanternA', -3.4, 35.6, 0.85, 0.4); stone_lantern('lanternB', 4.6, 31.6, 0.7, -0.3)
    for i in range(10): sphere(f'grock{i}', (rs.uniform(-6, 7), rs.uniform(31, 44), 0.0), rs.uniform(0.2, 0.5), stoneB, scale=(1.4, 1, 0.55), sub=1)
    # waiting bench under a little roof
    wd = ink('wood', C['wood'], shade=0.3, grain='wood'); dk = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    box('bench', (-5.0, 39.5, 0.45), (2.2, 0.6, 0.06), wd)
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'bench_p{sx}{sy}', (-5.0 + sx * 1.1, 39.5 + sy * 0.4, 1.05), (0.08, 0.08, 2.1), dk)
    box('bench_back', (-5.0, 39.85, 1.0), (2.3, 0.05, 1.6), ink('mudwall', (0.74, 0.66, 0.54), shade=0.3, grain='plaster'))
    gable_roof('bench_roof', -5.0, 39.5, 2.6, 1.3, 2.1, 0.4, 0.3, ink('shingle', (0.45, 0.42, 0.38), shade=0.35, grain='wood'))
    # tea house: earthen walls, posts, shoji windows, round window, crawl-in door, thatched roof with a shingle skirt
    mud = ink('teamud', (0.76, 0.68, 0.55), shade=0.3, grain='plaster'); shoji = ink('shoji', (0.94, 0.92, 0.86), shade=0.15)
    thatch = ink('thatch', C['thatch'], shade=0.4, grain='thatch', wash=0.12)
    cx, cy, W, D, H = 2.6, 40.0, 4.4, 4.0, 2.4
    box('tea_body', (cx, cy, H / 2 + 0.3), (W, D, H), mud)
    box('tea_base', (cx, cy, 0.15), (W + 0.2, D + 0.2, 0.3), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
    for sx in (-1, 0, 1):
        for sy in (-1, 1): box(f'tea_post{sx}{sy}', (cx + sx * W / 2, cy + sy * D / 2, H / 2 + 0.3), (0.12, 0.12, H), dk)
    box('tea_beam', (cx, cy - D / 2 - 0.01, H + 0.2), (W + 0.1, 0.1, 0.14), dk)
    box('nijiriguchi', (cx + 0.9, cy - D / 2 - 0.02, 0.68), (0.66, 0.03, 0.72), ink('itado', (0.58, 0.50, 0.40), shade=0.25, grain='wood'))
    for k in range(4): box(f'nij_bat{k}', (cx + 0.66 + k * 0.16, cy - D / 2 - 0.04, 0.68), (0.03, 0.02, 0.72), dk)
    box('shoji_win', (cx - 1.0, cy - D / 2 - 0.02, 1.7), (1.2, 0.03, 0.9), shoji)
    for k in range(5): box(f'sw_v{k}', (cx - 1.5 + k * 0.25, cy - D / 2 - 0.04, 1.7), (0.025, 0.02, 0.9), dk)
    for k in range(3): box(f'sw_h{k}', (cx - 1.0, cy - D / 2 - 0.04, 1.4 + k * 0.3), (1.2, 0.02, 0.025), dk)
    cyl('round_win', (cx + 2.21, cy + 0.2, 1.6), 0.5, 0.03, shoji, rot=(0, math.pi / 2, 0), seg=28)
    cyl('round_rim', (cx + 2.22, cy + 0.2, 1.6), 0.53, 0.02, dk, rot=(0, math.pi / 2, 0), seg=28, caps=False)
    for k in range(5): box(f'rw_bam{k}', (cx + 2.25, cy + 0.2 - 0.4 + k * 0.2, 1.6), (0.02, 0.025, 0.95 * math.sqrt(max(0.05, 1 - ((k - 2) * 0.4) ** 2))), bamb)
    gable_roof('tea_eave', cx, cy, W, D, H + 0.25, 0.5, 0.8, ink('shingle', (0.45, 0.42, 0.38), shade=0.35, grain='wood'), axis='x')
    gable_roof('tea_roof', cx, cy, W * 0.8, D * 0.85, H + 0.55, 1.7, 0.25, thatch, axis='x')
    box('tea_ridge', (cx, cy, H + 2.3), (W * 0.9, 0.35, 0.18), ink('ridgebamboo', (0.36, 0.42, 0.34), shade=0.3))
    for k in range(5): cyl(f'tea_ridgecap{k}', (cx - W * 0.36 + k * W * 0.18, cy, H + 2.42), 0.05, 0.4, dk, rot=(math.pi / 2, 0, 0), seg=6)
    box('tea_drip', (cx, cy - D / 2 - 0.5, 0.02), (W + 1.2, 0.4, 0.04), ink('pebble', (0.62, 0.62, 0.60), shade=0.2, grain='stone'))
    tree(9, 36, 1.0, 'maple', seed=91); tree(-8, 46, 1.2, 'maple', seed=92)
    for i in range(30): leaves(f'noline_fern{i}', [(rs.uniform(-8, 9), rs.uniform(29, 46), 0.05)], ink('fern', (0.46, 0.60, 0.44), shade=0.2), n=9, L=0.45, W=0.05, seed=200 + i) if (i % 2 or True) else None
    mountains(y=200, scale=0.8)

SHOTS = {
    'path':      [(0, (0.3, -9.0, 1.6), (0.0, 30, 3.0), 24), (1, (0.3, -6.0, 1.6), (0.0, 30, 3.2), 24)],
    'in_grove':  [(0, (-5.0, 0.0, 1.5), (-2.5, 14, 5.0), 22), (1, (-4.6, 1.2, 1.5), (-2.3, 15, 5.4), 22)],
    'fence':     [(0, (0.9, 9.0, 0.9), (-1.7, 15.5, 0.8), 30), (1, (0.9, 10.5, 0.9), (-1.7, 17.0, 0.8), 30)],
    'teahouse':  [(0, (-3.6, 28.6, 1.6), (2.4, 40, 1.9), 26), (1, (-2.6, 28.9, 1.6), (2.6, 40, 1.9), 26)],
    'basin':     [(0, (1.6, 29.8, 0.95), (-1.6, 34.0, 0.5), 34), (1, (1.3, 30.3, 0.95), (-1.6, 34.0, 0.5), 34)],
    'grove_high': [(0, (0.8, -12.0, 7.0), (0.0, 24, 1.5), 24), (1, (0.6, -10.5, 7.4), (0.0, 25, 1.5), 24)],
}

def cast(shot):
    sprite('guest', 'woman', [(1, (-0.95, 33.2))], anim='kneel', height=1.55, mirror=True)
    sprite('host', 'monk', [(1, (0.9, 37.2))], anim='stand', height=1.62, mirror=True)
    walk('samurai', 'samurai', -5.5, 31.2, 1, NF, height=1.66)
    petals(50, region=(-4, 4, -8, 34, 4, 9), col=(0.50, 0.62, 0.46), seed=21, size=0.08)

if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'bamboo'))
