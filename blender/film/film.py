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
# walkers keep walking past the end of the town's 12 seconds
from bpy_extras import anim_utils
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action and o.instance_type == 'COLLECTION':
        if hasattr(ad.action, 'fcurves'): fcs = ad.action.fcurves
        else: cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot); fcs = cb.fcurves if cb else []      # Blender 5
        for fc in fcs: fc.extrapolation = 'LINEAR'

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
    clip = (HANDS.get(who, {}).get(pose) or {}) if isinstance(HANDS.get(who, {}).get(pose), dict) else None
    d = os.path.join(CAST_DIR, who); fn = f'{d}/{pose}_0001.png'
    l = t = 1.0; r = b = 0.0
    if clip:      # one drawing per film frame
        run = f'{d}/{pose}_24'; os.makedirs(run, exist_ok=True)
        for k in range(clip['n']):
            q = f'{run}/{k + 1:04d}.webp'
            if not os.path.exists(q): os.symlink(os.path.abspath(f'{d}/{pose}_{k + 1:04d}.webp'), q)
        fn = f'{run}/0001.webp'
    for k in (range(1, 25, 3) if not clip else range(1, clip['n'] + 1)):
        im = Image.open(f'{d}/{pose}_{k:04d}.' + ('webp' if clip else 'png')); bb = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if bb: w, h = im.size; l, t, r, b = min(l, bb[0] / w), min(t, bb[1] / h), max(r, bb[2] / w), max(b, bb[3] / h)
    hw = min(0.5, max(0.5 - l, r - 0.5) + 0.01); t = max(0, t - 0.01); u0, u1 = 0.5 - hw, 0.5 + hw; Wd = H1 * w / h
    img = bpy.data.images.load(fn); img.source = 'SEQUENCE'
    name = f'noline_cast_{who}_{pose}'; me = bpy.data.meshes.new(name)
    me.from_pydata([((u0 - 0.5) * Wd, 0, (1 - b) * H1 - ZF), ((u1 - 0.5) * Wd, 0, (1 - b) * H1 - ZF), ((u1 - 0.5) * Wd, 0, (1 - t) * H1 - ZF), ((u0 - 0.5) * Wd, 0, (1 - t) * H1 - ZF)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uvd = me.uv_layers[0].data
    for i, (u, w) in enumerate([(u0, 1 - b), (u1, 1 - b), (u1, 1 - t), (u0, 1 - t)]): uvd[i].uv = (u, w)
    mat, iu = card_material(name, img); me.materials.append(mat)
    if clip: iu.frame_duration = clip['n']; iu.use_cyclic = False
    col = bpy.data.collections.new(f'cast_{who}_{pose}'); ob = bpy.data.objects.new(name, me); ob.pass_index = 32000; col.objects.link(ob)
    if SHADOW and not clip: so = bpy.data.objects.new(name + '_sh', SHADOW); so.location = (0, 0, 0.012); so.pass_index = 20002; col.objects.link(so)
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
    mk.inputs['A'].default_value = (*srgb((0.98, 0.81, 0.47)), 1); mk.inputs['B'].default_value = (*srgb((0.10, 0.09, 0.09)), 1)
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = Vector((-0.45, -0.55, 0.70)).normalized(); L.new(geo.outputs['Normal'], dot.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.3; mr.inputs['From Max'].default_value = 0.9; mr.inputs['To Min'].default_value = 0.90; mr.inputs['To Max'].default_value = 1.03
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
    """Fire: white-gold in the heart of each tongue, orange toward its edge, deep red at the torn tips. Never takes sun or shade."""
    m = plain(name, cols[0], True); N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = next(n for n in N if n.type == 'EMISSION')
    def math_(op, a, b, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.6, 2.6, 0.9); d = mp.inputs['Location'].driver_add('default_value', 2).driver; d.type = 'SCRIPTED'; d.expression = '-frame*0.075'; L.new(tc.outputs['Object'], mp.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], nz.inputs['Vector'])
    heat = math_('MULTIPLY_ADD', math_('POWER', lw.outputs['Facing'], 0.6), 0.55, math_('MULTIPLY_ADD', sp.outputs['Z'], 0.85, math_('MULTIPLY_ADD', nz.outputs['Fac'], 0.7, -0.42)))
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[1].position = 0.12, 0.98; e[0].color = (*srgb(cols[0]), 1); e[1].color = (*srgb(cols[3]), 1)
    for at, c in ((0.36, cols[1]), (0.64, cols[2])): q = e.new(at); q.color = (*srgb(c), 1)
    L.new(heat, cr.inputs[0]); L.new(cr.outputs['Color'], em.inputs['Color'])
    al = N.new('ShaderNodeMapRange'); al.interpolation_type = 'SMOOTHSTEP'; al.inputs['From Min'].default_value = 1.04; al.inputs['From Max'].default_value = 0.93; L.new(math_('MULTIPLY_ADD', sp.outputs['Z'], 0.75, math_('MULTIPLY', nz.outputs['Fac'], 0.75)), al.inputs['Value'])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(al.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
def smoke_material(name, rgb):
    """A soft billow: dark in the middle, gone at the edge."""
    m = plain(name, rgb); N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = next(n for n in N if n.type == 'EMISSION'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1]); p3 = N.new('ShaderNodeMath'); p3.operation = 'POWER'; p3.inputs[1].default_value = 2.6; L.new(inv.outputs[0], p3.inputs[0]); r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 0.8; L.new(p3.outputs[0], r.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m
MATS = {}
def mats():
    if not MATS: MATS.update(paper=umbrella_material(), bamboo=plain('t_bamboo_rod', (0.55, 0.45, 0.30)), dark=plain('t_rod_dark', (0.22, 0.18, 0.16)),
                             flame=flame_material('flame_lamp', ((1.0, 0.95, 0.72), (1.0, 0.80, 0.34), (0.98, 0.50, 0.13), (0.78, 0.17, 0.07))), rib=plain('t_rib', (0.66, 0.54, 0.34)), cap=plain('t_cap', (0.13, 0.11, 0.12)), tie=plain('t_tie', (0.72, 0.20, 0.16)), char=plain('t_char', (0.12, 0.10, 0.10)))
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
    M = mats(); parts = []; P = lambda a, r, z: (math.cos(a) * r, math.sin(a) * r, z)
    def sheet(nm, rows, mat):   # rings of points joined into a skin
        n = len(rows[0]); o = mesh_obj(nm, [q for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)], mat, coll)
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); parts.append(o); return o
    turned = lambda nm, prof, mat, n=20: sheet(nm, [[P(math.tau * i / n, r, z) for i in range(n)] for r, z in prof], mat)
    line = lambda nm, a, b, r, mat, n=5: parts.append(rod('noline_' + nm, a, b, r, mat, coll, n))
    if open_:   # forty split-bamboo ribs with the paper sagging a little between them
        R, ribs, S = 0.56, 40, 4; q = ribs * S; top = lambda t: 0.985 - 0.185 * t ** 1.35; sag = (0, .72, 1, .72)
        sheet(name + '_paper', [[P(math.tau * i / q, R * t * (1 - .016 * t * sag[i % S]), top(t) - .012 * t * sag[i % S]) for i in range(q)] for t in (.05, .2, .35, .5, .65, .8, .92, 1)], M['paper'])
        for k in range(ribs):
            a = math.tau * k / ribs; line(f'{name}_rb{k}', P(a, R * .06, top(.06) - .006), P(a, R * .55, top(.55) - .004), .0032, M['rib']); line(f'{name}_rc{k}', P(a, R * .55, top(.55) - .004), P(a, R * 1.012, top(1) - .002), .0032, M['rib'])
            line(f'{name}_st{k}', P(a, .02, .60), P(a, R * .55, top(.55) - .012), .0026, M['rib'], 4)
        parts.append(rod(name + '_shaft', (0, 0, 0), (0, 0, .985), 0.012, M['bamboo'], coll, 10)); turned(name + '_hub', [(.010, .575), (.027, .58), (.028, .615), (.010, .62)], M['bamboo'])
        turned(name + '_cap', [(.040, .972), (.050, .970), (.052, .985), (.034, 1.010), (.012, 1.020), (.001, 1.035)], M['cap'])
    else:       # furled: deep folds between the ribs, a tie round the waist, a black cap
        S = 6; q = 22 * S; pr = [(.014, .185), (.033, .20), (.047, .30), (.049, .50), (.041, .59), (.046, .68), (.041, .86), (.029, .985), (.013, 1.0)]
        sheet(name + '_paper', [[P(math.tau * i / q + .10 * math.sin(z * 5), r * (1 - .22 * abs((i % S) / S * 2 - 1) ** 1.5), z) for i in range(q)] for r, z in pr], M['paper'])
        for k in range(22): a = math.tau * (k + .5) / 22; line(f'{name}_rb{k}', P(a, .035, .24), P(a, .030, .165), .0032, M['rib'])
        turned(name + '_tie', [(.043, .578), (.0465, .584), (.0465, .600), (.043, .606)], M['tie']); turned(name + '_cap', [(.027, .980), (.035, .985), (.034, 1.006), (.018, 1.030), (.009, 1.050), (.001, 1.053)], M['cap']); parts.append(rod(name + '_shaft', (0, 0, 0), (0, 0, .25), 0.012, M['bamboo'], coll, 10))
    for k in range(3): turned(f'{name}_grip{k}', [(.0125, .05 + k * .028), (.0150, .056 + k * .028), (.0150, .070 + k * .028), (.0125, .076 + k * .028)], M['cap'], 12)
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    for p in parts: p.parent = root
    return root
def orient(o, up_tilt, toward):
    """Turn an umbrella so its canopy leans `up_tilt` radians toward `toward` (a horizontal direction) and a mark faces that way."""
    f = Vector((toward.x, toward.y, 0)); f = f.normalized() if f.length > 1e-6 else Vector((0, -1, 0))
    z = (Vector((0, 0, 1)) * math.cos(up_tilt) + f * math.sin(up_tilt)).normalized(); y = -(f - z * f.dot(z)).normalized(); x = y.cross(z)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
SHAPES = {}   # a flame's shapes, one after the other
def fire(name, coll, x, y, z, w=4.0, away=(0, 1)):
    """A burning shop front: tongues of flame (white-gold hearts, orange edges, red torn tips; they curl and flicker frame by frame), embers, charred posts and beams, and a dark smoke plume above.
    `away` points from the camera to the fire: the fire spreads across the picture and its posts stand at the back."""
    M = mats(); objs = []; r = random.Random(5); ax, ay = away; at = lambda u, d: (x + u * ay + d * ax, y - u * ax + d * ay)   # u across, d deep
    if 'smoke' not in MATS: MATS['smoke'] = smoke_material('smoke_fire', (0.16, 0.15, 0.17)); MATS['ember'] = plain('t_ember_lamp', (1.0, 0.45, 0.15), True)
    def tongue(nm, fx, fy, h, wd):
        """One flame as a solid, so it reads as a flame from every side: a fluted teardrop whose tip curls; eight shapes that follow each other."""
        n, S, ph0 = 18, 20, r.random() * math.tau; shapes = []; flute = [r.uniform(.10, .22), r.uniform(.05, .12)]; ph1 = r.random() * math.tau
        for q in range(8):
            ph = ph0 + math.tau * q / 8; vs = [(0, 0, 0)]
            for i in range(1, n):
                t = i / n; rad = wd / 2 * min(1, (t / .16) ** .5) * (1 - t) ** 1.55 * 1.3 * (1 + .20 * math.sin(11 * t - ph)); bx = h * .13 * t ** 1.3 * math.sin(6.0 * t - ph + ph1); by = h * .10 * t ** 1.3 * math.cos(5.2 * t - ph)
                vs += [(bx + math.cos(a) * rad * (1 + flute[0] * math.sin(3 * a + 5 * t - ph) + flute[1] * math.sin(5 * a - 4 * t)), by + math.sin(a) * rad * (1 + flute[0] * math.sin(3 * a + 5 * t - ph)), t * h) for a in [math.tau * j / S for j in range(S)]]
            vs.append((h * .13 * math.sin(6.0 - ph + ph1), h * .10 * math.cos(5.2 - ph), h)); m_ = len(vs) - 1
            fs = [(0, 1 + (j + 1) % S, 1 + j) for j in range(S)] + [(1 + i * S + j, 1 + i * S + (j + 1) % S, 1 + (i + 1) * S + (j + 1) % S, 1 + (i + 1) * S + j) for i in range(n - 2) for j in range(S)] + [(m_ - S + j, m_ - S + (j + 1) % S, m_) for j in range(S)]
            me = bpy.data.meshes.new(f'{nm}_{q}'); me.from_pydata(vs, [], fs); me.materials.append(M['flame']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); shapes.append(me)
        o = bpy.data.objects.new('noline_' + nm, shapes[0]); coll.objects.link(o); o.location = (fx, fy, z - .05); o.pass_index = 20003; o['lean'] = r.uniform(-.06, .06); o['seed'] = r.random() * 6.28; SHAPES[o.name] = shapes; return o
    for k in range(46):   # tall in the middle, low at the ends
        u = r.uniform(-1, 1); h = r.uniform(.8, 1.7) + 3.4 * (1 - abs(u) ** 1.6) * r.uniform(.35, 1); h *= min(1, .45 + w / 7); objs.append(tongue(f'{name}_f{k}', *at(u * w / 2, r.uniform(-0.8, 1.2)), h, h * r.uniform(.20, .34)))
    for k in range(6):
        rod(f'{name}_post{k}', (*at(k * w / 5 - w / 2, 0.8), z), (*at(k * w / 5 - w / 2 + r.uniform(-.3, .3), 0.8), z + r.uniform(2.2, 3.8)), 0.1, M['char'], coll)
    rod(f'{name}_beam', (*at(-w / 2, 0.8), z + 3.0), (*at(w / 2, 0.9), z + 2.4), 0.11, M['char'], coll)
    for k in range(10):   # smoke: dark lumps rising above the flames
        sx, sy = at(r.uniform(-w / 2, w / 2), r.uniform(0, 2))
        me = bpy.data.meshes.new(f'{name}_sm{k}'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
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
CHARS = {o.name for c in bpy.data.collections if c.name.startswith('Chars') for o in c.all_objects}      # (the people of the single sets: the street, the camp, the village)
CROWD = np.array([o.name in CHARS or bool(o.instance_collection and o.instance_collection.name.startswith('crowd_')) or 'crowd' in o.name for o in movable], bool)
import sets; sets.NIGHT = mood == 'night'; API = sets.Api(sys.modules[__name__], os.path.join(os.path.dirname(os.path.dirname(HERE)), SPEC['sets_py']) if SPEC.get('sets_py') else None)
PETALS = [o for o in bpy.data.objects if o.name.startswith('petal')]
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
    top = 3.0 if tz < -0.5 else tz + 1.2      # over a river or moat: there may be a bridge above
    ok, loc, *_ = sc.ray_cast(dg, Vector((x, y, top)), Vector((0, 0, -1)), distance=top - tz + 0.8)
    return loc.z if ok else tz
WATER = re.compile(r'water|^(t_)?(valley)?(river|sea|moat|pond|paddy|pool|stream)(\.\d+)?$')
def floor(x, y, z, deep=4.0, dry=False):
    """The first solid thing under (x, y, z), townspeople and trees not counted: its height, or None (also over water when `dry`)."""
    dg = bpy.context.evaluated_depsgraph_get(); o = Vector((x, y, z)); end = z - deep
    for _ in range(6):
        ok, loc, _n, i, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=max(0.01, o.z - end))
        if not ok: return None
        if passes(ob) and ('crowd' in ob.name or not ob.name.startswith('noline')): o = loc - Vector((0, 0, 0.02)); continue      # (flat things without an outline, such as roads, do carry people)
        if dry and ob.type == 'MESH' and ob.material_slots:
            m = ob.material_slots[min(ob.data.polygons[i].material_index, len(ob.material_slots) - 1)].material
            if m and WATER.search(m.name): return None
        return loc.z
def shore(S, gz):
    """The spot of a view can lie on a rice field, the sea or inside a house. Then the whole shot (camera, cast, props)
    moves to the nearest dry, level place where the camera sees two people standing side by side. Returns the new floor."""
    cam = Vector(S['cam'][0][1]); A = S['anchor']; v = Vector((A[0] - cam.x, A[1] - cam.y, 0)).normalized(); r = Vector((v.y, -v.x, 0)); h = cam.z
    def level(dx, dy):
        zs = [floor(A[0] + dx + r.x * q, A[1] + dy + r.y * q, gz + 1.6, 6.5, True) for q in (-0.55, 0, 0.55)]
        if None in zs or max(zs) - min(zs) > 0.25: return None
        z = zs[1]; c = (cam.x + dx, cam.y + dy, z + h)
        ok = [all(sees(c, (A[0] + dx + r.x * q, A[1] + dy + r.y * q, z + k)) for k in (0.7, 1.4)) for q in (-0.55, 0.55)]
        return z if all(ok) else None
    z = floor(*A, gz + 1.6, 3.2, True)
    if z is not None and any(level(r.x * q + v.x * k, r.y * q + v.y * k) is not None for q in (0, -0.5, 0.5) for k in (0, 0.6)): return gz
    for R in np.arange(1.0, 14.1, 1.0):
        for k in sorted(range(20), key=lambda k: min(k, 20 - k)):   # toward the camera's own view first
            d = v * math.cos(k * math.tau / 20) * R + r * math.sin(k * math.tau / 20) * R; z = level(d.x, d.y)
            if z is None: continue
            print(f"  shot {S['id']}: no dry, open ground at the spot, moved {R:.0f} m"); mv = lambda p: [p[0] + d.x, p[1] + d.y, *p[2:]]
            S['anchor'] = mv(A); S['cam'] = [[t, mv(a), mv(b)] for t, a, b in S['cam']]
            for c in S.get('cast', []) + S.get('props', []):
                if len(c['at']) == 2: c['at'] = mv(c['at']); c.update({'to': mv(c['to'])} if 'to' in c else {})
            S['keep_clear'] = [mv(q) for q in S.get('keep_clear', [])]
            return z
    print(f"  WARNING shot {S['id']}: no dry, open ground near the spot"); return gz
def passes(ob): return bool(ob) and (ob.name in MOVN or 'crowd' in ob.name or ob.name.startswith(('petal', 'noline')) or (ob.parent and ob.parent.name in MOVN))
def sees(a, b):
    """Nothing solid stands between a and b."""
    dg = bpy.context.evaluated_depsgraph_get(); o = Vector(a); b = Vector(b); d = (b - o).normalized()
    for _ in range(8):
        L = (b - o).length
        if L < 0.02: return True
        ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, d, distance=L)
        if not ok: return True
        if not passes(ob): return False
        o = loc + d * 0.03
    return True
