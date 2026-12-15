# Japan in Ink 3D kit: flat ink-wash materials, primitives, ink trees, 2D character cut-outs, camera keys, render passes.
# A set file defines build() (the empty set), SHOTS (named camera angles) and an optional demo cast(); see blender/README.md.
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

ARGS = sys.argv[1:]
def arg(name, default, cast=str):
    return cast(ARGS[ARGS.index(name) + 1]) if name in ARGS else default
RES = arg('--res', 1080, int); SAMPLES = arg('--samples', 5, int)
FPS = 24; NF = arg('--frames', 288, int)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.environ.get('INK_SPRITES', os.path.join(ROOT, 'blender', 'sprites'))
PAPER = (0.937, 0.905, 0.835)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NF

def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

# ------------------------------------------------------------------ materials
MATS = {}
FOG = [9, 95, 0.88]
def ink(name, rgb, wash=0.10, shade=0.34, grain=None, fog=None, glow=False):
    fog = tuple(fog or FOG)
    """Flat ink-wash material: soft fake sun, low-frequency wash blooms, optional texture (wood/plaster/stone/thatch/water),
    fades to paper with distance. No lights needed, so it renders clean at a few samples."""
    key = (name, tuple(rgb), wash, shade, grain, fog)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    geo = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord')
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((-0.45, -0.55, 0.70)).normalized()
    L.new(geo.outputs['Normal'], dot.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 0.9
    mr.inputs['To Min'].default_value = 1 - shade; mr.inputs['To Max'].default_value = 1.03
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.3; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr2 = N.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0.3; mr2.inputs['From Max'].default_value = 0.7
    mr2.inputs['To Min'].default_value = 1 - wash; mr2.inputs['To Max'].default_value = 1 + wash * 0.6
    L.new(nz.outputs['Fac'], mr2.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mul.inputs[0]); L.new(mr2.outputs['Result'], mul.inputs[1])
    fac = mul.outputs[0]
    def times(sock):
        nonlocal fac
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(fac, mm.inputs[0]); L.new(sock, mm.inputs[1]); fac = mm.outputs[0]
    def rng(sock, a, b, c, d, interp='LINEAR'):
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b
        r.inputs['To Min'].default_value = c; r.inputs['To Max'].default_value = d; r.interpolation_type = interp; L.new(sock, r.inputs['Value']); return r.outputs['Result']
    if grain == 'wood':  # long grain streaks
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 7
        wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], wv.inputs['Vector'])
        times(rng(wv.outputs['Fac'], 0, 1, 0.86, 1.04))
    elif grain == 'plaster':  # dirt creeping up from the ground, water stains
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
        times(rng(sep.outputs['Z'], 0.0, 0.9, 0.78, 1.0, 'SMOOTHSTEP'))
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.9; n2.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n2.inputs['Vector'])
        times(rng(n2.outputs['Fac'], 0.55, 0.75, 1.0, 0.9))
    elif grain == 'stone':  # cut stone blocks
        vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.6
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.2); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], vo.inputs['Vector'])
        times(rng(vo.outputs['Distance'], 0.0, 0.06, 0.55, 1.0, 'SMOOTHSTEP'))
    elif grain == 'thatch':  # straw strands running down the slope
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 26
        wv.inputs['Distortion'].default_value = 9; wv.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], wv.inputs['Vector'])
        times(rng(wv.outputs['Fac'], 0, 1, 0.82, 1.06))
    elif grain == 'water':  # horizontal ripple streaks that drift with time
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 3.0, 1)
        fr = mp.inputs['Location'].driver_add('default_value', 0).driver; fr.type = 'SCRIPTED'; fr.expression = 'frame*0.004'
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 2.5; n2.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], n2.inputs['Vector'])
        times(rng(n2.outputs['Fac'], 0.42, 0.62, 1.07, 0.86, 'SMOOTHSTEP'))
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*srgb(rgb), 1)
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs['Factor'].default_value = 1
    L.new(base.outputs[0], cm.inputs['A']); L.new(fac, cm.inputs['B'])
    cam = N.new('ShaderNodeCameraData')
    fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = fog[0]; fd.inputs['From Max'].default_value = fog[1]
    fd.inputs['To Min'].default_value = 0; fd.inputs['To Max'].default_value = fog[2]; fd.interpolation_type = 'SMOOTHSTEP'
    L.new(cam.outputs['View Distance'], fd.inputs['Value'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'
    L.new(fd.outputs['Result'], fg.inputs['Factor']); L.new(cm.outputs['Result'], fg.inputs['A'])
    fg.inputs['B'].default_value = (*srgb((0.90, 0.885, 0.85)), 1)
    L.new(fg.outputs['Result'], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface'])
    MATS[key] = m
    return m

C = dict(
    plaster=(0.86, 0.83, 0.77), plaster2=(0.78, 0.76, 0.72), white=(0.93, 0.91, 0.86), wood=(0.42, 0.38, 0.34), darkwood=(0.25, 0.23, 0.22),
    tile=(0.46, 0.51, 0.58), tile2=(0.38, 0.42, 0.49), ground=(0.93, 0.90, 0.83), stone=(0.70, 0.69, 0.66), stone2=(0.58, 0.58, 0.57),
    indigo=(0.30, 0.40, 0.55), indigo2=(0.55, 0.64, 0.72), red=(0.80, 0.26, 0.19), vermilion=(0.86, 0.33, 0.20), paperlamp=(0.95, 0.92, 0.84),
    pine=(0.33, 0.43, 0.38), pine2=(0.45, 0.56, 0.48), leaf=(0.52, 0.66, 0.55), mountain=(0.55, 0.56, 0.60), straw=(0.76, 0.67, 0.48),
    thatch=(0.58, 0.50, 0.38), ink=(0.14, 0.13, 0.12), water=(0.70, 0.78, 0.82), tatami=(0.80, 0.78, 0.58), sakura=(0.95, 0.80, 0.82),
)
def M(name, **kw): return ink(name, C[name] if name in C else kw.pop('rgb'), **kw)
INK = lambda: ink('cap', C['ink'], shade=0.15)

# ------------------------------------------------------------------ primitives
COLL = {}
def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name); sc.collection.children.link(c); COLL[name] = c
    return COLL[name]
def link(ob, cname='World'):
    coll(cname).objects.link(ob); return ob
def _obj(name, me, loc, rot, mat, cname, smooth=False):
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return link(ob, cname)
def box(name, loc, size, mat, rot=(0, 0, 0), cname='World'):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free(); return _obj(name, me, loc, rot, mat, cname)
def cyl(name, loc, r, h, mat, rot=(0, 0, 0), seg=12, cname='World', r2=None, caps=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free(); return _obj(name, me, loc, rot, mat, cname, True)
def sphere(name, loc, r, mat, scale=(1, 1, 1), cname='World', sub=2):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bm.to_mesh(me); bm.free(); ob = _obj(name, me, loc, (0, 0, 0), mat, cname, True); ob.scale = scale; return ob
def poly(name, verts, faces, mat, cname='World', smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); return _obj(name, me, (0, 0, 0), (0, 0, 0), mat, cname, smooth)
def seg(name, a, b, r, mat, segs=8, r2=None):
    """Cylinder from point a to point b (posts, beams, branches, ropes)."""
    a, b = Vector(a), Vector(b); d = b - a
    ob = cyl(name, (a + b) / 2, r, d.length, mat, seg=segs, r2=r2); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return ob
def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), name='grp'):
    piv = bpy.data.objects.new(name, None); link(piv); piv.location = loc; piv.rotation_euler = rot
    for o in objs:
        if o.parent is None and o is not piv: o.parent = piv
    return piv
class Capture:
    """with Capture() as cap: ...build...;  cap.objs -> everything created (for grouping/turning)."""
    def __enter__(self): self.before = set(bpy.data.objects); return self
    def __exit__(self, *a): self.objs = [o for o in bpy.data.objects if o not in self.before]

def gable_roof(name, cx, cy, w, d, z0, rise, over, mat, ribs=True, cap=None, axis='x', flare=0.0):
    """Two-slope roof over a w (along axis) x d footprint, eaves at z0, ridge rise above. Round-tile ribs + end caps."""
    hw, hd = w / 2 + over, d / 2 + over
    def P(u, v, z):  # u along ridge, v across
        return (cx + u, cy + v, z) if axis == 'x' else (cx + v, cy + u, z)
    th = 0.12
    for sgn in (-1, 1):
        vs = [P(-hw, 0, z0 + rise), P(hw, 0, z0 + rise), P(hw, sgn * hd, z0 - flare), P(-hw, sgn * hd, z0 - flare)]
        vs += [(x, y, z - th) for x, y, z in vs]
        poly(f'{name}_s{sgn}', vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)
        if ribs:
            n = max(2, int(2 * hw / 0.3))
            for i in range(n + 1):
                u = -hw + 2 * hw * i / n
                seg(f'{name}_r{sgn}_{i}', P(u, 0, z0 + rise + 0.03), P(u, sgn * hd, z0 - flare + 0.03), 0.045, mat, segs=5)
                sphere(f'{name}_c{sgn}_{i}', P(u, sgn * hd, z0 - flare + 0.02), 0.07, cap or INK(), sub=1)
    seg(f'{name}_ridge', P(-hw - 0.1, 0, z0 + rise + 0.08), P(hw + 0.1, 0, z0 + rise + 0.08), 0.16, ink('ridge', C['tile2'], shade=0.2), segs=6)
    for u in (-hw - 0.1, hw + 0.1): sphere(f'{name}_oni{u}', P(u, 0, z0 + rise + 0.12), 0.2, cap or INK(), sub=1)
    # gable triangles
    for u in (-w / 2, w / 2):
        poly(f'{name}_g{u}', [P(u, 0, z0 + rise - 0.1), P(u, -d / 2, z0 - flare * 0.5), P(u, d / 2, z0 - flare * 0.5)], [(0, 1, 2)], ink('plaster', C['plaster'], grain='plaster'))

def hip_roof(name, cx, cy, w, d, z0, rise, over, mat, flare=0.25, ribs=True):
    """Four-slope (hipped) roof with lifted corners, for castles and temples."""
    hw, hd = w / 2 + over, d / 2 + over; rr = min(hw, hd) * 0.55
    top = [(cx - max(hw - hd, 0.2), cy, z0 + rise), (cx + max(hw - hd, 0.2), cy, z0 + rise)]
    c = [(cx - hw, cy - hd, z0 + flare), (cx + hw, cy - hd, z0 + flare), (cx + hw, cy + hd, z0 + flare), (cx - hw, cy + hd, z0 + flare)]
    mid = [(cx, cy - hd, z0 - 0.05), (cx + hw, cy, z0 - 0.05), (cx, cy + hd, z0 - 0.05), (cx - hw, cy, z0 - 0.05)]
    vs = top + c + mid
    f = [(2, 6, 0), (6, 1, 0), (6, 3, 1), (3, 7, 1), (7, 4, 1), (4, 8, 1), (8, 0, 1), (8, 5, 0), (5, 9, 0), (9, 2, 0)]
    poly(name, vs, f, mat)
    vs2 = [(x, y, z - 0.18) for x, y, z in vs]; poly(name + '_under', vs2, [tuple(reversed(t)) for t in f], ink('darkwood', C['darkwood']))
    # ridge and hip ridges
    seg(name + '_ridge', (top[0][0] - 0.2, cy, z0 + rise + 0.1), (top[1][0] + 0.2, cy, z0 + rise + 0.1), 0.18, ink('ridge', C['tile2'], shade=0.2), segs=6)
    for i, t in ((2, 0), (3, 1), (4, 1), (5, 0)):
        seg(f'{name}_hip{i}', (vs[t][0], vs[t][1], vs[t][2] + 0.08), (vs[i][0], vs[i][1], vs[i][2] + 0.1), 0.1, ink('ridge', C['tile2'], shade=0.2), segs=5)
        sphere(f'{name}_hc{i}', vs[i], 0.16, INK(), sub=1)
    if ribs:  # tile ribs on the long faces
        for sgn in (-1, 1):
            n = int(2 * hw / 0.35)
            for i in range(1, n):
                x = cx - hw + 2 * hw * i / n; xt = max(top[0][0], min(top[1][0], x))
                seg(f'{name}_rb{sgn}{i}', (xt, cy, z0 + rise), (x, cy + sgn * hd, z0 + 0.02), 0.045, mat, segs=4)

def leaves(name, centers, mat, n=14, L=0.55, W=0.07, seed=0, spread=0.5):
    """Many slim leaf blades (bamboo, willow) as one mesh: reads as quick brush flicks."""
    r = random.Random(seed); vs, fs = [], []
    for c in centers:
        c = Vector(c)
        for k in range(n):
            a = r.uniform(0, 6.283); tilt = r.uniform(-0.9, -0.2); d = Vector((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)))
            p0 = c + Vector((r.uniform(-spread, spread), r.uniform(-spread, spread), r.uniform(-.8 * spread, .8 * spread))); side = d.cross(Vector((0, 0, 1))).normalized() * W
            i = len(vs); vs += [tuple(p0), tuple(p0 + d * L * 0.45 + side), tuple(p0 + d * L), tuple(p0 + d * L * 0.45 - side)]; fs.append((i, i + 1, i + 2, i + 3))
    return poly(name, vs, fs, mat)
