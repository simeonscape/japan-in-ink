# Set 5: fishing harbour on the shore (blueprint: Higgsfield "sea" plate): moving sea, beached and moored boats,
# a plank pier on posts, net-drying racks, fishermen's huts, a leaning pine, islands on the horizon.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(17)
FOG[:] = [14, 220, 0.85]

def boat(name, x, y, z, L=6.0, W=1.5, rot=0.0, sail=False):
    """Wooden fishing boat: plank hull lofted from ribs, thwarts, a sculling oar."""
    hull = ink('hull', (0.52, 0.44, 0.36), shade=0.35, grain='wood'); dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    with Capture() as cp:
        n = 9; vs = []; fs = []
        for i in range(n):
            t = i / (n - 1); u = (t - 0.5) * L
            w = W / 2 * (1 - abs(2 * t - 1) ** 2.2) + 0.02; zk = 0.0 + 0.25 * (2 * t - 1) ** 4 + (0.25 if t > 0.85 else 0) * (t - 0.85) * 6
            zt = 0.75 + 0.35 * (2 * t - 1) ** 2 + (0.3 * (t - 0.8) * 5 if t > 0.8 else 0)
            vs += [(u, -w, zt), (u, -w * 0.6, zk + 0.15), (u, 0, zk), (u, w * 0.6, zk + 0.15), (u, w, zt)]
            if i:
                a, b = 5 * (i - 1), 5 * i
                for q in range(4): fs.append((a + q, a + q + 1, b + q + 1, b + q))
        poly(name + '_hull', vs, fs, hull)
        for side, (a_, b_) in ((0, (0, 1)), (1, (4, 3))):  # plank seams along each side
            for tt in (0.3, 0.65):
                pts = [Vector(vs[5 * i + a_]).lerp(Vector(vs[5 * i + b_]), tt) for i in range(n)]
                for i in range(n - 1): seg(f'{name}_pl{side}{tt}{i}', pts[i], pts[i + 1], 0.012, dark, segs=3)
            for i in range(n - 1): seg(f'{name}_gw{side}{i}', Vector(vs[5 * i + a_]) + Vector((0, 0, 0.03)), Vector(vs[5 * (i + 1) + a_]) + Vector((0, 0, 0.03)), 0.05, dark, segs=4)
        poly(name + '_transom', [vs[0], vs[4], (vs[4][0], vs[4][1] * 0.6, 0.2), (vs[0][0], vs[0][1] * 0.6, 0.2)], [(0, 1, 2, 3)], dark)
        seg(name + '_gun_l', vs[5][:1] + (vs[5][1], vs[5][2] + 0.03), vs[5 * (n - 2)][:1] + (vs[5 * (n - 2)][1], vs[5 * (n - 2)][2] + 0.03), 0.04, dark)
        seg(name + '_gun_r', (vs[9][0], vs[9][1], vs[9][2] + 0.03), (vs[5 * (n - 2) + 4][0], vs[5 * (n - 2) + 4][1], vs[5 * (n - 2) + 4][2] + 0.03), 0.04, dark)
        for k in range(3): box(f'{name}_thw{k}', ((k - 1) * L * 0.25, 0, 0.62), (0.2, W * 0.85, 0.05), dark)
        seg(name + '_oar', (-L * 0.5, 0.2, 0.9), (-L * 0.5 - 2.2, 0.5, -0.2), 0.04, dark)
        if sail:
            seg(name + '_mast', (L * 0.1, 0, 0.3), (L * 0.1, 0, 5.0), 0.06, dark)
            box(name + '_sail', (L * 0.1 - 0.05, 0, 3.0), (0.03, 2.2, 3.4), ink('sail', (0.90, 0.86, 0.76), shade=0.2, wash=0.15))
            for k in range(6): box(f'{name}_sb{k}', (L * 0.1 - 0.08, 0, 1.4 + k * 0.62), (0.03, 2.25, 0.05), dark)
    return group(cp.objs, (x, y, z), (0, 0, rot), name)

