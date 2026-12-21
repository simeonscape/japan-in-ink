# Town life for the Japan in Ink town map: shops with their goods and brush-lettered signs, everyday Edo buildings
# (teahouse, bathhouse, writing school, physician, theatre, magistrate's office, ward gate and guard hut, Inari shrine,
# small temples with graveyards, back-alley row houses) and park pieces (willow, boat, pond, benches, banners).
# Every model is built at the origin, front facing -y, ground z=0, like models.py; town.py places them as instances.
import os, math, random
import bpy
from mathutils import Vector
from inklib import ink, C, box, cyl, sphere, poly, seg, gable_roof, hip_roof, lantern, stone_lantern, picture, leaves
from trees import at as tree
import models
from models import mats, slats, pent, machiya, kura

HERE = os.path.dirname(os.path.abspath(__file__)); SIGNS = os.path.join(HERE, 'signs')
def S(name): return os.path.join(SIGNS, name + '.png')

def mat(key, rgb, **kw):
    kw.setdefault('shade', 0.3); return ink('t_' + key, rgb, **kw)

# ------------------------------------------------------------------ small pieces
def sign_board(name, key, x, y, h=2.0, w=0.56, rot=0.0):
    """Standing kanban: board on two legs, lettering on the street side (-y)."""
    m = mats(); im = bpy.data.images.load(S('board_' + key), check_existing=True); hh = w * im.size[1] / im.size[0]
    z0 = max(0.25, h - hh)
    for sx in (-1, 1): box(f'{name}_leg{sx}', (x + sx * w * 0.42, y + 0.03, z0 / 2 + 0.05), (0.05, 0.05, z0 + 0.1), m['dark'])
    box(f'{name}_back', (x, y + 0.03, z0 + hh / 2), (w + 0.04, 0.04, hh + 0.04), m['dark'])
    picture(f'noline_{name}_face', S('board_' + key), [(x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, z0 + hh), (x - w / 2, y, z0 + hh)])
    box(f'{name}_cap', (x, y + 0.02, z0 + hh + 0.06), (w + 0.16, 0.14, 0.06), m['dark'])

def plaque(name, key, x, y, z, w=1.8):
    """Horizontal board hung over the door (text right to left)."""
    m = mats(); im = bpy.data.images.load(S('plaque_' + key), check_existing=True); hh = w * im.size[1] / im.size[0]
    box(f'{name}_back', (x, y + 0.03, z + hh / 2), (w + 0.06, 0.05, hh + 0.06), m['dark'])
    picture(f'noline_{name}_face', S('plaque_' + key), [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + hh), (x - w / 2, y, z + hh)])

def noren_cloth(name, key, x, y, z_top=2.45, w=1.5):
    hh = w * 300 / 420
    picture(f'noline_{name}', S('noren_' + key), [(x - w / 2, y, z_top - hh), (x + w / 2, y, z_top - hh), (x + w / 2, y, z_top), (x - w / 2, y, z_top)])
    seg(f'{name}_rod', (x - w / 2 - 0.1, y + 0.02, z_top + 0.02), (x + w / 2 + 0.1, y + 0.02, z_top + 0.02), 0.025, mats()['dark'], segs=6)

def nobori(name, key, x, y, h=4.2, w=0.55):
    """Tall banner on a bamboo pole (shops, shrines, theatres)."""
    im = bpy.data.images.load(S('nobori_' + key), check_existing=True); hh = w * im.size[1] / im.size[0]
    pole = mat('bamboo', (0.70, 0.64, 0.44), grain='wood')
    seg(f'{name}_pole', (x, y, 0), (x, y, h + 0.3), 0.03, pole, segs=6)
    seg(f'{name}_arm', (x, y, h + 0.2), (x + w + 0.05, y, h + 0.2), 0.02, pole, segs=4)
    z1 = h + 0.15; z0 = z1 - hh
    picture(f'noline_{name}_cloth', S('nobori_' + key), [(x + 0.03, y, z0), (x + w + 0.03, y, z0), (x + w + 0.03, y, z1), (x + 0.03, y, z1)])

def bench(name, x, y, rot=0.0, red=False, L=1.8):
    m = mats(); a = Vector((math.cos(rot), math.sin(rot), 0))
    top = mat('redfelt', (0.76, 0.26, 0.20), shade=0.2) if red else m['wood2']
    b = box(f'{name}_top', (x, y, 0.45), (L, 0.6, 0.07), top); b.rotation_euler.z = rot
    for s_ in (-1, 1):
        p = Vector((x, y, 0)) + a * s_ * (L / 2 - 0.15)
        box(f'{name}_leg{s_}', (p.x, p.y, 0.21), (0.08, 0.5, 0.42), m['dark']).rotation_euler.z = rot

def umbrella(name, x, y, r=1.4, h=2.6, red=True):
    """Big open paper parasol (nodategasa) over a teahouse bench."""
    col = mat('parasol', (0.78, 0.28, 0.22), shade=0.25) if red else mat('parasol2', (0.88, 0.84, 0.72), shade=0.25)
    seg(f'{name}_pole', (x, y, 0), (x, y, h), 0.03, mats()['wood'], segs=6)
    cyl(f'{name}_top', (x, y, h - 0.25), r, 0.5, col, seg=20, r2=0.06)
    for k in range(10):
        a = k * math.pi / 5; seg(f'{name}_rib{k}', (x, y, h - 0.05), (x + math.cos(a) * r, y + math.sin(a) * r, h - 0.5), 0.012, mats()['dark'], segs=4)

def pots(name, x, y, n=3, seed=0):
    """Potted plants by the door (morning glories, pines in pots)."""
    r = random.Random(seed); clay = mat('clay', (0.62, 0.42, 0.30)); green = ink('t_potgreen', (0.42, 0.56, 0.44), shade=0.3, wash=0.2)
    for k in range(n):
        px = x + (k - (n - 1) / 2) * 0.45
        cyl(f'{name}_pot{k}', (px, y, 0.15), 0.17, 0.3, clay, seg=10, r2=0.13)
        sphere(f'{name}_leaf{k}', (px, y, 0.42), r.uniform(0.18, 0.28), green, scale=(1, 1, 0.8), sub=1)

def bales(name, x, y, rows=(3, 2, 1)):
    straw = ink('t_bale', C['straw'], shade=0.35, grain='thatch'); k = 0
    for j, n in enumerate(rows):
        for i in range(n):
            cyl(f'{name}_{k}', (x + (i - (n - 1) / 2) * 0.62, y, 0.3 + j * 0.5), 0.3, 0.8, straw, rot=(math.pi / 2, 0, math.pi / 2), seg=12); k += 1

def sugidama(name, x, y, z):
    """Ball of cedar twigs hung outside a sake brewery."""
    seg(f'{name}_rope', (x, y, z + 0.5), (x, y, z + 0.9), 0.015, mats()['dark'], segs=4)
    sphere(f'{name}', (x, y, z), 0.5, ink('t_sugidama', (0.42, 0.40, 0.30), shade=0.35, grain='thatch'), sub=2)

def laundry(name, x, y, L=3.0, seed=0):
    r = random.Random(seed); m = mats()
    for s_ in (-1, 1): seg(f'{name}_post{s_}', (x + s_ * L / 2, y, 0), (x + s_ * L / 2, y, 2.0), 0.03, m['wood'], segs=4)
    seg(f'{name}_pole', (x - L / 2, y, 1.95), (x + L / 2, y, 1.95), 0.025, mat('bamboo', (0.70, 0.64, 0.44), grain='wood'), segs=4)
    cols = [(0.32, 0.40, 0.56), (0.90, 0.88, 0.82), (0.66, 0.50, 0.36), (0.50, 0.58, 0.50)]
    for k in range(r.randint(2, 4)):
        cx = x - L / 2 + 0.4 + k * 0.75
        box(f'{name}_cloth{k}', (cx, y, 1.5), (0.6, 0.02, 0.9), ink(f't_cloth{k}', cols[k % 4], shade=0.15, wash=0.2))