# ------------------------------------------------------------------ ink trees
def tree(x, y, s=1.0, kind='pine', seed=0, lean=0.0, z=0.0):
    """Sumi-e trees: a crooked trunk, a few branches, foliage as layered pads of overlapping flattened blobs in two tones."""
    r = random.Random(seed)
    bark = ink('bark', C['darkwood'], shade=0.25, grain='wood')
    if kind == 'sugi':  # tall cedar: straight trunk, stacked cone tiers
        seg(f'trk{seed}', (x, y, z), (x, y, z + 14 * s), 0.35 * s, bark, r2=0.12 * s)
        mA, mB = ink('sugiA', (0.30, 0.40, 0.36), shade=0.35, wash=0.2), ink('sugiB', (0.40, 0.50, 0.44), shade=0.35, wash=0.2)
        for k in range(7):
            zz = (4.5 + k * 1.45) * s; rad = (2.6 - k * 0.32) * s
            cyl(f'sg{seed}_{k}', (x + r.uniform(-.2, .2) * s, y, z + zz), rad, 1.6 * s, mA if k % 2 else mB, r2=rad * 0.25, seg=9)
        return
    mA = ink('fA_' + kind, {'pine': C['pine'], 'maple': (0.74, 0.40, 0.30), 'sakura': C['sakura'], 'leaf': (0.42, 0.56, 0.46)}[kind], shade=0.32, wash=0.22)
    mB = ink('fB_' + kind, {'pine': C['pine2'], 'maple': (0.84, 0.55, 0.38), 'sakura': (0.98, 0.90, 0.90), 'leaf': C['leaf']}[kind], shade=0.32, wash=0.22)
    pts = [Vector((x, y, z))]; d = Vector((lean, 0, 1)).normalized()
    for k in range(4):
        d = (d + Vector((r.uniform(-.35, .35), r.uniform(-.2, .2), 0.25))).normalized(); pts.append(pts[-1] + d * 1.3 * s)
    for k in range(4): seg(f'trk{seed}_{k}', pts[k], pts[k + 1], (0.26 - k * 0.045) * s, bark, r2=(0.22 - k * 0.045) * s)
    tips = [pts[-1]]
    for b in range(5 if kind != 'sakura' else 6):
        st = pts[r.randint(2, 4)]; ang = r.uniform(0, 6.28); L = r.uniform(1.2, 2.4) * s
        tip = st + Vector((math.cos(ang) * L, math.sin(ang) * L * 0.5, r.uniform(-0.1, 0.6) * s)); seg(f'br{seed}_{b}', st, tip, 0.08 * s, bark, r2=0.03 * s); tips.append(tip)
    for i, t in enumerate(tips):
        pad = (1.0 if kind == 'pine' else 1.2) * s * r.uniform(0.75, 1.15)
        if kind == 'sakura':  # a cloud of small pink dabs, two tones, no outlines
            leaves(f'noline_sak{seed}_{i}a', [tuple(t + Vector((r.uniform(-.7, .7), r.uniform(-.5, .5), r.uniform(-.3, .4))) * 1) for _ in range(5)], mA, n=40, L=0.32 * s, W=0.11 * s, seed=seed * 10 + i, spread=0.9 * s)
            leaves(f'noline_sak{seed}_{i}b', [tuple(t + Vector((r.uniform(-.7, .7), r.uniform(-.5, .5), r.uniform(-.2, .5)))) for _ in range(4)], mB, n=40, L=0.3 * s, W=0.11 * s, seed=seed * 10 + i + 5, spread=0.9 * s)
            continue
        nb, rs = (6, (0.45, 0.7)) if kind == 'pine' else (11, (0.28, 0.46))
        for j in range(nb):
            off = Vector((r.uniform(-.6, .6), r.uniform(-.4, .4), r.uniform(-.25, .3) + j * 0.02)) * pad
            sc_ = (1.5, 1.1, 0.4) if kind == 'pine' else (1.15, 1.0, 0.8)
            sphere(f'pd{seed}_{i}_{j}', t + off, pad * r.uniform(*rs), mA if j % 2 == 0 else mB, scale=sc_, sub=2)

