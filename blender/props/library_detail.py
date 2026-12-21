"""Second detail pass on the prop library: every prop gets the small parts a close-up shows (nail heads, joints, cord
bindings, rims, contents, labels, wear). Each function here runs right after the prop of the same name is built, in the
same coordinates, so the base models stay readable and the extra detail stays in one place."""
import math, random
from mathutils import Vector
import library as L
from library import m, bx, cy, lathe, ring, prism, tube, rod, sphere, poly, pillow, mon, koban, stave_bucket

MORE = {}
def more(fn):
    MORE[fn.__name__] = fn; return fn

def nails(name, pts, r=0.004, mat='iron'):
    for k, p in enumerate(pts): sphere(f'{name}{k}', p, r, m(mat), scale=(1, 1, 0.6) if abs(p[2]) > 0 else (1, 1, 1), sub=1)

def label(name, loc, w, h, rot=(0, 0, 0), lines=3, mat='paper', ink_='ink'):
    """A paper label with brushed characters (short dark strokes), standing in the xz plane."""
    bx(name, loc, (w, 0.002, h), m(mat), rot, bevel=0)
    for k in range(lines):
        x = loc[0] + (k - (lines - 1) / 2) * w / (lines + 0.5)
        for j in range(3):
            bx(f'{name}_s{k}{j}', (x, loc[1] - 0.0015, loc[2] + h * 0.3 - j * h * 0.28), (w * 0.12, 0.001, h * 0.07 * (1 + 0.6 * ((k + j) % 2))), m(ink_), rot, bevel=0)

def weave(name, R, z0, z1, n, mat, sy=1.0, r1=None, thick=0.004):
    """Vertical stakes of a woven basket wall (the base model has the horizontal weavers)."""
    r1 = R if r1 is None else r1
    for k in range(n):
        a = 2 * math.pi * k / n
        rod(f'{name}{k}', (math.cos(a) * R, math.sin(a) * R * sy, z0), (math.cos(a) * r1, math.sin(a) * r1 * sy, z1), thick, m(mat), segs=3)

# ------------------------------------------------------------------ money
@more
def koban_tray():
    for s in (-1, 1):  # the stand's cut-out sides (sanbo)
        prism(f'ktd_eye{s}', [(-0.025, 0.0), (0.025, 0.0), (0.02, 0.03), (0.0, 0.04), (-0.02, 0.03)], 0.004, m('ink'), loc=(0, s * 0.071, 0.03), plane='xz')
    for k in range(5): koban(f'ktd_loose{k}', (0.16 + k * 0.012, -0.05 + k * 0.025, 0.004 + k * 0.001), lean=0.05, rz=0.4 * k)
    label('ktd_note', (0.0, -0.115, 0.13), 0.08, 0.03, lines=2)

@more
def mon_pile():
    for s in range(2):  # two strings among the loose coins
        for k in range(30):
            t = k / 29; p = Vector((-0.12 + t * 0.2, -0.06 + s * 0.1 + 0.02 * math.sin(t * 6), 0.014))
            o = mon(f'mpd{s}_{k}', p); o.rotation_euler = (0, math.pi / 2, 0)
        tube(f'mpd_cord{s}', [(-0.13, -0.06 + s * 0.1, 0.014), (0.09, -0.06 + s * 0.1, 0.014), (0.12, -0.08 + s * 0.1, 0.01)], 0.0016, m('rope'))
    lathe('mpd_purse', [(0, 0), (0.04, 0.0), (0.05, 0.04), (0.035, 0.07), (0.02, 0.075), (0.03, 0.09), (0, 0.085)], m('brown_cloth'), loc=(0.11, 0.08, 0), seg=14)
    ring('mpd_draw', 0.022, 0.003, m('red'), loc=(0.11, 0.08, 0.073), seg=12, seg2=3)

@more
def money_chest():
    W, D, H = 0.42, 0.26, 0.24
    for x in (-0.12, 0.12):  # rivets along the iron bands
        nails(f'mcd_n{x}', [(x, -D / 2 - 0.004, z) for z in (0.04, 0.1, 0.16)] + [(x, -0.06, H + 0.004), (x, 0.06, H + 0.004)], r=0.005)
    for k in range(3): bx(f'mcd_plank{k}', (0, -D / 2 - 0.0015, 0.05 + k * 0.06), (W - 0.06, 0.001, 0.003), m('wood'), bevel=0)
    label('mcd_seal', (0.0, -D / 2 - 0.004, H * 0.86), 0.035, 0.09, rot=(0, 0, 0), lines=1)
    for s in (-1, 1): tube(f'mcd_rope{s}', [(s * (W / 2 + 0.006), -0.03, H * 0.62), (s * (W / 2 + 0.05), 0, H * 0.45), (s * (W / 2 + 0.006), 0.03, H * 0.62)], 0.006, m('rope'))

@more
def money_chest_open():
    W, D, H = 0.42, 0.26, 0.20
    bx('mod_lining', (0, D / 2 + 0.06, H + 0.1), (W - 0.02, 0.004, 0.2), m('lacquer_red'), rot=(-0.35, 0, 0), bevel=0)
    for k in range(4): koban(f'mod_floor{k}', (0.24 + k * 0.03, -0.2 + k * 0.02, 0.003), lean=0, rz=k)
    for k in range(3): label(f'mod_tag{k}', (-0.14 + k * 0.14, -D / 2 - 0.004, H * 0.6), 0.03, 0.05, lines=1)

@more
def silver_chogin():
    rnd = random.Random(4)
    for k in range(5):
        for j in range(3): bx(f'scd_st{k}{j}', (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.033 + k * 0.004), (0.008, 0.008, 0.002), m('ink'), bevel=0)
    for s in (-1, 1): ring(f'scd_lip{s}', 0.12, 0.003, m('brass'), loc=(0, 0, 0.012), seg=28, seg2=3)
    lathe('scd_wt', [(0, 0), (0.02, 0), (0.015, 0.025), (0.008, 0.03), (0, 0.03)], m('brass'), loc=(0.17, 0.05, 0), seg=12)