def build():
    sand = ink('sand', (0.90, 0.86, 0.76), wash=0.1, shade=0.08)
    wet = ink('wetsand', (0.78, 0.76, 0.70), wash=0.1, shade=0.05)
    wood = ink('wood', C['wood'], shade=0.3, grain='wood'); dark = ink('darkwood', C['darkwood'], shade=0.2, grain='wood')
    thatch = ink('thatch', C['thatch'], shade=0.4, grain='thatch'); net = ink('net', (0.36, 0.34, 0.33), shade=0.1)
    # beach slopes down into the sea along +y; sea is a gently heaving surface
    box('beach', (0, -10, -0.4), (200, 30, 0.8), sand)
    poly('slope', [(-100, 5, 0), (100, 5, 0), (100, 12, -0.9), (-100, 12, -0.9)], [(0, 1, 2, 3)], wet)
    me = bpy.data.meshes.new('sea'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=80, y_segments=60, size=1)
    for v in bm.verts: v.co.x *= 140; v.co.y = v.co.y * 160 + 168; v.co.z = -0.55
    bm.to_mesh(me); bm.free(); sea = bpy.data.objects.new('sea', me); link(sea); me.materials.append(ink('sea', (0.66, 0.76, 0.80), shade=0.15, wash=0.08, grain='water'))
    for p in me.polygons: p.use_smooth = True
    md = sea.modifiers.new('waves', 'DISPLACE'); tx = bpy.data.textures.new('wv', 'CLOUDS'); tx.noise_scale = 3.0; md.texture = tx; md.strength = 0.35; md.texture_coords = 'GLOBAL'
    md2 = sea.modifiers.new('swell', 'WAVE'); md2.use_x = False; md2.height = 0.18; md2.width = 6.0; md2.speed = 0.06; md2.narrowness = 2.0; md2.start_position_y = -5
    # foam line: a few white ink strokes along the shore that slide in and out
    for k in range(4):
        f = box(f'foam{k}', (0, 11.0 + k * 1.6, -0.5), (200, 0.12, 0.02), ink('foam', (0.96, 0.95, 0.92), shade=0.0))
        f.location.y = 10.5 + k * 1.7; f.keyframe_insert('location', frame=1); f.location.y = 9.6 + k * 1.7; f.keyframe_insert('location', frame=36); f.location.y = 10.5 + k * 1.7; f.keyframe_insert('location', frame=72)
        try:
            for fc in f.animation_data.action.fcurves: fc.modifiers.new('CYCLES')
        except AttributeError: pass
    # pier on posts running out to sea
    for k in range(16):
        y = 4.0 + k * 1.5
        for sx in (-1, 1): seg(f'pp{k}{sx}', (6.0 + sx * 0.9, y, -2.0), (6.0 + sx * 0.9, y, 1.1), 0.12, dark)
        seg(f'pbrace{k}', (5.1, y, -0.6), (6.9, y + 1.5, 0.5), 0.05, dark)
    for k in range(40): box(f'plank{k}', (6.0, 4.0 + k * 0.6, 0.85), (2.2, 0.55, 0.08), wood, rot=(0, random.uniform(-0.02, 0.02), 0))
    for sx in (-1, 1): seg(f'prail{sx}', (6.0 + sx * 1.0, 4.0, 1.25), (6.0 + sx * 1.0, 26.5, 1.25), 0.04, dark)
    # boats: two beached, two moored at the pier, one with a sail further out
    boat('b1', -3.5, 2.0, 0.0, rot=0.5); boat('b2', -7.0, 6.5, -0.55, rot=-0.2)
    boat('b3', 3.6, 14.0, -0.8, rot=math.pi / 2 + 0.05); boat('b4', 8.6, 18.0, -0.8, L=5.0, rot=math.pi / 2 - 0.08)
    b5 = boat('b5', -18.0, 55.0, -0.7, L=7, rot=0.1, sail=True); boat('b6', -4.0, 70.0, -0.7, L=6, rot=-0.3, sail=True); boat('b7', 10.0, 42.0, -0.7, L=5, rot=0.6)
    b5.keyframe_insert('location', frame=1); b5.location.x += 2.0; b5.keyframe_insert('location', frame=NF)
    # net drying racks: poles with a hanging net (grid of thin cords)
    for r, (x0, y0) in enumerate(((-13, -3.5), (-16.5, 1.5))):
        for k in range(4): seg(f'nrpole{r}{k}', (x0 + k * 2.2, y0, 0), (x0 + k * 2.2, y0, 2.3), 0.05, dark)
        seg(f'nrbar{r}', (x0, y0, 2.25), (x0 + 6.6, y0, 2.25), 0.035, dark)
        for k in range(23): seg(f'noline_nv{r}{k}', (x0 + k * 0.3, y0, 2.25), (x0 + k * 0.3 + 0.06, y0, 0.55 + 0.25 * math.sin(k * 0.7)), 0.006, net, segs=3)
        for k in range(7): seg(f'noline_nh{r}{k}', (x0, y0, 0.7 + k * 0.24), (x0 + 6.6, y0, 0.7 + k * 0.24 + 0.05), 0.006, net, segs=3)
        for k in range(10): sphere(f'float{r}{k}', (x0 + 0.3 + k * 0.66, y0, 0.55), 0.07, ink('float', (0.70, 0.60, 0.40), shade=0.2), sub=1)
    # fishermen's huts with thatched roofs and hanging dried fish
    for h, (x, y, rot) in enumerate(((-16, -9, 0.2), (-7.5, -11, -0.1), (2.5, -10, 0.1))):
        with Capture() as cp:
            box(f'hut{h}', (0, 0, 1.2), (4.5, 3.4, 2.4), ink('hutwall', (0.62, 0.54, 0.44), shade=0.3, grain='wood'))
            for k in range(10): box(f'hutb{h}{k}', (-2.25 + k * 0.5, -1.72, 1.2), (0.05, 0.04, 2.4), dark)
            box(f'hutd{h}', (0.8, -1.73, 1.0), (1.0, 0.04, 1.9), ink('doorgap', (0.26, 0.24, 0.23), shade=0.05))
            gable_roof(f'hutr{h}', 0, 0, 4.5, 3.4, 2.4, 1.6, 0.5, thatch, ribs=False)
            seg(f'fishpole{h}', (-2.6, -2.4, 1.9), (2.6, -2.4, 1.9), 0.03, dark)
            for k in range(9): sphere(f'fish{h}{k}', (-2.2 + k * 0.55, -2.4, 1.6), 0.06, ink('fish', (0.66, 0.66, 0.68), shade=0.3), scale=(0.6, 0.6, 3.2), sub=1)
        group(cp.objs, (x, y, 0), (0, 0, rot), f'hutg{h}')
    for k, (x, y) in enumerate(((-10.0, -7.5), (-9.2, -7.8), (1.0, -8.0))): barrel(x, y)
    for k in range(5): sphere(f'rock{k}', (14 + k * 1.6, 6 + random.uniform(-1, 1), -0.2), random.uniform(0.5, 1.1), ink('rock', C['stone2'], shade=0.45, grain='stone'), scale=(1.3, 1, 0.7), sub=2)
    tree(15.5, 2.0, 1.5, 'pine', seed=801, lean=-1.2); tree(-22, -6, 1.6, 'pine', seed=802, lean=0.5)
    for k, x in enumerate((-30, -12, 8, 22)): tree(x, -16 + (k % 2) * 2, 1.7, 'pine', seed=810 + k, lean=0.6 if k % 2 else -0.5)
    rg = random.Random(3)
    leaves('noline_beachgrass', [(rg.uniform(-30, 25), rg.uniform(-14, -2), 0.0) for _ in range(90)], ink('beachgrass', (0.56, 0.62, 0.44), shade=0.2), n=8, L=0.5, W=0.03, seed=8)
    for k in range(7):
        dx, dy = rg.uniform(-20, 12), rg.uniform(-2, 3); seg(f'drift{k}', (dx, dy, 0.05), (dx + rg.uniform(-1.5, 1.5), dy + rg.uniform(-0.6, 0.6), 0.1), 0.06, ink('drift', (0.70, 0.66, 0.60), shade=0.3, grain='wood'))
    for k in range(10): sphere(f'brock{k}', (rg.uniform(-25, 20), rg.uniform(3, 7), -0.3), rg.uniform(0.3, 0.9), ink('rock', C['stone2'], shade=0.45, grain='stone'), scale=(1.3, 1, 0.6), sub=2)
    # islands and far mountains
    for k, (x, y, w, h) in enumerate(((-40, 120, 30, 9), (30, 160, 50, 14), (75, 110, 18, 6))):
        ridge(f'isle{k}', x - w, x + w, y, 0.5, [(x, w * 0.5, h)], mtn_mat(f'isle{k}', (0.56, 0.62, 0.62), h, -0.5), 30 + k, n=40, z0=-1)
    ridge('far', -300, 300, 330, 2, [(-60, 60, 40), (90, 70, 55)], mtn_mat('farcoast', (0.74, 0.77, 0.80), 60, 0), 40)
    # gulls: little ink V strokes drifting
    for k in range(6):
        g = poly(f'gull{k}', [(-0.35, 0, 0.12), (0, 0, 0), (0.35, 0, 0.12), (0, 0, 0.04)], [(0, 1, 3), (1, 2, 3)], ink('gull', (0.22, 0.21, 0.21), shade=0.0))
        x, y, z = random.uniform(-15, 15), random.uniform(20, 45), random.uniform(6, 12)
        g.location = (x, y, z); g.keyframe_insert('location', frame=1); g.location = (x + random.uniform(3, 6), y + random.uniform(-2, 2), z + random.uniform(-1, 1)); g.keyframe_insert('location', frame=NF)

