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
EARTH = {'ground', 'earth', 'pathearth', 'roadearth', 't_road', 't_road_main', 't_footpath', 'sand', 'wetsand', 't_sand', 't_gravel', 'gravel', 'gravelg', 'innerground', 't_hatake_soil', 't_causeway'}
MEADOW = {'campgrass', 'grass', 'slopegrass', 'moss', 'terrain', 't_grass', 't_bailey', 't_moss', 't_verge'}
def ink(name, rgb, wash=0.10, shade=0.34, grain=None, fog=None, glow=False, hi=0.0, tight=0.94):
    fog = tuple(fog or FOG)
    """Flat ink-wash material: soft fake sun, low-frequency wash blooms, optional texture (wood/plaster/stone/thatch/water),
    fades to paper with distance. No lights needed, so it renders clean at a few samples."""
    grain = 'earth' if name in EARTH else 'meadow' if name in MEADOW else 'rock' if name.startswith(('rock', 'cliff', 'boulder', 't_rock')) and grain == 'stone' else grain   # ground is always painted with dabs and scuffs
    key = (name, tuple(rgb), wash, shade, grain, fog, hi)     # hi: a painted highlight (0..1) where the sun would glint: lacquer, glaze, metal; tight: how small it is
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
    elif grain == 'rock':  # bare rock: slanting dry strokes, moss in patches comes from the wash
        for sc_, a, b, lo in (((1.0, 1.0, 4.2), 0.50, 0.60, 0.80), ((5.0, 5.0, 1.1), 0.56, 0.62, 0.72)):
            mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc_; mp.inputs['Rotation'].default_value = (0.5, 0.35, 0); L.new(geo.outputs['Position'], mp.inputs['Vector'])
            n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.9; n2.inputs['Detail'].default_value = 5; n2.inputs['Roughness'].default_value = 0.62; L.new(mp.outputs[0], n2.inputs['Vector']); times(rng(n2.outputs['Fac'], a, b, 1.03, lo, 'SMOOTHSTEP'))
    elif grain in ('woodx', 'woody', 'woodz', 'fibrex', 'fibrey', 'fibrez'):  # long strokes along the piece itself: a plank, a pole, a sheaf of straw
        ax = 'xyz'.index(grain[-1]); wd_ = grain.startswith('wood')
        for along, across, a, b, lo in ((0.9, 16, 0.46, 0.60, 0.80), (2.2, 46, 0.55, 0.62, 0.70)) if wd_ else ((2.0, 40, 0.44, 0.58, 0.76), (5.0, 95, 0.52, 0.62, 0.70)):
            mp = N.new('ShaderNodeMapping'); sc_ = [across] * 3; sc_[ax] = along; mp.inputs['Scale'].default_value = sc_; L.new(tc.outputs['Object'], mp.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.0; n2.inputs['Detail'].default_value = 3; n2.inputs['Distortion'].default_value = 0.35 if wd_ else 0.0
            L.new(mp.outputs[0], n2.inputs['Vector']); times(rng(n2.outputs['Fac'], a, b, 1.04, lo, 'SMOOTHSTEP'))
        oi = N.new('ShaderNodeObjectInfo'); times(rng(oi.outputs['Random'], 0, 1, 0.93, 1.05)); times(rng(geo.outputs['Random Per Island'], 0, 1, 0.90, 1.06))
    elif grain == 'granite':  # carved stone: speckles and rain stains
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60; L.new(tc.outputs['Object'], vo.inputs['Vector']); times(rng(vo.outputs['Distance'], 0.16, 0.30, 0.80, 1.0, 'SMOOTHSTEP'))
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (6, 6, 1.0); L.new(geo.outputs['Position'], mp.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.5; n2.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], n2.inputs['Vector']); times(rng(n2.outputs['Fac'], 0.50, 0.66, 1.02, 0.80, 'SMOOTHSTEP'))
    elif grain == 'fall':  # falling water: long threads that run down with time
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (7.0, 7.0, 0.32); fr = mp.inputs['Location'].driver_add('default_value', 2).driver; fr.type = 'SCRIPTED'; fr.expression = 'frame*0.055'; L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.6; n2.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], n2.inputs['Vector']); times(rng(n2.outputs['Fac'], 0.44, 0.60, 1.10, 0.62, 'SMOOTHSTEP'))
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
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*srgb(rgb), 1); src = base.outputs[0]
    if grain in ('earth', 'meadow'):   # brush work on the ground, in world space: broad stains, dry strokes, scuffs and a few pebbles
        def nz_(sc_, k, det=3, rough=0.55):
            v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = sc_; L.new(geo.outputs['Position'], v.inputs[0])
            q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = k; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = rough; L.new(v.outputs[0], q.inputs['Vector']); return q.outputs['Fac']
        def tone(f, amt, mult):
            nonlocal src
            t = N.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs['B'].default_value = (*mult, 1); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = amt
            L.new(f, k.inputs[0]); L.new(k.outputs[0], t.inputs['Factor']); L.new(src, t.inputs['A']); src = t.outputs['Result']
        S_ = 'SMOOTHSTEP'
        if grain == 'earth':
            tone(rng(nz_((1, 1, 1), 0.16, 5), 0.42, 0.66, 0, 1, S_), 1.0, (0.86, 0.80, 0.72)); tone(rng(nz_((0.8, 0.8, 1), 0.9, 5, 0.65), 0.52, 0.68, 0, 1, S_), 0.55, (0.84, 0.77, 0.69))
            tone(rng(nz_((1.0, 3.4, 1), 2.4, 5, 0.65), 0.585, 0.645, 0, 1, S_), 0.34, (0.60, 0.50, 0.42)); tone(rng(nz_((3.1, 0.9, 1), 1.9, 5, 0.65), 0.60, 0.66, 0, 1, S_), 0.28, (0.62, 0.52, 0.44))
            vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3.6; L.new(geo.outputs['Position'], vo.inputs['Vector']); cs = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], cs.inputs[0])
            sz = N.new('ShaderNodeMath'); sz.operation = 'MULTIPLY'; sz.inputs[1].default_value = 0.10; L.new(rng(cs.outputs['Red'], 0.66, 1.0, 0, 1), sz.inputs[0]); lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; L.new(vo.outputs['Distance'], lt.inputs[0]); L.new(sz.outputs[0], lt.inputs[1]); tone(lt.outputs[0], 0.6, (0.44, 0.40, 0.38))
        else:
            tone(rng(nz_((1, 1, 1), 0.07, 5), 0.40, 0.64, 0, 1, S_), 1.0, (0.80, 0.88, 0.66)); tone(rng(nz_((1, 1, 1), 0.35, 5, 0.62), 0.48, 0.66, 0, 1, S_), 0.8, (0.76, 0.86, 0.60))
            tone(rng(nz_((4.5, 1.1, 1), 2.3, 5, 0.65), 0.55, 0.62, 0, 1, S_), 0.42, (0.50, 0.66, 0.42)); tone(rng(nz_((1.2, 5.0, 1), 1.6, 5, 0.65), 0.57, 0.64, 0, 1, S_), 0.36, (0.56, 0.68, 0.44))
    cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.blend_type = 'MULTIPLY'; cm.inputs['Factor'].default_value = 1; cm.label = 'wash'
    L.new(src, cm.inputs['A']); L.new(fac, cm.inputs['B'])
    if hi:
        hv = N.new('ShaderNodeVectorMath'); hv.operation = 'ADD'; hv.inputs[1].default_value = Vector((-0.56, -0.46, 0.60)).normalized(); L.new(geo.outputs['Incoming'], hv.inputs[0]); hn = N.new('ShaderNodeVectorMath'); hn.operation = 'NORMALIZE'; L.new(hv.outputs[0], hn.inputs[0])
        hd = N.new('ShaderNodeVectorMath'); hd.operation = 'DOT_PRODUCT'; L.new(hn.outputs[0], hd.inputs[0]); L.new(geo.outputs['Normal'], hd.inputs[1]); hm = N.new('ShaderNodeMix'); hm.data_type = 'RGBA'; hm.inputs['B'].default_value = (*srgb(tuple(0.45 * c + 0.55 for c in rgb)), 1)
        L.new(rng(hd.outputs['Value'], tight, tight + (1 - tight) * 0.55, 0, hi, 'SMOOTHSTEP'), hm.inputs['Factor']); L.new(cm.outputs['Result'], hm.inputs['A'])
    cam = N.new('ShaderNodeCameraData')
    fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = fog[0]; fd.inputs['From Max'].default_value = fog[1]
    fd.inputs['To Min'].default_value = 0; fd.inputs['To Max'].default_value = fog[2]; fd.interpolation_type = 'SMOOTHSTEP'
    L.new(cam.outputs['View Distance'], fd.inputs['Value'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'
    L.new(fd.outputs['Result'], fg.inputs['Factor']); L.new((hm if hi else cm).outputs['Result'], fg.inputs['A'])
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
ROCKY = ('rock', 'cliff', 'boulder', 't_rock')
def crag(name, loc, r, mat, scale=(1, 1, 1), cname='World', sub=3):
    """A boulder: a ball cut by a few flat planes and roughened, so it has faces that catch sun and shade."""
    from mathutils import noise
    q = random.Random(hash((round(loc[0], 2), round(loc[1], 2), round(r, 2))) & 0xffff); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=max(2, min(sub + 1, 4)), radius=1.0); off = Vector((q.uniform(0, 90), q.uniform(0, 90), q.uniform(0, 90)))
    cuts = [(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0.1, 0.8))).normalized(), q.uniform(0.62, 0.90)) for _ in range(13)]
    for v in bm.verts:
        d = v.co.normalized(); k = 1.12
        for n, h in cuts:
            c = d.dot(n)
            if c > 0.05: k = min(k, h / c)
        v.co = d * r * (k + 0.07 * noise.noise(d * 2.2 + off) + 0.035 * noise.noise(d * 6 + off))
    bm.to_mesh(me); bm.free(); ob = _obj(name, me, loc, (0, 0, q.uniform(0, 6.28) if abs(scale[0] - scale[1]) < 0.05 else 0), mat, cname, False); ob.scale = scale; return ob