@more
def soroban():
    for s in (-1, 1):
        for y in (-1, 1): sphere(f'sod_c{s}{y}', (s * 0.17, y * 0.045, 0.02), 0.006, m('brass'), sub=1)
    for k in range(5): sphere(f'sod_dot{k}', (-0.14 + k * 0.07, 0.0175, 0.0205), 0.0025, m('white'), sub=1)

@more
def balance_scale():
    bx('bsd_drawer', (0, -0.091, 0.02), (0.14, 0.004, 0.025), m('wood'))
    ring('bsd_pull', 0.008, 0.002, m('brass'), loc=(0, -0.095, 0.02), rot=(math.pi / 2, 0, 0), seg=10, seg2=3)
    for k in range(3): lathe(f'bsd_wt{k}', [(0, 0), (0.012 - k * 0.002, 0), (0.008 - k * 0.001, 0.02 - k * 0.003), (0, 0.02 - k * 0.003)], m('brass'), loc=(0.1 + k * 0.025, -0.05, 0.04), seg=10)
    lathe('bsd_finial', [(0, 0.46), (0.01, 0.46), (0.006, 0.49), (0, 0.5)], m('brass'), seg=10)

@more
def ledger():
    tube('lgd_loop', [(-0.075, 0.11, 0.074), (-0.08, 0.16, 0.09), (-0.075, 0.2, 0.074)], 0.002, m('white'))
    for k in range(6): bx(f'lgd_page{k}', (0.087, 0, 0.012 + k * 0.01), (0.002, 0.24, 0.001), m('paper'), bevel=0)

@more
def shop_counter():
    bx('cbd_cashbox', (-0.35, 0.05, 0.27), (0.22, 0.16, 0.12), m('wood_dark'))
    bx('cbd_slot', (-0.35, 0.05, 0.331), (0.12, 0.02, 0.002), m('ink'), bevel=0)
    for k in range(3): mon(f'cbd_coin{k}', (-0.3 + k * 0.03, -0.05, 0.216))
    lathe('cbd_tea', [(0, 0.215), (0.03, 0.215), (0.035, 0.29), (0.03, 0.29), (0, 0.22)], m('glaze_brown'), loc=(0.35, 0.1, 0), seg=14)
    rod('cbd_kiseru', (0.2, 0.12, 0.218), (0.42, 0.06, 0.218), 0.004, m('bamboo'), segs=5)

@more
def rice_bales():
    rnd = random.Random(7)
    for k, (x, z) in enumerate([(-0.24, 0.23), (0.24, 0.23), (0.0, 0.62)]):
        for s in (-1, 1):  # straw ends splaying out of the caps
            for j in range(10):
                a = j * 0.628; r = 0.15
                rod(f'rbd_tuft{k}{s}{j}', (x + math.cos(a) * r * 0.5, s * 0.39, z + math.sin(a) * r * 0.5), (x + math.cos(a) * r, s * (0.43 + rnd.uniform(0, 0.03)), z + math.sin(a) * r), 0.006, m('straw'), segs=3, r2=0.002)
    label('rbd_tag', (0.0, -0.4, 0.68), 0.06, 0.1, lines=1, mat='paper_old')

# ------------------------------------------------------------------ containers
@more
def bucket():
    for s in (-1, 1): sphere(f'bkd_peg{s}', (s * 0.16, 0, 0.34), 0.012, m('wood_dark'), scale=(0.6, 1, 1), sub=1)
    for k in range(12): sphere(f'bkd_rip{k}', (math.cos(k) * 0.06, math.sin(k * 1.3) * 0.06, 0.213), 0.03, m('water'), scale=(1.6, 0.3, 0.03), sub=1)
    tube('bkd_cloth', [(0.13, 0.02, 0.27), (0.16, 0.03, 0.22), (0.165, 0.035, 0.12)], 0.012, m('white'))

@more
def well_bucket():
    for k in range(4): ring(f'wbd_knot{k}', 0.01, 0.004, m('rope'), loc=(0, 0, 0.4 + k * 0.15), seg=8, seg2=3)
    for s in (-1, 1): sphere(f'wbd_lug{s}', (s * 0.13, 0, 0.22), 0.012, m('iron'), sub=1)

@more
def shoulder_buckets():
    for s in (-1, 1):
        x = s * 0.65; ring(f'sbd_notch{s}', 0.02, 0.005, m('rope'), loc=(x, 0, 1.25), rot=(0, math.pi / 2, 0), seg=10, seg2=3)
        for k in range(8): sphere(f'sbd_drop{s}{k}', (x + math.cos(k) * 0.1, math.sin(k) * 0.1, 0.02), 0.03, m('water'), scale=(1.5, 1.5, 0.05), sub=1)
        rod(f'sbd_ladle{s}', (x, 0.0, 0.3), (x + 0.1 * s, 0.08, 0.5), 0.006, m('bamboo'), segs=4)

@more
def wash_tub():
    for k in range(6): rod(f'wtd_rib{k}', (0.12 + 0.03 * k * 0.6, -0.2 + 0.07 * k, 0.12 + 0.05 * k), (0.28 + 0.03 * k * 0.6, -0.2 + 0.07 * k, 0.28 - 0.05 * k * 0.2), 0.004, m('wood'), segs=3)
    pillow('wtd_soap', 0.05, 0.03, 0.02, m('white'), loc=(-0.25, -0.33, 0.2))
    for k in range(3): sphere(f'wtd_suds{k}', (-0.1 + k * 0.08, -0.05 * k, 0.157), 0.04, m('white'), scale=(1, 1, 0.25), sub=2)
    tube('wtd_hang', [(-0.3, 0.2, 0.2), (-0.38, 0.25, 0.12), (-0.4, 0.28, 0.01)], 0.02, m('indigo'))

