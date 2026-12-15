# Set 4: tatami reception room (blueprint: Higgsfield "room" plate): tatami, tokonoma alcove with a hanging scroll,
# staggered shelves, painted fusuma, shoji open onto a veranda and a garden with a pond. Paintings reuse the Higgsfield plates.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(13)
FOG[:] = [30, 200, 0.6]

def build():
    tat = ink('tatami', C['tatami'], shade=0.15, wash=0.06, grain='thatch')
    border = ink('tatamiborder', (0.20, 0.22, 0.26), shade=0.1)
    wood = ink('wood', (0.55, 0.44, 0.34), shade=0.3, grain='wood'); dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    wall = ink('roomwall', (0.86, 0.80, 0.68), shade=0.25, grain='plaster', wash=0.05)
    paper = ink('shoji', (0.95, 0.93, 0.87), shade=0.05, wash=0.03)
    moss = ink('moss', (0.70, 0.78, 0.64), wash=0.2, shade=0.1)
    # floor: 18 mats in the classic staggered layout, 1.82 x 0.91 m, black cloth borders
    X0, X1, Y0, Y1 = -4.55, 4.55, -1.0, 6.28
    box('floorbase', (0, 2.6, -0.06), (9.4, 7.6, 0.1), dark)
    mats = []
    for j in range(4):
        for i in range(5):
            x = X0 + i * 1.82 + 0.91; y = Y0 + j * 1.82 + 0.91
            if (i + j) % 2: mats += [((x, y - 0.455), (1.82, 0.91)), ((x, y + 0.455), (1.82, 0.91))]
            else: mats += [((x - 0.455, y), (0.91, 1.82)), ((x + 0.455, y), (0.91, 1.82))]
    for k, ((x, y), (w, d)) in enumerate(mats):
        if x - w / 2 > X1 + 0.01 or y + d / 2 > Y1 + 0.5: continue
        box(f'mat{k}', (x, y, 0.0), (w - 0.012, d - 0.012, 0.06), tat)
        for (dx, dy, bw, bd) in ((0, -d / 2 + 0.02, w, 0.04), (0, d / 2 - 0.02, w, 0.04)) if w > d else ((-w / 2 + 0.02, 0, 0.04, d), (w / 2 - 0.02, 0, 0.04, d)):
            box(f'matb{k}{dx}{dy}', (x + dx, y + dy, 0.031), (bw, bd, 0.005), border)
    H = 2.75
    # back wall: tokonoma alcove (left) with scroll and ikebana; chigaidana shelves (right)
    box('backwall', (0, Y1 + 0.1, H / 2), (9.4, 0.2, H), wall)
    box('toko_floor', (-2.3, Y1 - 0.45, 0.12), (2.7, 0.9, 0.12), wood)
    box('toko_post', (-0.92, Y1 - 0.9, H / 2), (0.16, 0.16, H), ink('tokobashira', (0.50, 0.38, 0.28), shade=0.3, grain='wood'))
    box('toko_back', (-2.3, Y1 - 0.02, H / 2), (2.7, 0.05, H), ink('tokowall', (0.80, 0.74, 0.62), shade=0.2, grain='plaster'))
    box('otoshigake', (-2.3, Y1 - 0.9, H - 0.3), (2.7, 0.1, 0.12), dark)
    # hanging scroll: mounted painting from the bamboo plate, brocade borders, wooden roller
    box('scroll_mount', (-2.3, Y1 - 0.06, 1.55), (0.78, 0.02, 1.85), ink('brocade', (0.62, 0.56, 0.46), shade=0.1))
    picture('scroll_art', f'{PLATES}/bamboo.jpg', [(-2.6, Y1 - 0.08, 0.85), (-2.0, Y1 - 0.08, 0.85), (-2.0, Y1 - 0.08, 2.2), (-2.6, Y1 - 0.08, 2.2)], uv=(0.05, 0.2, 0.95, 0.98))
    seg('scroll_roll', (-2.75, Y1 - 0.08, 0.62), (-1.85, Y1 - 0.08, 0.62), 0.025, dark)
    # ikebana: low vase, two branches with blossoms
    cyl('vase', (-1.6, Y1 - 0.45, 0.3), 0.14, 0.2, ink('celadon', (0.60, 0.70, 0.66), shade=0.3), seg=14, r2=0.1)
    seg('ike1', (-1.6, Y1 - 0.45, 0.38), (-1.35, Y1 - 0.5, 1.15), 0.012, dark); seg('ike2', (-1.6, Y1 - 0.45, 0.38), (-1.85, Y1 - 0.4, 0.85), 0.012, dark)
    leaves('noline_ikebana', [(-1.38, Y1 - 0.5, 1.1), (-1.82, Y1 - 0.42, 0.85)], ink('blossom', (0.92, 0.74, 0.76), shade=0.1), n=20, L=0.08, W=0.04, seed=4, spread=0.12)
    # chigaidana: staggered shelves with a small cabinet
    for k, (x, z) in enumerate(((0.3, 1.1), (1.1, 1.3), (0.6, 0.55))): box(f'shelf{k}', (x, Y1 - 0.3, z), (0.8, 0.45, 0.05), wood)
    box('cabinet', (0.8, Y1 - 0.3, 2.1), (1.3, 0.45, 0.4), ink('lacquer', (0.20, 0.12, 0.10), shade=0.2))
    box('chigai_floor', (0.8, Y1 - 0.3, 0.06), (1.6, 0.6, 0.06), wood)
    # left wall: painted fusuma (four panels with the sea plate across them)
    for k in range(4):
        y0 = Y0 + 0.1 + k * 1.75
        box(f'fus{k}', (X0 - 0.05, y0 + 0.87, 0.95), (0.05, 1.72, 1.85), wall)
        picture(f'fus_art{k}', f'{PLATES}/sea.jpg', [(X0 - 0.02, y0 + 1.72, 0.05), (X0 - 0.02, y0 + 0.02, 0.05), (X0 - 0.02, y0 + 0.02, 1.85), (X0 - 0.02, y0 + 1.72, 1.85)], uv=(k / 4, 0.25, (k + 1) / 4, 0.75), tint=(0.98, 0.95, 0.88))
        box(f'fus_pull{k}', (X0 + 0.0, y0 + 1.55, 0.95), (0.02, 0.07, 0.12), dark)
    box('ranma_l', (X0 - 0.05, 2.6, 2.3), (0.08, 7.3, 0.7), wall)
    for k in range(18): box(f'ranma_slat{k}', (X0, -0.8 + k * 0.4, 2.3), (0.03, 0.04, 0.6), dark)
    box('kamoi_l', (X0, 2.6, 1.9), (0.12, 7.3, 0.1), dark)
    # front wall (behind the camera in most shots): plain fusuma
    for k in range(5): box(f'ffus{k}', (X0 + 0.91 + k * 1.82, Y0 - 0.05, 0.95), (1.8, 0.05, 1.85), ink('fusplain', (0.88, 0.84, 0.74), shade=0.2, grain='plaster'))
    box('front_upper', (0, Y0 - 0.05, 2.33), (9.4, 0.08, 0.85), wall)
    # right side: shoji slid open onto the engawa veranda, garden beyond
    for k, y in enumerate((Y0 + 0.5, Y1 - 0.5)):
        box(f'shoji{k}', (X1 + 0.05, y, 0.95), (0.04, 0.9, 1.85), paper)
        for q in range(4): box(f'shv{k}{q}', (X1 + 0.03, y - 0.45 + q * 0.3, 0.95), (0.03, 0.025, 1.85), wood)
        for q in range(7): box(f'shh{k}{q}', (X1 + 0.03, y, 0.1 + q * 0.28), (0.03, 0.9, 0.025), wood)
    box('kamoi_r', (X1 + 0.05, 2.6, 1.9), (0.12, 7.3, 0.1), dark)
    box('ranma_r', (X1 + 0.05, 2.6, 2.33), (0.06, 7.3, 0.85), wall)
    for k in range(4): box(f'post_r{k}', (X1 + 0.05, Y0 + k * (Y1 - Y0) / 3, H / 2), (0.14, 0.14, H), dark)
    box('engawa', (X1 + 0.75, 2.6, -0.02), (1.3, 7.6, 0.08), ink('engawa', (0.60, 0.48, 0.36), shade=0.2, grain='wood'))
    for k in range(10): box(f'engawa_b{k}', (X1 + 0.15 + k * 0.13, 2.6, 0.022), (0.01, 7.6, 0.005), dark)
    box('eave_r', (X1 + 1.0, 2.6, H + 0.25), (2.6, 8.0, 0.1), ink('ceil', (0.50, 0.42, 0.34), shade=0.2, grain='wood'))
    box('ceiling', (0, 2.6, H + 0.05), (9.4, 7.6, 0.06), ink('ceil2', (0.70, 0.62, 0.52), shade=0.2, grain='wood'))
    for k in range(12): box(f'sao{k}', (X0 + 0.4 + k * 0.78, 2.6, H - 0.01), (0.05, 7.4, 0.05), dark)
    # garden
    box('garden', (16, 2.6, -0.55), (24, 40, 0.5), ink('gravelg', (0.86, 0.85, 0.80), wash=0.06, shade=0.05))
    for k in range(9): box(f'rake{k}', (8.0 + k * 0.35, 2.6, -0.3), (0.03, 12, 0.005), ink('rakeline', (0.76, 0.75, 0.70), shade=0.0))
    box('pond', (12.0, 5.0, -0.29), (5.5, 6.0, 0.02), ink('pond', (0.62, 0.72, 0.74), shade=0.0, grain='water'))
    for k in range(12):
        a = k / 12 * 6.283; sphere(f'pondrock{k}', (12 + math.cos(a) * 3.0, 5 + math.sin(a) * 3.2, -0.28), random.uniform(0.25, 0.45), ink('rock', C['stone2'], shade=0.4), scale=(1.3, 1.0, 0.6), sub=2)
    box('mossbed', (15.5, -2.0, -0.28), (6, 5, 0.04), moss)
    stone_lantern('glan', 9.2, 1.0, 1.0, rot=0.4)
    for k, (x, y) in enumerate(((6.4, 1.2), (7.0, 2.2), (7.7, 3.0))): cyl(f'step{k}', (x, y, -0.27), 0.3, 0.08, ink('stepstone', C['stone'], shade=0.3), seg=9)
    tree(10.0, -1.5, 1.0, 'maple', seed=701); tree(15.5, 8.0, 1.4, 'pine', seed=702, lean=0.4); tree(18, -4, 1.3, 'leaf', seed=703)
    box('garden_wall', (21.0, 2.6, 0.7), (0.4, 30, 2.0), ink('plaster', C['plaster'], grain='plaster'))
    gable_roof('garden_wall_roof', 21.0, 2.6, 30, 0.4, 1.7, 0.35, 0.35, ink('tile', C['tile2'], shade=0.3), axis='y')
    mountains(y=240, scale=0.8)
    # furniture: low table with tea, cushions, paper lamp, sword stand
    box('table_top', (0.0, 2.8, 0.36), (1.6, 0.9, 0.05), ink('lacquer', (0.22, 0.13, 0.10), shade=0.25))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'tleg{sx}{sy}', (sx * 0.7, 2.8 + sy * 0.35, 0.17), (0.07, 0.07, 0.34), ink('lacquer', (0.22, 0.13, 0.10), shade=0.25))
    cyl('teapot', (-0.3, 2.8, 0.47), 0.09, 0.14, ink('teapot', (0.30, 0.28, 0.26), shade=0.3), seg=14, r2=0.07)
    for k, x in enumerate((0.15, 0.45)): cyl(f'cup{k}', (x, 2.75, 0.42), 0.04, 0.07, ink('cup', (0.88, 0.84, 0.74), shade=0.3), seg=12, r2=0.032)
    for k, (x, y) in enumerate(((0, 3.75), (0, 1.85), (-1.4, 2.8))): box(f'zabuton{k}', (x, y, 0.06), (0.62, 0.62, 0.08), ink('zabuton', (0.56, 0.30, 0.28), shade=0.2, wash=0.12))
    box('andon_frame', (3.4, 5.4, 0.55), (0.36, 0.36, 0.8), ink('andon', (0.97, 0.90, 0.70), shade=0.0))
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'andon_p{sx}{sy}', (3.4 + sx * 0.18, 5.4 + sy * 0.18, 0.55), (0.03, 0.03, 0.84), dark)
    box('katanakake', (-3.6, 4.9, 0.15), (0.5, 0.3, 0.06), ink('lacquer', (0.22, 0.13, 0.10)))
    for sx in (-1, 1): box(f'kk_arm{sx}', (-3.6 + sx * 0.2, 4.9, 0.4), (0.05, 0.08, 0.5), ink('lacquer', (0.22, 0.13, 0.10)))
    for k, z in enumerate((0.42, 0.58)): seg(f'katana{k}', (-3.95, 4.9, z), (-3.25 + k * 0.1, 4.9, z + 0.04), 0.025, ink('saya', (0.12, 0.11, 0.11), shade=0.2))
    # folding screen behind the lord: gold leaf with the castle plate painted on it
    for k in range(4):
        x0 = -1.6 + k * 0.8; dy = 0.12 if k % 2 else 0.0
        picture(f'byobu{k}', f'{PLATES}/castle.jpg', [(x0, 5.2 + dy, 0.02), (x0 + 0.8, 5.32 - dy, 0.02), (x0 + 0.8, 5.32 - dy, 1.5), (x0, 5.2 + dy, 1.5)], uv=(k / 4, 0.42, (k + 1) / 4, 0.95), tint=(1.0, 0.88, 0.58))