def cast(shot):
    walk('fisher1', 'farmer', -6.0, -1.5, 1, NF, height=1.62, phase=0)
    walk('fisher2', 'farmer', 6.3, 14.0, 1, NF, height=1.6, phase=10)  # walking out on the pier (side-on)
    sprite('merchant', 'merchant', [(1, (-8.4, -8.6))], anim='stand', height=1.62)
    walk('woman', 'woman', 3.0, 0.8, 1, NF, dirn=-1, height=1.55, phase=6)
    sprite('child', 'child', [(1, (-1.4, 0.8))], anim='stand', height=1.1)
    petals(0)

SHOTS = {
    'shore':      [(0, (11.0, -3.0, 2.2), (-12.0, -2.0, 0.6)), (1, (10.0, -3.5, 2.2), (-12.0, -2.5, 0.6))],
    'pier':       [(0, (6.0, 1.0, 2.4), (6.0, 40, 1.2)), (1, (6.0, 4.0, 2.4), (6.0, 40, 1.2))],
    'boats_low':  [(0, (2.5, -5.5, 0.8), (-5.0, 5.0, 0.5)), (1, (3.0, -4.5, 0.8), (-5.0, 5.5, 0.5))],
    'nets':       [(0, (-6.0, -6.0, 1.6), (-14.0, 0.0, 1.3)), (1, (-6.5, -5.0, 1.6), (-14.5, 1.0, 1.3))],
    'sea_out':    [(0, (6.0, 25.0, 2.4), (-14.0, 55, 2.6)), (1, (6.0, 25.5, 2.4), (-12.0, 55, 2.6))],
    'from_sea':   [(0, (2.0, 32.0, 1.5), (-4.0, -10, 2.0)), (1, (3.0, 31.0, 1.6), (-4.0, -10, 2.0))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'harbour'))