@more
def sake_barrel():
    R, H = 0.27, 0.62
    for row in range(4):  # the diamond net of rope over the straw
        for k in range(12):
            a0 = k * math.pi / 6 + (row % 2) * math.pi / 12; z0 = 0.08 + row * 0.12
            tube(f'skd_net{row}{k}', [(math.cos(a0) * (R + 0.032), math.sin(a0) * (R + 0.032), z0), (math.cos(a0 + 0.26) * (R + 0.033), math.sin(a0 + 0.26) * (R + 0.033), z0 + 0.12)], 0.004, m('rope'), seg=3)
    cy('skd_tap', (0.12, -R - 0.03, 0.12), 0.018, 0.06, m('wood_light'), rot=(math.pi / 2, 0, 0), seg=10)
    cy('skd_spigot', (0.12, -R - 0.065, 0.12), 0.008, 0.03, m('bamboo'), rot=(math.pi / 2, 0, 0), seg=8)
    ring('skd_rim', R - 0.015, 0.012, m('rope'), loc=(0, 0, H + 0.01), seg=28, seg2=4)

@more
def sake_set():
    for k in range(3): cy(f'ssd_sake{k}', (0.07, -0.06 + k * 0.05, 0.05), 0.02, 0.002, m('rice'), seg=14)
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'ssd_foot{sx}{sy}', (sx * 0.13, sy * 0.09, -0.004), (0.03, 0.03, 0.008), m('lacquer_red'))
    label('ssd_tag', (-0.07, 0.03 - 0.046, 0.1), 0.03, 0.04, lines=1)

@more
def water_jar():
    for k in range(10):
        a = k * 0.63; rod(f'wjd_drip{k}', (math.cos(a) * 0.245, math.sin(a) * 0.245, 0.42), (math.cos(a) * 0.262, math.sin(a) * 0.262, 0.27 - 0.03 * (k % 3)), 0.007, m('celadon'), segs=4)
    for s in (-1, 1): ring(f'wjd_ear{s}', 0.025, 0.006, m('glaze_brown'), loc=(s * 0.21, 0, 0.46), rot=(0, math.pi / 2, 0), seg=10, seg2=3)

@more
def basket():
    weave('bsd_stake', 0.14, 0.02, 0.165, 24, 'wood_light', r1=0.2)
    for k in range(5): sphere(f'bsd_egg{k}', (math.cos(k * 1.3) * 0.07, math.sin(k * 1.3) * 0.07, 0.05), 0.025, m('white'), scale=(1, 1, 1.25), sub=2)
    for k in range(3): ring(f'bsd_bind{k}', 0.012, 0.004, m('rope'), loc=(0.2 * math.cos(0.2 + k * 0.08), 0.0, 0.17 + k * 0.03), seg=8, seg2=3)

@more
def back_basket():
    weave('bbd_stake', 0.16, 0.02, 0.62, 18, 'wood_light', sy=0.75, r1=0.245)
    tube('bbd_rope', [(-0.2, -0.05, 0.6), (0, -0.2, 0.75), (0.2, -0.05, 0.6)], 0.008, m('rope'))

@more
def winnowing_basket():
    for k in range(9): rod(f'wnd_rib{k}', (-0.25 + k * 0.06, -0.2, 0.009), (-0.25 + k * 0.06, 0.24, 0.009), 0.003, m('wood_light'), segs=3)

@more
def crate():
    nails('crd_n', [(x, -0.202, z) for x in (-0.27, 0.27) for z in (0.06, 0.2, 0.34)] + [(x, y, 0.402) for x in (-0.25, 0, 0.25) for y in (-0.15, 0.15)], r=0.005)
    for s in (-1, 1): bx(f'crd_cleat{s}', (s * 0.29, 0, 0.2), (0.02, 0.42, 0.42), m('wood'))
    for x in (-0.15, 0.15): ring(f'crd_knot{x}', 0.02, 0.008, m('rope'), loc=(x, 0, 0.41), seg=10, seg2=3)

@more
def jubako():
    for k in range(3):
        for j in range(4): sphere(f'jbd_flower{k}{j}', (-0.07 + j * 0.045, -0.107, 0.03 + k * 0.075), 0.008, m('gold'), scale=(1, 0.2, 1), sub=1)
    rod('jbd_hashi', (0.12, -0.1, 0.005), (0.12, 0.1, 0.005), 0.004, m('lacquer_red'), segs=4)

@more
def bundle():
    for k in range(8): rod(f'frd_fold{k}', (-0.15 + k * 0.04, -0.12, 0.03), (-0.12 + k * 0.035, -0.08, 0.17), 0.004, m('indigo_dark'), segs=3)
    rod('frd_stick', (-0.25, 0.0, 0.19), (0.3, 0.0, 0.21), 0.012, m('bamboo'), segs=6)

@more
def tansu():
    W, D, H = 0.9, 0.42, 1.0
    for k in range(4): bx(f'tsd_lock{k}', (0.0 if k in (0, 3) else (-0.22 if k == 1 else 0.22), -D / 2 - 0.012, [0.18, 0.4, 0.62, 0.88][k]), (0.03, 0.004, 0.03), m('iron'))
    for sx in (-1, 1): bx(f'tsd_strip{sx}', (sx * (W / 2 - 0.005), -D / 2 - 0.006, H / 2), (0.012, 0.006, H - 0.04), m('iron'), bevel=0)
    bx('tsd_base', (0, 0, 0.015), (W + 0.02, D + 0.02, 0.03), m('wood_dark'))

