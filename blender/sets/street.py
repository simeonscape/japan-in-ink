# Set 6 (the first one): merchant street (blueprint: Higgsfield "market" plate), now in the shared kit with named angles.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from inklib import *
random.seed(7)
BODY = r'''
def slab_roof(name, x_in, x_out, y0, y1, z_in, z_out, mat, thick=0.09, ribs=True, side=1, cap_mat=None):
    """Sloped tiled roof running along y, from wall (x_in, z_in) down to the eave (x_out, z_out)."""
    v = [(x_in, y0, z_in), (x_out, y0, z_out), (x_out, y1, z_out), (x_in, y1, z_in)]
    v += [(a, b, c - thick) for a, b, c in v]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    poly(name, v, f, mat)
    if ribs:  # rows of round tiles running down the slope
        n = int(abs(y1 - y0) / 0.28)
        L = math.hypot(x_out - x_in, z_out - z_in); ang = math.atan2(z_in - z_out, (x_in - x_out) * side)
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            ob = cyl(f'{name}_rib{i}', ((x_in + x_out) / 2, y, (z_in + z_out) / 2 + 0.035), 0.045, L, mat, seg=6)
            ob.rotation_euler = (0, math.pi / 2 - ang * side, 0) if side > 0 else (0, -(math.pi / 2 - ang), 0)
            ob.rotation_euler = (0, math.atan2(x_out - x_in, z_out - z_in), 0)
            sphere(f'{name}_cap{i}', (x_out, y, z_out + 0.02), 0.075, cap_mat or MATS_CAP, sub=1)

# ---------------------------------------------------------------- the street
MATS_CAP = ink('cap', C['ink'], shade=0.15)
GROUND = ink('ground', C['ground'], wash=0.07, shade=0.05)
def ground_mat():
    m = GROUND; nt = m.node_tree; N = nt.nodes; L = nt.links
    tc = [n for n in N if n.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ab.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1.9; mr.inputs['From Max'].default_value = 3.3
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.80; mr.interpolation_type = 'SMOOTHSTEP'
    L.new(ab.outputs[0], mr.inputs['Value'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.18; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr2 = N.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0.45; mr2.inputs['From Max'].default_value = 0.75
    mr2.inputs['To Min'].default_value = 1.0; mr2.inputs['To Max'].default_value = 0.86; L.new(nz.outputs['Fac'], mr2.inputs['Value'])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(mr.outputs[0], m1.inputs[0]); L.new(mr2.outputs[0], m1.inputs[1])
    mix = [n for n in N if n.label == 'wash'][0]
    old = mix.inputs['B'].links[0].from_socket
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(old, m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(m2.outputs[0], mix.inputs['B'])
ground_mat()
box('ground', (0, 30, -0.05), (80, 120, 0.1), GROUND)
# cross street in the foreground, main street running away (+y); gutters of stone
for s in (-1, 1):
    for i in range(30):
        box(f'gutter{s}_{i}', (s * 3.05, 2.2 + i * 1.6, 0.03), (0.22, 1.55, 0.06), ink('stone', C['stone'], shade=0.2))
# faint wheel ruts / brush marks on the road
for i in range(0):
    box(f'rut{i}', (random.uniform(-1.8, 1.8), random.uniform(-6, 40), 0.004), (random.uniform(0.6, 2.4), 0.03, 0.005), ink('rut', (0.80, 0.77, 0.70)), rot=(0, 0, random.uniform(-0.15, 0.15) + math.pi / 2))

def lantern(x, y, z, red=True, hang=True):
    m = ink('lamp_red' if red else 'lamp_paper', C['red'] if red else C['paperlamp'], shade=0.18)
    sphere(f'lan{x}{y}', (x, y, z), 0.22, m, scale=(1, 1, 1.45), sub=2)
    for k, dz in enumerate((-0.30, 0.30)):
        cyl(f'lanc{x}{y}{k}', (x, y, z + dz), 0.12, 0.05, ink('cap', C['ink']), seg=10)
    for k in range(-2, 3):  # ribs
        cyl(f'lanr{x}{y}{k}', (x, y, z + k * 0.11), 0.225 * math.sqrt(max(0.05, 1 - (k * 0.11 / 0.32) ** 2)), 0.008, ink('cap', C['ink']), seg=16)
    if hang: cyl(f'lanw{x}{y}', (x, y, z + 0.55), 0.008, 0.5, ink('cap', C['ink']), seg=4)

def barrel(x, y, r=0.28, h=0.6):
    cyl(f'bar{x}{y}', (x, y, h / 2), r, h, ink('wood', C['wood'], shade=0.3), seg=14)
    for dz in (0.12, h - 0.12):
        cyl(f'barh{x}{y}{dz}', (x, y, dz), r + 0.012, 0.035, ink('cap', C['ink']), seg=14)

def kanban(x, y, side):
    box(f'kan{x}{y}', (x, y, 0.75), (0.05, 0.42, 1.3), ink('wood', C['wood']), rot=(0, side * 0.12, 0))
    box(f'kanp{x}{y}', (x - side * 0.03, y, 0.95), (0.02, 0.3, 0.8), ink('plaster', C['paperlamp'], shade=0.1))
    for k in range(4):
        box(f'kant{x}{y}{k}', (x - side * 0.045, y, 1.2 - k * 0.17), (0.01, 0.12 if k % 2 else 0.18, 0.05), ink('cap', C['ink']))

def machiya(side, y0, width, depth=7.0, floors=2, seed=0):
    """A merchant townhouse facing the street. side=-1 left, +1 right. Front wall at x = side*3.6."""
    r = random.Random(seed); fx = side * 3.6; bx = side * (3.6 + depth); y1 = y0 + width
    wall = ink('plaster', C['plaster'] if r.random() < 0.6 else C['plaster2'], shade=0.3)
    wood = ink('wood', C['wood'], shade=0.3); dark = ink('darkwood', C['darkwood'], shade=0.2)
    tile = ink('tile', C['tile'] if r.random() < 0.5 else C['tile2'], shade=0.32)
    h1, h2 = 3.0, 2.4 if floors == 2 else 0
    # main body
    box(f'body{seed}', ((fx + bx) / 2, (y0 + y1) / 2, (h1 + h2) / 2), (depth, width - 0.04, h1 + h2), wall)
    # posts and beams on the facade
    nb = max(2, round(width / 1.8))
    for i in range(nb + 1):
        y = y0 + width * i / nb
        box(f'post{seed}_{i}', (fx - side * 0.06, y, h1 / 2), (0.16, 0.16, h1), dark)
    box(f'beam{seed}', (fx - side * 0.07, (y0 + y1) / 2, h1 - 0.12), (0.18, width, 0.22), dark)
    box(f'sill{seed}', (fx - side * 0.05, (y0 + y1) / 2, 0.12), (0.14, width, 0.24), dark)
    # ground floor bays: lattice (koshi), sliding doors, noren shop entrance
    kinds = [r.choice(['koshi', 'koshi', 'door', 'noren']) for _ in range(nb)]
    if 'noren' not in kinds: kinds[r.randrange(nb)] = 'noren'
    for i, k in enumerate(kinds):
        ya, yb = y0 + width * i / nb + 0.09, y0 + width * (i + 1) / nb - 0.09; yc = (ya + yb) / 2; bw = yb - ya
        if k == 'koshi':
            box(f'kb{seed}{i}', (fx - side * 0.02, yc, 1.25), (0.05, bw, 2.1), ink('darkwood', C['darkwood']))
            n = int(bw / 0.13)
            for j in range(n):
                box(f'kl{seed}{i}{j}', (fx - side * 0.10, ya + bw * (j + 0.5) / n, 1.25), (0.05, 0.035, 2.1), wood)
            box(f'klr{seed}{i}', (fx - side * 0.11, yc, 2.32), (0.06, bw, 0.06), wood)
        elif k == 'door':
            for j in range(2):
                yy = ya + bw * (j + 0.5) / 2
                box(f'dr{seed}{i}{j}', (fx - side * (0.05 + j * 0.04), yy, 1.15), (0.04, bw / 2, 2.2), ink('wood', (0.55, 0.50, 0.45)))
                for q in range(5):
                    box(f'drq{seed}{i}{j}{q}', (fx - side * (0.08 + j * 0.04), yy, 0.4 + q * 0.4), (0.02, bw / 2, 0.03), dark)
        else:  # dark opening with indigo noren split curtains
            box(f'op{seed}{i}', (fx + side * 0.05, yc, 1.2), (0.06, bw, 2.3), ink('ink', (0.20, 0.19, 0.19), shade=0.05))
            cyl(f'nr{seed}{i}', (fx - side * 0.35, yc, 2.45), 0.025, bw + 0.1, dark, rot=(math.pi / 2, 0, 0), seg=6)
            npan = 3 if bw > 1.2 else 2
            nm = ink('indigo', C['indigo'] if r.random() < 0.7 else C['indigo2'], shade=0.25, wash=0.16)
            for j in range(npan):
                box(f'np{seed}{i}{j}', (fx - side * 0.36, ya + bw * (j + 0.5) / npan, 1.95), (0.02, bw / npan - 0.04, 1.0), nm, rot=(r.uniform(-0.04, 0.04), side * 0.05, 0))
            box(f'nsym{seed}{i}', (fx - side * 0.38, yc, 2.0), (0.01, 0.28, 0.28), ink('plaster', C['paperlamp'], shade=0.05), rot=(0.785, 0, 0))
    # lower eave roof (hisashi) over the street
    slab_roof(f'hisa{seed}', fx, fx - side * 1.25, y0 - 0.1, y1 + 0.1, h1 + 0.55, h1 + 0.05, tile, side=side)
    if floors == 2:
        # upper storey windows: mushiko slats or a railing balcony
        if r.random() < 0.55:
            for j in range(2):
                yy = y0 + width * (j + 1) / 3
                box(f'mw{seed}{j}', (fx - side * 0.02, yy, h1 + 1.35), (0.05, 1.1, 0.7), ink('ink', (0.32, 0.30, 0.29)))
                for q in range(7):
                    box(f'mws{seed}{j}{q}', (fx - side * 0.05, yy - 0.5 + q * 1.0 / 6, h1 + 1.35), (0.04, 0.07, 0.72), wall)
        else:
            box(f'bal{seed}', (fx - side * 0.45, (y0 + y1) / 2, h1 + 0.85), (0.08, width - 0.4, 0.06), wood)
            box(f'bal2{seed}', (fx - side * 0.45, (y0 + y1) / 2, h1 + 0.55), (0.06, width - 0.4, 0.05), wood)
            for q in range(int(width / 0.35)):
                box(f'balp{seed}{q}', (fx - side * 0.45, y0 + 0.2 + q * 0.35, h1 + 0.62), (0.04, 0.04, 0.5), wood)
            box(f'balw{seed}', (fx - side * 0.02, (y0 + y1) / 2, h1 + 1.2), (0.05, width * 0.7, 1.2), ink('wood', (0.62, 0.58, 0.52)))
        # main roof, slope toward the street, ridge at the middle of the house
        zr = h1 + h2 + 1.6
        slab_roof(f'roof{seed}', (fx + bx) / 2, fx - side * 0.9, y0 - 0.35, y1 + 0.35, zr, h1 + h2 - 0.05, tile, side=side)
        box(f'ridge{seed}', ((fx + bx) / 2, (y0 + y1) / 2, zr + 0.08), (0.35, width + 0.8, 0.22), ink('darkwood', C['tile2'], shade=0.2))
        for e in (y0 - 0.35, y1 + 0.35):
            sphere(f'oni{seed}{e}', ((fx + bx) / 2, e, zr + 0.16), 0.18, MATS_CAP, sub=1)
        # gable end walls (triangles) so the roof reads as solid
        for yy in (y0, y1):
            poly(f'gab{seed}{yy}', [((fx + bx) / 2, yy, zr), (fx, yy, h1 + h2), (bx, yy, h1 + h2)], [(0, 1, 2)], wall)
    # props
    if r.random() < 0.7: lantern(fx - side * 0.9, y0 + width * r.uniform(0.25, 0.75), h1 - 0.25, red=r.random() < 0.7)
    if r.random() < 0.5: kanban(fx - side * 0.65, y0 + 0.4, side)
    if r.random() < 0.5:
        barrel(fx - side * 0.45, y1 - 0.5); barrel(fx - side * 0.45, y1 - 1.1, r=0.24, h=0.5)

sys.path.insert(0, os.path.join(ROOT, 'blender', 'town'))
import houses
def townhouse(side, y0, w, two, seed):
    """A house of the town's own kind (town/houses.py) with its front on the street line x = side * 3.6."""
    rr_ = random.Random(seed * 7 + 3)
    with Capture() as cp: houses.machiya(w - 0.05, 7.0, two=two, shop=rr_.random() < 0.8, noren=rr_.choice(['n_indigo', 'n_indigo', 'n_white', 'n_brown', 'n_red']), udatsu=two and rr_.random() < 0.3, lantern_=rr_.random() < 0.4, balcony=two and rr_.random() < 0.4, seed=1200 + seed)
    group(cp.objs, (side * 7.1, y0 + w / 2, 0), (0, 0, -side * math.pi / 2), f'house{seed}')
y = 0.0; k = 0
for side in (-1, 1):
    y = -1.0 if side < 0 else 0.6
    while y < 70:
        w = random.choice([5.0, 5.6, 6.4, 7.0]); two = random.random() < 0.72; townhouse(side, y, w, two, k); y += w + random.choice([0.12, 0.12, 0.6]); k += 1

def nobori(x, y, col, seed):
    cyl(f'nbp{seed}', (x, y, 2.0), 0.03, 4.0, ink('darkwood', C['darkwood']), seg=6)
    box(f'nbc{seed}', (x, y + 0.27, 2.25), (0.015, 0.5, 2.4), ink('nobori', col, shade=0.15, wash=0.15), rot=(0.03, 0, 0))
    box(f'nbt{seed}', (x, y + 0.27, 3.47), (0.03, 0.56, 0.04), ink('darkwood', C['darkwood']))
    for k in range(3): box(f'nbk{seed}{k}', (x - 0.01, y + 0.27, 2.9 - k * 0.45), (0.01, 0.22, 0.28), ink('cap', C['ink']))
for i, (x, y, c) in enumerate([(-2.55, 6.5, C['indigo2']), (2.55, 9.0, C['paperlamp']), (-2.55, 15, C['red']), (2.55, 21, C['indigo2'])]):
    nobori(x, y, c, i)

# foreground pine branch hanging into the top of the frame (strong parallax): layered needle pads
pmA = ink('pineA', (0.33, 0.43, 0.38), shade=0.3, wash=0.25); pmB = ink('pineB', (0.45, 0.56, 0.48), shade=0.3, wash=0.25)
bw_ = ink('darkwood', C['darkwood'])
pts = [(3.5, -8.6, 5.6), (1.9, -8.8, 4.6), (0.8, -8.7, 4.35), (-0.3, -8.9, 4.1)]
for i in range(0):
    a, b = Vector(pts[i]), Vector(pts[i + 1]); d = b - a
    ob = cyl(f'fgbr{i}', (a + b) / 2, 0.12 - i * 0.025, d.length, bw_, seg=8, r2=0.1 - i * 0.025)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
rr = random.Random(5)
for i, (x, z, sz) in enumerate([][:0] and [(2.0, 4.4, 0.9), (0.9, 4.15, 0.8), (-0.2, 3.9, 0.65), (2.9, 5.0, 0.75), (1.4, 4.85, 0.55)]):
    for j in range(4):
        sphere(f'pad{i}_{j}', (x + rr.uniform(-0.35, 0.35) * sz, -8.75 + rr.uniform(-0.2, 0.2), z + j * 0.07), (0.62 - j * 0.1) * sz, pmA if j % 2 == 0 else pmB, scale=(1.6, 1.0, 0.32), sub=2)

# corner houses on the near side of the cross street, facing the camera (built as street houses, then turned 90 degrees)
def turned_house(seed, width, rotz, loc, floors=2):
    before = set(bpy.data.objects)
    machiya(1, 0.0, width, depth=5.0, floors=floors, seed=seed)
    piv = bpy.data.objects.new(f'piv{seed}', None); link(piv); piv.rotation_euler = (0, 0, rotz); piv.location = loc
    for o in set(bpy.data.objects) - before:
        if o is piv or o.parent is not None: continue
        o.parent = piv
# facade of a side=+1 house sits at x=3.6, facing -x; turning +90deg makes it face -y at y=3.6
turned_house(900, 7.6, math.pi / 2, (-3.3, -9.6, 0))      # spans x -10.9..-3.3, facade at y=-6.0
turned_house(901, 6.4, math.pi / 2, (9.8, -9.6, 0))       # spans x 3.4..9.8
turned_house(902, 6.0, math.pi / 2, (-11.2, -9.6, 0), floors=1)

# far end of the street: a gate and trees, then mountains
for s in (-1, 1):
    box(f'gate{s}', (s * 2.6, 74, 2.3), (0.3, 0.3, 4.6), ink('darkwood', C['darkwood']))
box('gate_beam', (0, 74, 4.4), (6.6, 0.35, 0.32), ink('darkwood', C['darkwood']))
slab_roof('gate_roof_a', 0, 0, 73.3, 74.7, 5.2, 5.2, ink('tile', C['tile']), ribs=False)
poly('gate_roof', [(-3.8, 73.0, 4.65), (3.8, 73.0, 4.65), (3.8, 75.0, 4.65), (-3.8, 75.0, 4.65), (0, 74, 5.5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], ink('tile', C['tile2']))

def tree_old(x, y, s=1.0, pine=False, seed=0):
    r = random.Random(seed); m = ink('pine' if pine else 'leaf', C['pine'] if pine else C['leaf'], shade=0.35, wash=0.18)
    cyl(f'trunk{seed}', (x, y, 2.2 * s), 0.16 * s, 4.4 * s, ink('darkwood', C['darkwood']), rot=(r.uniform(-.1, .1), r.uniform(-.1, .1), 0), r2=0.08 * s)
    for i in range(7 if pine else 9):
        sphere(f'fol{seed}_{i}', (x + r.uniform(-1.6, 1.6) * s, y + r.uniform(-1.2, 1.2) * s, (3.6 + r.uniform(0, 2.2)) * s), r.uniform(0.7, 1.15) * s, m,
               scale=(1.3, 1.1, 0.55) if pine else (1, 1, 0.8), sub=1)

for i, (x, y, s, p) in enumerate([(-6.5, 76, 1.6, False), (6.0, 77, 1.8, True), (-1, 84, 1.5, False), (8.5, 62, 1.5, False), (-9.5, 55, 1.4, True), (12, 40, 1.6, True)]):
    tree(x, y, s, 'pine' if p else 'leaf', seed=100 + i)

def mtn_mat(name, rgb, top, bot):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.05; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 14; L.new(nz.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = bot; mr.inputs['From Max'].default_value = top; mr.interpolation_type = 'SMOOTHSTEP'
    L.new(add.outputs[0], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor'])
    mx.inputs['A'].default_value = (*srgb((0.91, 0.895, 0.86)), 1); mx.inputs['B'].default_value = (*srgb(rgb), 1)
    L.new(mx.outputs['Result'], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface']); return m

def ridge(name, x0, x1, y, base, peaks, mat, seed, n=90):
    r = random.Random(seed); vs = []; fs = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = base + sum(ph * math.exp(-((x - px) / pw) ** 2) for px, pw, ph in peaks) + r.uniform(-0.4, 0.4) * base * 0.05
        vs += [(x, y, -10), (x, y, h)]
        if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    return poly(name, vs, fs, mat)

ridge('mt_far', -260, 260, 340, 18, [(-40, 70, 85), (35, 45, 60), (120, 80, 50)], mtn_mat('mtfar', (0.74, 0.76, 0.78), 110, 0), 1)
ridge('mt_mid', -200, 200, 240, 8, [(-70, 40, 38), (10, 30, 30), (90, 55, 34), (-140, 30, 20)], mtn_mat('mtmid', (0.62, 0.66, 0.68), 45, -6), 2)
ridge('hill', -120, 120, 140, 4, [(-30, 25, 12), (40, 20, 10)], mtn_mat('hill', (0.50, 0.60, 0.54), 15, 0), 3)

'''
def build():
    exec(BODY, globals())
    # better materials than the first version: plaster stains, wood grain
    for m in bpy.data.materials: pass