def stand(S, gz):
    """Put the cast on their feet: on the floor of the spot (not on a table or a stool, not sunk in a slope) and in plain
    sight of the camera (not behind a lantern, a post or a wall). Whoever stands badly takes the nearest good place."""
    cam = S['cam'][0][1]; A = S['anchor']; v = Vector((A[0] - cam[0], A[1] - cam[1], 0)); v = v.normalized() if v.length > 1e-6 else Vector((0, 1, 0)); r = Vector((v.y, -v.x, 0)); done = []
    def good(x, y, h, who):
        z = floor(x, y, gz + 1.1, 2.6, True)
        if z is None or abs(z - gz) > 0.30 or any(math.hypot(x - a, y - b) < who for a, b in done): return None
        body = [Vector((x, y, z + h * k)) + r * q for k, q in ((0.35, 0), (0.62, -0.2), (0.62, 0.2), (0.88, 0))]
        return z if all(sees(cam, b) for b in body) else None
    for c in S.get('cast', []):
        if len(c['at']) != 2: done.append(tuple(c['at'][:2])); continue
        x, y = c['at']; h = c.get('h', 1.62)
        if h > 2.6 or h < 0.8: c['at'] = [x, y, ground(x, y) if floor(x, y, gz + 1.1, 2.6) is None else floor(x, y, gz + 1.1, 2.6)]; continue      # painted hills, walls, things on the ground
        near = min([math.hypot(x - a, y - b) for a, b in done] or [9]) ; gap = min(0.75, near * 0.95); best = None
        for R in (0, 0.25, 0.5, 0.75, 1.0, 1.3, 1.6):
            for k in range(1 if R == 0 else 12):
                d = r * math.cos(k * math.tau / 12) * R + v * math.sin(k * math.tau / 12) * R; z = good(x + d.x, y + d.y, h, gap)
                if z is not None: best = (x + d.x, y + d.y, z); break
            if best: break
        if best and R: print(f"  {c['who']} moved {R} m to stand clear")
        if not best: z = floor(x, y, gz + 1.1, 2.6); best = (x, y, gz if z is None or abs(z - gz) > 0.6 else z); print(f"  WARNING shot {S['id']}: no clear place for {c['who']}")
        if 'to' in c: c['to'] = [c['to'][0] + best[0] - x, c['to'][1] + best[1] - y, *c['to'][2:]]
        c['at'] = list(best); done.append(best[:2])