@more
def long_chest():
    W, D, H = 1.6, 0.7, 0.75
    nails('lcd_n', [(x, -D / 2 - 0.004, z) for x in (-0.6, -0.2, 0.2, 0.6) for z in (0.1, 0.38, 0.66)], r=0.007)
    bx('lcd_lock', (0, -D / 2 - 0.02, H - 0.06), (0.1, 0.03, 0.07), m('iron')); ring('lcd_hasp', 0.025, 0.005, m('iron'), loc=(0, -D / 2 - 0.035, H - 0.02), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)
    for sx in (-1, 1): ring(f'lcd_tie{sx}', 0.06, 0.012, m('rope'), loc=(sx * (W / 2 + 0.3), 0, H * 0.7), rot=(0, math.pi / 2, 0), seg=14, seg2=4)

@more
def gourd():
    lathe('gdd_band', [(0.0302, 0.125), (0.034, 0.12), (0.034, 0.13), (0.0302, 0.135)], m('lacquer_red'), seg=20)
    sphere('gdd_tassel', (0.07, 0, 0.05), 0.01, m('red'), scale=(1, 1, 1.8), sub=1)

# ------------------------------------------------------------------ weapons
def _sword_extras(name, loc, L_, rot_y=0.0):
    x, y, z = loc  # the kogai and kozuka pockets on the scabbard, a cord knot at the kurikata
    bx(f'{name}_kozuka', (x + 0.05, y - 0.017, z - 0.006), (0.09, 0.004, 0.012), m('gold'), bevel=0)
    for k in range(3): ring(f'{name}_kn{k}', 0.006, 0.0025, m('indigo'), loc=(x + 0.1 + k * 0.012, y + 0.005, z - 0.03), rot=(0, math.pi / 2, 0), seg=8, seg2=3)

@more
def katana():
    _sword_extras('kad', (-0.24, 0, 0.022), 0.75)
    for k in range(4): bx(f'kad_band{k}', (0.05 + k * 0.17, 0, 0.022 + 0.025 * ((0.29 + k * 0.17) / 0.75) ** 1.6), (0.012, 0.036, 0.036), m('lacquer_gold'), bevel=0.002)

@more
def katana_drawn():
    _sword('kdd_saya', 0.71, 0.26, 0.022, saya=True, loc=(-0.22, 0.12, 0.02))
    for o in [L.bpy.data.objects[n] for n in ('kdd_saya_tsuka', 'kdd_saya_tsuba', 'kdd_saya_kashira', 'kdd_saya_fuchi', 'kdd_saya_seppa', 'kdd_saya_menuki') if n in L.bpy.data.objects]:
        L.bpy.data.objects.remove(o)   # the empty scabbard lies beside the blade
    for k in range(int(0.26 / 0.026)):
        for t in ('a', 'b'):
            n = f'kdd_saya_ito{k}{t}'
            if n in L.bpy.data.objects: L.bpy.data.objects.remove(L.bpy.data.objects[n])
        n = f'kdd_saya_same{k}'
        if n in L.bpy.data.objects: L.bpy.data.objects.remove(L.bpy.data.objects[n])

from library import _sword

@more
def wakizashi():
    _sword_extras('wkd', (-0.15, 0, 0.02), 0.5)

@more
def tanto():
    tube('tnd_cord', [(0.0, 0, 0.0), (0.04, -0.03, -0.01), (0.1, -0.05, -0.012), (0.18, -0.04, -0.012)], 0.003, m('purple'))
    for k in range(4): rod(f'tnd_tas{k}', (0.18, -0.04, -0.012), (0.23, -0.05 + k * 0.008, -0.014), 0.0025, m('purple'), segs=3)

@more
def sword_rack():
    for s in (-1, 1):
        for k in range(6): sphere(f'srd_gold{s}{k}', (s * 0.36, -0.017, 0.05 + k * 0.05), 0.006, m('gold'), scale=(1, 0.3, 1), sub=1)
    bx('srd_cloth', (0, 0.02, 0.035), (0.6, 0.12, 0.01), m('purple'))

@more
def spear():
    for k in range(3): ring(f'ypd_band{k}', 0.0165, 0.003, m('brass'), loc=(0, 0, 2.45 + k * 0.05), seg=12, seg2=3)
    lathe('ypd_sheath', [(0, 0), (0.02, 0), (0.024, 0.08), (0.016, 0.22), (0, 0.26)], m('lacquer'), loc=(0.18, 0, 0.0), rot=(0, math.pi / 2, 0), seg=10)
    for k in range(6): rod(f'ypd_tas{k}', (0, 0, 2.62), (0.03 * math.cos(k), 0.03 * math.sin(k), 2.45), 0.004, m('red'), segs=3)

@more
def spear_procession():
    for k in range(4): ring(f'spd_band{k}', 0.017, 0.003, m('gold'), loc=(0, 0, 0.5 + k * 0.6), seg=12, seg2=3)

@more
def naginata():
    for k in range(10): rod(f'ngd_wrap{k}a', (0.017, -0.012, 0.8 + k * 0.05), (-0.017, 0.012, 0.825 + k * 0.05), 0.003, m('purple'), segs=3)
    lathe('ngd_cover', [(0, 0), (0.03, 0), (0.05, 0.25), (0.03, 0.5), (0, 0.55)], m('lacquer'), loc=(0.25, 0, 0.03), rot=(0, math.pi / 2, 0), seg=12, sy=0.35)

@more
def bow():
    tube('bwd_spare', [(0.15, 0.05, 0.02), (0.25, 0.08, 0.03), (0.3, 0.02, 0.02)], 0.002, m('white'))
    ring('bwd_spool', 0.04, 0.01, m('white'), loc=(0.25, 0.05, 0.01), seg=16, seg2=4)
    for k in range(4): ring(f'bwd_r{k}', 0.0125, 0.003, m('red'), loc=(-0.09 * (1 - (k / 4) ** 2), 0, 0.75 + 0.1 + k * 0.05), seg=10, seg2=3)

@more
def quiver():
    tube('qvd_strap', [(0.05, 0.0, 0.55), (0.12, 0.05, 0.4), (0.06, 0.03, 0.1)], 0.008, m('indigo'))