# ------------------------------------------------------------------ shops: a townhouse + its trade's sign, noren and goods
SHOPS = {  # kind: (board, noren key, two storeys, goods)
    'rice': ('kome', 'kome', True, 'bales'), 'sake': ('sake', 'sake', True, 'barrels'), 'pharmacy': ('kusuri', 'kusuri', True, 'jars'),
    'kimono': ('gofuku', 'gofuku', True, 'cloth'), 'books': ('hon', 'mon1', False, 'prints'), 'tea': ('cha', 'cha', False, 'jars'),
    'oil': ('abura', 'mon2', False, 'barrels'), 'sweets': ('kashi', 'mon4', False, 'trays'), 'umbrella': ('kasa', 'mon3', False, 'umbrellas'),
    'fish': ('sakana', 'mon2', False, 'fish'), 'greengrocer': ('yaoya', 'mon3', False, 'veg'), 'tofu': ('tofu', 'mon1', False, 'tubs'),
    'paper': ('kami', 'mon4', False, 'prints'), 'charcoal': ('sumi', 'mon3', False, 'bags'), 'pawn': ('shichi', 'shichi', True, 'none'),
    'money': ('ryogae', 'mon1', True, 'none'), 'dango': ('dango', 'dango', False, 'bench'), 'sushi': ('sushi', 'mon4', False, 'bench'),
    'eel': ('unagi', 'mon2', False, 'bench'), 'geta': ('geta', 'mon3', False, 'racks'), 'tobacco': ('tabako', 'mon1', False, 'trays'),
    'prints': ('nishikie', 'mon4', False, 'prints'), 'hardware': ('kanamono', 'mon2', False, 'racks'), 'pottery': ('tsuchi', 'mon1', False, 'pots'),
    'soba': ('soba', 'soba', False, 'bench'), 'towels': ('tenugui', 'mon3', False, 'cloth'),
}