# ------------------------------------------------------------------ mountains (ridge cards with misty gradient)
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
def ridge(name, x0, x1, y, base, peaks, mat, seed, n=90, z0=-10):
    r = random.Random(seed); vs = []; fs = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = base + sum(ph * math.exp(-((x - px) / pw) ** 2) for px, pw, ph in peaks) + r.uniform(-0.4, 0.4) * base * 0.05
        vs += [(x, y, z0), (x, y, h)]
        if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    return poly(name, vs, fs, mat)
def mountains(y=240, scale=1.0, seed=1):
    ridge('mt_far', -300, 300, y + 100, 18 * scale, [(-40, 70, 85 * scale), (35, 45, 60 * scale), (120, 80, 50 * scale)], mtn_mat('mtfar', (0.74, 0.76, 0.78), 110 * scale, 0), seed)
    ridge('mt_mid', -220, 220, y, 8 * scale, [(-70, 40, 38 * scale), (10, 30, 30 * scale), (90, 55, 34 * scale), (-140, 30, 20 * scale)], mtn_mat('mtmid', (0.62, 0.66, 0.68), 45 * scale, -6), seed + 1)

# ------------------------------------------------------------------ props
def lantern(x, y, z, red=True, hang=True, s=1.0):
    m = ink('lamp_red' if red else 'lamp_paper', C['red'] if red else C['paperlamp'], shade=0.18)
    sphere(f'lan{x:.2f}{y:.2f}{z:.2f}', (x, y, z), 0.22 * s, m, scale=(1, 1, 1.45), sub=2)
    for k, dz in enumerate((-0.30, 0.30)): cyl(f'lanc{x:.2f}{y:.2f}{z:.2f}{k}', (x, y, z + dz * s), 0.12 * s, 0.05 * s, INK(), seg=10)
    for k in range(-2, 3): cyl(f'lanr{x:.2f}{y:.2f}{z:.2f}{k}', (x, y, z + k * 0.11 * s), 0.225 * s * math.sqrt(max(0.05, 1 - (k * 0.11 / 0.32) ** 2)), 0.008, INK(), seg=16)
    if hang: cyl(f'lanw{x:.2f}{y:.2f}{z:.2f}', (x, y, z + 0.55 * s), 0.008, 0.5, INK(), seg=4)