def cast(shot):
    walk('samurai', 'samurai', -3.4, -7.2, 1, NF, height=1.68)
    walk('woman', 'woman', 2.8, -1.0, 1, NF, dirn=-1, height=1.55, phase=9)
    walk('farmer', 'farmer', -2.2, 16.0, 1, NF, height=1.62, phase=5)
    walk('merchant', 'merchant', 1.8, 8.0, 1, NF, dirn=-1, height=1.62, phase=14)
    sprite('ninja', 'ninja', [(1, (-2.5, 30.0))], anim='stand', height=1.6, show=(999, 999))
    sprite('woman_k', 'woman', [(1, (2.9, 4.8))], anim='kneel', height=1.55)
    walk('monk', 'monk', -1.2, 24, 1, NF, height=1.6, phase=3)
    petals(36, region=(-6, 3, -10.5, 4, 3, 6.5), seed=11)

SHOTS = {
    'crossroads': [(0, (-1.2, -12.5, 1.65), (-0.6, 12, 3.6)), (1, (-1.0, -11.0, 1.6), (0.5, 12, 3.4))],
    'corner_reveal': [(0, (-6.3, -12.9, 1.7), (-6.3, 12, 4.4)), (1, (-2.5, -12.7, 1.68), (-2.0, 12, 4.4))],
    'shopfront': [(0, (1.6, 2.0, 1.5), (-3.6, 6.5, 1.8)), (1, (1.6, 5.0, 1.5), (-3.6, 9.5, 1.8))],
    'eaves_low': [(0, (1.3, 10.5, 0.5), (2.6, 34, 3.4)), (1, (1.2, 13.0, 0.5), (2.4, 36, 3.4))],
    'rooftops': [(0, (-9.0, -6.0, 13.0), (0.0, 30, 1.0)), (1, (-6.0, -7.0, 12.0), (0.0, 32, 1.0))],
    'gate_end': [(0, (0.6, 58.0, 1.7), (0.0, 80, 4.0)), (1, (0.4, 61.0, 1.8), (0.0, 80, 4.2))],
}
if __name__ == '__main__': run(build, SHOTS, cast, os.path.join(ROOT, 'blender', 'out', 'street'))
