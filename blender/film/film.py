"""Film a Short inside the living town: every shot is an animated Blender render of the saved town (crowds walking, the
camera moving), with the cast standing in it as animated ink sprite cards (shadows, right size, hidden behind what is in
front of them) and real 3D props (umbrellas with the shop's mark), lit by look.py and painted by paint.py.

    python blender/film/film.py town.blend film.json OUTDIR [--group NAME] [--only 0,5,7] [--res 1080] [--samples 6]
                                [--step 1] [--preview]

film.json: {"fps": 24, "cast_dir": "/tmp/castspr", "mark": "mark.png", "groups": {name: {"mood": "day"|"rain"|"night",
"center": [x, y], "radius": 300}}, "shots": [{"id": 0, "group": name, "start": s, "end": s, "lens": 24,
"cam": [[t, [x, y, z], [lx, ly, lz]], ...] (t 0..1 along the shot, smoothed), "lens_to": 30,
"cast": [{"who": "mitsui", "pose": "give_h", "at": [x, y, z?], "to": [x, y] (walks there over the shot), "face": [dx, dy] | "cam" | who, "side": 1|-1 (screen side for a camera-facing person),
"hold": "open" | "closed", "phase": 0}], "props": [{"kind": "umbrella_open" | "umbrella_closed" | "fire", "at": [x, y, z], "rot": deg, "s": 1}],
"clear": 1.0}]}
Frames go to OUTDIR/<id>/NNNN.jpg (frame 1 = the shot's start); one Blender run per group (a trimmed copy of the town).
"""
import sys, os, json, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'town'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
blend, spec_path, OUT = argv[0], argv[1], argv[2]
SPEC = json.load(open(spec_path)); FPS = SPEC.get('fps', 24)
only = [int(s) for s in (opt('--only') or '').split(',') if s]
group = opt('--group')
if group is None:   # parent: one Blender process per group of shots
    import subprocess
    gs = []
    for s in SPEC['shots']:
        if (not only or s['id'] in only) and s['group'] not in gs: gs.append(s['group'])
    for g in gs:
        subprocess.run([sys.executable, __file__] + argv + ['--group', g], check=True)
    sys.exit(0)