def stone_lantern(name, x, y, s=1.0, rot=0.0):
    st = ink('stonelan', (0.66, 0.66, 0.64), shade=0.35, grain='stone')
    with Capture() as cp:
        cyl(name + 'b', (0, 0, 0.12 * s), 0.38 * s, 0.24 * s, st, seg=6); cyl(name + 'p', (0, 0, 0.7 * s), 0.13 * s, 0.95 * s, st, seg=8)
        cyl(name + 'm', (0, 0, 1.22 * s), 0.3 * s, 0.12 * s, st, seg=6); box(name + 'f', (0, 0, 1.5 * s), (0.42 * s, 0.42 * s, 0.42 * s), st)
        box(name + 'w', (0, -0.215 * s, 1.5 * s), (0.2 * s, 0.01, 0.2 * s), ink('lampglow', (0.95, 0.85, 0.6), shade=0.0))
        cyl(name + 'r', (0, 0, 1.82 * s), 0.52 * s, 0.25 * s, st, seg=6, r2=0.1 * s); sphere(name + 'k', (0, 0, 2.03 * s), 0.09 * s, st, sub=1)
    group(cp.objs, (x, y, 0), (0, 0, rot), name)
def barrel(x, y, r=0.28, h=0.6):
    cyl(f'bar{x:.2f}{y:.2f}', (x, y, h / 2), r, h, ink('wood', C['wood'], shade=0.3, grain='wood'), seg=14)
    for dz in (0.12, h - 0.12): cyl(f'barh{x:.2f}{y:.2f}{dz}', (x, y, dz), r + 0.012, 0.035, INK(), seg=14)