def goods(kind, w, fy, seed):
    r = random.Random(seed); m = mats(); y = fy - 0.7
    if kind == 'bales': bales('g_bales', -w / 2 + 1.2, y, (3, 2, 1))
    elif kind == 'barrels':
        for i, (x, z) in enumerate([(-w / 2 + 0.7, 0), (-w / 2 + 1.35, 0), (-w / 2 + 1.02, 0.62)]):
            cyl(f'g_komo{i}', (x, y, z + 0.31), 0.31, 0.62, ink('t_komo', (0.84, 0.78, 0.62), shade=0.35, grain='thatch'), seg=14)
            cyl(f'g_komoband{i}', (x, y, z + 0.31), 0.32, 0.18, ink('t_komoband', (0.72, 0.30, 0.24), shade=0.3), seg=14)
    elif kind == 'jars':
        for i in range(4): cyl(f'g_jar{i}', (-w / 2 + 0.6 + i * 0.6, y + 0.2, 0.35), 0.26, 0.7, ink('t_jar', (0.48, 0.40, 0.34), shade=0.4), seg=12, r2=0.18)
    elif kind == 'cloth':
        box('g_dais', (0, y + 0.3, 0.2), (w * 0.6, 0.8, 0.4), m['wood2'])
        cols = [(0.30, 0.38, 0.56), (0.78, 0.34, 0.30), (0.88, 0.84, 0.74), (0.50, 0.60, 0.48), (0.60, 0.46, 0.58)]
        for i in range(6): box(f'g_bolt{i}', (-w * 0.25 + i * w * 0.1, y + 0.3, 0.5), (w * 0.08, 0.5, 0.2), ink(f't_bolt{i % 5}', cols[i % 5], shade=0.25, wash=0.2))
    elif kind == 'prints':
        fr = box('g_frame', (-w / 2 + 1.0, y + 0.2, 1.2), (1.6, 0.05, 1.6), m['wood'])
        cols = [(0.80, 0.40, 0.30), (0.36, 0.46, 0.62), (0.88, 0.80, 0.56), (0.52, 0.62, 0.50)]
        for i in range(6): box(f'g_print{i}', (-w / 2 + 0.55 + (i % 3) * 0.45, y + 0.16, 1.55 - (i // 3) * 0.7), (0.38, 0.02, 0.6), ink(f't_print{i % 4}', cols[i % 4], shade=0.1, wash=0.25))
    elif kind == 'trays':
        box('g_table', (0, y + 0.2, 0.55), (w * 0.5, 0.8, 0.08), m['wood2'])
        for i in range(5): cyl(f'g_tray{i}', (-w * 0.2 + i * w * 0.1, y + 0.2, 0.62), 0.2, 0.06, ink('t_tray', (0.30, 0.24, 0.22), shade=0.3), seg=12)
        for i in range(10): sphere(f'g_sweet{i}', (-w * 0.22 + i * w * 0.05, y + 0.2 + r.uniform(-.05, .05), 0.68), 0.05, ink('t_sweet', (0.92, 0.84, 0.80), shade=0.2), sub=1)
    elif kind == 'umbrellas':
        for i in range(3): umbrella(f'g_umb{i}', -w / 2 + 0.9 + i * 1.3, y - 0.2, r=0.6, h=1.0, red=i % 2 == 0)
    elif kind == 'fish':
        box('g_table', (0, y + 0.2, 0.6), (w * 0.45, 0.9, 0.08), m['wood2'])
        for i in range(8): sphere(f'g_fish{i}', (-w * 0.18 + (i % 4) * w * 0.12, y + 0.05 + (i // 4) * 0.3, 0.68), 0.09, ink('t_fish', (0.62, 0.66, 0.70), shade=0.4), scale=(2.6, 0.8, 0.6), sub=1)
    elif kind == 'veg':
        cols = [(0.86, 0.55, 0.30), (0.50, 0.62, 0.40), (0.90, 0.88, 0.80), (0.70, 0.36, 0.34)]
        for i in range(5):
            x = -w / 2 + 0.6 + i * 0.6
            cyl(f'g_bask{i}', (x, y, 0.2), 0.25, 0.4, ink('t_basket', (0.70, 0.60, 0.42), shade=0.3, grain='thatch'), seg=12, r2=0.2)
            for j in range(4): sphere(f'g_veg{i}{j}', (x + r.uniform(-.1, .1), y + r.uniform(-.1, .1), 0.43), 0.09, ink(f't_veg{i % 4}', cols[i % 4], shade=0.3), sub=1)
    elif kind == 'tubs':
        for i in range(2): cyl(f'g_tub{i}', (-w / 2 + 0.8 + i * 0.9, y, 0.3), 0.38, 0.6, m['wood2'], seg=14)
    elif kind == 'bags':
        for i in range(5): sphere(f'g_bag{i}', (-w / 2 + 0.6 + (i % 3) * 0.6, y, 0.3 + (i // 3) * 0.45), 0.3, ink('t_sack', (0.36, 0.34, 0.32), shade=0.35, grain='thatch'), scale=(1, 0.8, 0.8), sub=1)
    elif kind == 'racks':
        box('g_rack', (-w / 2 + 1.1, y + 0.2, 0.7), (1.6, 0.4, 1.4), m['wood'])
        for i in range(8): box(f'g_item{i}', (-w / 2 + 0.55 + (i % 4) * 0.37, y - 0.02, 0.35 + (i // 4) * 0.6), (0.25, 0.12, 0.22), ink('t_item', (0.56, 0.46, 0.36), shade=0.3))
    elif kind == 'pots':
        for i in range(6): cyl(f'g_pot{i}', (-w / 2 + 0.55 + (i % 3) * 0.5, y + (i // 3) * 0.4, 0.2), 0.2, 0.4, ink('t_crock', (0.52, 0.48, 0.42), shade=0.35), seg=12, r2=0.14)
    elif kind == 'bench':
        bench('g_bench', -w / 2 + 1.3, y - 0.1, 0.0, red=True)

OPEN_D = 3.6   # depth of the open shop room behind the front

def shop(kind, w=7.0, d=11.0, seed=0, two=None, open_=True):
    """A shop: townhouse with its front opened up into a furnished shop room (interior()), sign board, noren and goods."""
    board, nkey, two_, gk = SHOPS[kind]; two = two_ if two is None else two
    r = random.Random(seed); door = r.uniform(-w / 4, w / 4)  # same first draw as machiya(), so the cloth hangs on its door
    machiya(w, d, two=two, shop=False, roof='tile' if two or seed % 3 else 'shingle', udatsu=two and seed % 2 == 0, lantern_=seed % 3 == 0, balcony=two and seed % 4 == 1, seed=seed, open_d=OPEN_D if open_ else 0.0)
    fy = -d / 2
    if open_:
        interior(kind, w, fy, OPEN_D, seed)
        noren_cloth('s_noren', nkey, max(-w / 2 + 1.1, min(w / 2 - 1.1, door)), fy + 0.05, z_top=2.55, w=1.5)   # short, over the way in: the room stays in view
    else:
        noren_cloth('s_noren', nkey, door, fy - 0.12)
    sx = w / 2 - 0.45 if door < 0 else -w / 2 + 0.45
    sign_board('s_board', board, sx, fy - 0.85, h=2.0 if not two else 2.3)
    if two and seed % 2: plaque('s_plaque', board if board in ('yado', 'gofuku', 'ryogae', 'kusuri', 'sake', 'kome', 'hon', 'cha') else 'gofuku', 0, fy - 0.08, 3.2, w=min(2.2, w * 0.35))
    if not (open_ and kind in FOOD): goods(gk, w, fy - (0.25 if open_ else 0.0), seed)
    if kind == 'sake': sugidama('s_sugidama', door + 1.2, fy - 0.6, 2.3)
    if seed % 5 == 2: pots('s_pots', -sx * 0.6, fy - 0.35, 3, seed)

# ------------------------------------------------------------------ everyday buildings
def teahouse(seed=0):
    """Roadside teahouse: open front, red-felt benches, a big parasol, a banner and a lantern."""
    m = mats(); w, d, H = 8.0, 6.0, 3.0; fy = -d / 2
    box('th_body', (0, d * 0.15, H / 2), (w, d * 0.7, H), m['plaster2'])
    for sx in (-1, 1):
        for k in range(3): seg(f'th_post{sx}{k}', (sx * (w / 2 - 0.1), fy + k * 1.6, 0), (sx * (w / 2 - 0.1), fy + k * 1.6, H), 0.07, m['dark'], segs=6)
    box('th_floor', (0, fy + 0.9, 0.4), (w - 0.4, 1.8, 0.08), m['wood2'])
    box('th_counter', (w * 0.25, fy + 1.6, 0.75), (2.0, 0.6, 0.9), m['wood'])
    for k in range(3): cyl(f'th_kettle{k}', (w * 0.2 + k * 0.4, fy + 1.6, 1.3), 0.15, 0.25, m['black'], seg=10)
    pent('th_eave', w + 0.4, fy + 0.2, H, 1.4, 0.4, m['shingle'])
    gable_roof('th_roof', 0, d * 0.15, w, d * 0.7, H, 1.6, 0.5, m['thatch'] if seed % 2 else m['shingle'], axis='x', ribs=False)
    for k, x in enumerate((-w / 2 + 1.3, 0.6)): bench(f'th_bench{k}', x, fy - 1.0, 0.0, red=True)
    umbrella('th_umb', -w / 2 + 2.0, fy - 1.6, r=1.5, h=2.7)
    nobori('th_nobori', 'cha' if seed % 2 else 'dango', w / 2 - 0.3, fy - 0.9, h=3.6)
    lantern(w / 2 - 1.2, fy - 0.3, 2.3, red=True, hang=True, s=0.8)

def sento():
    """Bathhouse: big gabled front with a carved bargeboard, noren with ゆ, a tall chimney and firewood stacks at the back."""
    m = mats(); w, d, H = 14.0, 18.0, 6.5; fy = -d / 2
    box('se_body', (0, 0, H / 2), (w, d, H), m['plaster'])
    box('se_front', (0, fy - 0.03, 1.4), (w - 0.6, 0.05, 2.6), m['wood'])
    slats('se_lattice', -w / 2 + 0.5, -1.5, 0.3, 2.5, fy - 0.07, 0.14, 0.05, m['dark'])
    slats('se_lattice2', 1.5, w / 2 - 0.5, 0.3, 2.5, fy - 0.07, 0.14, 0.05, m['dark'])
    box('se_door', (0, fy - 0.05, 1.1), (2.6, 0.04, 2.1), m['black'])
    noren_cloth('se_noren', 'yu', 0, fy - 0.12, z_top=2.5, w=2.4)
    pent('se_hisashi', w + 0.4, fy, 3.1, 1.2, 0.4, m['tile2'])
    box('se_upper', (0, fy - 0.03, 4.4), (w * 0.7, 0.05, 1.6), m['shoji'])
    gable_roof('se_roof', 0, 0, w, d, H, 4.5, 0.7, m['tile'], axis='y', ribs=True)
    sign_board('se_board', 'yu', w / 2 - 0.6, fy - 0.9, h=2.4)
    cyl('se_chimney', (w / 2 - 2.5, d / 2 - 2.0, 6.0), 0.6, 12.0, mat('brick', (0.52, 0.46, 0.42), grain='stone'), seg=10)
    for k in range(3): bales(f'se_wood{k}', -w / 2 + 2 + k * 1.8, d / 2 + 0.9, (3, 2))

def terakoya():
    """Writing school in a teacher's house: open front, rows of low desks, a plaque 手習指南."""
    m = mats(); w, d, H = 10.0, 9.0, 3.2; fy = -d / 2
    box('tk_back', (0, d / 2 - 0.1, H / 2), (w, 0.2, H), m['plaster'])
    for sx in (-1, 1): box(f'tk_side{sx}', (sx * (w / 2 - 0.1), 0, H / 2), (0.2, d, H), m['plaster'])
    box('tk_floor', (0, 0, 0.45), (w, d, 0.1), ink('t_tatami', (0.80, 0.78, 0.60), shade=0.2, grain='thatch'))
    for i in range(int(w / 1.8) + 1): seg(f'tk_post{i}', (-w / 2 + i * w / int(w / 1.8), fy, 0), (-w / 2 + i * w / int(w / 1.8), fy, H), 0.08, m['dark'], segs=6)
    for row in range(3):
        for col in range(4): box(f'tk_desk{row}{col}', (-3.0 + col * 2.0, fy + 2.0 + row * 1.8, 0.72), (1.1, 0.45, 0.06), m['wood'])
    box('tk_teacher', (0, d / 2 - 1.2, 0.72), (1.4, 0.6, 0.06), m['dark'])
    box('tk_scrolls', (0, d / 2 - 0.25, 1.9), (3.0, 0.04, 1.4), m['shoji'])
    box('tk_engawa', (0, fy - 0.45, 0.42), (w, 0.9, 0.08), m['wood2'])
    hip_roof('tk_roof', 0, 0, w + 0.4, d + 0.4, H, 2.6, 0.9, m['tile'], flare=0.25, ribs=False)
    plaque('tk_plaque', 'terakoya', 0, fy - 0.02, H - 0.75, w=2.4)
    pots('tk_pots', w / 2 - 1.0, fy - 1.1, 2, 3)

def physician():
    """Town physician's house: small roofed gate in a fence, a board 本道医 and a bed of medicinal herbs."""
    m = mats(); w, d, H = 11.0, 10.0, 3.4; fy = -d / 2 + 2.5
    box('ph_house', (0, fy + d / 2, H / 2), (w, d - 2, H), m['plaster'])
    box('ph_shoji', (0, fy + 1.0 - 0.03, 1.5), (w * 0.7, 0.04, 1.8), m['shoji'])
    box('ph_engawa', (0, fy + 0.5, 0.45), (w * 0.8, 1.0, 0.08), m['wood2'])
    hip_roof('ph_roof', 0, fy + d / 2, w, d - 2, H, 2.8, 0.9, m['tile'], flare=0.3, ribs=False)
    fence = mat('fence', (0.58, 0.52, 0.40), grain='wood')
    for sx in (-1, 1): slats(f'ph_fence{sx}', sx * 1.3 if sx > 0 else -w / 2, w / 2 if sx > 0 else -1.3, 0, 1.5, -d / 2, 0.1, 0.05, fence)
    for sx in (-1, 1): box(f'ph_gpost{sx}', (sx * 1.2, -d / 2, 1.2), (0.2, 0.2, 2.4), m['dark'])
    gable_roof('ph_groof', 0, -d / 2, 2.9, 1.2, 2.4, 0.5, 0.25, m['tile2'], axis='x', ribs=False)
    sign_board('ph_board', 'isha', 1.9, -d / 2 - 0.3, h=2.2)
    green = ink('t_herb', (0.46, 0.58, 0.42), shade=0.3, wash=0.25)
    for k in range(6): box(f'ph_herb{k}', (-w / 2 + 1.0 + k * 0.6, -d / 2 + 1.3, 0.15), (0.45, 0.9, 0.3), green)

def theatre():
    """Kabuki theatre: tall front with the drum tower (yagura) on the roof, painted billboards, banners and lanterns."""
    m = mats(); w, d, H = 24.0, 30.0, 9.5; fy = -d / 2
    box('tr_body', (0, 0, H / 2), (w, d, H), m['plaster2'])
    box('tr_front', (0, fy - 0.05, 3.0), (w, 0.1, 6.0), m['wood'])
    box('tr_entry', (0, fy - 0.1, 1.2), (6.0, 0.05, 2.4), m['black'])
    cols = [(0.78, 0.32, 0.26), (0.34, 0.44, 0.62), (0.88, 0.78, 0.52), (0.42, 0.56, 0.44), (0.72, 0.52, 0.66)]
    for i in range(8): box(f'tr_bill{i}', (-w / 2 + 1.6 + i * 2.9, fy - 0.14, 4.6), (2.4, 0.05, 2.6), ink(f't_bill{i % 5}', cols[i % 5], shade=0.1, wash=0.3))
    for i in range(12): lantern(-w / 2 + 1.0 + i * 2.0, fy - 0.5, 6.4, red=i % 2 == 0, hang=True, s=0.7)
    pent('tr_eave', w + 0.6, fy, 6.3, 1.4, 0.5, m['tile2'])
    gable_roof('tr_roof', 0, 0, w, d, H, 4.0, 0.6, m['tile'], axis='y', ribs=True)
    # drum tower: a box wrapped in a crest-dyed curtain, with spears (bonten) on top
    box('tr_yagura', (0, fy + 2.5, H + 2.6), (3.2, 3.2, 2.0), mat('yagura', (0.30, 0.36, 0.52), shade=0.2))
    box('tr_yagura_mon', (0, fy + 0.88, H + 2.6), (1.2, 0.02, 1.2), mats()['n_white'])
    hip_roof('tr_yroof', 0, fy + 2.5, 3.6, 3.6, H + 3.6, 1.0, 0.3, m['tile'], flare=0.1, ribs=False)
    for k in range(5): seg(f'tr_bonten{k}', (-1.2 + k * 0.6, fy + 2.5, H + 3.6), (-1.2 + k * 0.6, fy + 2.5, H + 5.2), 0.03, m['dark'], segs=4)
    for i in range(6): nobori(f'tr_nob{i}', 'oiri' if i % 2 else 'shibai', -w / 2 + 1.5 + i * 4.2, fy - 2.2, h=5.0, w=0.7)
    plaque('tr_plaque', 'shibai', 0, fy - 0.2, 7.0, w=4.0)

def bugyosho():
    """Magistrate's office: a long black row-gate (nagaya-mon) with barred windows, walls, a plaque 奉行所."""
    m = mats(); w, d = 34.0, 22.0; fy = -d / 2
    blk = mat('blackwall', (0.26, 0.26, 0.27), grain='wood')
    box('bg_gatehouse', (0, fy + 2.5, 2.0), (w, 5.0, 4.0), blk)
    box('bg_namako', (0, fy - 0.02, 0.7), (w, 0.05, 1.4), ink('t_namako', (0.30, 0.31, 0.33), shade=0.25, grain='stone'))
    for k in range(6):
        x = -w / 2 + 3 + k * 5.6
        if abs(x) < 4: continue
        slats(f'bg_win{k}', x - 0.9, x + 0.9, 2.2, 3.2, fy - 0.05, 0.2, 0.08, m['dark'])
    box('bg_gate', (0, fy - 0.06, 1.7), (4.0, 0.1, 3.4), m['dark'])
    for sx in (-1, 1): box(f'bg_gpost{sx}', (sx * 2.2, fy - 0.1, 1.9), (0.4, 0.4, 3.8), m['black'])
    gable_roof('bg_roof', 0, fy + 2.5, w, 5.0, 4.0, 1.6, 0.6, m['tile'], axis='x', ribs=True)
    plaque('bg_plaque', 'bugyo', 0, fy - 0.15, 3.85, w=2.6)
    box('bg_hall', (0, fy + 13.0, 2.2), (w * 0.7, 10.0, 3.8), m['plaster'])
    hip_roof('bg_hroof', 0, fy + 13.0, w * 0.7, 10.0, 4.1, 3.5, 1.0, m['tile'], flare=0.35, ribs=False)
    box('bg_court', (0, fy + 6.6, 0.03), (12.0, 3.0, 0.06), ink('t_whitesand', (0.92, 0.90, 0.84), shade=0.1))  # white-sand court (shirasu)
    for sx in (-1, 1): box(f'bg_wall{sx}', (sx * (w / 2 - 0.2), fy + 11, 1.3), (0.4, 17.0, 2.6), m['plaster'])
    box('bg_wallb', (0, d / 2 - 0.2, 1.3), (w, 0.4, 2.6), m['plaster'])
    stone_lantern('bg_toro', -5.0, fy - 2.0, 0.9)

def kido():
    """Ward gate across a back lane: two posts, open doors, a little roof; a guard hut (jishinban) beside it."""
    m = mats()
    for sx in (-1, 1):
        box(f'kd_post{sx}', (sx * 1.9, 0, 1.8), (0.28, 0.28, 3.6), m['dark'])
        box(f'kd_door{sx}', (sx * 2.5, -0.6, 1.5), (0.08, 1.4, 2.8), m['wood'])
    box('kd_beam', (0, 0, 3.5), (4.4, 0.3, 0.25), m['dark'])
    gable_roof('kd_roof', 0, 0, 4.8, 0.9, 3.65, 0.35, 0.2, m['tile2'], axis='x', ribs=False)
    # guard hut
    hx = 4.6
    box('kd_hut', (hx, 1.0, 1.25), (3.2, 3.0, 2.5), m['plaster2'])
    box('kd_hutfront', (hx, -0.52, 1.1), (2.4, 0.04, 1.8), m['shoji'])
    gable_roof('kd_hroof', hx, 1.0, 3.2, 3.0, 2.5, 0.9, 0.35, m['shingle'], axis='x', ribs=False)
    sign_board('kd_board', 'bannya', hx + 1.3, -0.9, h=1.8, w=0.34)
    lad = m['wood']
    for sx in (-1, 1): seg(f'kd_ladder{sx}', (hx - 1.7 + sx * 0.22, 2.4, 0), (hx - 1.7 + sx * 0.22, 2.0, 3.2), 0.03, lad, segs=4)
    for k in range(7): seg(f'kd_rung{k}', (hx - 1.92, 2.4 - k * 0.055, 0.4 + k * 0.4), (hx - 1.48, 2.4 - k * 0.055, 0.4 + k * 0.4), 0.02, lad, segs=4)
    for k in range(3): cyl(f'kd_bucket{k}', (hx - 0.9 + k * 0.33, -0.9, 0.15), 0.14, 0.3, ink('t_bucket', (0.62, 0.34, 0.24), shade=0.3), seg=10, r2=0.12)

def torii(name, x, y, h=4.0, w=3.6, red=True, rot=0.0):
    col = mat('vermilion', (0.80, 0.30, 0.20), shade=0.3) if red else mat('torii_stone', (0.66, 0.65, 0.60), grain='stone')
    a = Vector((math.cos(rot), math.sin(rot), 0)); p = Vector((x, y, 0))
    for s_ in (-1, 1):
        q = p + a * s_ * w / 2; seg(f'{name}_pillar{s_}', (q.x, q.y, 0), (q.x, q.y, h), 0.16 * h / 4, col, segs=8)
    q0, q1 = p - a * (w / 2 + 0.7), p + a * (w / 2 + 0.7)
    seg(f'{name}_kasagi', (q0.x, q0.y, h + 0.1), (q1.x, q1.y, h + 0.1), 0.16 * h / 4, mats()['black'], segs=6)
    q0, q1 = p - a * (w / 2 + 0.35), p + a * (w / 2 + 0.35)
    seg(f'{name}_nuki', (q0.x, q0.y, h * 0.78), (q1.x, q1.y, h * 0.78), 0.1 * h / 4, col, segs=6)

def inari():
    """Neighbourhood Inari shrine: red gates in a row, a small hall on a stone base, two foxes, red banners."""
    m = mats()
    for k in range(3): torii(f'in_torii{k}', 0, -5.0 + k * 1.2, h=2.6, w=1.8)
    box('in_base', (0, 0.6, 0.35), (2.6, 2.4, 0.7), m['stone'])
    box('in_hall', (0, 0.6, 1.3), (1.6, 1.6, 1.2), mat('shrinewood', (0.56, 0.44, 0.34), grain='wood'))
    gable_roof('in_roof', 0, 0.6, 1.8, 2.2, 1.9, 0.6, 0.3, m['shingle'], axis='y', ribs=False)
    fox = ink('t_fox', (0.94, 0.92, 0.88), shade=0.3)
    for sx in (-1, 1):
        box(f'in_foxbase{sx}', (sx * 1.0, -1.2, 0.3), (0.5, 0.5, 0.6), m['stone'])
        sphere(f'in_fox{sx}', (sx * 1.0, -1.2, 0.85), 0.22, fox, scale=(0.8, 1.0, 1.5), sub=1)
        sphere(f'in_foxhead{sx}', (sx * 1.0, -1.28, 1.22), 0.13, fox, scale=(0.9, 1.2, 1.0), sub=1)
        nobori(f'in_nob{sx}', 'inari', sx * 2.0, -2.0, h=3.4, w=0.42)

def gravestones(name, x0, y0, cols, rows, seed=0):
    r = random.Random(seed); st = mats()['stone']; dk = ink('t_gravestone', (0.56, 0.56, 0.55), shade=0.35, grain='stone')
    for i in range(cols):
        for j in range(rows):
            x, y = x0 + i * 1.5, y0 + j * 2.0; hgt = r.uniform(0.7, 1.4)
            box(f'{name}_b{i}_{j}', (x, y, 0.15), (0.9, 0.9, 0.3), st)
            box(f'{name}_s{i}_{j}', (x, y, 0.3 + hgt / 2), (0.36, 0.3, hgt), dk)
            if r.random() < 0.5: box(f'{name}_t{i}_{j}', (x + 0.35, y + 0.3, 0.9), (0.08, 0.02, 1.8), ink('t_sotoba', (0.88, 0.84, 0.74), shade=0.2, grain='wood'))

def temple_small(seed=0):
    """Neighbourhood temple: roofed gate, main hall with a big curved roof, bell tower, stone lanterns, plastered wall
    with lines, a graveyard behind. About 44 x 56 m; front (gate) at -y."""
    m = mats(); r = random.Random(seed); W, D = 44.0, 56.0; fy = -D / 2
    wall = mat('tsuiji', (0.88, 0.80, 0.62), grain='plaster')
    for (cx, cy, lx, ly) in [(-W / 4 - 1.6, fy, W / 2 - 3.2, 0.6), (W / 4 + 1.6, fy, W / 2 - 3.2, 0.6), (-W / 2, 0, 0.6, D), (W / 2, 0, 0.6, D), (0, D / 2, W, 0.6)]:
        box(f'tp_wall{cx:.0f}{cy:.0f}', (cx, cy, 1.25), (lx, ly, 2.5), wall)
        for k in range(3): box(f'tp_line{cx:.0f}{cy:.0f}{k}', (cx, cy, 1.4 + k * 0.3), (lx + 0.03, ly + 0.03, 0.05), mats()['plaster'])
        if lx > ly: gable_roof(f'tp_cap{cx:.0f}{cy:.0f}', cx, cy, lx, 0.7, 2.5, 0.35, 0.3, m['tile2'], axis='x', ribs=False)
        else: gable_roof(f'tp_cap{cx:.0f}{cy:.0f}', cx, cy, 0.7, ly, 2.5, 0.35, 0.3, m['tile2'], axis='y', ribs=False)
    # gate
    for sx in (-1, 1):
        for sy in (-1, 1): box(f'tp_gpost{sx}{sy}', (sx * 2.0, fy + sy * 1.2, 2.0), (0.4, 0.4, 4.0), m['dark'])
    box('tp_gbeam', (0, fy, 4.0), (5.0, 3.0, 0.35), m['dark'])
    gable_roof('tp_groof', 0, fy, 6.4, 4.4, 4.2, 1.7, 0.6, m['tile'], axis='x', ribs=True, flare=0.3)
    # stone path, lanterns, main hall
    box('tp_path', (0, fy + 16, 0.03), (2.6, 30, 0.06), mats()['stone'])
    box('tp_gravel', (0, -4, 0.01), (W - 2, D - 18, 0.02), ink('t_gravel', (0.88, 0.85, 0.78), shade=0.1, grain='plaster'))
    for k, yy in enumerate((fy + 8, fy + 20)):
        for sx in (-1, 1): stone_lantern(f'tp_toro{k}{sx}', sx * 3.2, yy, 1.1)
    hy = 6.0; hw, hd = 20.0, 16.0
    box('tp_hplinth', (0, hy, 0.5), (hw + 2, hd + 2, 1.0), m['stone'])
    box('tp_hbody', (0, hy, 1.0 + 2.6), (hw, hd, 5.2), mat('templewood', (0.50, 0.40, 0.32), grain='wood'))
    box('tp_hdoors', (0, hy - hd / 2 - 0.05, 3.0), (hw * 0.7, 0.05, 3.6), m['shoji'])
    for i in range(7): box(f'tp_hpost{i}', (-hw / 2 + i * hw / 6, hy - hd / 2 - 1.2, 3.6), (0.4, 0.4, 5.2), m['dark'])
    box('tp_hveranda', (0, hy - hd / 2 - 0.9, 1.2), (hw + 1, 2.0, 0.15), m['wood2'])
    box('tp_steps', (0, hy - hd / 2 - 2.6, 0.5), (4.0, 1.6, 1.0), m['wood2'])
    hip_roof('tp_hroof', 0, hy, hw + 3.6, hd + 3.6, 6.0, 6.8, 1.8, m['tile'], flare=0.9, ribs=True)
    box('tp_hboard', (0, hy - hd / 2 - 2.0, 6.6), (2.8, 0.1, 1.0), m['dark'])
    # bell tower
    bx, by = W / 2 - 7, fy + 10
    for sx in (-1, 1):
        for sy in (-1, 1): seg(f'tp_bpost{sx}{sy}', (bx + sx * 1.6, by + sy * 1.6, 1.2), (bx + sx * 1.2, by + sy * 1.2, 5.6), 0.16, m['dark'], segs=6)
    box('tp_bbase', (bx, by, 0.6), (4.4, 4.4, 1.2), m['stone'])
    cyl('tp_bell', (bx, by, 4.6), 0.75, 1.6, ink('t_bronze', (0.42, 0.46, 0.40), shade=0.35), seg=14, r2=0.6)
    hip_roof('tp_broof', bx, by, 4.2, 4.2, 5.6, 1.8, 0.7, m['tile'], flare=0.5, ribs=False)
    # graveyard behind the hall
    gravestones('tp_grave', -W / 2 + 3, hy + hd / 2 + 2.5, 26, 3, seed)
    tree(-W / 2 + 6, fy + 9, 1.3, 'pine', seed=900 + seed); tree(-W / 2 + 7, hy + 2, 1.2, 'sakura' if seed % 2 else 'maple', seed=910 + seed)
    tree(W / 2 - 6, hy + 3, 1.15, 'sugi', seed=920 + seed)

def nagaya(units=6, seed=0):
    """Back-alley row house (ura-nagaya): one storey, a door and paper window per family, a shingle roof."""
    m = mats(); r = random.Random(seed); uw, d, H = 2.75, 4.5, 2.6; w = uw * units; fy = -d / 2
    box('ng_body', (0, 0, H / 2), (w, d, H), m['plaster2'])
    for i in range(units):
        x = -w / 2 + uw * (i + 0.5)
        box(f'ng_door{i}', (x - 0.55, fy - 0.03, 0.9), (0.85, 0.04, 1.8), m['shoji'] if i % 3 else m['wood'])
        box(f'ng_win{i}', (x + 0.6, fy - 0.03, 1.4), (0.8, 0.04, 0.6), m['shoji'])
        slats(f'ng_bars{i}', x + 0.25, x + 0.95, 1.1, 1.7, fy - 0.07, 0.1, 0.035, m['dark'])
        box(f'ng_wall{i}', (-w / 2 + uw * i, fy - 0.04, H / 2), (0.12, 0.08, H), m['dark'])
        if r.random() < 0.4: pots(f'ng_pots{i}', x + 0.6, fy - 0.35, r.randint(1, 3), seed * 10 + i)
    pent('ng_eave', w, fy, 2.2, 0.6, 0.2, m['shingle'])
    gable_roof('ng_roof', 0, 0, w, d, H, 1.3, 0.35, m['shingle'], axis='x', ribs=False)
    for k in range(units): box(f'ng_stone{k}', (-w / 2 + uw * (k + 0.5), -d * 0.25, H + 0.75), (0.2, 0.2, 0.14), m['stone'])

def willow(seed=0, s=1.0):
    """Weeping willow: leaning trunk and long green strands falling from the crown, as seen along Edo canals."""
    r = random.Random(seed); bark = ink('bark', C['darkwood'], shade=0.25, grain='wood')
    pts = [Vector((0, 0, 0))]; d = Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), 1)).normalized()
    for k in range(3):
        d = (d + Vector((r.uniform(-.25, .25), r.uniform(-.25, .25), 0.4))).normalized(); pts.append(pts[-1] + d * 1.6 * s)
    for k in range(3): seg(f'wl_trk{k}', pts[k], pts[k + 1], (0.3 - k * 0.07) * s, bark, r2=(0.24 - k * 0.07) * s)
    top = pts[-1]
    gA = ink('t_willowA', (0.56, 0.68, 0.48), shade=0.25, wash=0.25); gB = ink('t_willowB', (0.70, 0.78, 0.56), shade=0.25, wash=0.25)
    vs, fs, vs2, fs2 = [], [], [], []
    for k in range(70):
        a = r.uniform(0, 6.28); rr = r.uniform(0.3, 2.6) * s
        p = top + Vector((math.cos(a) * rr, math.sin(a) * rr, r.uniform(-0.3, 0.8) * s)); L = r.uniform(2.2, 4.4) * s; wd = 0.12 * s
        n = Vector((-math.sin(a), math.cos(a), 0)) * wd
        V, F = (vs, fs) if k % 2 else (vs2, fs2); i = len(V)
        V += [tuple(p - n), tuple(p + n), tuple(p + n * 0.3 + Vector((0, 0, -L))), tuple(p - n * 0.3 + Vector((0, 0, -L)))]; F.append((i, i + 1, i + 2, i + 3))
    poly('noline_wl_strandsA', vs, fs, gA); poly('noline_wl_strandsB', vs2, fs2, gB)
    sphere('wl_crown', top + Vector((0, 0, 0.3 * s)), 1.6 * s, gA, scale=(1.3, 1.3, 0.5), sub=2)

def boat(seed=0):
    """Small river boat (choki-bune): plank hull, a pole, a straw mat roof on some."""
    m = mats(); L, W = 7.0, 1.5; vs = []
    for i, x in enumerate((-L / 2, -L / 4, L / 4, L / 2)):
        hw = W / 2 * (0.25 if abs(x) == L / 2 else 1.0); z0 = 0.35 if abs(x) == L / 2 else 0.0
        vs += [(x, -hw, z0 + 0.55), (x, hw, z0 + 0.55), (x, hw * 0.6, z0), (x, -hw * 0.6, z0)]
    fs = []
    for i in range(3):
        a, b = 4 * i, 4 * (i + 1); fs += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2), (a + 2, b + 2, b + 3, a + 3), (a + 3, b + 3, b, a)]
    fs += [(0, 1, 2, 3), (15, 14, 13, 12)]
    poly('bt_hull', vs, fs, m['wood2'])
    box('bt_deck', (0, 0, 0.5), (L * 0.7, W * 0.9, 0.04), m['wood'])
    seg('bt_pole', (L / 2 - 0.6, 0, 0.5), (L / 2 + 0.3, 0.3, 4.2), 0.03, mat('bamboo', (0.70, 0.64, 0.44), grain='wood'), segs=4)
    if seed % 2: gable_roof('bt_mat', -0.6, 0, 2.2, W * 0.9, 1.4, 0.4, 0.05, mats()['thatch'], axis='x', ribs=False)
    else: bales('bt_cargo', -0.5, 0, (2, 1))

def pond_garden(w=36.0, d=24.0, seed=0):
    """Stroll garden: an irregular pond with an island, a curved bridge, rocks, stone lanterns, pines and maples."""
    r = random.Random(seed); m = mats()
    water = ink('t_pond', (0.62, 0.72, 0.74), shade=0.05, wash=0.1, grain='water')
    n = 28; vs = [(0, 0, 0.06)]
    for k in range(n):
        a = k / n * 6.283; rr = 1 + 0.18 * math.sin(a * 3 + seed) + 0.1 * math.cos(a * 5)
        vs.append((math.cos(a) * w * 0.38 * rr, math.sin(a) * d * 0.36 * rr, 0.06))
    poly('pg_water', vs, [(0, k + 1, (k + 1) % n + 1) for k in range(n)], water)
    for k in range(n):
        if k % 2: sphere(f'pg_rock{k}', (vs[k + 1][0] * 1.06, vs[k + 1][1] * 1.08, 0.2), r.uniform(0.4, 0.8), m['stone'], scale=(1.3, 1, 0.6), sub=1)
    sphere('pg_island', (w * 0.12, d * 0.05, 0.0), 3.0, ink('t_moss', (0.62, 0.70, 0.52), shade=0.3), scale=(1.4, 1, 0.35), sub=2)
    tree(w * 0.12, d * 0.05, 0.9, 'pine', seed=600 + seed, z=0.6)
    models.bridge('pg_bridge', (-w * 0.05, -d * 0.36), (-w * 0.05, -d * 0.05), width=1.8, rise=1.0, z0=0.25)
    stone_lantern('pg_toro', -w * 0.3, -d * 0.1, 1.0); stone_lantern('pg_toro2', w * 0.32, d * 0.2, 0.9)
    for k in range(8):
        a = r.uniform(0, 6.28); tree(math.cos(a) * w * 0.5, math.sin(a) * d * 0.5, r.uniform(0.9, 1.2), r.choice(['pine', 'maple', 'sakura', 'maple']), seed=620 + seed * 10 + k)
    for sx in (-1, 1): bench(f'pg_bench{sx}', sx * w * 0.25, -d * 0.48, 0.0)

def stone_lantern_pair(name='slp', gap=4.0):
    for sx in (-1, 1): stone_lantern(f'{name}{sx}', sx * gap / 2, 0, 1.0)

def well_privy():
    """Shared alley well and privy (the heart of every back alley)."""
    m = mats(); models.well()
    box('wp_privy', (2.6, 0.4, 1.0), (1.2, 1.2, 2.0), m['wood2'])
    box('wp_privydoor', (2.6, -0.22, 0.6), (0.9, 0.04, 1.2), m['wood'])
    gable_roof('wp_proof', 2.6, 0.4, 1.4, 1.4, 2.0, 0.4, 0.2, m['shingle'], axis='x', ribs=False)
    box('wp_trash', (-2.2, 0.3, 0.35), (1.0, 0.8, 0.7), m['wood'])
    laundry('wp_laundry', 0, 1.8, 3.2, 4)

def nobori_pair(key='hono'):
    for sx in (-1, 1): nobori(f'np{sx}', key, sx * 1.6, 0, h=4.0)

def lantern_row(n=6, gap=2.2):
    """String of paper lanterns on a line between two poles (festival street)."""
    m = mats(); L = (n + 1) * gap
    for sx in (-1, 1): seg(f'lr_pole{sx}', (sx * L / 2, 0, 0), (sx * L / 2, 0, 4.2), 0.05, m['dark'], segs=6)
    seg('lr_line', (-L / 2, 0, 4.0), (L / 2, 0, 4.0), 0.01, m['dark'], segs=4)
    for i in range(n): lantern(-L / 2 + gap * (i + 1), 0, 3.6, red=i % 2 == 0, hang=False, s=0.7)

# name: (builder, kwargs, width along the road, depth)
BUILDINGS = {
    **{f'shop_{k}': (shop, dict(kind=k, w=(7.0 if not SHOPS[k][2] else 8.0), d=11.0, seed=i * 7 + 3), (7.0 if not SHOPS[k][2] else 8.0), 11.0)
       for i, k in enumerate(SHOPS)},
    **{f'shop_{k}_b': (shop, dict(kind=k, w=6.5, d=10.5, seed=i * 11 + 5, two=not SHOPS[k][2]), 6.5, 10.5)
       for i, k in enumerate(['rice', 'sake', 'kimono', 'tea', 'pharmacy', 'sweets', 'books', 'pottery', 'tofu', 'greengrocer', 'fish', 'soba'])},
    'teahouse_a': (teahouse, dict(seed=0), 8.0, 6.0), 'teahouse_b': (teahouse, dict(seed=1), 8.0, 6.0),
    'sento': (sento, dict(), 14.0, 18.0), 'terakoya': (terakoya, dict(), 10.0, 9.0), 'physician': (physician, dict(), 11.0, 10.0),
    'theatre': (theatre, dict(), 24.0, 30.0), 'bugyosho': (bugyosho, dict(), 34.0, 22.0),
    'nagaya4': (nagaya, dict(units=4, seed=1), 11.0, 4.5), 'nagaya6': (nagaya, dict(units=6, seed=2), 16.5, 4.5), 'nagaya8': (nagaya, dict(units=8, seed=3), 22.0, 4.5),
    'temple_a': (temple_small, dict(seed=1), 44.0, 56.0), 'temple_b': (temple_small, dict(seed=2), 44.0, 56.0),
}
PIECES = {
    'kido': (kido, dict()), 'inari': (inari, dict()), 'well_privy': (well_privy, dict()), 'willow_0': (willow, dict(seed=1)),
    'willow_1': (willow, dict(seed=2, s=1.15)), 'boat_0': (boat, dict(seed=0)), 'boat_1': (boat, dict(seed=1)),
    'pond_garden': (pond_garden, dict()), 'nobori_hono': (nobori_pair, dict(key='hono')), 'nobori_inari': (nobori_pair, dict(key='inari')),
    'lantern_row': (lantern_row, dict()), 'stone_lanterns': (stone_lantern_pair, dict()),
    'torii_red': (lambda: torii('tr', 0, 0, h=5.0, w=4.4), dict()), 'torii_stone': (lambda: torii('ts', 0, 0, h=6.0, w=5.2, red=False), dict()),
    'teabench': (lambda: (bench('tb', 0, 0, 0, red=True), umbrella('tbu', -0.6, -0.6, r=1.3, h=2.6)), dict()),
    'pots': (lambda: pots('pp', 0, 0, 3, 1), dict()), 'laundry': (lambda: laundry('ld', 0, 0, 3.0, 2), dict()),
    'graves': (lambda: gravestones('gv', -9, -2, 12, 3, 4), dict()),
}

def library(lib):
    """Adds every building and piece above to the model library (collections named lib_<name>)."""
    from inklib import Capture
    for name, spec in list(BUILDINGS.items()) + [(k, (v[0], v[1], 0, 0)) for k, v in PIECES.items()]:
        fn, kw = spec[0], spec[1]
        with Capture() as cp: fn(**kw)
        lib[name] = models.to_collection('lib_' + name, cp.objs)
    return lib


# ------------------------------------------------------------------ open shop rooms
FOOD = {'soba', 'sushi', 'eel', 'dango'}
_PL = {}
def P(name, x, y, z=0.0, rot=0.0, s=1.0):
    """Places one prop from the prop library (blender/props/library.py), built fresh at (x, y, z), turned rot radians."""
    if not _PL:
        import sys; sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'props')); import library as L; _PL['L'] = L
    from inklib import Capture
    from mathutils import Matrix
    with Capture() as cp: _PL['L'].PROPS[name][0]()
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4)
    for o in cp.objs:
        if o.parent is None: o.matrix_world = M @ o.matrix_world
    return cp.objs

def interior(kind, w, fy, D, seed):
    """The open front room of a shop: earth-floored doma along the street, a raised floor with tatami behind it, side
    walls, a ceiling, a back wall with a curtained doorway, and the trade's furniture and stock."""
    m = mats(); r = random.Random(seed * 3 + 1); hw = w / 2 - 0.12; yb = fy + D; H = 2.62
    food = kind in FOOD; doma = 1.3 if not food else D - 1.5   # restaurants: a deep earth floor with benches and the kitchen
    tat = ink('t_tatami', (0.80, 0.76, 0.56), shade=0.2, grain='thatch'); heri = ink('t_heri', (0.16, 0.18, 0.22), shade=0.2)
    earth = ink('t_doma', (0.58, 0.52, 0.44), shade=0.25, grain='stone')
    box('i_doma', (0, fy + D / 2, 0.02), (w - 0.2, D, 0.04), earth)
    for sx in (-1, 1): box(f'i_side{sx}', (sx * (hw + 0.04), fy + D / 2, H / 2), (0.08, D, H), m['plaster2'])
    box('i_ceil', (0, fy + D / 2, H + 0.03), (w - 0.2, D, 0.06), m['wood'])
    for k in range(4): box(f'i_joist{k}', (0, fy + 0.4 + k * (D - 0.6) / 3, H - 0.05), (w - 0.25, 0.1, 0.1), m['dark'])
    # back wall: dark wood panels, a doorway to the house with a short white noren
    box('i_back', (0, yb - 0.03, H / 2), (w - 0.2, 0.06, H), m['wood'])
    dx = r.choice([-1, 1]) * w * 0.28
    box('i_backdoor', (dx, yb - 0.065, 0.95 + (0.45 if not food else 0)), (0.95, 0.02, 1.9), m['black'])
    box('i_backnoren', (dx, yb - 0.08, 2.15), (1.0, 0.01, 0.55), m['n_white'] if r.random() < 0.6 else m['n_indigo'])
    # the raised floor
    fz = 0.45; fy0 = fy + doma; fd = yb - fy0
    if fd > 0.4:
        span = (-hw, hw) if not food else ((-hw, 0.2) if dx > 0 else (-0.2, hw))
        cx, cw = (span[0] + span[1]) / 2, span[1] - span[0]
        box('i_floorbody', (cx, fy0 + fd / 2, fz / 2), (cw, fd, fz), m['wood2'])
        box('i_floor', (cx, fy0 + fd / 2, fz + 0.015), (cw - 0.04, fd - 0.04, 0.03), tat)
        box('i_kamachi', (cx, fy0 + 0.05, fz + 0.02), (cw + 0.02, 0.12, 0.08), m['dark'])   # the polished edge beam
        nt = max(1, int(cw / 0.95))
        for k in range(1, nt): box(f'i_heri{k}', (span[0] + k * cw / nt, fy0 + fd / 2, fz + 0.032), (0.04, fd - 0.06, 0.006), heri)
        box('i_step', (cx + cw * 0.3, fy0 - 0.25, 0.12), (0.8, 0.36, 0.2), m['stone'])
    # lanterns: a hanging paper lantern and a floor lamp
    P('chochin', -w * 0.18, fy + 0.9, H - 0.75)
    if fd > 0.4: P('andon', hw - 0.45, yb - 0.45, fz + 0.03)
    if food: return eatery(kind, w, fy, D, seed, dx, hw, yb, fz, fy0)
    group = {'kimono': 'cloth', 'towels': 'cloth', 'money': 'money', 'pawn': 'money', 'pharmacy': 'drawers', 'tobacco': 'drawers',
             'books': 'books', 'prints': 'books', 'paper': 'books', 'tea': 'jars', 'sweets': 'jars', 'pottery': 'jars',
             'rice': 'bulk', 'sake': 'bulk', 'oil': 'bulk', 'charcoal': 'bulk', 'umbrella': 'hang', 'geta': 'hang', 'hardware': 'hang',
             'fish': 'market', 'greengrocer': 'market', 'tofu': 'market'}.get(kind, 'jars')
    # the counting desk behind its low lattice (choba-goshi) on the raised floor, with abacus and ledger
    cs = 1 if dx < 0 else -1; bxp = cs * (hw - 0.9)
    if group != 'market':
        P('shop_counter', bxp, fy0 + 0.75, fz + 0.03)
        P('soroban', bxp - 0.1, fy0 + 0.75, fz + 0.26); P('ledger', bxp + 0.2, fy0 + 0.72, fz + 0.25)
        if group == 'money': P('money_chest_open', bxp - 0.6, fy0 + 1.3, fz + 0.03); P('balance_scale', bxp + 0.15, fy0 + 1.2, fz + 0.03)
    sx0 = -hw + 0.3; sx1 = hw - 0.3; shelf = m['dark']
    if group in ('cloth', 'books', 'jars', 'drawers', 'hang', 'money'):
        # wall shelves (tana) along the back wall, either side of the doorway, filled with the trade's stock
        cols = [(0.30, 0.38, 0.56), (0.78, 0.34, 0.30), (0.88, 0.84, 0.74), (0.50, 0.60, 0.48), (0.60, 0.46, 0.58), (0.30, 0.30, 0.34), (0.82, 0.70, 0.42)]
        for side in (-1, 1):
            a, b = (sx0, dx - 0.6) if side < 0 else (dx + 0.6, sx1)
            if b - a < 0.6: continue
            L = b - a; c = (a + b) / 2; y = yb - 0.25
            for sx_ in (a, b): box(f'i_shpost{side}{sx_:.1f}', (sx_, y, (fz + H) / 2), (0.06, 0.4, H - fz), shelf)
            for j, z in enumerate((fz + 0.5, fz + 1.0, fz + 1.5)):
                box(f'i_shelf{side}{j}', (c, y, z), (L, 0.4, 0.03), shelf)
                if group == 'cloth':   # bolts of cloth stacked flat, ends out
                    n = int(L / 0.34)
                    for i in range(n):
                        for q in range(2): box(f'i_bolt{side}{j}{i}{q}', (a + 0.2 + i * (L - 0.3) / max(1, n - 1), y, z + 0.07 + q * 0.12), (0.28, 0.34, 0.11), ink(f't_bolt{(i + j + q) % 7}', cols[(i + j + q + seed) % 7], shade=0.2, wash=0.2))
                elif group == 'books':
                    n = int(L / 0.24)
                    for i in range(n): box(f'i_book{side}{j}{i}', (a + 0.15 + i * (L - 0.25) / max(1, n - 1), y, z + 0.06 + 0.03 * (i % 3)), (0.2, 0.3, 0.1 + 0.06 * (i % 3)), ink(f't_bk{i % 4}', [(0.24, 0.30, 0.44), (0.88, 0.84, 0.74), (0.52, 0.30, 0.24), (0.40, 0.44, 0.36)][(i + j) % 4], shade=0.2))
                elif group in ('jars', 'money'):
                    n = int(L / 0.32)
                    for i in range(n): cyl(f'i_jar{side}{j}{i}', (a + 0.18 + i * (L - 0.3) / max(1, n - 1), y, z + 0.14), 0.11, 0.26, ink(f't_jr{i % 3}', [(0.48, 0.40, 0.34), (0.30, 0.34, 0.40), (0.62, 0.56, 0.46)][(i + j) % 3], shade=0.35), seg=10, r2=0.08)
                elif group == 'drawers':   # a wall of little drawers (hyakumi-dansu): rows of small fronts with dark pulls
                    n = int(L / 0.2)
                    for i in range(n):
                        box(f'i_drw{side}{j}{i}', (a + 0.12 + i * (L - 0.22) / max(1, n - 1), y - 0.19, z + 0.24), (0.17, 0.02, 0.4), m['wood2'])
                        sphere(f'i_pull{side}{j}{i}', (a + 0.12 + i * (L - 0.22) / max(1, n - 1), y - 0.21, z + 0.24), 0.018, m['black'], sub=1)
                elif group == 'hang':
                    n = int(L / 0.3)
                    for i in range(n): cyl(f'i_hang{side}{j}{i}', (a + 0.15 + i * (L - 0.25) / max(1, n - 1), y, z + 0.22), 0.05, 0.42, ink(f't_hg{i % 3}', [(0.62, 0.30, 0.24), (0.86, 0.80, 0.62), (0.30, 0.36, 0.44)][(i + seed) % 3], shade=0.3), seg=8)
    if group == 'cloth':
        # bolts unrolled on the tatami for a customer, and a stand with a kimono on show
        for i in range(3): box(f'i_unroll{i}', (-cs * 0.6 + i * 0.5 - 0.5, fy0 + 0.9 + i * 0.1, fz + 0.04), (0.36, 1.1, 0.01), ink(f't_ur{i}', [(0.30, 0.38, 0.56), (0.78, 0.34, 0.30), (0.50, 0.60, 0.48)][i], shade=0.15, wash=0.2))
        seg('i_ikou', (-cs * (hw - 0.5), yb - 0.9, fz + 1.7), (-cs * (hw - 1.9), yb - 0.9, fz + 1.7), 0.02, m['dark'], segs=5)
        box('i_kimono', (-cs * (hw - 1.2), yb - 0.9, fz + 1.05), (1.25, 0.04, 1.3), ink('t_kimono_show', [(0.66, 0.24, 0.30), (0.26, 0.34, 0.52)][seed % 2], shade=0.15, wash=0.25))
        P('tansu', -cs * (hw - 0.6), fy0 + 1.0, fz + 0.03, rot=-cs * math.pi / 2)
    elif group == 'drawers':
        P('water_jar', -cs * (hw - 0.6), fy0 + 0.8, fz + 0.03)
    elif group == 'books':
        for i in range(3): box(f'i_pile{i}', (-cs * 0.8 + i * 0.35, fy0 + 0.6, fz + 0.1), (0.24, 0.32, 0.17), ink('t_bk1', (0.88, 0.84, 0.74), shade=0.2))
    elif group == 'bulk':
        stock = {'rice': 'rice_bales', 'sake': 'barrel_stack', 'oil': 'barrel_stack', 'charcoal': 'basket_stack'}[kind]
        P(stock, -cs * (hw - 1.0), fy + 0.8, 0.04, rot=r.uniform(-0.2, 0.2)); P(stock, 0.2 * cs, yb - 0.9, fz + 0.03) if fd > 1.2 else None
    elif group == 'hang':
        if kind == 'umbrella':
            P('umbrellas_drying', -cs * (hw - 1.1), fy + 0.75, 0.04); P('umbrella_closed', cs * 0.2, fy0 + 0.9, fz + 0.03)
        else: P('crate_stack', -cs * (hw - 0.8), fy + 0.7, 0.04)
    elif group == 'market':
        P({'fish': 'fish_display', 'greengrocer': 'vegetable_stall', 'tofu': 'pickle_barrel'}[kind], 0.0, fy + 0.75, 0.04)
        P('basket_stack', -hw + 0.6, fy + 1.6, 0.04); P('crate_stack', hw - 0.7, fy0 + 0.6, fz + 0.03)
    P('cushions', cs * (hw - 0.6), yb - 0.7, fz + 0.03) if fd > 1.0 else None

def eatery(kind, w, fy, D, seed, dx, hw, yb, fz, fy0):
    """Soba, sushi, eel and dango houses: a kitchen (stove, pots, chopping board) on one side of the earth floor, a raised
    eating platform with trays and cushions on the other, benches for quick customers, menu tags on the back wall."""
    m = mats(); r = random.Random(seed); ks = 1 if dx > 0 else -1   # kitchen on the doorway side
    kx = ks * (hw - 0.9)
    P('kamado', kx, yb - 0.55, 0.04, rot=math.pi)
    box('i_kcounter', (kx - ks * 0.2, fy + 1.4, 0.42), (1.5, 0.6, 0.84), m['wood'])
    box('i_kctop', (kx - ks * 0.2, fy + 1.4, 0.86), (1.6, 0.66, 0.05), m['wood2'])
    if kind == 'sushi': P('fish_board', kx - ks * 0.3, fy + 1.4, 0.885); P('sushi', kx + ks * 0.25, fy + 1.35, 0.885)
    elif kind == 'soba':
        for i in range(3): P('soba_bowl', kx - ks * (0.6 - i * 0.25), fy + 1.35, 0.885)
    elif kind == 'eel':   # eel grilled over charcoal at the street front: the smell was the advertisement
        box('i_grill', (kx, fy + 0.35, 0.4), (1.0, 0.4, 0.8), m['black']); box('i_coals', (kx, fy + 0.35, 0.81), (0.9, 0.32, 0.03), ink('t_ember', (0.95, 0.42, 0.16), shade=0.05, glow=True))
        for i in range(6): seg(f'i_skewer{i}', (kx - 0.4 + i * 0.16, fy + 0.2, 0.86), (kx - 0.4 + i * 0.16, fy + 0.5, 0.86), 0.006, m['wood2'], segs=3); box(f'i_eel{i}', (kx - 0.4 + i * 0.16, fy + 0.35, 0.87), (0.09, 0.26, 0.015), ink('t_kabayaki', (0.52, 0.30, 0.16), shade=0.3))
    elif kind == 'dango': P('dango', kx, fy + 1.35, 0.885)
    P('water_jar', kx + ks * 0.55, yb - 1.4, 0.04)
    for i in range(5): box(f'i_menu{i}', (-ks * 0.4 + i * 0.32 * -ks, yb - 0.07, 1.95), (0.18, 0.01, 0.5), ink('t_menu', (0.95, 0.93, 0.86), shade=0.1))
    for i in range(5): box(f'i_menuch{i}', (-ks * 0.4 + i * 0.32 * -ks, yb - 0.08, 1.95), (0.035, 0.01, 0.34), ink('t_menuink', (0.12, 0.11, 0.10), shade=0.1))
    # benches in the doma, trays on the raised platform
    bench('i_bench', -ks * 0.6, fy + 0.9, 0.0, red=kind in ('dango', 'eel'), L=1.5)
    if yb - fy0 > 0.6:
        for i in range(2):
            P('meal_tray', -ks * (0.6 + i * 0.9), fy0 + 0.65, fz + 0.03)
            P('cushions', -ks * (0.6 + i * 0.9), fy0 + 1.05, fz + 0.03, s=0.9)
    P('chochin', ks * 0.9, fy + 0.4, 1.85)