def curves(ob):
    """An object's animation curves (Blender 5 keeps them in a channel bag, older ones on the action itself)."""
    ad = ob.animation_data; act = ad.action if ad else None
    if not act: return []
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot); return list(cb.fcurves) if cb else []
def puff_mat(name, rgb, alpha=0.42):
    """Smoke, steam and spray: a soft see-through wash that fades towards its edge."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(rgb), 1); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1])      # 1 in the middle, 0 at the rim
    p3 = N.new('ShaderNodeMath'); p3.operation = 'POWER'; p3.inputs[1].default_value = 3.0; L.new(inv.outputs[0], p3.inputs[0]); r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; L.new(p3.outputs[0], r.inputs[0])
    oi = N.new('ShaderNodeObjectInfo'); al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; al.inputs[1].default_value = alpha * 1.5; L.new(oi.outputs['Alpha'], al.inputs[0]); L.new(al.outputs[0], r.inputs[1])      # an object's own alpha thins it as it rises
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; q = N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = 0.3; q.inputs['From Max'].default_value = 0.65; q.inputs['To Min'].default_value = 0.35; L.new(nz.outputs['Fac'], q.inputs['Value']); L.new(r.outputs[0], k.inputs[0]); L.new(q.outputs[0], k.inputs[1])
    L.new(k.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
def sphere(name, loc, r, mat, scale=(1, 1, 1), cname='World', sub=2):
    if mat and mat.name.startswith(ROCKY): return crag(name, loc, r, mat, scale, cname, sub)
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

class MB:
    """Mesh builder: collects boxes, quads and round bars per material and writes one mesh per material (light files, quick to
    append, one brush outline per part). mat = an ink material. at: optional function that moves every point (x, y, z)."""
    def __init__(self, name, at=None): self.name = name; self.g = {}; self.at = at
    def quads(self, mat, vs, fs):
        V, F = self.g.setdefault(mat.name, (mat, [], []))[1:]; k = len(V); V += [tuple(self.at(*v)) if self.at else tuple(v) for v in vs]; F += [tuple(i + k for i in f) for f in fs]
    def box(self, mat, c, d, tilt=0.0, turn=0.0):
        """c centre, d size, tilt = turn round the x axis, turn = round the z axis (rad)."""
        ct, st, cz, sz_ = math.cos(tilt), math.sin(tilt), math.cos(turn), math.sin(turn); vs = []
        for sx in (-.5, .5):
            for sy in (-.5, .5):
                for sz in (-.5, .5):
                    x, y, z = sx * d[0], sy * d[1], sz * d[2]; y, z = y * ct - z * st, y * st + z * ct; vs.append((c[0] + x * cz - y * sz_, c[1] + x * sz_ + y * cz, c[2] + z))
        self.quads(mat, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def bar(self, mat, a, b, r, n=6, r2=None, caps=True):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2; vs = []
        for p, rr in ((a, r), (b, r2)):
            for k in range(n): t = k * 6.2832 / n; vs.append(p + u * math.cos(t) * rr + w * math.sin(t) * rr)
        self.quads(mat, vs, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + ([tuple(range(n))[::-1], tuple(range(n, 2 * n))] if caps else []))
    def path(self, mat, pts, r, n=6, r2=None):
        """A round bar through points, thinning from r to r2."""
        r2 = r if r2 is None else r2; k = len(pts) - 1
        for i in range(k): self.bar(mat, pts[i], pts[i + 1], r + (r2 - r) * i / k, n, r + (r2 - r) * (i + 1) / k, caps=i in (0, k - 1))
    def slats(self, mat, x0, x1, z0, z1, y, step, wd, dp=None):
        n = max(1, round((x1 - x0) / step))
        for i in range(n + 1): self.box(mat, (x0 + (x1 - x0) * i / n, y, (z0 + z1) / 2), (wd, dp or wd, z1 - z0))
    def finish(self, cname='World', smooth=()):
        return [poly(f'{self.name}_{mn}', V, F, mat, cname, smooth=mn in smooth) for mn, (mat, V, F) in self.g.items() if F]

def roof_style(mat):
    n = mat.name; return 'thatch' if 'thatch' in n or 'straw' in n else 'board' if any(k in n for k in ('shingle', 'bark', 'wood')) else 'tile'
def _slope(b, mat, half, L_of, z_of, side, nc, style, pitch, caps, eave_mat, seg_=8):
    """One slope of a roof in (u along the eave, v out from the ridge) space. half(t): half width at t (0 ridge .. 1 eave),
    L_of(t): distance out, z_of(u, t): height, side(u, v, z) -> point. Stepped courses, round tile rows, eave discs."""
    n = seg_; lip = {'tile': 0.045, 'board': 0.035, 'thatch': 0.10}[style]
    for i in range(nc):   # every course lies a little proud of the one below it, so its lower edge draws a line
        t0, t1 = i / nc, (i + 1) / nc; h0, h1 = half(t0), half(t1); vs = []
        for k in range(n + 1): u = -h0 + 2 * h0 * k / n; vs.append(side(u, L_of(t0), z_of(u, t0)))
        for k in range(n + 1): u = -h1 + 2 * h1 * k / n; vs.append(side(u, L_of(t1), z_of(u, t1) + lip))
        for k in range(n + 1): u = -h1 + 2 * h1 * k / n; vs.append(side(u, L_of(t1), z_of(u, t1) - 0.02))
        b.quads(mat, vs, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)] + [(n + 1 + k, n + 2 + k, 2 * n + 3 + k, 2 * n + 2 + k) for k in range(n)])
    he = half(1); r0 = half(0); m = max(2, round(2 * he / pitch))
    if style == 'tile':
        for i in range(m + 1):
            u = -he + 2 * he * i / m; t0 = 0.0 if abs(u) <= r0 or he <= r0 else (abs(u) - r0) / (he - r0)
            if t0 > 0.97: continue
            q = max(1, round((1 - t0) * 4)); pt = [t0 + (1 - t0) * j / q for j in range(q + 1)]
            for a, c in zip(pt, pt[1:]): b.bar(mat, side(u, L_of(a), z_of(u, a) + 0.05), side(u, L_of(c), z_of(u, c) + 0.05), 0.2 * pitch, 5, caps=False)
            if caps: b.bar(caps, side(u, L_of(1) - 0.02, z_of(u, 1) + 0.05), side(u, L_of(1) + 0.06, z_of(u, 1) + 0.05), 0.28 * pitch, 8)
    th = {'tile': 0.12, 'board': 0.09, 'thatch': 0.42}[style]; vs = []
    for k in range(n + 1): u = -he + 2 * he * k / n; vs += [side(u, L_of(1), z_of(u, 1) - 0.02), side(u, L_of(1) - (0.10 if style == 'thatch' else 0), z_of(u, 1) - th)]
    b.quads(mat if style == 'thatch' else eave_mat, vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)])   # eave board, or the thick cut edge of the thatch
    vs = []
    for t in (0, 0.2, 0.4, 0.6, 0.8, 1):
        for k in range(n + 1): u = (-1 + 2 * k / n) * half(t); vs.append(side(u, max(0, L_of(t) - 0.02), z_of(u, t) - th))
    b.quads(eave_mat, vs, [(j * (n + 1) + k, (j + 1) * (n + 1) + k, (j + 1) * (n + 1) + k + 1, j * (n + 1) + k + 1) for j in range(5) for k in range(n)])
def _ridge(b, mat, a, c, s=1.0, ends=True):
    """Stacked ridge: two tile layers with a white mortar line, a round top row, a flared tile at each end. a, c: end points."""
    a, c = Vector(a), Vector(c); d = c - a; L = d.length; mid = (a + c) / 2; an = math.atan2(d.y, d.x); hz_ = Vector((d.x, d.y, 0)).length
    rg = ink('ridge', C['tile2'], shade=0.2); mo = ink('mortar', (0.95, 0.93, 0.88)); up = Vector((0, 0, 1)); w = Vector((-d.y, d.x, 0)).normalized() * s
    def layer(m, z0, z1, hw):
        vs = [p + w * k * hw + up * z * s for p in (a, c) for z in (z0, z1) for k in (-1, 1)]; b.quads(m, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    layer(rg, -0.06, 0.14, 0.18); layer(mo, 0.14, 0.20, 0.15); layer(rg, 0.20, 0.32, 0.14); b.bar(rg, a + up * 0.38 * s, c + up * 0.38 * s, 0.10 * s, 8)
    if ends:
        dn = d.normalized()
        for p, q in ((a, -1), (c, 1)):
            o = p + dn * q * 0.05 * s; vs = [o + w * x + up * z * s + dn * q * y * s for y in (0, 0.10) for x, z in ((-0.30, -0.04), (0.30, -0.04), (0.26, 0.42), (0, 0.72), (-0.26, 0.42))]
            b.quads(rg, vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k) for k in range(5)])
def _thatch_ridge(b, a, c, s=1.0):
    """A straw ridge roll under crossed poles."""
    a, c = Vector(a), Vector(c); d = (c - a).normalized(); w = Vector((-d.y, d.x, 0)); st = ink('t_ridge_straw_thatch', (0.44, 0.36, 0.27), shade=0.3, grain='thatch'); wd = ink('darkwood', C['darkwood'])
    b.bar(st, a - d * 0.25, c + d * 0.25, 0.30 * s, 9); L = (c - a).length; n = max(2, round(L / 1.1))
    for k in range(n + 1):
        p = a + d * L * k / n
        for sg in (-1, 1): b.bar(wd, p - w * sg * 0.62 * s - Vector((0, 0, 0.32 * s)), p + w * sg * 0.24 * s + Vector((0, 0, 0.52 * s)), 0.055 * s, 5)
    b.bar(wd, a - d * 0.2 + Vector((0, 0, 0.36 * s)), c + d * 0.2 + Vector((0, 0, 0.36 * s)), 0.05 * s, 5)

def gable_roof(name, cx, cy, w, d, z0, rise, over, mat, ribs=True, cap=None, axis='x', flare=0.0):
    """Two-slope roof over a w (along axis) x d footprint, eaves at z0, ridge rise above: softly sagging slopes with stepped
    courses, round tile rows with end discs (tile), a stacked ridge, bargeboards and a timbered gable."""
    hw, hd = w / 2 + over, d / 2 + over; style = roof_style(mat); small = d < 1.8; sag = 0.0 if small else min(0.05 * rise + 0.03, 0.16); L = math.hypot(hd, rise)
    def P(u, v, z): return (cx + u, cy + v, z) if axis == 'x' else (cx - v, cy + u, z)
    b = MB(name); dk = ink('darkwood', C['darkwood']); rg = ink('ridge', C['tile2'], shade=0.2)
    def z_of(u, t): return z0 + rise * (1 - t) - sag * 4 * t * (1 - t) - flare * 0.25 * t + flare * 0.6 * t * abs(u / hw) ** 3
    nc = max(2, min(9, round(L / (0.36 if style == 'tile' else 0.42 if style == 'board' else 0.8))))
    for sg in (-1, 1): _slope(b, mat, lambda t: hw, lambda t: hd * t, z_of, lambda u, v, z, sg=sg: P(u, sg * v, z), nc, style, 0.30 if not small else 0.26, (cap or rg) if ribs or small else None, dk)
    if style == 'thatch': _thatch_ridge(b, P(-hw, 0, z0 + rise + 0.05), P(hw, 0, z0 + rise + 0.05), 0.9)
    elif style == 'board':
        b.box(dk, P(0, 0, z0 + rise + 0.07), (2 * hw + 0.1, 0.34, 0.10) if axis == 'x' else (0.34, 2 * hw + 0.1, 0.10)); r = random.Random(int(w * 100 + d * 10)); st = ink('t_stone', (0.66, 0.66, 0.63), shade=0.35, grain='stone')
        if not small:   # poles and stones that hold the shingles down
            for sg in (-1, 1):
                for t in (0.34, 0.74):
                    b.bar(dk, P(-hw, sg * hd * t, z_of(0, t) + 0.09), P(hw, sg * hd * t, z_of(0, t) + 0.09), 0.035, 5)
                    for k in range(max(2, int(hw * 2 / 1.1))): u = -hw + 0.5 + k * 1.1 + r.uniform(-.2, .2); b.box(st, P(u, sg * hd * t, z_of(0, t) + 0.17), (r.uniform(.18, .28), r.uniform(.16, .24), 0.14), turn=r.uniform(0, 1.5))
    else: _ridge(b, mat, P(-hw - 0.08, 0, z0 + rise + 0.04), P(hw + 0.08, 0, z0 + rise + 0.04), 0.62 if small else 1.0)
    for sx in (-1, 1):   # gable: plaster triangle, king post and tie beam, hanging bargeboards
        g = [P(sx * w / 2, 0, z0 + rise - 0.1), P(sx * w / 2, -d / 2, z0 - flare * 0.5), P(sx * w / 2, d / 2, z0 - flare * 0.5)]; b.quads(ink('plaster', C['plaster'], grain='plaster') if style != 'thatch' else mat, g, [(0, 1, 2), (0, 2, 1)][:1 if sx > 0 else 2][-1:])
        if small: continue
        x = sx * (w / 2 + 0.03); sz = lambda a_, b_, c_: (a_, b_, c_) if axis == 'x' else (b_, a_, c_)
        b.box(dk, P(x, 0, z0 + rise * 0.42), sz(0.08, d * 0.54, 0.14)); b.box(dk, P(x, 0, z0 + rise * 0.45), sz(0.08, 0.15, rise * 0.84)); b.box(dk, P(x, 0, z0 + 0.02), sz(0.08, d, 0.15))
        if style != 'thatch':
            for sg in (-1, 1):
                q = 6; vs = []
                for k in range(q + 1): t = k / q; zz = z_of(hw, t) - 0.10; vs += [P(sx * (hw - 0.03), sg * hd * t, zz), P(sx * (hw - 0.03), sg * hd * t, zz - 0.26)]
                b.quads(dk, vs, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(q)])
            b.box(dk, P(sx * (hw - 0.01), 0, z0 + rise - 0.42), sz(0.06, 0.30, 0.42))
    b.finish()

def hip_roof(name, cx, cy, w, d, z0, rise, over, mat, flare=0.25, ribs=True):
    """Four-slope (hipped) roof with a deep curve and lifted corners, for castles, temples and farmhouses."""
    turned = d > w; W, D = (d, w) if turned else (w, d); hw, hd = W / 2 + over, D / 2 + over; r0 = max(hw - hd, 0.2); style = roof_style(mat); L = math.hypot(hd, rise)
    def P(u, v, z): return (cx + u, cy + v, z) if not turned else (cx - v, cy + u, z)
    b = MB(name); dk = ink('darkwood', C['darkwood']); rg = ink('ridge', C['tile2'], shade=0.2); sag = 0.0 if style == 'thatch' else 0.085 * rise
    if style == 'thatch': sag = -0.05 * rise   # thatch bellies out
    prof = lambda t: z0 + rise * (1 - t) - sag * 4 * t * (1 - t)
    nc = max(2, min(11, round(L / (0.42 if style == 'tile' else 0.45 if style == 'board' else 1.4)))); big = max(w, d) > 9
    for sg in (-1, 1):   # long sides, then the two hipped ends
        half = lambda t: r0 + (hw - r0) * t; z_of = lambda u, t: prof(t) + flare * (t ** 2) * min(1, abs(u) / hw) ** 4
        _slope(b, mat, half, lambda t: hd * t, z_of, lambda u, v, z, sg=sg: P(u * -sg, sg * v, z), nc, style, 0.32 if not big else 0.36, rg if ribs or big else None, dk)
        half2 = lambda t: max(0.001, hd * t); z2 = lambda u, t: prof(t) + flare * (t ** 2) * min(1, abs(u) / hd) ** 4
        _slope(b, mat, half2, lambda t: (hw - r0) * t, z2, lambda u, v, z, sg=sg: P(sg * (r0 + v), u * sg, z), nc, style, 0.32 if not big else 0.36, rg if ribs or big else None, dk)
    if style == 'thatch': _thatch_ridge(b, P(-r0, 0, z0 + rise + 0.1), P(r0, 0, z0 + rise + 0.1), 1.0)
    else:
        s = 1.0 if big else 0.75; _ridge(b, mat, P(-r0 - 0.12, 0, z0 + rise + 0.05), P(r0 + 0.12, 0, z0 + rise + 0.05), s)
        for su in (-1, 1):
            for sv in (-1, 1):   # hip ridges follow the curve down to the lifted corner
                q = 7; pts = [Vector(P(su * (r0 + (hw - r0) * t), sv * hd * t, prof(t) + flare * t ** 2 + 0.10)) for t in [k / q for k in range(q + 1)]]
                b.path(rg, pts, 0.15 * s, 7); b.path(rg, [p + Vector((0, 0, 0.16 * s)) for p in pts[:-1]], 0.09 * s, 6); e = pts[-1]; b.box(rg, (e.x, e.y, e.z + 0.10 * s), (0.30 * s, 0.30 * s, 0.42 * s), turn=math.pi / 4)
        if big:   # rafter ends in a row under the eaves
            n = max(4, round(2 * hw / 0.55))
            for sg in (-1, 1):
                for k in range(1, n):
                    u = -hw + 2 * hw * k / n; e = flare * min(1, abs(u) / hw) ** 4; b.bar(dk, P(u, sg * (hd - 1.1), prof(1) + 0.10 + e * 0.3), P(u, sg * (hd - 0.10), prof(1) - 0.20 + e), 0.055, 4)
                m = max(3, round(2 * hd / 0.55))
                for k in range(1, m):
                    v = -hd + 2 * hd * k / m; e = flare * min(1, abs(v) / hd) ** 4; b.bar(dk, P(sg * (hw - 1.1), v, prof(1) + 0.10 + e * 0.3), P(sg * (hw - 0.10), v, prof(1) - 0.20 + e), 0.055, 4)
    b.finish()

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
    """Trees of the sets: see foliage.py (pine, sugi, maple, sakura, leaf)."""
    import foliage
    return foliage.at(x, y, s * {'sugi': 0.72}.get(kind, 1.0), kind, seed, lean, z, tag='tr_')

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
def _fbm(n, seed, oct=6, base=3):
    import numpy as np
    r = np.random.default_rng(seed); x = np.linspace(0, 1, n); out = np.zeros(n)
    for o in range(oct): k = base * 2 ** o; out += np.interp(x * k, np.arange(k + 2), r.uniform(-1, 1, k + 2)) * 0.52 ** o
    return out
def range_mat(name, hi, mist, z0, z1, snow=None, k=1.0):
    """A painted mountain side (object space, x along the range): folds in two tones, rising out of the mist; snow = (line, raggedness)
    lays white in the gullies with blue in its shaded folds. k: size of the folds (1 = kilometres away)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    def nz(sc_, scale, det):
        v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; v.inputs[1].default_value = sc_; L.new(tc.outputs['Object'], v.inputs[0]); q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = 0.62; L.new(v.outputs[0], q.inputs['Vector']); return q.outputs['Fac']
    def ramp(v, a, b): r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; L.new(v, r.inputs['Value']); return r.outputs['Result']
    def madd(a, b, c): q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; L.new(a, q.inputs[0]); q.inputs[1].default_value = b; (L.new(c, q.inputs[2]) if not isinstance(c, (int, float)) else setattr(q.inputs[2], 'default_value', c)); return q.outputs[0]
    def mix(f, a, b):
        q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; L.new(f, q.inputs['Factor'])
        for key, x in (('A', a), ('B', b)): (setattr(q.inputs[key], 'default_value', (*srgb(x), 1)) if isinstance(x, tuple) else L.new(x, q.inputs[key]))
        return q.outputs['Result']
    n = nz((1, 0, 0.35), 0.012 * k, 7); col = mix(ramp(n, 0.40, 0.62), tuple(min(1, v * 1.10) for v in hi), tuple(v * 0.86 for v in hi))
    if snow: s_ = ramp(madd(nz((1, 0, 0.10), 0.016 * k, 4), snow[1], madd(sep.outputs['Z'], 1, -0.5 * snow[1])), snow[0] - 14 / k, snow[0] + 14 / k); col = mix(s_, col, mix(ramp(n, 0.46, 0.60), (0.99, 0.98, 0.95), (0.80, 0.86, 0.93)))
    col = mix(ramp(madd(n, (z1 - z0) * 0.35, sep.outputs['Z']), z0, z1), mist, col); em = N.new('ShaderNodeEmission'); out = N.new('ShaderNodeOutputMaterial'); L.new(col, em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface']); return m
def far_range(name, x0, x1, y, prof, mat, n=1400, z0=-30):
    """A mountain range as a tall card from x0 to x1; prof(xs) gives its skyline."""
    import numpy as np
    xs = np.linspace(x0, x1, n); h = prof(xs); vs = [p for x, q in zip(xs, h) for p in ((float(x), 0, z0), (float(x), 0, float(q)))]; o = poly(name, vs, [(2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1) for i in range(1, n)], mat); o.location = (0, y, 0); return o
MIST = (0.965, 0.915, 0.83)
def fuji(x, fx, H, w=760, top=62, seed=2):
    """Skyline of a Fuji-like cone at fx, H high."""
    import numpy as np
    d = np.maximum(np.abs(x - fx) - top, 0); return H * np.exp(-d / w) + np.where(np.abs(x - fx) < top + 1, -H * .011 + H * .0085 * np.cos((x - fx) / (top * .18)), 0) + _fbm(len(x), seed, 7, 12) * H * .0072 - 30
def mountains(y=240, scale=1.0, seed=1):
    """Backdrop of a set rendered on its own: a snowy cone far off and two wooded ranges in the haze."""
    import numpy as np
    far_range('mt_far', -420, 420, y + 110, lambda x: fuji(x, -45 + 12 * seed, 122 * scale, 88, 8, seed) + 26 * scale, range_mat('mtfar', (0.46, 0.57, 0.70), MIST, 14 * scale, 74 * scale, snow=(74 * scale, 40 * scale), k=8))
    far_range('mt_mid', -320, 320, y, lambda x: (12 + 26 * np.exp(-((x - 60) / 34) ** 2) + 20 * np.exp(-((x + 85) / 40) ** 2) + _fbm(len(x), 9 + seed, 8, 14) * 5) * scale, range_mat('mtmid', (0.38, 0.54, 0.58), MIST, 0, 34 * scale, k=10))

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
            for fc in curves(ob):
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