def petals(n=36, region=(-6, 3, -10.5, 4, 3, 6.5), col='sakura', seed=11, size=0.08):
    pet = ink('petal_' + str(col), C[col] if isinstance(col, str) else col, shade=0.1, wash=0.05); rp = random.Random(seed)
    for i in range(n):
        ob = box(f'petal{i}', (0, 0, 0), (size, size * 0.7, 0.004), pet)
        x0, y0, z0 = rp.uniform(region[0], region[1]), rp.uniform(region[2], region[3]), rp.uniform(region[4], region[5]); f0 = rp.randint(-200, 200); dur = rp.randint(180, 280)
        for f, k in ((f0, 0), (f0 + dur, 1)):
            ob.location = (x0 + k * rp.uniform(1.5, 3.5), y0 + k * rp.uniform(-0.5, 0.5), z0 - k * z0); ob.rotation_euler = (k * rp.uniform(8, 20), k * rp.uniform(8, 20), k * rp.uniform(3, 8))
            ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)

# ------------------------------------------------------------------ camera
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
cam_data.lens = 26; cam_data.sensor_fit = 'VERTICAL'; cam_data.sensor_height = 24 * 16 / 9 * 0.62; cam_data.clip_end = 2000
def key_cam(f, loc, tgt, lens=None):
    cam.location = loc; d = Vector(tgt) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    if lens: cam_data.lens = lens; cam_data.keyframe_insert('lens', frame=f)