@more
def arrow():
    for k in range(3): ring(f'ard_band{k}', 0.0048, 0.0012, m('ink'), loc=(0.3 - k * 0.1, 0, 0.01), rot=(0, math.pi / 2, 0), seg=8, seg2=3)
    prism('ard_nock', [(0, -0.003), (0.012, -0.003), (0.012, 0.003), (0, 0.003)], 0.006, m('wood_dark'), loc=(-0.462, 0, 0.007), plane='xz')

@more
def matchlock():
    lathe('mld_flask', [(0, 0), (0.03, 0.0), (0.04, 0.03), (0.035, 0.07), (0.012, 0.09), (0.012, 0.11), (0, 0.11)], m('lacquer'), loc=(0.2, -0.2, 0.0), seg=14, sx=1.4, sy=0.6)
    for k in range(5): sphere(f'mld_ball{k}', (0.35 + k * 0.02, -0.18, 0.006), 0.006, m('iron'), sub=1)
    bx('mld_butt', (-0.31, 0, 0.0), (0.02, 0.042, 0.06), m('brass'))

@more
def armour_stand():
    for s in (-1, 1):  # kote sleeves of mail and the haidate thigh guards
        for k in range(6): ring(f'ayd_kote{s}{k}', 0.035, 0.006, m('iron'), loc=(s * 0.27, -0.04, 0.85 - k * 0.04), seg=10, seg2=3)
        for k in range(5): bx(f'ayd_hai{s}{k}', (s * 0.12, -0.17 - 0.004 * k, 0.4 - k * 0.04), (0.14, 0.012, 0.035), m('lacquer'), rot=(0.2, 0, 0))
    for k in range(12): sphere(f'ayd_kan{k}', (-0.15 + k * 0.027, -0.155, 0.95), 0.005, m('gold'), sub=1)
    tube('ayd_agemaki', [(0, 0.17, 0.95), (0.04, 0.2, 0.9), (0.0, 0.21, 0.85), (-0.04, 0.2, 0.9), (0, 0.17, 0.95)], 0.008, m('red'))

@more
def kabuto():
    for k in range(16):
        a = k * math.pi / 8
        for j in range(3): sphere(f'kbd_rv{k}{j}', (math.cos(a) * (0.13 - j * 0.03), math.sin(a) * (0.13 - j * 0.03), 0.2 + 0.05 + j * 0.04), 0.004, m('gold'), sub=1)

@more
def jingasa():
    for k in range(24):
        a = k * math.pi / 12; rod(f'jgd_rib{k}', (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.131), (math.cos(a) * 0.255, math.sin(a) * 0.255, 0.022), 0.0025, m('lacquer_gold'), segs=3)
    for s in (-1, 1): tube(f'jgd_tie{s}', [(s * 0.12, 0, 0.06), (s * 0.08, -0.05, -0.0), (s * 0.02, -0.06, 0.0)], 0.004, m('white'))

@more
def spear_rack():
    for k in range(3):
        x = -0.25 + k * 0.25
        for j in range(3): ring(f'ykd_b{k}{j}', 0.015, 0.003, m('brass'), loc=(x, -0.06, 1.0 + j * 0.5), seg=10, seg2=3)
    for s in (-1, 1): bx(f'ykd_cap{s}', (s * 0.4, 0, 2.42), (0.09, 0.09, 0.04), m('lacquer'))

@more
def field_shield():
    nails('tdd_n', [(x, -0.027, z) for x in (-0.3, 0.3) for z in (0.3, 1.2)], r=0.012)
    for k in range(4): bx(f'tdd_plank{k}', (-0.26 + k * 0.175, -0.026, 0.75), (0.004, 0.002, 1.48), m('wood'), bevel=0)
    for k in range(3): rod(f'tdd_arrow{k}', (-0.1 + k * 0.12, -0.03, 1.0 - k * 0.2), (-0.15 + k * 0.12, -0.5, 1.05 - k * 0.2), 0.004, m('bamboo'), segs=3)

@more
def war_banner():
    for k in range(6): sphere(f'nbd_knot{k}', (0.5, 0.0, 1.45 + k * 0.4), 0.012, m('white'), sub=1)
    lathe('nbd_finial', [(0, 3.6), (0.02, 3.6), (0.012, 3.7), (0, 3.75)], m('brass'), seg=10)

@more
def war_drum():
    for s in (-1, 1):
        for k in range(12):
            a = k * math.pi / 6; rod(f'wdd_lace{s}{k}', (math.cos(a) * 0.41, s * 0.25, 0.75 + math.sin(a) * 0.41), (math.cos(a + 0.2) * 0.43, s * 0.0, 0.75 + math.sin(a + 0.2) * 0.43), 0.004, m('rope'), segs=3)
    for s in (-1, 1): sphere(f'wdd_bachi_tip{s}', (0.3 + (0.05 if s > 0 else 0), -0.35, 0.02), 0.02, m('cypress'), sub=1)

@more
def jitte():
    for k in range(8): ring(f'jtd_wrap{k}', 0.0115, 0.002, m('ink'), loc=(-0.1 + k * 0.014, 0, 0.01), rot=(0, math.pi / 2, 0), seg=8, seg2=3)
    sphere('jtd_pommel', (-0.115, 0, 0.01), 0.012, m('iron'), sub=1)

@more
def practice_swords():
    bx('bkrd_sign', (0, 0.0, 0.95), (0.4, 0.02, 0.1), m('wood_light'))
    label('bkrd_sig', (0, -0.012, 0.95), 0.3, 0.06, lines=4, mat='wood_light')

