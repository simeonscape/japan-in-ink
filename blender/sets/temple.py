# Set 7: Buddhist temple (blueprint: Higgsfield "temple" plate): gravel court, main hall, five-storey pagoda,
# bell tower, incense burner, stone lanterns, the gate, pines and maples.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(21)
FOG[:] = [14, 200, 0.8]

def pagoda(cx, cy, s=1.0):
    wood = ink('pagwood', (0.66, 0.34, 0.24), shade=0.32, grain='wood'); white = ink('pagwhite', (0.92, 0.89, 0.82), shade=0.3)
    tile = ink('ptile', (0.34, 0.37, 0.42), shade=0.3); bronze = ink('sorin', (0.42, 0.40, 0.32), shade=0.35)
    box('pag_base', (cx, cy, 0.5 * s), (8.4 * s, 8.4 * s, 1.0 * s), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
    z = 1.0 * s
    for k in range(5):
        w = (6.0 - k * 0.55) * s; h = (3.2 if k == 0 else 2.2) * s
        box(f'pag_body{k}', (cx, cy, z + h / 2), (w, w, h), white)
        for sx in (-1, 1):  # posts and the vermilion frame
            for t in (-0.5, -0.17, 0.17, 0.5):
                box(f'pag_px{k}{sx}{t}', (cx + t * w, cy + sx * w / 2, z + h / 2), (0.18 * s, 0.08, h), wood)
                box(f'pag_py{k}{sx}{t}', (cx + sx * w / 2, cy + t * w, z + h / 2), (0.08, 0.18 * s, h), wood)
        for sx in (-1, 1):
            box(f'pag_door{k}{sx}', (cx, cy + sx * (w / 2 + 0.02), z + h * 0.45), (w * 0.3, 0.05, h * 0.7), ink('pagdoor', (0.58, 0.30, 0.22), shade=0.25, grain='wood'))
        box(f'pag_beam{k}', (cx, cy, z + h - 0.15 * s), (w + 0.1, w + 0.1, 0.3 * s), wood)
        if k:  # balcony railing on upper tiers
            for sx in (-1, 1):
                seg(f'pag_rx{k}{sx}', (cx - w / 2 - 0.3, cy + sx * (w / 2 + 0.3), z + 0.5 * s), (cx + w / 2 + 0.3, cy + sx * (w / 2 + 0.3), z + 0.5 * s), 0.04, wood, segs=4)
                seg(f'pag_ry{k}{sx}', (cx + sx * (w / 2 + 0.3), cy - w / 2 - 0.3, z + 0.5 * s), (cx + sx * (w / 2 + 0.3), cy + w / 2 + 0.3, z + 0.5 * s), 0.04, wood, segs=4)
        hip_roof(f'pag_roof{k}', cx, cy, w, w, z + h, (1.2 + 0.05 * k) * s, (2.4 - k * 0.12) * s, tile, flare=0.75 * s, ribs=False)
        z += h + 1.25 * s
    # sorin: the bronze spire with nine rings and a flame finial
    seg('sorin', (cx, cy, z - 0.2), (cx, cy, z + 7.5 * s), 0.12 * s, bronze)
    for k in range(9): cyl(f'sorin_r{k}', (cx, cy, z + 1.2 * s + k * 0.55 * s), 0.42 * s - k * 0.012, 0.1 * s, bronze, seg=16)
    sphere('sorin_ball', (cx, cy, z + 7.0 * s), 0.3 * s, bronze, sub=2)
    cyl('sorin_flame', (cx, cy, z + 6.2 * s), 0.55 * s, 0.25 * s, bronze, seg=12, r2=0.2 * s)

def build():
    gravel = ink('gravel', (0.88, 0.86, 0.80), wash=0.06, shade=0.05)
    wood = ink('hallwood2', (0.50, 0.40, 0.32), shade=0.3, grain='wood'); dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    verm = ink('vermilion', (0.78, 0.36, 0.26), shade=0.3); tile = ink('ttile', (0.36, 0.39, 0.44), shade=0.3)
    plaster = ink('hallwhite', (0.90, 0.87, 0.80), shade=0.3, grain='plaster'); bronze = ink('bronze', (0.40, 0.44, 0.38), shade=0.35)
    box('ground', (0, 30, -0.05), (200, 200, 0.1), gravel)
    for k in range(26): box(f'rakeT{k}', (0, -8 + k * 1.6, 0.003), (60, 0.04, 0.004), ink('rakeline', (0.78, 0.77, 0.72), shade=0.0))
    box('path', (0, 10, 0.02), (3.2, 42, 0.04), ink('pathstone', (0.74, 0.73, 0.70), shade=0.2, grain='stone'))
    # main hall on a stone platform
    Z = 1.4
    box('hall_plat', (0, 34, Z / 2), (22, 14, Z), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
    for k in range(6): box(f'hall_step{k}', (0, 26.6 + k * 0.25, 0.12 + k * 0.23), (6, 0.3, 0.24 + k * 0.0001 + 0.0), ink('slab', (0.72, 0.71, 0.68), shade=0.3))
    box('hall_body', (0, 35, Z + 2.6), (16, 9, 5.2), plaster)
    for i in range(9):
        x = -8 + i * 2
        box(f'hcol{i}', (x, 30.45, Z + 2.6), (0.32, 0.32, 5.2), wood)
        if i < 8:
            box(f'hdoor{i}', (x + 1, 30.5, Z + 2.0), (1.6, 0.05, 3.6), ink('pagdoor', (0.58, 0.46, 0.36), shade=0.25, grain='wood'))
            for q in range(5): box(f'hdl{i}{q}', (x + 0.35 + q * 0.32, 30.46, Z + 2.0), (0.04, 0.04, 3.6), dark)
    box('hall_nageshi', (0, 30.4, Z + 4.4), (16.4, 0.15, 0.3), dark)
    for i in range(30): box(f'hbr{i}', (-8 + i * 0.55, 30.2, Z + 5.0), (0.25, 0.6, 0.3), ink('bracket', (0.80, 0.74, 0.62), shade=0.3))
    hip_roof('hall_roof1', 0, 35, 16, 9, Z + 5.3, 4.2, 3.0, tile, flare=0.9)
    box('hall_ridgeplate', (0, 35, Z + 9.6), (6, 0.5, 0.4), tile)
    for sx in (-1, 1): sphere(f'shibi{sx}', (sx * 3.2, 35, Z + 10.1), 0.45, ink('gold', (0.62, 0.52, 0.30), shade=0.3), scale=(0.5, 0.4, 1.2), sub=2)
    box('hall_engawa', (0, 30.0, Z + 0.4), (17, 1.2, 0.12), wood)
    for i in range(18): box(f'heng_r{i}', (-8.5 + i * 1.0, 29.45, Z + 0.75), (0.06, 0.06, 0.6), dark)
    seg('heng_rail', (-8.6, 29.45, Z + 1.05), (8.6, 29.45, Z + 1.05), 0.04, dark, segs=4)
    pagoda(-13.0, 18.0, 1.0)
    # bell tower
    for sx in (-1, 1):
        for sy in (-1, 1): seg(f'bt_post{sx}{sy}', (12 + sx * 1.6, 14 + sy * 1.6, 0), (12 + sx * 1.3, 14 + sy * 1.3, 5.2), 0.16, wood)
    box('bt_base', (12, 14, 0.4), (4.6, 4.6, 0.8), ink('stonewall', C['stone2'], shade=0.35, grain='stone'))
    seg('bt_beam', (10.5, 14, 4.9), (13.5, 14, 4.9), 0.14, dark)
    cyl('bell', (12, 14, 3.6), 0.85, 2.0, bronze, seg=20, r2=0.7)
    for k in range(4): cyl(f'bell_band{k}', (12, 14, 2.9 + k * 0.45), 0.87 - k * 0.04, 0.05, ink('bronzeD', (0.30, 0.33, 0.28), shade=0.3), seg=20)
    seg('shumoku', (10.0, 14.0, 3.0), (11.0, 14.0, 3.0), 0.12, wood)
    for k in range(2): seg(f'shumoku_rope{k}', (10.2 + k * 0.6, 14, 3.0), (10.2 + k * 0.6, 14, 4.9), 0.015, ink('rope', (0.84, 0.76, 0.56), shade=0.3), segs=3)
    hip_roof('bt_roof', 12, 14, 3.4, 3.4, 5.3, 1.6, 1.3, tile, flare=0.6)
    # incense burner (jokoro) in front of the hall, smoke wisps rising
    cyl('jokoro_leg', (0, 22, 0.45), 0.5, 0.9, bronze, seg=6, r2=0.35); cyl('jokoro_bowl', (0, 22, 1.15), 0.75, 0.5, bronze, seg=16, r2=0.95)
    for sx in (-1, 1):
        for sy in (-1, 1): seg(f'jk_post{sx}{sy}', (sx * 0.55, 22 + sy * 0.55, 1.4), (sx * 0.55, 22 + sy * 0.55, 2.2), 0.05, bronze)
    cyl('jk_roof', (0, 22, 2.42), 1.0, 0.45, bronze, seg=6, r2=0.12); cyl('jk_eave', (0, 22, 2.2), 1.02, 0.06, ink('bronzeD', (0.30, 0.33, 0.28), shade=0.3), seg=6)
    sphere('jk_fin', (0, 22, 2.75), 0.14, bronze, sub=1)
    for k in range(5):
        sm = sphere(f'noline_smoke{k}', (0, 22, 2.0), 0.25, puff_mat('smoke_incense', (0.74, 0.76, 0.82), 0.42), scale=(1, 1, 2.4), sub=3)
        f0 = 1 + k * 14
        for f, z, sc, al in ((f0 - 72, 2.0, 0.6, 1.0), (f0, 5.0, 1.4, 0.0)):
            sm.color = (1, 1, 1, al); sm.keyframe_insert('color', frame=f)
            sm.location = (0.3 * math.sin(k), 22, z); sm.scale = (sc * 0.8, sc * 0.8, sc * 2.6); sm.keyframe_insert('location', frame=f); sm.keyframe_insert('scale', frame=f)
        try:
            for fc in curves(sm): fc.modifiers.new('CYCLES')
        except AttributeError: pass
    # gate (sanmon) behind the camera start, lanterns, trees
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'gate_p{sx}{sy}', (sx * 2.4, -10 + sy * 1.2, 2.6), (0.4, 0.4, 5.2), verm)
    box('gate_beam', (0, -10, 5.0), (6.0, 3.0, 0.5), verm)
    hip_roof('gate_roof', 0, -10, 6, 3, 5.4, 1.8, 1.4, tile, flare=0.5)
    for i in range(4):
        for sx in (-1, 1): stone_lantern(f'tl{i}{sx}', sx * 2.8, -4 + i * 7, 1.0)
    for i, (x, y, s, k) in enumerate([(-22, 30, 1.6, 'pine'), (20, 30, 1.5, 'pine'), (18.5, 20, 1.2, 'maple'), (-6, 4, 1.0, 'maple'), (16, 42, 1.4, 'leaf'), (-20, 44, 1.6, 'sugi')]):
        tree(x, y, s, k, seed=900 + i)
    mountains(y=230)

def cast(shot):
    walk('monk', 'monk', -3.0, 12.0, 1, NF, height=1.62)
    walk('monk2', 'scribe', 4.2, 24.0, 1, NF, dirn=-1, height=1.6, phase=8)
    sprite('pray', 'merchant', [(1, (1.4, 21.6))], anim='kneel', height=1.62, mirror=True)
    sprite('woman', 'woman', [(1, (-1.5, 21.5))], anim='bow', height=1.55)
    petals(50, region=(-6, 6, 0, 20, 3, 7), col=(0.86, 0.45, 0.30), seed=33, size=0.09)

SHOTS = {
    'courtyard': [(0, (1.5, -7.0, 1.7), (0.0, 34, 5.0)), (1, (0.8, -4.0, 1.7), (0.0, 34, 5.2))],
    'pagoda_up': [(0, (-5.0, 6.0, 1.2), (-13, 18, 14), 20), (1, (-4.0, 7.5, 1.2), (-13, 18, 15), 20)],
    'bell':      [(0, (3.2, 8.2, 1.4), (12, 14, 3.2), 30), (1, (3.8, 9.0, 1.45), (12, 14, 3.3), 30)],
    'incense':   [(0, (1.1, 16.4, 1.4), (0.0, 22.5, 1.8), 32), (1, (0.9, 17.2, 1.45), (0.0, 22.7, 1.8), 32)],
    'hall_front': [(0, (5.0, 19.5, 1.5), (-1.0, 34, 5.5), 22), (1, (4.4, 20.5, 1.55), (-1.0, 34, 5.8), 22)],
    'gate_frame': [(0, (0.0, -15.0, 1.7), (0.0, 20, 4.0)), (1, (0.0, -13.0, 1.7), (0.0, 20, 4.2))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'temple'))