# ------------------------------------------------------------------ 2D ink characters on billboard planes
_IMG = {}
def sprite(name, typ, path, anim='walk', height=1.65, mirror=False, phase=0, show=None, cycle=24, shadow=True):
    """path: [(frame, (x, y)), ...] linear. anim: 'walk'/'run' cycles (24 frames = 1 s) or a still pose name."""
    seq = anim in ('walk', 'run')
    fn = f'{SPR}/{typ}/{anim}_0001.png' if seq else f'{SPR}/{typ}/{anim}.png'
    img = bpy.data.images.load(fn, check_existing=True)  # one image per pose, shared by every person using it
    if seq: img.source = 'SEQUENCE'
    H = height * 1500 / 1090; W = H * 1000 / 1500; zfoot = H * (36 / 1500)
    v = [(-W / 2, 0, -zfoot), (W / 2, 0, -zfoot), (W / 2, 0, H - zfoot), (-W / 2, 0, H - zfoot)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, (u, w) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = (1 - u if mirror else u, w)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tx = N.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    if seq:
        iu = tx.image_user; iu.frame_duration = cycle; iu.use_cyclic = True; iu.use_auto_refresh = True; iu.frame_offset = 0; iu.frame_start = 1 - phase
    em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(tx.outputs['Color'], em.inputs['Color']); L.new(tx.outputs['Alpha'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    me.materials.append(m); ob = bpy.data.objects.new(name, me); link(ob, 'Chars')
    for f, (x, y, *z) in path:
        ob.location = (x, y, z[0] if z else 0); ob.keyframe_insert('location', frame=f)
    if ob.animation_data and ob.animation_data.action:
        try:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except AttributeError:
            pass
    objs = [ob]
    if shadow:
        sh = bpy.data.meshes.new(name + '_sh'); sh.from_pydata([(-0.55, -0.22, 0), (0.55, -0.22, 0), (0.55, 0.22, 0), (-0.55, 0.22, 0)], [], [(0, 1, 2, 3)]); sh.uv_layers.new()
        sm = bpy.data.materials.new(name + '_sh'); sm.use_nodes = True; n2 = sm.node_tree.nodes; l2 = sm.node_tree.links; n2.clear()
        o2 = n2.new('ShaderNodeOutputMaterial'); g = n2.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; tc = n2.new('ShaderNodeTexCoord')
        mp = n2.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2, 2, 1); mp.inputs['Location'].default_value = (-1, -1, 0)
        l2.new(tc.outputs['UV'], mp.inputs['Vector']); l2.new(mp.outputs[0], g.inputs['Vector'])
        pw = n2.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 0.42; l2.new(g.outputs['Fac'], pw.inputs[0])
        e2 = n2.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*srgb((0.45, 0.43, 0.41)), 1); t2 = n2.new('ShaderNodeBsdfTransparent'); m2 = n2.new('ShaderNodeMixShader')
        l2.new(pw.outputs[0], m2.inputs[0]); l2.new(t2.outputs[0], m2.inputs[1]); l2.new(e2.outputs[0], m2.inputs[2]); l2.new(m2.outputs[0], o2.inputs['Surface'])
        sh.materials.append(sm); so = bpy.data.objects.new(name + '_sh', sh); link(so, 'Chars'); so.parent = ob; so.location = (0, 0, 0.01); objs.append(so)
    if show:
        for o in objs:
            for f, hid in ((1, True), (show[0], False), (show[1] + 1, True)):
                if f < 1: continue
                o.hide_render = hid; o.keyframe_insert('hide_render', frame=f)
    con = ob.constraints.new('DAMPED_TRACK'); con.target = cam; con.track_axis = 'TRACK_NEGATIVE_Y'
    return ob
SPEED = 1.36  # m/s: the 24-frame walk cycle's stride
def walk(name, typ, x0, y, f0, f1, dirn=1, speed=SPEED, **kw):
    """Walk along x from x0 between frames f0..f1 (dirn -1 walks left, sprite mirrored)."""
    x1 = x0 + dirn * speed * (f1 - f0) / FPS
    return sprite(name, typ, [(f0, (x0, y)), (f1, (x1, y))], anim='walk', mirror=dirn < 0, **kw)

# ------------------------------------------------------------------ render
def finish(out):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 48; sc.cycles.use_adaptive_sampling = False; sc.cycles.filter_width = 1.2
    sc.render.resolution_x = RES; sc.render.resolution_y = RES * 16 // 9; sc.render.fps = FPS
    sc.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(PAPER), 1)
    sc.render.use_freestyle = False
    vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
    chars = {o.name for c in bpy.data.collections if c.name.startswith('Chars') for o in c.objects}  # (users_collection is slow on big scenes)
    for i, ob in enumerate([o for o in bpy.data.objects if o.type == 'MESH']):
        nol = ob.name in chars or ob.name.startswith(('petal', 'noline'))
        ob.pass_index = (20000 + i % 10000) if nol else (1 + i % 19000)
    ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'
    os.makedirs(out, exist_ok=True)
    if '--still' in ARGS:
        for f in [int(v) for v in arg('--frame', '150').split(',')]:
            sc.frame_set(f); sc.render.filepath = f'{out}/still_{f:04d}.exr'; bpy.ops.render.render(write_still=True)
    if '--anim' in ARGS:
        sc.frame_start, sc.frame_end = arg('--from', 1, int), arg('--to', NF, int)
        sc.render.filepath = f'{out}/f_'; bpy.ops.render.render(animation=True)
    if '--save' in ARGS:
        bpy.ops.wm.save_as_mainfile(filepath=f'{out}/scene.blend')