@more
def archery_target():
    for k in range(4): rod(f'mtd_old{k}', (-0.4 + k * 0.2, 0.1, 0.24), (-0.38 + k * 0.2, -0.2, 0.3), 0.004, m('bamboo'), segs=3)
    for k in range(10): sphere(f'mtd_pebble{k}', (-0.45 + k * 0.1, -0.02, 0.24), 0.02, m('stone'), scale=(1, 1, 0.5), sub=1)

@more
def war_fan():
    for k in range(6): sphere(f'tfd_rivet{k}', (0.05 + k * 0.045, 0, 0.026), 0.003, m('brass'), sub=1)

# ------------------------------------------------------------------ household
@more
def andon():
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'and_foot{sx}{sy}', (sx * 0.15, sy * 0.15, 0.015), (0.05, 0.05, 0.03), m('wood_dark'))
    rod('and_oilpot', (0.0, 0.08, 0.235), (0.0, 0.08, 0.27), 0.02, m('clay'), segs=10)

@more
def chochin():
    for k in range(5): bx(f'chd_char{k}', (0.03, -0.138, 0.24 + k * 0.035), (0.02, 0.002, 0.01 + 0.006 * (k % 2)), m('ink'), rot=(0.25 - k * 0.12, 0, 0), bevel=0)

@more
def candle_stand():
    for k in range(3): rod(f'csd_drip{k}', (0.016 * math.cos(k * 2), 0.016 * math.sin(k * 2), 0.73), (0.018 * math.cos(k * 2), 0.018 * math.sin(k * 2), 0.67), 0.003, m('white'), segs=3)
    ring('csd_ring', 0.012, 0.003, m('iron'), loc=(0, 0, 0.35), seg=10, seg2=3)

@more
def hibachi():
    for k in range(8): sphere(f'hbd_crack{k}', (math.cos(k * 0.8) * 0.221, math.sin(k * 0.8) * 0.221, 0.08 + 0.02 * (k % 3)), 0.01, m('glaze_white'), scale=(0.3, 0.3, 1.2), sub=1)
    tube('hbd_tongs3', [(0.12, 0.05, 0.2), (0.25, 0.1, 0.3)], 0.003, m('iron'))

@more
def irori():
    for k in range(8): sphere(f'ird_ash{k}', (math.cos(k) * 0.3, math.sin(k) * 0.3, 0.04), 0.05, m('ash'), scale=(1.5, 1, 0.3), sub=1)
    pillow('ird_mat', 0.6, 0.5, 0.04, m('tatami'), loc=(0, -0.85, 0))
    pillow('ird_cush', 0.4, 0.4, 0.06, m('indigo'), loc=(0, -0.85, 0.04))

@more
def kamado():
    for k in range(6): bx(f'kmd_tile{k}', (-0.5 + k * 0.2, -0.31, 0.62), (0.18, 0.004, 0.04), m('clay'), bevel=0)
    lathe('kmd_ladle', [(0, 0), (0.04, 0.0), (0.045, 0.03), (0, 0.03)], m('wood_light'), loc=(0.05, 0.2, 0.67), seg=12)
    rod('kmd_ladleh', (0.05, 0.2, 0.69), (0.05, -0.1, 0.75), 0.006, m('wood_light'), segs=4)
    for k in range(4): rod(f'kmd_fwood{k}', (0.5 + k * 0.04, -0.55, 0.03), (0.55 + k * 0.04, -0.9, 0.03), 0.025, m('wood'), segs=6)
    rod('kmd_bamboo', (-0.4, -0.5, 0.02), (-0.1, -0.7, 0.02), 0.02, m('bamboo'), segs=6)

@more
def tea_set():
    pillow('tsd_mat', 0.9, 0.6, 0.01, m('tatami'), loc=(0.05, 0, -0.01))
    bx('tsd_cloth', (0.2, -0.2, 0.002), (0.1, 0.08, 0.004), m('purple'))

@more
def teapot():
    bx('tpd_tray', (0.1, -0.04, -0.005), (0.42, 0.24, 0.01), m('wood_dark'))
    for k in range(2): cy(f'tpd_tea{k}', (0.16 + k * 0.08, -0.08, 0.06), 0.027, 0.002, m('leaf_light'), seg=14)

@more
def meal_tray():
    for k in range(4): sphere(f'znd_garnish{k}', (-0.04 + k * 0.025, 0.06, 0.21), 0.006, m('leaf'), sub=1)
    bx('znd_napkin', (0.15, -0.15, 0.188), (0.05, 0.06, 0.004), m('white'))

@more
def folding_screen():
    for k in range(6):
        a = 0.35 if k % 2 else -0.35; x = (k - 2.5) * 0.36 * math.cos(0.35); y = 0.06 if k % 2 else -0.06
        for j in range(3): bx(f'byd_hinge{k}{j}', (x + 0.17, y, 0.2 + j * 0.6), (0.01, 0.03, 0.04), m('gold'), rot=(0, 0, a))

@more
def futon():
    pillow('ftd_pillow', 0.3, 0.12, 0.1, m('brown_cloth'), loc=(0.0, -0.35, 0.0))

@more
def writing_desk():
    lathe('wdd_water', [(0, 0.312), (0.02, 0.312), (0.022, 0.33), (0.006, 0.345), (0, 0.345)], m('celadon'), loc=(-0.28, -0.07, 0), seg=12)
    for k in range(5): bx(f'wdd_sheet{k}', (0.24, 0.12, 0.316 + k * 0.001), (0.1, 0.06, 0.001), m('paper'), rot=(0, 0, 0.05 * k), bevel=0)

@more
def scrolls():
    lathe('scd_box', [(0, 0), (0.04, 0), (0.04, 0.34), (0, 0.34)], m('wood_light'), loc=(-0.3, 0.1, 0.04), rot=(0, math.pi / 2, 0), seg=4)
    ring('scd_boxtie', 0.042, 0.004, m('purple'), loc=(-0.15, 0.1, 0.04), rot=(0, math.pi / 2, 0), seg=4, seg2=3)