def cast(shot):
    sprite('lord', 'lord', [(1, (0.0, 3.85))], anim='kneel', height=1.62, mirror=True)
    sprite('sam', 'samurai', [(1, (-0.15, 1.75))], anim='kneel', height=1.68)
    sprite('scribe', 'scribe', [(1, (-1.45, 2.8))], anim='kneel', height=1.6)
    walk('maid', 'woman', 5.0, -0.4, 1, NF, dirn=1, height=1.55, phase=5)
    walk('maid2', 'woman', 4.9, 5.6, 1, NF, dirn=-1, height=1.55, phase=13)

SHOTS = {
    'wide_room':   [(0, (2.6, -0.6, 1.5), (-1.5, 5.5, 0.9), 18), (1, (2.2, -0.5, 1.45), (-1.5, 5.5, 0.9), 18)],
    'meeting':     [(0, (2.9, 1.5, 1.0), (-0.6, 3.1, 0.75), 24), (1, (2.7, 1.9, 1.0), (-0.6, 3.2, 0.75), 24)],
    'tokonoma':    [(0, (-1.2, 3.6, 1.2), (-2.3, 6.2, 1.4), 26), (1, (-1.5, 4.1, 1.25), (-2.3, 6.2, 1.45), 26)],
    'garden_view': [(0, (-3.4, -0.4, 1.2), (9.0, 3.6, 0.6), 22), (1, (-3.0, -0.2, 1.2), (9.0, 3.8, 0.6), 22)],
    'from_garden': [(0, (11.0, 1.5, 1.4), (0.0, 3.2, 0.9), 26), (1, (10.0, 2.0, 1.35), (0.0, 3.2, 0.9), 26)],
    'overhead':    [(0, (3.0, -0.6, 2.6), (-0.5, 3.6, 0.0), 16), (1, (2.6, -0.4, 2.6), (-0.6, 3.8, 0.0), 16)],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'room'))