import bpy, numpy as np
from mathutils import Vector, Matrix
import look, paint, seasons
G = SPEC['groups'][group]; RES = int(opt('--res', 1080)); SAMPLES = int(opt('--samples', 6)); STEP = int(opt('--step', 1))
SENSOR_H = 24 * 16 / 9 * 0.62
def srgb(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
print('opened', round(time.time() - t0), flush=True)

# ------------------------------------------------------------------ trim the town to the neighbourhood of the shots
def trim(center, R):
    keep = set()
    def walk(c):
        for o in c.objects: keep.add(o.name)
        for ch in c.children: walk(ch)
    for o in bpy.data.objects:   # every model a collection instance can show (the libraries of houses, people, props)
        if o.instance_type == 'COLLECTION' and o.instance_collection: walk(o.instance_collection)
    c0 = Vector((center[0], center[1], 0)); kill = []
    for o in bpy.data.objects:
        if o.name in keep or o.type in ('CAMERA', 'LIGHT'): continue
        r = o
        while r.parent: r = r.parent
        if r.name in keep: continue
        size = max(r.dimensions) if r.type == 'MESH' else 0.0
        if (r.matrix_world.translation.xy - c0.xy).length - size / 2 > R: kill.append(o)
    bpy.data.batch_remove(kill); bpy.data.orphans_purge(do_recursive=True)
    print('trim: removed', len(kill), 'left', len(bpy.data.objects), round(time.time() - t0), flush=True)
trim(G['center'], G.get('radius', 300))
# walkers keep walking past the town's 72-frame loop
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action and o.instance_type == 'COLLECTION':
        for fc in getattr(ad.action, 'fcurves', []): fc.extrapolation = 'LINEAR'

# ------------------------------------------------------------------ cast sprite cards (as in town/crowd.py, without inklib)
CAST_DIR = SPEC['cast_dir']; HANDS = json.load(open(os.path.join(CAST_DIR, 'hands.json')))
H1 = 1500 / 1090; ZF = H1 * 36 / 1500   # canvas height in metres for a 1 m person, feet offset
FOG = [30, 1400, 0.86]
def card_material(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sep.inputs[0])
    vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'VECTOR'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; vt.inputs[0].default_value = (1, 0, 0)
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'INSTANCER'; at.attribute_name = 'face'
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L.new(vt.outputs[0], dot.inputs[0]); L.new(at.outputs['Vector'], dot.inputs[1])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0; L.new(dot.outputs['Value'], lt.inputs[0])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY_ADD'; L.new(sep.outputs[0], m1.inputs[0]); m1.inputs[1].default_value = -2; m1.inputs[2].default_value = 1
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY_ADD'; L.new(lt.outputs[0], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(sep.outputs[0], m2.inputs[2])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(m2.outputs[0], cmb.inputs[0]); L.new(sep.outputs[1], cmb.inputs[1])
    tx = N.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Linear'; tx.extension = 'CLIP'; L.new(cmb.outputs[0], tx.inputs[0])
    iu = tx.image_user; iu.frame_duration = 24; iu.use_cyclic = True; iu.use_auto_refresh = True; iu.frame_start = 1
    cam = N.new('ShaderNodeCameraData'); fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = FOG[0]; fd.inputs['From Max'].default_value = FOG[1]
    fd.inputs['To Min'].default_value = 0; fd.inputs['To Max'].default_value = FOG[2]; fd.interpolation_type = 'SMOOTHSTEP'; L.new(cam.outputs['View Distance'], fd.inputs['Value'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'; L.new(fd.outputs['Result'], fg.inputs['Factor']); L.new(tx.outputs['Color'], fg.inputs['A'])
    fg.inputs['B'].default_value = (*srgb((0.90, 0.885, 0.85)), 1)
    em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(fg.outputs['Result'], em.inputs['Color'])
    ac = N.new('ShaderNodeMapRange'); ac.inputs['From Min'].default_value = 0.3; ac.inputs['From Max'].default_value = 0.7
    L.new(tx.outputs['Alpha'], ac.inputs['Value']); L.new(ac.outputs['Result'], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m, iu

SHADOW = bpy.data.meshes.get('crowd_shadow')
CARDS = {}
def card(who, pose):
    """Library collection for one cast member's pose: a card cropped to the drawing (over all 24 frames) + ground shadow."""
    if (who, pose) in CARDS: return CARDS[(who, pose)]
    from PIL import Image
    d = os.path.join(CAST_DIR, who); fn = f'{d}/{pose}_0001.png'
    l = t = 1.0; r = b = 0.0
    for k in range(1, 25, 3):
        im = Image.open(f'{d}/{pose}_{k:04d}.png'); bb = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if bb: w, h = im.size; l, t, r, b = min(l, bb[0] / w), min(t, bb[1] / h), max(r, bb[2] / w), max(b, bb[3] / h)
    hw = min(0.5, max(0.5 - l, r - 0.5) + 0.01); t = max(0, t - 0.01); u0, u1 = 0.5 - hw, 0.5 + hw; Wd = H1 * 1000 / 1500
    img = bpy.data.images.load(fn); img.source = 'SEQUENCE'
    name = f'noline_cast_{who}_{pose}'; me = bpy.data.meshes.new(name)
    me.from_pydata([((u0 - 0.5) * Wd, 0, (1 - b) * H1 - ZF), ((u1 - 0.5) * Wd, 0, (1 - b) * H1 - ZF), ((u1 - 0.5) * Wd, 0, (1 - t) * H1 - ZF), ((u0 - 0.5) * Wd, 0, (1 - t) * H1 - ZF)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uvd = me.uv_layers[0].data
    for i, (u, w) in enumerate([(u0, 1 - b), (u1, 1 - b), (u1, 1 - t), (u0, 1 - t)]): uvd[i].uv = (u, w)
    mat, iu = card_material(name, img); me.materials.append(mat)
    col = bpy.data.collections.new(f'cast_{who}_{pose}'); ob = bpy.data.objects.new(name, me); ob.pass_index = 32000; col.objects.link(ob)
    if SHADOW: so = bpy.data.objects.new(name + '_sh', SHADOW); so.location = (0, 0, 0.012); so.pass_index = 20002; col.objects.link(so)
    CARDS[(who, pose)] = (col, iu); return CARDS[(who, pose)]

# ------------------------------------------------------------------ the shop's umbrellas: oiled paper, the mark brushed on
def umbrella_material():
    m = bpy.data.materials.new('t_bangasa'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tc = N.new('ShaderNodeTexCoord'); geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    at2 = N.new('ShaderNodeMath'); at2.operation = 'ARCTAN2'; L.new(sep.outputs['Y'], at2.inputs[0]); L.new(sep.outputs['X'], at2.inputs[1])
    u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; L.new(at2.outputs[0], u.inputs[0]); u.inputs[1].default_value = 1 / (2 * math.pi); u.inputs[2].default_value = 0.5
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; cxy = N.new('ShaderNodeCombineXYZ'); L.new(sep.outputs['X'], cxy.inputs[0]); L.new(sep.outputs['Y'], cxy.inputs[1]); L.new(cxy.outputs[0], ln.inputs[0])
    v = N.new('ShaderNodeMath'); v.operation = 'DIVIDE'; L.new(ln.outputs['Value'], v.inputs[0]); v.inputs[1].default_value = 0.56
    vv = N.new('ShaderNodeMath'); vv.operation = 'SUBTRACT'; vv.inputs[0].default_value = 1.0; L.new(v.outputs[0], vv.inputs[1])
    uv = N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0], uv.inputs[0]); L.new(vv.outputs[0], uv.inputs[1])
    tx = N.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(SPEC['mark']); tx.extension = 'EXTEND'; L.new(uv.outputs[0], tx.inputs[0])
    tx.image.colorspace_settings.name = 'Non-Color'
    mk = N.new('ShaderNodeMix'); mk.data_type = 'RGBA'; L.new(tx.outputs['Color'], mk.inputs['Factor'])
    mk.inputs['A'].default_value = (*srgb((0.90, 0.80, 0.58)), 1); mk.inputs['B'].default_value = (*srgb((0.10, 0.09, 0.09)), 1)
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = Vector((-0.45, -0.55, 0.70)).normalized(); L.new(geo.outputs['Normal'], dot.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 0.9; mr.inputs['To Min'].default_value = 0.72; mr.inputs['To Max'].default_value = 1.03
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    sh = N.new('ShaderNodeMix'); sh.data_type = 'RGBA'; sh.blend_type = 'MULTIPLY'; sh.inputs['Factor'].default_value = 1; L.new(mk.outputs['Result'], sh.inputs['A']); L.new(mr.outputs['Result'], sh.inputs['B'])
    cam = N.new('ShaderNodeCameraData'); fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = 9; fd.inputs['From Max'].default_value = 95; fd.inputs['To Min'].default_value = 0; fd.inputs['To Max'].default_value = 0.88
    fd.interpolation_type = 'SMOOTHSTEP'; L.new(cam.outputs['View Distance'], fd.inputs['Value'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'; L.new(fd.outputs['Result'], fg.inputs['Factor']); L.new(sh.outputs['Result'], fg.inputs['A']); fg.inputs['B'].default_value = (*srgb((0.90, 0.885, 0.85)), 1)
    L.new(fg.outputs['Result'], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface'])
    return m
def plain(name, rgb, glow=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(rgb), 1); em.inputs['Strength'].default_value = 1.0
    if glow: em.label = 'glow'
    L.new(em.outputs[0], out.inputs['Surface']); return m
def flame_material(name, cols):
    """Fire: pale at the root, deep red at the torn, see-through tips; the tears climb with time. Never takes sun or shade."""
    m = plain(name, cols[0], True); N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = next(n for n in N if n.type == 'EMISSION')
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb(cols[0]), 1); cr.color_ramp.elements[1].color = (*srgb(cols[2]), 1); e = cr.color_ramp.elements.new(0.42); e.color = (*srgb(cols[1]), 1)
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.6, 1, 1.1); d = mp.inputs['Location'].driver_add('default_value', 2).driver; d.type = 'SCRIPTED'; d.expression = '-frame*0.075'; L.new(tc.outputs['Object'], mp.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.7; L.new(nz.outputs['Fac'], ad.inputs[0]); s2 = N.new('ShaderNodeMath'); s2.operation = 'SUBTRACT'; s2.inputs[1].default_value = 0.35; L.new(sp.outputs['Z'], s2.inputs[0]); L.new(s2.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], cr.inputs[0]); L.new(cr.outputs['Color'], em.inputs['Color'])
    al = N.new('ShaderNodeMapRange'); al.interpolation_type = 'SMOOTHSTEP'; al.inputs['From Min'].default_value = 0.88; al.inputs['From Max'].default_value = 0.62; L.new(ad.outputs[0], al.inputs['Value']); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(al.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
def smoke_material(name, rgb):
    """A soft billow: dark in the middle, gone at the edge."""
    m = plain(name, rgb); N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = next(n for n in N if n.type == 'EMISSION'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5; r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = 0.92; r.inputs['From Max'].default_value = 0.2; r.inputs['To Max'].default_value = 0.72
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Facing'], r.inputs['Value']); L.new(r.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
MATS = {}
def mats():
    if not MATS: MATS.update(paper=umbrella_material(), bamboo=plain('t_bamboo_rod', (0.55, 0.45, 0.30)), dark=plain('t_rod_dark', (0.22, 0.18, 0.16)),
                             flame=flame_material('flame_lamp', ((1.0, 0.80, 0.36), (0.99, 0.52, 0.15), (0.80, 0.20, 0.08))), flame2=flame_material('flame2_lamp', ((1.0, 0.97, 0.80), (1.0, 0.86, 0.48), (1.0, 0.62, 0.22))), char=plain('t_char', (0.12, 0.10, 0.10)))
    return MATS
def mesh_obj(name, verts, faces, mat, coll):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.pass_index = 1 + random.randrange(18000); return o
def rod(name, a, b, r, mat, coll, n=6):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y'); vs = []; fs = []
    for k in range(n):
        an = 2 * math.pi * k / n; p = q @ Vector((math.cos(an) * r, math.sin(an) * r, 0)); vs += [tuple(a + p), tuple(b + p)]
    for k in range(n): k2 = (k + 1) % n; fs.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
    return mesh_obj(name, vs, fs, mat, coll)
def umbrella(name, coll, open_=True):
    """Bangasa at the origin, handle end at z=0: open = shaft 0.95 m and a shallow paper cone (r 0.56 m) with ribs; closed = a furled bundle."""
    M = mats(); parts = []
    if open_:
        R, top, rim = 0.56, 0.98, 0.80; n = 48; vs = [(0, 0, top + 0.01)]; fs = []
        for ring, (rr, z) in enumerate([(R * 0.35, top - 0.04), (R * 0.7, top - 0.10), (R, rim)]):
            for k in range(n): a = 2 * math.pi * k / n; vs.append((math.cos(a) * rr, math.sin(a) * rr, z))
        for k in range(n):
            k2 = (k + 1) % n; fs.append((0, 1 + k, 1 + k2))
            for ring in range(2): b = 1 + ring * n; fs.append((b + k, b + n + k, b + n + k2, b + k2))
        cp = mesh_obj(name + '_paper', vs, fs, M['paper'], coll); parts.append(cp)
        me = cp.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        parts.append(rod(name + '_shaft', (0, 0, 0), (0, 0, top), 0.012, M['bamboo'], coll))
        parts.append(rod(name + '_runner', (0, 0, 0.56), (0, 0, 0.62), 0.03, M['dark'], coll))
        for k in range(0, 48, 3):   # struts under the canopy
            a = 2 * math.pi * k / 48; parts.append(rod(f'{name}_st{k}', (0, 0, 0.6), (math.cos(a) * R * 0.55, math.sin(a) * R * 0.55, top - 0.1), 0.004, M['bamboo'], coll, 4))
        parts.append(rod(name + '_cap', (0, 0, top), (0, 0, top + 0.06), 0.03, M['dark'], coll))
    else:
        vs = [(0, 0, 1.0)]; fs = []
        for ring, (rr, z) in enumerate([(0.045, 0.85), (0.06, 0.55), (0.03, 0.32)]):
            for k in range(12): a = 2 * math.pi * k / 12; vs.append((math.cos(a) * rr, math.sin(a) * rr, z))
        for k in range(12):
            k2 = (k + 1) % 12; fs.append((0, 1 + k, 1 + k2))
            for ring in range(2): b = 1 + ring * 12; fs.append((b + k, b + 12 + k, b + 12 + k2, b + k2))
        parts.append(mesh_obj(name + '_paper', vs, fs, M['paper'], coll)); parts.append(rod(name + '_shaft', (0, 0, 0), (0, 0, 1.05), 0.012, M['bamboo'], coll))
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    for p in parts: p.parent = root
    return root
def orient(o, up_tilt, toward):
    """Turn an umbrella so its canopy leans `up_tilt` radians toward `toward` (a horizontal direction) and a mark faces that way."""
    f = Vector((toward.x, toward.y, 0)); f = f.normalized() if f.length > 1e-6 else Vector((0, -1, 0))
    z = (Vector((0, 0, 1)) * math.cos(up_tilt) + f * math.sin(up_tilt)).normalized(); y = -(f - z * f.dot(z)).normalized(); x = y.cross(z)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
def fire(name, coll, x, y, z, w=4.0):
    """A burning shop front: tongues of flame (an orange body with a yellow core, flat ribbons that sway and flicker frame by
    frame), embers, charred posts and beams, and a dark smoke plume above."""
    M = mats(); objs = []; r = random.Random(5)
    if 'smoke' not in MATS: MATS['smoke'] = smoke_material('smoke_fire', (0.16, 0.15, 0.17)); MATS['ember'] = plain('t_ember_lamp', (1.0, 0.45, 0.15), True)
    def tongue(nm, fx, fy, h, wd, mat, lean):
        n = 7; vs = []; fs = []
        for i in range(n + 1):
            t = i / n; hw = wd * (1 - t) ** 0.8 * (0.6 + 0.8 * math.sin(math.pi * min(1, t * 1.6))) / 2
            vs += [(-hw, 0, t * h), (hw, 0, t * h)]
        for i in range(n): fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        o = mesh_obj(nm, vs, fs, mat, coll); o.location = (fx, fy, z); o.pass_index = 20003
        o['h'] = h; o['lean'] = lean; o['seed'] = r.random() * 6.28; return o
    for k in range(18):   # tongues facing every way, so they read from any camera
        fx, fy, h = x + r.uniform(-w / 2, w / 2), y + r.uniform(-1.2, 1.2), r.uniform(1.8, 5.0); rot = r.uniform(0, math.pi)
        o = tongue(f'{name}_f{k}', fx, fy, h, h * 0.42, M['flame'], r.uniform(-0.15, 0.15)); o.rotation_euler.z = rot; objs.append(o)
        o2 = tongue(f'{name}_c{k}', fx, fy, h * 0.6, h * 0.22, M['flame2'], o['lean']); o2.rotation_euler.z = rot; o2.location.y -= 0.02; objs.append(o2)
    for k in range(6):
        rod(f'{name}_post{k}', (x - w / 2 + k * w / 5, y + 0.8, z), (x - w / 2 + k * w / 5 + r.uniform(-.3, .3), y + 0.8, z + r.uniform(2.2, 3.8)), 0.1, M['char'], coll)
    rod(f'{name}_beam', (x - w / 2, y + 0.8, z + 3.0), (x + w / 2, y + 0.9, z + 2.4), 0.11, M['char'], coll)
    for k in range(10):   # smoke: dark lumps rising above the flames
        sx, sy = x + r.uniform(-w / 2, w / 2), y + r.uniform(0, 2)
        me = bpy.data.meshes.new(f'{name}_sm{k}'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0); bm.to_mesh(me); bm.free()
        me.materials.append(MATS['smoke']); o = bpy.data.objects.new(f'{name}_sm{k}', me); coll.objects.link(o); o.pass_index = 20004
        o.location = (sx, sy, z + 5.5 + k * 0.9); s = r.uniform(1.4, 2.6); o.scale = (s, s * 0.8, s * 0.7); o['rise'] = r.uniform(0.02, 0.05); objs.append(o)
    return objs

# ------------------------------------------------------------------ mood
mood = G.get('mood', 'day')
if mood == 'rain': seasons.rain()
if mood == 'night': seasons.night(1.0)
if mood == 'snow': seasons.snow(1.0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.render.use_freestyle = False; sc.cycles.transparent_max_bounces = 32; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9; sc.render.use_persistent_data = True
look.passes(sc)

# everything that can stand in the way of the cast and the camera
movable = []
for c in ('Crowds', 'Chars', 'Dressing', 'Street props', 'Trees', 'Cherry park'):
    col = bpy.data.collections.get(c)
    if col: movable += [o for o in col.all_objects if not o.hide_render]
import re
TREE = re.compile(r'^(pine|maple|sakura|leaf|ume|bamboo|keyaki|sugi|willow)')
for o in bpy.data.objects:
    if (o.instance_type == 'COLLECTION' and o.instance_collection and o.instance_collection.name.startswith('crowd_')) or (TREE.match(o.name) and o.type in ('EMPTY', 'MESH')):
        if not o.hide_render: movable.append(o)
movable = list({o.name: o for o in movable}.values())
def positions(f):
    sc.frame_set(f); return np.array([o.matrix_world.translation[:2] for o in movable]) if movable else np.zeros((0, 2))

def smooth(t): return t * t * (3 - 2 * t)
def cam_at(path, t):
    """Camera keys [[t, pos, look], ...]: smoothstep between keys."""
    if t <= path[0][0]: return Vector(path[0][1]), Vector(path[0][2])
    for (ta, pa, la), (tb, pb, lb) in zip(path, path[1:]):
        if t <= tb:
            u = smooth((t - ta) / max(1e-6, tb - ta)); return Vector(pa).lerp(Vector(pb), u), Vector(la).lerp(Vector(lb), u)
    return Vector(path[-1][1]), Vector(path[-1][2])

collS = bpy.data.collections.new('Shot'); sc.collection.children.link(collS)
cd = bpy.data.cameras.new('film'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = SENSOR_H; cd.clip_start = 0.1; cd.clip_end = 8000
CAM = bpy.data.objects.new('film', cd); sc.collection.objects.link(CAM); sc.camera = CAM
if 'cam' in bpy.data.objects: bpy.data.objects['cam'].animation_data_clear()
TOWNCAM = bpy.data.objects.get('cam')   # the crowd's sprites turn to 'cam': keep it on the film camera
os.makedirs(OUT, exist_ok=True)
TIMES = []
def push_fog(a, b):
    """Aerials see hundreds of metres: push every material's distance fade back (once per material)."""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for nd in m.node_tree.nodes:
            if nd.type == 'MAP_RANGE' and nd.inputs['Value'].is_linked and nd.inputs['Value'].links[0].from_node.type == 'CAMERA' and not nd.get('pushed'):
                nd.inputs['From Min'].default_value += a; nd.inputs['From Max'].default_value += b; nd['pushed'] = 1
STEP = int(G.get('step', STEP))
# ground height anywhere in town: the terrain, then whatever floor (road, bridge deck, shop floor) lies just above it
from mathutils.bvhtree import BVHTree
_TER = bpy.data.objects.get('terrain'); _TBVH = BVHTree.FromObject(_TER, bpy.context.evaluated_depsgraph_get()) if _TER else None
def ground(x, y):
    tz = 0.0
    if _TBVH:
        M = _TER.matrix_world; Mi = M.inverted(); o = Mi @ Vector((x, y, 2000)); d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit = _TBVH.ray_cast(o, d)
        if hit[0] is not None: tz = (M @ hit[0]).z
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, *_ = sc.ray_cast(dg, Vector((x, y, tz + 1.2)), Vector((0, 0, -1)), distance=2.0)
    return loc.z if ok else tz
def resolve(S):
    """Shots made by kit.py give 2D spots: put the cast on the ground there, and cameras relative to the ground at the anchor."""
    for c in S.get('cast', []):
        if len(c['at']) == 2: c['at'] = [*c['at'], ground(*c['at'])]
    for p in S.get('props', []):
        if len(p['at']) == 2: p['at'] = [*p['at'], ground(*p['at'])]
    if S.get('cam_rel') and not S.get('_resolved'):
        gz = ground(*S['anchor']); S['cam'] = [[t, [a[0], a[1], a[2] + gz], [b[0], b[1], b[2] + gz]] for t, a, b in S['cam']]; S['_resolved'] = 1
        S['cam'] = [[t, unblock(a, b), b] for t, a, b in S['cam']]
MOVN = {o.name for o in movable}
def unblock(cam, look):
    """A camera placed relative to a spot can end up inside a house or with a post or wall filling half the frame:
    look from the spot back to the camera and to points round it (the edges of the view), and bring the camera in
    front of the nearest solid thing (people, trees and props are skipped: they get hidden)."""
    dg = bpy.context.evaluated_depsgraph_get(); c, l = Vector(cam), Vector(look); o = Vector((l.x, l.y, c.z))
    v = c - o; D = v.length
    if D < 0.5: return cam
    d = v.normalized(); r = Vector((-d.y, d.x, 0)).normalized() if abs(d.z) < 0.99 else Vector((1, 0, 0))
    best = D
    for off in (Vector((0, 0, 0)), r * 0.6, -r * 0.6, Vector((0, 0, 0.5)), Vector((0, 0, -0.4))):
        t = c + off; dv = t - o; L = dv.length; dv.normalize(); start = o
        for _ in range(8):
            ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, start, dv, distance=max(0.01, L - (start - o).length))
            if not ok: break
            nm = ob.name if ob else ''
            if nm in MOVN or 'crowd' in nm or (ob and ob.parent and ob.parent.name in MOVN):
                start = loc + dv * 0.05; continue
            best = min(best, (loc - o).length * (D / L) - 0.5); break
    if best >= D - 0.01: return cam
    if best < D * 0.35: return cam      # a wall right at the spot: leave it (better than a camera inside the cast)
    print(f'  camera moved in front of a wall: {D:.1f} -> {best:.1f} m'); n = o + d * best
    return [n.x, n.y, n.z]
for S in SPEC['shots']:
    if S['group'] != group or (only and S['id'] not in only): continue
    ts = time.time(); random.seed(S['id'])
    resolve(S)
    for o in list(collS.objects): bpy.data.objects.remove(o)
    nf = max(1, round((S['end'] - S['start']) * FPS)); F0 = S.get('frame0', 10)   # town frame of the shot's first frame
    cd.lens = S.get('lens', 24)
    # cast members: an empty instancing the pose card, turned to the camera, facing the way asked
    people = []
    for c in S.get('cast', []):
        col, iu = card(c['who'], c['pose'])
        iu.frame_start = 1 - (F0 + c.get('phase', random.randrange(24)))
        e = bpy.data.objects.new(f"cast_{c['who']}", None); e.instance_type = 'COLLECTION'; e.instance_collection = col; collS.objects.link(e)
        h = c.get('h', 1.62); e.scale = (h, h, h)
        k = e.constraints.new('LOCKED_TRACK'); k.target = CAM; k.track_axis = 'TRACK_NEGATIVE_Y'; k.lock_axis = 'LOCK_Z'
        for o in col.objects: o.visible_shadow = h <= 2.6 and not o.name.endswith('_sh')      # painted hills and churches throw no shadow on the cast
        a = Vector((*c['at'][:2], c['at'][2] if len(c['at']) > 2 else 0.0)); b = Vector((*c['to'][:2], a.z)) if 'to' in c else a
        hold = None
        if c.get('hold'):
            hold = umbrella(f"brolly_{c['who']}", collS, c['hold'] == 'open')
        people.append(dict(c=c, e=e, a=a, b=b, h=h, hold=hold, hands=HANDS.get(c['who'], {}).get(c['pose'])))
    for p in S.get('props', []):
        x, y, z = (*p['at'][:2], p['at'][2] if len(p['at']) > 2 else 0.0)
        if p['kind'] == 'fire': p['_objs'] = fire('fire', collS, x, y, z, p.get('w', 4.0)); continue
        o = umbrella(f"prop{random.randrange(10**6)}", collS, p['kind'] == 'umbrella_open'); o.location = (x, y, z); s = p.get('s', 1.0); o.scale = (s, s, s)
        fv = Vector((*p['face'], 0)) if 'face' in p else (Vector(cam_at(S['cam'], 0.5)[0]) - Vector((x, y, z)))
        orient(o, math.radians(p.get('tilt', 0)), fv)
    # clear the townspeople and trees that would stand in the cast's spots or right in front of the lens
    clear = S.get('clear', 1.0); hide = []
    P0 = positions(F0); P1 = positions(F0 + nf)
    cams = [np.array(cam_at(S['cam'], t / 4)[0][:2]) for t in range(5)]
    def segdist(P, a, b):
        ab = b - a; L2 = max(1e-9, ab @ ab); t = np.clip(((P - a) @ ab) / L2, 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
    if len(movable):
        bad = np.zeros(len(movable), bool)
        for q in people:
            a2, b2 = np.array(q['a'][:2]), np.array(q['b'][:2])
            for P in (P0, P1, (P0 + P1) / 2): bad |= segdist(P, a2, b2) < clear
            for cp in cams[1:4]:   # line of sight from the camera to the person
                for P in (P0, P1): bad |= segdist(P, cp, (a2 + b2) / 2) < 0.55
        for cp in cams:
            for P in (P0, P1): bad |= np.linalg.norm(P - cp, axis=1) < S.get('cam_clear', 1.6)
        for x, y, r in S.get('keep_clear', []):
            for P in (P0, P1): bad |= np.linalg.norm(P - np.array([x, y]), axis=1) < r
        hide = [movable[i] for i in np.nonzero(bad)[0] if not movable[i].hide_render]
        for o in hide: o.hide_render = True
    if 'fog' in G: push_fog(*G['fog'])
    d = os.path.join(OUT, str(S['id'])); os.makedirs(d, exist_ok=True)
    look.light(sc, mood); spot = S.get('anchor') or (S['cast'][0]['at'] if S.get('cast') else cam_at(S['cam'], 0.5)[1])     # new materials of this shot get their light; is it filmed under a roof?
    bpy.context.view_layer.update(); indoor = look.indoors(sc, spot[:2], ground(*spot[:2]))
    frames = sorted(set(range(1, nf + 1, STEP)) | {nf}) if '--preview' not in argv else sorted({1, nf // 2 + 1, nf})
    for f in frames:
        t = (f - 1) / max(1, nf - 1); sc.frame_set(F0 + f - 1)
        pos, look = cam_at(S['cam'], t); CAM.location = pos; CAM.rotation_euler = (look - pos).to_track_quat('-Z', 'Y').to_euler()
        if 'lens_to' in S: cd.lens = S.get('lens', 24) + (S['lens_to'] - S.get('lens', 24)) * smooth(t)
        if TOWNCAM: TOWNCAM.matrix_world = CAM.matrix_world.copy()
        for q in people:
            c = q['c']; wt = smooth(t) if c.get('ease') else t
            q['e'].location = q['a'].lerp(q['b'], wt)
            fc = c.get('face', 'cam')
            if fc == 'cam': fv = pos - q['e'].location
            elif isinstance(fc, str): other = next((r for r in people if r['c']['who'] == fc), None); fv = (other['e'].location - q['e'].location) if other else (pos - q['e'].location)
            else: fv = Vector((fc[0], fc[1], 0))
            if (q['b'] - q['a']).length > 0.05 and 'face' not in c: fv = q['b'] - q['a']
            fv.z = 0; fv.normalize()
            # a card faces the camera, so a person looking at (or away from) the camera sits on the mirror line: tiny camera moves
            # flip the drawing left/right every frame. Lean such a face toward one screen side, fixed for the whole shot.
            R = (CAM.matrix_world.to_3x3() @ Vector((1, 0, 0))); R.z = 0; R.normalize(); dr = fv.dot(R)
            if 'side' not in q: q['side'] = c.get('side', 1 if dr >= 0.35 else -1 if dr <= -0.35 else 1)
            if abs(dr) < 0.35: fv = (fv - R * dr + R * q['side'] * 0.6); fv.z = 0; fv.normalize()
            q['e']['face'] = (fv.x, fv.y, 0.0); q['fv'] = fv
        bpy.context.view_layer.update()
        for q in people:   # held umbrellas go to the drawn hand, mirrored with the drawing
            if not q['hold'] or not q['hands']: continue
            k = (F0 + f - 1 + q['c'].get('phase', 0)) % 24; hx, hy = q['hands'][k] or q['hands'][0]
            M = q['e'].matrix_world; X = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); flip = -1 if X.dot(q['fv']) < 0 else 1
            lx = (hx - 500) / 1500 * H1 * flip; lz = ((1500 - hy) / 1500 * H1 - ZF)
            hand = q['e'].location + X * lx * q['h'] + Vector((0, 0, lz * q['h']))
            q['hold'].location = hand - Vector((0, 0, 0.08)); s = q['c'].get('s', 1.0); q['hold'].scale = (s, s, s)
            orient(q['hold'], math.radians(q['c'].get('tilt', 10)), (pos - hand) if q['c'].get('mark_cam', True) else q['fv'])
        for p in S.get('props', []):   # flames sway and flicker, smoke rises
            for o in p.get('_objs', []):
                if 'rise' in o: o.location.z += o['rise']; continue
                ph = o['seed'] + f * 0.55; rr = random.Random(f * 977 + int(o['seed'] * 1000))
                o.scale = (1 + 0.18 * math.sin(ph * 1.3), 1, 0.8 + 0.25 * math.sin(ph) + rr.uniform(0, 0.15))
                o.rotation_euler.x = o['lean'] + 0.12 * math.sin(ph * 0.8); o.rotation_euler.y = 0.1 * math.sin(ph * 1.1)
        if f == frames[0]: g = CAM.matrix_world.to_3x3() @ Vector((0, 0, -1)); way = int((math.atan2(g.y, g.x) / math.tau % 1) * 8)   # the sky over this direction
        ex = os.path.join(d, f'{f:04d}.exr'); sc.render.filepath = ex; tr = time.time(); bpy.ops.render.render(write_still=True); tr = time.time() - tr; ti = time.time()
        paint.paint(ex, os.path.join(d, f'{f:04d}.jpg'), F0 + f, mood=mood, zscale=S.get('zscale', 1.0), sky=S.get('sky'), mist=S.get('mist', 0.2), indoor=indoor, way=way)
        os.remove(ex); TIMES.append((round(tr, 1), round(time.time() - ti, 1)))
    for o in hide: o.hide_render = False
    print(f"shot {S['id']}: {len(frames)} frames in {round(time.time() - ts)} s, hid {len(hide)}; render/ink s: {TIMES[-3:]}", flush=True)