def resolve(S):
    """Shots made by kit.py give 2D spots: put the cast on the ground there, and cameras relative to the ground at the anchor."""
    if S.get('cam_rel') and not S.get('_resolved'):
        z = floor(*S['anchor'], S['eye'] + 0.3, 4.3) if 'eye' in S else None; gz = ground(*S['anchor']) if z is None else z      # the view's own camera height tells which floor is meant
        if S.get('cast') and not S.get('free'): gz = shore(S, gz)
        S['cam'] = [[t, [a[0], a[1], a[2] + gz], [b[0], b[1], b[2] + gz]] for t, a, b in S['cam']]; S['_resolved'] = 1; S['gz'] = gz
        if 'camf' in S: S['camf'] = [[[*a[:2], a[2] + gz], [*b[:2], b[2] + gz], l] for a, b, l in S['camf']]
        if S.get('free'):      # the shot has its own camera and marks: everybody stands on the ground there (plus "up")
            for c in S.get('cast', []):
                z = floor(*c['at'], gz + 1.1, 2.6); z = gz if z is None or abs(z - gz) > 0.35 else z; 
                if 'track' in c:      # he walks over real ground: its height under each step, evened out
                    T = c['track']; k_ = max(1, len(T) // 8); zs = []; last = z
                    for q in T[::k_] + [T[-1]]:
                        v = floor(q[0], q[1], last + 1.1, 2.6); last = last if v is None or abs(v - last) > 0.35 else v; zs.append(last)
                    if abs(c.get('up', 0)) > .01 or S.get('flat'): zs = [gz] * len(zs)
                    c['zs'] = [float(np.interp(i, [min(j * k_, len(T) - 1) for j in range(len(zs))], zs)) for i in range(len(T))]; c['at'] = [*c['at'], c['zs'][0] + c.get('up', 0)]; continue
                c['at'] = [*c['at'], (gz if 'up' in c else z) + c.get('up', 0)]
        else: S['cam'] = [[t, unblock(a, b), b] for t, a, b in S['cam']]; stand(S, gz)
        for q in S.get('sets', []): q['at'] = [*q['at'], gz]
    for c in S.get('cast', []):
        if len(c['at']) == 2: c['at'] = [*c['at'], ground(*c['at'])]
    for p in S.get('props', []):
        if len(p['at']) == 2: p['at'] = [*p['at'], ground(*p['at'])]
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
    for off in (Vector((0, 0, 0)), r * 0.15, -r * 0.15, r * 0.35, -r * 0.35, r * 0.6, -r * 0.6, Vector((0, 0, 0.5)), Vector((0, 0, -0.4))):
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
    for o in list(collS.objects): bpy.data.objects.remove(o)      # the shot before this one leaves first: its umbrella must not be taken for the floor
    bpy.context.view_layer.update(); resolve(S)
    nf = max(1, round((S['end'] - S['start']) * FPS)); F0 = S.get('frame0', 10)   # town frame of the shot's first frame
    cd.lens = S.get('lens', 24)
    # cast members: an empty instancing the pose card, turned to the camera, facing the way asked
    people = []; API.start(collS); API.dur = S['end'] - S['start']; API.n = nf
    for q in S.get('sets', []): sets.build(API, q)
    for c in S.get('cast', []):
        col, iu = card(c['who'], c['pose'])
        iu.frame_start = F0 if c.get('clip') else 1 - (F0 + c.get('phase', random.randrange(24)))
        e = bpy.data.objects.new(f"cast_{c['who']}", None); e.instance_type = 'COLLECTION'; e.instance_collection = col; collS.objects.link(e)
        h = c.get('h', 1.62); e.scale = (h, h, h)
        k = e.constraints.new('LOCKED_TRACK'); k.target = CAM; k.track_axis = 'TRACK_NEGATIVE_Y'; k.lock_axis = 'LOCK_Z'
        for o in col.objects: o.visible_shadow = h <= 2.6 and not o.name.endswith('_sh')      # painted hills and churches throw no shadow on the cast
        a = Vector((*c['at'][:2], c['at'][2] if len(c['at']) > 2 else 0.0)); b = Vector((*c['to'][:2], a.z)) if 'to' in c else a.copy()
        if 'up_to' in c: b.z = a.z - c.get('up', 0) + c['up_to']
        hold = None
        if c.get('hold') in ('open', 'closed'):
            hold = umbrella(f"brolly_{c['who']}", collS, c['hold'] == 'open')
        elif c.get('hold'): hold = sets.held(API, c['hold'])
        if c.get('clip') and SHADOW and not c.get('noshadow'):
            so = bpy.data.objects.new('noline_sh_' + c['who'], SHADOW); so.pass_index = 20002; so.scale = (h, h, h); collS.objects.link(so)
        else: so = None
        people.append(dict(nf=nf, sh=so, c=c, e=e, a=a, b=b, h=h, hold=hold, hands=HANDS.get(c['who'], {}).get(c['pose'])))
    sets.life(API, S, people, HANDS)
    for p in S.get('props', []):
        x, y, z = (*p['at'][:2], p['at'][2] if len(p['at']) > 2 else 0.0)
        if p['kind'] == 'fire':
            v = np.array([x, y]) - np.array(cam_at(S['cam'], 0.5)[0][:2]); p['_objs'] = fire('fire', collS, x, y, z, p.get('w', 4.0), tuple(v / max(1e-6, np.linalg.norm(v)))); continue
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
        for k, cp in enumerate(cams):   # somebody walking past the lens during the shot is a huge cut-off sleeve at the edge of the picture
            bad |= np.linalg.norm(P0 + (P1 - P0) * k / 4 - cp, axis=1) < 1.6 * S.get('cam_clear', 1.6)
        if 'camf' in S:     # stickman takes: the camera and the people move all the time, so follow them through the take
            for k in range(13):
                f_ = min(len(S['camf']) - 1, round(k / 12 * (nf - 1))); (ca, cb) = (np.array(v_[:2]) for v_ in S['camf'][f_][:2]); P = P0 + (P1 - P0) * k / 12; ax = (cb - ca) / (np.linalg.norm(cb - ca) or 1)
                dep = (P - ca) @ ax; lat = np.abs((P - ca) @ np.array([-ax[1], ax[0]])); bad |= CROWD & (dep > -.3) & (dep < 2.7) & (lat < np.maximum(dep, 0) * .62 + .5)      # nobody walks right past the lens
                for q in people:
                    if 'track' not in q['c']: continue
                    at = np.array(q['c']['track'][min(f_, len(q['c']['track']) - 1)][:2]); bad |= CROWD & ((segdist(P, ca, at) < .6) | (np.linalg.norm(P - at, axis=1) < .9))      # nor between the lens and the cast, nor through them
        if S.get('nocrowd'): bad |= CROWD
        for q in S.get('sets', []):
            for P in (P0, P1): bad |= np.linalg.norm(P - np.array(q['at'][:2]), axis=1) < q.get('clear', 11)
        for x, y, r in S.get('keep_clear', []):
            for P in (P0, P1): bad |= np.linalg.norm(P - np.array([x, y]), axis=1) < r
        hide = [movable[i] for i in np.nonzero(bad)[0] if not movable[i].hide_render]
        for o in hide: o.hide_render = True
    for nm in S.get('hide', []) + (['Chars'] if S.get('nocrowd') else []):      # parts of the town that do not belong in this shot: a collection ("Set: camp") or objects by the start of their names ("bar*")
        c_ = bpy.data.collections.get(nm); off = [o for o in (c_.all_objects if c_ else bpy.data.objects if nm.endswith('*') else []) if not o.hide_render and (c_ or o.name.startswith(nm[:-1]))]; hide += off
        for o in off: o.hide_render = True
    if 'fog' in G: push_fog(*G['fog'])
    d = os.path.join(OUT, str(S['id'])); os.makedirs(d, exist_ok=True)
    look.light(sc, mood); spot = S.get('anchor') or (S['cast'][0]['at'] if S.get('cast') else cam_at(S['cam'], 0.5)[1])     # new materials of this shot get their light; is it filmed under a roof?
    bpy.context.view_layer.update(); indoor = look.indoors(sc, spot[:2], ground(*spot[:2]))
    frames = sorted(set(range(1, nf + 1, STEP)) | {nf}) if '--preview' not in argv else sorted({1, nf // 2 + 1, nf}) if not opt('--every') else sorted(set(range(1, nf + 1, int(opt('--every')))) | {nf})
    for f in frames:
        t = (f - 1) / max(1, nf - 1); sc.frame_set(F0 + f - 1)
        pos, aim = cam_at(S['cam'], t)
        if 'camf' in S: a_, b_, l_ = S['camf'][min(f - 1, len(S['camf']) - 1)]; pos, aim, cd.lens = Vector(a_), Vector(b_), l_
        M_ = (aim - pos).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); M_.translation = pos; CAM.matrix_world = M_      # (the matrix itself: read back from the camera it would still be the last picture's, and people would stand edge-on in the first one)
        if 'lens_to' in S: cd.lens = S.get('lens', 24) + (S['lens_to'] - S.get('lens', 24)) * smooth(t)
        if TOWNCAM: TOWNCAM.matrix_world = M_
        for q in people:
            c = q['c']; wt = smooth(t) if c.get('ease') else t
            q['e'].location = q['a'].lerp(q['b'], wt)
            if 'track' in c:
                i_ = min(f - 1, len(c['track']) - 1); x_, y_, u_, j_ = c['track'][i_]; z_ = c['zs'][i_] if 'zs' in c else q['a'].z - c.get('up', 0); q['e'].location = (x_, y_, z_ + u_ + j_); hd = q['hands']; q['dir'] = hd['dir'][min(f - 1, len(hd['dir']) - 1)] if hd else 1
                if q['sh']: q['sh'].location = (x_, y_, z_ + u_ + .012); s_ = q['h'] * max(.35, 1 - j_ * .5); q['sh'].scale = (s_, s_, s_); q['sh'].hide_render = u_ < -.1
                R = (CAM.matrix_world.to_3x3() @ Vector((1, 0, 0))); R.z = 0; R.normalize(); q['e']['face'] = (R.x, R.y, 0.0); q['fv'] = R * q['dir']; q['side'] = 1; continue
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
        for o in PETALS: o.hide_render = (o.matrix_world.translation - pos).length < 3.0   # a petal right at the lens is a big pink square
        for q in people:   # held umbrellas go to the drawn hand, mirrored with the drawing
            if not q['hold'] or not q['hands']: continue
            if isinstance(q['hands'], dict): k = min(q['hands']['n'] - 1, f - 1); hx, hy = q['hands']['hand'][k]; cw, ch, cy = q['hands']['size']; hx = 500 + (hx - cw / 2) * 1500 / ch; hy = hy * 1500 / ch
            else: k = (F0 + f - 1 + q['c'].get('phase', 0)) % 24; hx, hy = q['hands'][k] or q['hands'][0]
            M = q['e'].matrix_world; X = (M.to_3x3() @ Vector((1, 0, 0))).normalized(); flip = -1 if X.dot(q['fv']) < 0 else 1
            if 'dir' in q: X = q['fv'] * q['dir']; flip = 1
            lx = (hx - 500) / 1500 * H1 * flip; lz = ((1500 - hy) / 1500 * H1 - ZF)
            hand = q['e'].location + X * lx * q['h'] + Vector((0, 0, lz * q['h']))
            if isinstance(q['hands'], dict): sets.grip(q, hand, pos, X * q.get('dir', flip), f - 1); continue
            q['hold'].location = hand - Vector((0, 0, 0.08)); s = q['c'].get('s', 1.0); q['hold'].scale = (s, s, s)
            orient(q['hold'], math.radians(q['c'].get('tilt', 10)), (pos - hand) if q['c'].get('mark_cam', True) else q['fv'])
        API.animate(f - 1, t)
        for p in S.get('props', []):   # flames sway and flicker, smoke rises
            for o in p.get('_objs', []):
                if 'rise' in o: o.location.z += o['rise']; continue
                ph = o['seed'] + f * 0.55; rr = random.Random(f * 977 + int(o['seed'] * 1000))
                if o.name in SHAPES: o.data = SHAPES[o.name][(f // 2) % 8]
                o.scale = (1 + 0.10 * math.sin(ph * 1.3), 1, 0.8 + 0.25 * math.sin(ph) + rr.uniform(0, 0.15))
                o.rotation_euler.x = o['lean'] + 0.12 * math.sin(ph * 0.8); o.rotation_euler.y = 0.1 * math.sin(ph * 1.1)
        if f == frames[0]: g = CAM.matrix_world.to_3x3() @ Vector((0, 0, -1)); way = int((math.atan2(g.y, g.x) / math.tau % 1) * 8)   # the sky over this direction
        ex = os.path.join(d, f'{f:04d}.exr'); sc.render.filepath = ex; tr = time.time(); bpy.ops.render.render(write_still=True); tr = time.time() - tr; ti = time.time()
        paint.paint(ex, os.path.join(d, f'{f:04d}.jpg'), F0 + f, mood=mood, zscale=S.get('zscale', 1.0), sky=S.get('sky'), mist=S.get('mist', 0.2), indoor=indoor, way=way)
        os.remove(ex); TIMES.append((round(tr, 1), round(time.time() - ti, 1)))
    for o in hide: o.hide_render = False
    print(f"shot {S['id']}: {len(frames)} frames in {round(time.time() - ts)} s, hid {len(hide)}; render/ink s: {TIMES[-3:]}", flush=True)