@more
def umbrella_open():
    for k in range(32):
        a = k * math.pi / 16 + 0.1; rod(f'wgd_thread{k}', (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.83), (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.825), 0.002, m('white'), segs=3)

@more
def fans():
    for k in range(10): sphere(f'fnd_cloud{k}', (math.cos(math.radians(40 + k * 11)) * 0.22, -0.013, math.sin(math.radians(40 + k * 11)) * 0.22 + 0.03), 0.012, m('white'), scale=(1.6, 0.1, 0.6), sub=1)

@more
def footwear():
    for s in (-1, 1): bx(f'fwd_tabi{s}', (0.6 + s * 0.08, 0.0, 0.04), (0.08, 0.24, 0.06), m('white'))

@more
def mirror_stand():
    for k in range(6): sphere(f'kdd_mon{k}', (-0.1 + k * 0.04, -0.112, 0.19), 0.006, m('gold'), scale=(1, 0.2, 1), sub=1)

@more
def smoking_set():
    for k in range(3): sphere(f'tbd_leaf{k}', (0.06, 0, 0.19 + k * 0.004), 0.015, m('brown_cloth'), scale=(1, 1, 0.4), sub=1)

@more
def broom():
    for k in range(14): rod(f'brd_str{k}', (0.0, 0.0, 0.02), (-0.11 + k * 0.017, 0.0, -0.005), 0.003, m('straw'), segs=3)

@more
def bathtub():
    for k in range(3): rod(f'obd_step{k}', (-0.6, -0.3 + k * 0.3, 0.0), (-0.6, -0.3 + k * 0.3, 0.3), 0.04, m('cypress'), segs=6)
    bx('obd_stepboard', (-0.6, 0, 0.32), (0.3, 0.8, 0.04), m('cypress'))
    bx('obd_towel', (0.45, 0.2, 0.735), (0.25, 0.08, 0.02), m('white'), rot=(0, 0, 0.6))

# ------------------------------------------------------------------ food
@more
def rice_bowl():
    lathe('rbd_soup', [(0, 0), (0.025, 0.0), (0.05, 0.06), (0, 0.06)], m('lacquer'), loc=(0.15, 0.06, 0), seg=18)
    cy('rbd_miso', (0.15, 0.06, 0.052), 0.046, 0.002, m('broth'), seg=16)

@more
def soba_bowl():
    bx('sbd_tray', (0, 0, -0.005), (0.24, 0.24, 0.01), m('lacquer'))
    for k in range(2): rod(f'sbd_hashi{k}', (0.1, -0.08 + k * 0.01, 0.003), (-0.1, -0.1 + k * 0.01, 0.003), 0.003, m('cypress'), segs=4)

@more
def sushi():
    bx('sud_wasabi', (0.13, -0.045, 0.045), (0.02, 0.015, 0.012), m('leaf_light'))
    lathe('sud_soy', [(0, 0), (0.03, 0.0), (0.035, 0.015), (0, 0.015)], m('glaze_white'), loc=(0.22, 0.08, 0), seg=14)
    cy('sud_soyl', (0.22, 0.08, 0.012), 0.03, 0.002, m('broth'), seg=14)

@more
def onigiri():
    for k in range(3):
        for j in range(4): sphere(f'ogd_sesame{k}{j}', (-0.08 + k * 0.08 - 0.02 + j * 0.013, -0.018, 0.055 + 0.004 * (j % 2)), 0.002, m('ink'), sub=1)

@more
def fish_board():
    for k in range(6): prism(f'fbd_scale{k}', [(0, 0), (0.01, 0.006), (0.0, 0.012)], 0.002, m('fish_red'), loc=(-0.05 + k * 0.03, -0.004, 0.1), plane='xz')
    lathe('fbd_bowl', [(0, 0), (0.05, 0), (0.06, 0.04), (0, 0.04)], m('glaze_blue'), loc=(-0.2, -0.1, 0.06), seg=14)

@more
def vegetables():
    for k in range(5): sphere(f'ved_carrot{k}', (-0.3, -0.2 + k * 0.03, 0.02), 0.012, m('persimmon'), scale=(5, 1, 1), sub=1)

@more
def persimmons():
    for c in range(4):
        x = -0.3 + c * 0.2
        for k in range(7): rod(f'psd_stem{c}{k}', (x, 0, 1.33 - k * 0.11), (x, 0, 1.345 - k * 0.11), 0.004, m('wood_dark'), segs=3)

@more
def mochi_mortar():
    for k in range(3): sphere(f'mud_mochi{k}', (0.35 + k * 0.08, 0.35, 0.03), 0.035, m('rice'), scale=(1, 1, 0.5), sub=2)
    bx('mud_board', (0.43, 0.35, 0.005), (0.32, 0.16, 0.01), m('cypress'))

@more
def pickle_barrel():
    for k in range(4): ring(f'pkd_rope{k}', 0.3, 0.006, m('rope'), loc=(0, 0, 0.1 + k * 0.1), seg=24, seg2=3)

# ------------------------------------------------------------------ tools
@more
def hoe():
    for k in range(3): ring(f'hod_wedge{k}', 0.018, 0.003, m('iron'), loc=(1.15 - k * 0.01, 0, 0.12 + k * 0.01), rot=(0, math.pi / 2 - 0.1, 0), seg=10, seg2=3)
    sphere('hod_mud', (1.15, -0.04, 0.03), 0.04, m('clay'), scale=(1.6, 0.5, 0.5), sub=1)

@more
def sickle():
    for k in range(4): ring(f'skd_wrap{k}', 0.0125, 0.0025, m('rope'), loc=(0.05 + k * 0.05, 0, 0.012), rot=(0, math.pi / 2, 0), seg=8, seg2=3)

@more
def axe_block():
    for k in range(6): sphere(f'axd_chip{k}', (math.cos(k * 1.1) * 0.3, math.sin(k * 1.1) * 0.3, 0.01), 0.02, m('wood_light'), scale=(1.5, 0.6, 0.3), sub=1)