# ------------------------------------------------------------------ universal sets: named camera angles
def run(build, shots, cast=None, default_out='out'):
    """build(): the empty set. shots: {name: [(t 0..1, cam_loc, target[, lens]), ...]}. cast(shot): optional demo people.
    CLI: --shot NAME (default: first) --frames N (shot length) --out DIR; renders into DIR/NAME/."""
    name = arg('--shot', list(shots)[0])
    build()
    if cast and '--empty' not in ARGS: cast(name)
    for k in shots[name]:
        t, loc, tgt = k[:3]; key_cam(1 + round(t * (NF - 1)), loc, tgt, k[3] if len(k) > 3 else None)
    finish(os.path.join(arg('--out', default_out), name))

# ------------------------------------------------------------------ painted surfaces (scrolls, fusuma, screens) from the Higgsfield art
def picture(name, img_path, corners, uv=(0, 0, 1, 1), tint=(1, 1, 1), fade=0.0):
    """A quad (4 corners: bl, br, tr, tl) showing a crop of an image, as flat paint (no shading)."""
    me = bpy.data.meshes.new(name); me.from_pydata(corners, [], [(0, 1, 2, 3)]); me.uv_layers.new(); d = me.uv_layers[0].data
    u0, v0, u1, v1 = uv
    for i, q in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]): d[i].uv = q
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tx = N.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(img_path)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; mx.inputs['B'].default_value = (*srgb(tint), 1)
    L.new(tx.outputs['Color'], mx.inputs['A'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'; fg.inputs['Factor'].default_value = fade; fg.inputs['B'].default_value = (*srgb((0.93, 0.9, 0.84)), 1)
    L.new(mx.outputs['Result'], fg.inputs['A']); L.new(fg.outputs['Result'], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface'])
    me.materials.append(m); ob = bpy.data.objects.new(name, me); return link(ob)
PLATES = os.path.join(ROOT, 'art', 'plates')