@more
def carpenter_box():
    for k in range(5): sphere(f'cbxd_shaving{k}', (0.3 + k * 0.03, 0.15, 0.01), 0.02, m('cypress'), scale=(1.5, 1, 0.5), sub=1)

@more
def fishing_gear():
    for k in range(3): sphere(f'fgd_fish{k}', (0.3 + k * 0.03, -0.35, 0.2), 0.04, m('fish'), scale=(0.2, 0.5, 0.15), sub=1)

@more
def oar():
    for k in range(3): ring(f'rod_band{k}', 0.032, 0.004, m('rope'), loc=(0.5 + k * 0.6, 0, 0.03), rot=(0, math.pi / 2, 0), seg=10, seg2=3)

@more
def anchor():
    for k in range(4): sphere(f'and_fluke{k}', (math.cos(k * math.pi / 2) * 0.26, math.sin(k * math.pi / 2) * 0.26, 0.3), 0.02, m('iron'), scale=(1, 1, 1.6), sub=1)

@more
def ladder():
    for s in (-1, 1): sphere(f'ldd_foot{s}', (s * 0.22, 0, 0.0), 0.03, m('bamboo'), sub=1)

@more
def loom():
    for k in range(20): rod(f'lmd_heddle{k}', (-0.38 + k * 0.04, -0.05, 0.75), (-0.38 + k * 0.04, -0.05, 0.9), 0.001, m('white'), segs=3)
    bx('lmd_bar', (0, -0.05, 0.92), (0.86, 0.03, 0.03), m('wood'))

@more
def millstone():
    for k in range(8):
        a = k * math.pi / 4; rod(f'msd_groove{k}', (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.401), (math.cos(a + 0.4) * 0.26, math.sin(a + 0.4) * 0.26, 0.401), 0.004, m('ink'), segs=3)

@more
def fire_brigade():
    label('fbd_board', (0.0, -0.6, 0.8), 0.4, 0.3, lines=4, mat='wood_light')
    rod('fbd_post', (0.0, -0.58, 0.0), (0.0, -0.58, 0.65), 0.03, m('wood'), segs=6)

@more
def plough():
    rod('pld_rope', (1.8, 0, 0.75), (2.2, 0, 0.8), 0.01, m('rope'), segs=4)
    bx('pld_yoke', (2.25, 0, 0.82), (0.06, 0.8, 0.06), m('wood'))

@more
def vendor_load():
    for s in (-1, 1):
        for k in range(3): ring(f'vld_w{s}{k}', 0.19 + k * 0.012, 0.004, m('wood_light'), loc=(s * 0.65, 0, 0.05 + k * 0.06), seg=22, seg2=3)

# ------------------------------------------------------------------ shrine
@more
def offering_box():
    for k in range(4): bx(f'obd_iron{k}', (-0.45 + k * 0.3, -0.252, 0.3), (0.03, 0.004, 0.58), m('iron'), bevel=0)
    label('obd_board', (0.0, -0.254, 0.52), 0.5, 0.08, lines=4, mat='wood_dark', ink_='gold')

@more
def jizo():
    for k in range(3): bx(f'jzd_coin{k}', (-0.05 + k * 0.05, -0.2, 0.162), (0.02, 0.02, 0.003), m('copper'), bevel=0)
    tube('jzd_windmill', [(0.2, -0.05, 0.16), (0.2, -0.05, 0.45)], 0.003, m('bamboo'))
    for k in range(4): prism(f'jzd_vane{k}', [(0, 0), (0.05, 0.01), (0.05, 0.03)], 0.002, m(['red', 'indigo', 'egg', 'leaf'][k]), loc=(0.2, -0.06, 0.45), rot=(0, k * math.pi / 2, 0), plane='xz')

@more
def ema_rack():
    for k in range(5): sphere(f'erd_bell{k}', (-0.6 + k * 0.3, -0.04, 1.6), 0.02, m('brass'), sub=1)

@more
def omikuji():
    label('omd_sign', (0.9, -0.29, 0.15), 0.04, 0.16, lines=1, mat='white', ink_='red')

@more
def incense_burner():
    for k in range(12): sphere(f'ibd_rel{k}', (math.cos(k * 0.52) * 0.45, math.sin(k * 0.52) * 0.45, 0.55), 0.02, m('bronze'), scale=(1, 1, 1.4), sub=1)
    ring('ibd_band', 0.44, 0.01, m('bronze'), loc=(0, 0, 0.5), seg=28, seg2=4)

@more
def sacred_rope():
    for k in range(3): sphere(f'srd_lump{k}', (-0.4 + k * 0.4, 0.15, 0.2), 0.3, m('stone'), scale=(1, 0.8, 0.7), sub=2)
    for k in range(6): sphere(f'srd_moss{k}', (-0.5 + k * 0.2, -0.2, 0.15), 0.06, m('leaf'), scale=(1.4, 1, 0.4), sub=1)

@more
def house_altar():
    for k in range(4): sphere(f'had_fruit{k}', (-0.1 + k * 0.06, -0.06, 0.48), 0.025, m('persimmon'), sub=1)
    lathe('had_vase', [(0, 0.37), (0.02, 0.37), (0.025, 0.42), (0.012, 0.46), (0, 0.46)], m('brass'), loc=(0.18, -0.03, 0), seg=10)

@more
def stone_fox():
    for k in range(6): sphere(f'sfd_moss{k}', (-0.18 + k * 0.07, -0.17, 0.42), 0.02, m('leaf'), scale=(1.4, 1, 0.5), sub=1)

@more
def temple_instruments():
    for k in range(8): ring(f'tid_rib{k}', 0.1 - k * 0.002, 0.0015, m('gold'), loc=(0, 0, 0.1 + k * 0.01), seg=24, seg2=3)
