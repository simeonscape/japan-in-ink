"""Town crowds: tens of thousands of 2D ink townspeople, cheap enough to fill every street like a Hiroshige print.

Every (character kind, pose, walk phase) is one small library collection: a cut-out plane cropped to the drawing plus a soft
ground shadow. A person in the town is an empty that instances one of them, turned to the camera (LOCKED_TRACK on 'cam').
Each empty carries the direction the person faces in the world (custom property 'face'); the sprite material mirrors the
drawing whenever the camera sees that direction as screen-left, so walkers never moonwalk and people talking keep facing
each other from every side.

Kinds: the ten base types of blender/sprites (samurai, woman, farmer, ...) plus the town variants in crowd.json
(vendors with shoulder poles, umbrellas and parasols, peddlers, pilgrims, komuso, spear and banner bearers, palanquins,
pack horses), drawn by crowd_sprites.mjs into the same sprites folder.
"""
import bpy, os, json, math, random
import numpy as np
import inklib
from inklib import SPR, srgb, FPS, NF, SPEED

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = {v['name']: v for v in json.load(open(os.path.join(HERE, 'crowd.json')))['variants']}
PHASES = 4             # walk-cycle offsets per kind, so a crowd does not step in unison
FOG = [30, 1400, 0.86]  # same as the town's material fog
LIB = {}               # (kind, pose, phase) -> collection
POSES = {}             # kind -> available poses
COUNT = {'n': 0}

def _poses(d):
    ps = set()
    for f in os.listdir(d):
        if f.endswith('_0001.png'): ps.add(f[:-9])
        elif f.endswith('.png') and '_' not in f: ps.add(f[:-4])
    return sorted(ps)

def _bbox(d, pose, seq):
    """Union of the drawing's opaque area over the frames, as fractions of the canvas (left, top, right, bottom)."""
    try:
        from PIL import Image
    except ImportError:
        return (0, 0, 1, 1)
    files = [f'{d}/{pose}_{k:04d}.png' for k in range(1, 25, 3)] if seq else [f'{d}/{pose}.png']
    l = t = 1.0; r = b = 0.0
    for f in files:
        if not os.path.exists(f): continue
        im = Image.open(f); bb = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if not bb: continue
        w, h = im.size; l, t, r, b = min(l, bb[0] / w), min(t, bb[1] / h), max(r, bb[2] / w), max(b, bb[3] / h)
    return (l, t, r, b) if r > l else (0, 0, 1, 1)

_SH = {}
def _shadow_mesh():
    if 'me' in _SH: return _SH['me']
    sh = bpy.data.meshes.new('crowd_shadow'); sh.from_pydata([(-0.34, -0.14, 0), (0.34, -0.14, 0), (0.34, 0.14, 0), (-0.34, 0.14, 0)], [], [(0, 1, 2, 3)]); sh.uv_layers.new()
    sm = bpy.data.materials.new('crowd_shadow'); sm.use_nodes = True; n2 = sm.node_tree.nodes; l2 = sm.node_tree.links; n2.clear()
    o2 = n2.new('ShaderNodeOutputMaterial'); g = n2.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; tc = n2.new('ShaderNodeTexCoord')
    mp = n2.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2, 2, 1); mp.inputs['Location'].default_value = (-1, -1, 0)
    l2.new(tc.outputs['UV'], mp.inputs['Vector']); l2.new(mp.outputs[0], g.inputs['Vector'])
    pw = n2.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 0.42; l2.new(g.outputs['Fac'], pw.inputs[0])
    e2 = n2.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*srgb((0.45, 0.43, 0.41)), 1); t2 = n2.new('ShaderNodeBsdfTransparent'); m2 = n2.new('ShaderNodeMixShader')
    l2.new(pw.outputs[0], m2.inputs[0]); l2.new(t2.outputs[0], m2.inputs[1]); l2.new(e2.outputs[0], m2.inputs[2]); l2.new(m2.outputs[0], o2.inputs['Surface'])
    sh.materials.append(sm); _SH['me'] = sh; return sh

def _material(name, img, seq, phase):
    """Cut-out with alpha, mirrored by the facing test, faded into the paper with distance like every ink material."""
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
    if seq:
        iu = tx.image_user; iu.frame_duration = 24; iu.use_cyclic = True; iu.use_auto_refresh = True; iu.frame_offset = 0; iu.frame_start = 1 - phase
    cam = N.new('ShaderNodeCameraData'); fd = N.new('ShaderNodeMapRange'); fd.inputs['From Min'].default_value = FOG[0]; fd.inputs['From Max'].default_value = FOG[1]
    fd.inputs['To Min'].default_value = 0; fd.inputs['To Max'].default_value = FOG[2]; fd.interpolation_type = 'SMOOTHSTEP'; L.new(cam.outputs['View Distance'], fd.inputs['Value'])
    fg = N.new('ShaderNodeMix'); fg.data_type = 'RGBA'; L.new(fd.outputs['Result'], fg.inputs['Factor']); L.new(tx.outputs['Color'], fg.inputs['A'])
    fg.inputs['B'].default_value = (*srgb((0.90, 0.885, 0.85)), 1)
    em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(fg.outputs['Result'], em.inputs['Color'])
    ac = N.new('ShaderNodeMapRange'); ac.inputs['From Min'].default_value = 0.3; ac.inputs['From Max'].default_value = 0.7  # crisp edge: no faint halo for the few samples to speckle
    L.new(tx.outputs['Alpha'], ac.inputs['Value']); L.new(ac.outputs['Result'], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m

def library(parent):
    """One collection per kind, pose and walk phase, under `parent` (excluded from the view layer)."""
    kinds = sorted(d for d in os.listdir(SPR) if os.path.isdir(os.path.join(SPR, d)))
    for kind in kinds:
        d = os.path.join(SPR, kind); ps = _poses(d)
        if not ps: continue
        POSES[kind] = ps; k = SPEC.get(kind, {}).get('k', 1.0)
        H = 1500 / 1090 / k; Wd = H * 1000 / 1500; zf = H * 36 / 1500   # canvas size in metres for a 1 m tall person
        for pose in ps:
            seq = pose in ('walk', 'run'); fn = f'{d}/{pose}_0001.png' if seq else f'{d}/{pose}.png'
            img = bpy.data.images.load(fn, check_existing=True)
            if seq: img.source = 'SEQUENCE'
            l, t, r, b = _bbox(d, pose, seq); hw = min(0.5, max(0.5 - l, r - 0.5) + 0.01); t = max(0, t - 0.01)  # symmetric, so the mirror stays inside
            u0, u1 = 0.5 - hw, 0.5 + hw
            for ph in (range(PHASES) if seq else [0]):
                name = f'noline_crowd_{kind}_{pose}{ph if seq else ""}'
                me = bpy.data.meshes.new(name)
                me.from_pydata([((u0 - 0.5) * Wd, 0, (1 - b) * H - zf), ((u1 - 0.5) * Wd, 0, (1 - b) * H - zf), ((u1 - 0.5) * Wd, 0, (1 - t) * H - zf), ((u0 - 0.5) * Wd, 0, (1 - t) * H - zf)], [], [(0, 1, 2, 3)])
                me.uv_layers.new(); uvd = me.uv_layers[0].data
                for i, (u, w) in enumerate([(u0, 1 - b), (u1, 1 - b), (u1, 1 - t), (u0, 1 - t)]): uvd[i].uv = (u, w)
                me.materials.append(_material(name, img, seq, ph * 24 // PHASES))
                col = bpy.data.collections.new(f'crowd_{kind}_{pose}{ph if seq else ""}'); parent.children.link(col)
                ob = bpy.data.objects.new(name, me); col.objects.link(ob)
                if kind not in ('horse', 'kago'):
                    so = bpy.data.objects.new(name + '_sh', _shadow_mesh()); so.location = (0, 0, 0.012); col.objects.link(so)
                else:
                    so = bpy.data.objects.new(name + '_sh', _shadow_mesh()); so.location = (0, 0, 0.012); so.scale = (3.2, 2.2, 1); col.objects.link(so)
                LIB[(kind, pose, ph)] = col
    print('crowd kinds', len(POSES), 'library', len(LIB), flush=True)

def has(kind, pose): return pose in POSES.get(kind, ())

def spawn(kind, pose, x, y, z, face, h=1.62, coll=None, move=None, rnd=random, path=None):
    """A person: kind/pose from the library at (x, y, z) facing the world direction `face` (dx, dy).
    move: (dx, dy) metres per second walked over the whole timeline (walk/run poses)."""
    if not has(kind, pose):
        pose = 'stand' if has(kind, 'stand') else POSES[kind][0]
    seq = pose in ('walk', 'run'); key = (kind, pose, rnd.randrange(PHASES) if seq else 0)
    e = bpy.data.objects.new(f'crowd{COUNT["n"]}', None); COUNT['n'] += 1
    e.instance_type = 'COLLECTION'; e.instance_collection = LIB[key]; e.empty_display_size = 0.3
    e.location = (x, y, z); e.scale = (h, h, h); f = np.array(face, float); f /= (np.linalg.norm(f) or 1); e['face'] = (float(f[0]), float(f[1]), 0.0)
    (coll or bpy.context.scene.collection).objects.link(e)
    cam = bpy.data.objects.get('cam')
    if cam:
        k = e.constraints.new('LOCKED_TRACK'); k.target = cam; k.track_axis = 'TRACK_NEGATIVE_Y'; k.lock_axis = 'LOCK_Z'
    if path:  # [(frame, (x, y, z)), ...] for walks over uneven ground (bridges)
        for fr, loc in path: e.location = loc; e.keyframe_insert('location', frame=fr)
        e.location = path[0][1]
    elif move is not None:
        dx, dy = move; T = (NF - 1) / FPS
        e.location = (x, y, z); e.keyframe_insert('location', frame=1)
        e.location = (x + dx * T, y + dy * T, z); e.keyframe_insert('location', frame=NF)
        try:
            for fc in e.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except AttributeError:
            pass
        e.location = (x, y, z)
    return e

# ------------------------------------------------------------------ who walks where
GROUPS = {
    'vendor': ['fishmonger', 'greengrocer', 'water_seller', 'sweets_seller', 'peddler', 'wood_porter'],
    'woman': ['woman', 'woman_bundle', 'woman_umbrella', 'woman_parasol', 'woman_brown', 'woman_green', 'woman_black', 'woman'],
    'man': ['merchant', 'merchant_grey', 'merchant_ochre', 'craftsman', 'man_umbrella', 'farmer', 'old_man', 'traveller', 'craftsman'],
    'samurai': ['samurai', 'samurai_brown', 'samurai_indigo', 'samurai_kasa', 'samurai_janome', 'lord'],
    'holy': ['monk', 'komuso', 'pilgrim', 'monk'],
    'kid': ['child', 'child_red', 'child_blue'],
    'rural': ['farmer', 'farmer_mino', 'traveller', 'pilgrim', 'wood_porter', 'greengrocer', 'farmer'],
}
MIX = {  # district -> (group weights), people per metre of street, share walking
    'town': ({'vendor': 0.16, 'woman': 0.32, 'man': 0.28, 'samurai': 0.09, 'holy': 0.04, 'kid': 0.11}, 0.60, 0.6),
    'monzen': ({'vendor': 0.10, 'woman': 0.34, 'man': 0.22, 'samurai': 0.06, 'holy': 0.18, 'kid': 0.10}, 0.65, 0.55),
    'harbour': ({'vendor': 0.30, 'woman': 0.14, 'man': 0.46, 'samurai': 0.04, 'kid': 0.06}, 0.45, 0.6),
    'samurai': ({'samurai': 0.62, 'man': 0.18, 'woman': 0.14, 'vendor': 0.06}, 0.09, 0.7),
    'bailey': ({'samurai': 0.85, 'man': 0.15}, 0.05, 0.7),
    'rural': ({'rural': 0.85, 'holy': 0.08, 'samurai': 0.07}, 0.04, 0.85),
}
KNEEL = ['woman', 'woman_brown', 'woman_green', 'merchant', 'merchant_grey', 'samurai', 'scribe']

def pick(rnd, weights):
    r = rnd.random() * sum(weights.values())
    for g, w in weights.items():
        r -= w
        if r <= 0: break
    return rnd.choice([k for k in GROUPS[g] if k in POSES] or ['merchant'])

def height_of(kind, rnd):
    if kind.startswith('child'): return rnd.uniform(1.35, 1.55)
    if kind.startswith('woman'): return rnd.uniform(1.48, 1.58)
    return rnd.uniform(1.55, 1.68)

def populate(T):
    """Fill the town: T is the town module (roads, squares, bridges, alleys, cameras, ground height)."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    col = bpy.data.collections.new('Crowds'); bpy.context.scene.collection.children.link(col)
    rnd = random.Random(2026); cams = T.cam_clear(); n0 = COUNT['n']
    def free(x, y, r=2.4): return not T.near_cam((x, y), cams, r)
    def put(kind, pose, x, y, face, z=None, move=None, h=None):
        if not free(x, y) or (z is None and T.hz(x, y) < -0.3): return None  # never in the river or the moat
        return spawn(kind, pose, x, y, T.hz(x, y) + 0.02 if z is None else z, face, h or height_of(kind, rnd), col, move, rnd)
    def walker(kind, x, y, d, z=None):
        d = np.array(d, float); d /= np.linalg.norm(d); pose = 'run' if has(kind, 'run') and not has(kind, 'walk') else 'walk'
        sp = SPEED * (1.5 if pose == 'run' else 1.0)
        return put(kind, pose, x, y, d, z, move=(d[0] * sp, d[1] * sp))
    def group(x, y, weights, n=None):  # people standing together, talking, facing the middle of the group
        n = n or rnd.choice((2, 2, 2, 3, 3, 4)); a0 = rnd.uniform(0, 6.283)
        for j in range(n):
            a = a0 + j * 6.283 / n; px, py = x + math.cos(a) * 0.55, y + math.sin(a) * 0.55
            k = pick(rnd, weights); put(k, rnd.choice([p for p in ('stand', 'stand', 'bow', 'talk', 'talk') if has(k, p)] or ['stand']), px, py, (x - px, y - py))  # chatting groups

    # streets: walkers in both directions, groups talking, vendors resting with customers round them
    for (name, pts, w, kind) in T.ROADS:
        if kind not in MIX: continue
        weights, dens, walking = MIX[kind]
        for (p, u) in T.road_points(pts, 2.0):
            if rnd.random() > dens * 2.0: continue
            nrm = np.array([-u[1], u[0]]); side = rnd.choice((-1, 1)); lat = rnd.uniform(-w / 2 + 0.7, w / 2 - 0.7)
            c = p + nrm * lat + u * rnd.uniform(-1, 1)
            if rnd.random() < walking:
                k = pick(rnd, weights); d = u * rnd.choice((-1, 1))
                if abs(u[0]) < 0.7:  # streets running toward the cameras: walk on a slant so the side-view drawings read
                    a = math.asin(min(0.45, max(0.12, (w - 2) / (SPEED * (NF - 1) / FPS)))); s_ = -np.sign(lat) or 1
                    d = d * math.cos(a) + nrm * s_ * math.sin(a)
                walker(k, *c, d)
            elif rnd.random() < 0.3 and kind in ('town', 'monzen', 'harbour'):  # a vendor set down with a customer or two
                k = rnd.choice([v for v in GROUPS['vendor'] if v in POSES]); fx = rnd.choice((-1, 1)); put(k, 'stand', *c, u * fx)
                for j in range(rnd.randint(1, 2)):
                    q = c + u * fx * (1.1 + 0.5 * j) + nrm * rnd.uniform(-0.5, 0.5); kq = pick(rnd, {'woman': 0.7, 'man': 0.3}); put(kq, 'talk' if has(kq, 'talk') and rnd.random() < 0.45 else 'stand', *q, -u * fx)
            else:
                group(*c, weights)
    # the main bridge: a thick crowd crossing, a few at the rails looking at the river
    for name, (bx, by0), (_, by1) in T.BRIDGES:
        if name != 'bridge_main': continue
        L = abs(by1 - by0)
        for j in range(int(L * 7 / 2.2)):
            t = rnd.uniform(0.02, 0.98); x = bx + rnd.uniform(-3.0, 3.0); y = by0 + (by1 - by0) * t; z = 0.25 + 2.0 * math.sin(math.pi * t) + 0.02
            k = pick(rnd, MIX['town'][0])
            if abs(x - bx) > 2.6: put(k, 'stand', x, y, (np.sign(x - bx), 0), z=z)
            else:
                d = np.array([rnd.uniform(0.25, 0.45) * rnd.choice((-1, 1)), rnd.choice((-1, 1))]); d /= np.linalg.norm(d)
                if not has(k, 'walk'): continue
                def at(fr):  # along the arched deck, wrapping round so the crowd never thins out
                    tt = (t + d[1] * SPEED * (fr - 1) / FPS / L * np.sign(by1 - by0)) % 1.0; xx = x + d[0] * SPEED * (fr - 1) / FPS * 0.2
                    return (xx, by0 + (by1 - by0) * tt, 0.25 + 2.0 * math.sin(math.pi * tt) + 0.02)
                fr = list(range(1, NF + 1, 12)); fr[-1] = NF
                spawn(k, 'walk', x, y, z, d, height_of(k, rnd), col, None, rnd, path=[(f_, at(f_)) for f_ in fr])
    # the squares at both bridge ends: packed with vendors, buyers, idlers
    for pi_, (x0, x1, y0, y1) in enumerate(T.PLAZAS):
        fishmarket = pi_ == 1  # the north square by the bridge is the morning fish market, as at Nihonbashi
        for _ in range(int((x1 - x0) * (y1 - y0) / 9)):
            x, y = rnd.uniform(x0 + 2, x1 - 2), rnd.uniform(y0 + 2, y1 - 2); r_ = rnd.random()
            if r_ < 0.45: walker(rnd.choice(['fishmonger', 'fishmonger', 'water_seller']) if fishmarket and rnd.random() < 0.4 else pick(rnd, MIX['town'][0]), x, y, (rnd.choice((-1, 1)), rnd.uniform(-0.4, 0.4)))
            elif r_ < 0.7: group(x, y, MIX['town'][0])
            else: put('fishmonger' if fishmarket and rnd.random() < 0.7 else rnd.choice([v for v in GROUPS['vendor'] if v in POSES]), 'stand', x, y, (rnd.choice((-1, 1)), 0))
    # shops: customers at the counter, the shopkeeper kneeling on the raised floor
    for ob in [o for o in bpy.data.objects if o.instance_type == 'COLLECTION' and o.name.startswith(('shop_', 'teahouse', 'sento'))]:
        v = ob.name.split('@')[0]; d = T.ALLV.get(v, (0, 0, 7, 11))[3]; a = ob.rotation_euler.z
        f = np.array([math.sin(a), -math.cos(a)]); sd = np.array([math.cos(a), math.sin(a)]); c = np.array(ob.location[:2]) + f * (d / 2 + 1.2)
        for j in range(rnd.choice((0, 1, 1, 2, 3))):
            q = c + sd * rnd.uniform(-2, 2) + f * rnd.uniform(0, 0.8); kq = pick(rnd, {'woman': 0.55, 'man': 0.3, 'samurai': 0.08, 'kid': 0.07}); put(kq, 'talk' if has(kq, 'talk') and rnd.random() < 0.35 else 'stand', *q, -f)
        if rnd.random() < 0.6:
            q = c - f * 0.9; k = rnd.choice(['merchant', 'merchant_grey', 'woman_brown']); put(k, 'kneel', *q, f, z=T.hz(*q) + 0.4)
    # back alleys: neighbours at the well, children, washing
    for (x, y, L) in T.ALLEYS:
        for j in range(rnd.randint(2, 4)):
            k = rnd.choice(['woman', 'woman_brown', 'woman_black', 'child', 'child_red', 'old_man', 'craftsman'])
            if rnd.random() < 0.4: walker(k, x + rnd.uniform(-L / 2 + 1, L / 2 - 1), y + rnd.uniform(-0.5, 0.5), (rnd.choice((-1, 1)), 0))
            else: put(k, 'stand', x + rnd.uniform(-L / 2 + 1, L / 2 - 1), y + rnd.uniform(-0.6, 0.6), (rnd.choice((-1, 1)), rnd.uniform(-1, 1)))
    # picnics under the cherry trees
    cx, cy, R = T.PARK
    for k in range(26):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(12, R - 8); x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        T.box(f'noline_picnic{k}', (x, y, T.hz(x, y) + 0.1), (2.6, 2.0, 0.04), T.ink('t_redmat', (0.78, 0.30, 0.24), shade=0.1, wash=0.15))
        for j in range(rnd.randint(2, 5)):
            px, py = x + (j - 2) * 0.6, y + rnd.uniform(-0.5, 0.5); put(rnd.choice(KNEEL), 'kneel', px, py, (x - px + 0.01, y - py), z=T.hz(x, y) + 0.12)
        if rnd.random() < 0.5: walker(rnd.choice(['child', 'child_red', 'child_blue']), x + 3, y + 2, (rnd.choice((-1, 1)), rnd.uniform(-0.5, 0.5)))
    for _ in range(140):  # strollers in the park
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(5, R - 4); x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        walker(pick(rnd, {'woman': 0.55, 'man': 0.25, 'samurai': 0.1, 'kid': 0.1}), x, y, (math.cos(a + 1.57), math.sin(a + 1.57)))
    # print-like foregrounds: people close in front of every street-level bookmark camera, walking across the view
    for name, keys in T.town_bookmarks({}).items():
        loc, tgt = np.array(keys[0][1], float), np.array(keys[0][2], float)
        if loc[2] - T.hz(loc[0], loc[1]) > 4.0: continue  # aerials and high views
        f = tgt[:2] - loc[:2]; f /= np.linalg.norm(f); side = np.array([-f[1], f[0]])
        mk = 'rural' if any(w in name for w in ('paddies', 'rice', 'highway')) else 'town'  # farmers out in the fields, townsfolk in town
        for j in range(16 if mk == 'town' else 5):
            dist = rnd.uniform(3.6, 16.0); lat = rnd.uniform(-0.42, 0.42) * dist; c = loc[:2] + f * dist + side * lat
            if T.hz(*c) < -0.3 or T.near_cam(c, cams, 3.0) and dist < 3.6: continue
            r_ = rnd.random(); k = pick(rnd, MIX[mk][0])
            if r_ < 0.55 or mk == 'rural': walker(k, *c, side * rnd.choice((-1, 1)) + f * rnd.uniform(-0.2, 0.2))
            elif r_ < 0.8: group(*c, MIX['town'][0], n=rnd.choice((2, 3)))
            else: put(rnd.choice([v for v in GROUPS['vendor'] if v in POSES]), 'stand', *c, side * rnd.choice((-1, 1)))
    # dogs nosing about the streets, pack horses led along the through roads, palanquins, crows over the roofs
    dogs = [k for k in ('dog_white', 'dog_brown', 'dog_black') if k in POSES]
    for (name, pts, w, kind) in T.ROADS:
        if kind not in MIX: continue
        for (p, u) in T.road_points(pts, 3.0):
            nrm = np.array([-u[1], u[0]]); r_ = rnd.random()
            if dogs and kind in ('town', 'monzen', 'harbour') and r_ < 0.07:
                c = p + nrm * rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
                if rnd.random() < 0.5: walker(rnd.choice(dogs), *c, u * rnd.choice((-1, 1)))
                else:
                    put(rnd.choice(dogs), 'stand', *c, (rnd.uniform(-1, 1), rnd.uniform(-1, 1)), h=1.0)
                    if rnd.random() < 0.4: put(rnd.choice(dogs), 'stand', *(c + u * 0.9), -u, h=1.0)
            elif 'horse' in POSES and abs(u[0]) > 0.6 and kind in ('rural', 'harbour', 'town') and r_ < (0.028 if kind == 'rural' else 0.012):
                d = u * rnd.choice((-1, 1)); c = p + nrm * rnd.uniform(-w / 4, w / 4)
                if walker('horse', *c, d): walker(rnd.choice(['farmer', 'traveller', 'craftsman']), *(c + d * 2.9 + nrm * 0.7), d)
            elif 'kago' in POSES and abs(u[0]) > 0.6 and kind in ('town', 'rural') and r_ < 0.008:
                d = u * rnd.choice((-1, 1)); walker('kago', *(p + nrm * rnd.uniform(-w / 4, w / 4)), d)
    # rice planting: rows of bent figures in straw hats out in the flooded paddies, people walking the dikes
    planters = [k for k in ('rice_planter', 'rice_planter_w') if k in POSES]
    for (x, y, pw, ph) in getattr(T, 'PADDIES', []):
        hero = math.hypot(x + pw / 2 + 815, y + ph / 2 - 345) < 70  # every paddy planted in front of the print_paddies camera
        if not planters or rnd.random() > (1.0 if hero else 0.3): continue
        row_y = y + rnd.uniform(2, ph - 2); d = rnd.choice((-1, 1)); x0 = x + rnd.uniform(3, pw / 2)
        for j in range(rnd.randint(2, 6)):
            put(rnd.choice(planters), 'plant', x0 + j * 1.3, row_y + rnd.uniform(-0.3, 0.3), (d, 0), z=0.0)
        if rnd.random() < 0.3: walker(rnd.choice(['farmer_mino', 'farmer', 'greengrocer', 'wood_porter']), x - 1.2, y + ph / 2, (0, rnd.choice((-1, 1))))
    if 'crow' in POSES:
        for _ in range(220):
            x, y = rnd.uniform(-700, 700), rnd.uniform(-600, 500); a = rnd.uniform(0, 6.283); d = (math.cos(a), math.sin(a))
            spawn('crow', 'walk', x, y, T.hz(x, y) + rnd.uniform(9, 30), d, rnd.uniform(1.4, 1.9), col, (d[0] * 7, d[1] * 7), rnd)
    print('crowd placed', COUNT['n'] - n0, flush=True)
    return col

def procession(T, x0, y, d=1, col=None, rnd=None):
    """A daimyo procession on an east-west road: spear bearers with feather sheaths, banners, lacquered boxes on poles,
    samurai, the lord's palanquin, led horses; townspeople kneel at the roadside as it passes."""
    rnd = rnd or random.Random(7); col = col or bpy.data.collections.get('Crowds'); x = x0
    order = ['yakko_spear'] * 6 + ['banner_bearer'] * 4 + ['box_bearer'] * 4 + ['samurai_brown', 'samurai', 'samurai_indigo', 'samurai'] + ['kago'] \
        + ['samurai', 'samurai_brown', 'samurai_indigo', 'samurai'] + ['horse'] + ['yakko_spear'] * 4 + ['box_bearer'] * 2
    for k in order:
        if k == 'kago' or k == 'horse':
            x -= d * 2.4; spawn(k, 'walk', x, y, T.hz(x, y) + 0.02, (d, 0), 1.6, col, (d * SPEED, 0), rnd); x -= d * 3.0
            if k == 'horse': spawn('farmer', 'walk', x + d * 4.6, y + 0.9, T.hz(x, y) + 0.02, (d, 0), 1.6, col, (d * SPEED, 0), rnd)
            continue
        for side in (-1, 1): spawn(k, 'walk', x, y + side * 1.5, T.hz(x, y) + 0.02, (d, 0), rnd.uniform(1.58, 1.68), col, (d * SPEED, 0), rnd)
        x -= d * 2.1
    for j in range(int(abs(x - x0) / 1.6) + 10):  # kneeling onlookers along both sides
        px = min(x, x0) - 8 + j * 1.6 + rnd.uniform(-0.3, 0.3)
        for side in (-1, 1):
            if rnd.random() < 0.6: spawn(rnd.choice(KNEEL), 'kneel', px, y + side * 3.3, T.hz(px, y) + 0.02, (0, -side), rnd.uniform(1.5, 1.62), col, None, rnd)

def festival(T, x, y0, d=-1, col=None, rnd=None):
    """A shrine festival (matsuri) coming down a north-south lane: banners first, men in white with red headbands round
    the portable shrine (mikoshi) on its poles, children running alongside, and the lane lined with people watching."""
    rnd = rnd or random.Random(11); col = col or bpy.data.collections.get('Crowds'); cams = T.cam_clear()
    if 'mikoshi' not in POSES: return
    sp = SPEED * 0.75; mv = (0, d * sp)
    def go(kind, px, py, pose='walk', h=None):
        if T.near_cam((px, py), cams, 2.2) or T.hz(px, py) < -0.3: return
        spawn(kind, pose if has(kind, pose) else 'stand', px, py, T.hz(px, py) + 0.02, (0, d), h or rnd.uniform(1.56, 1.68), col, mv, rnd)
    go('mikoshi', x, y0, h=1.62)
    for j in range(2):  # banner bearers lead
        go('banner_bearer', x + (j - 0.5) * 2.6, y0 + d * 7.5)
    for _ in range(16):  # the shouting crowd round the shrine, a little ahead and behind
        go('festival_man', x + rnd.uniform(-2.6, 2.6), y0 + rnd.uniform(-7, 7) * (1 if rnd.random() < 0.5 else 0.6))
    for _ in range(4):
        go(rnd.choice([k for k in GROUPS['kid'] if k in POSES]), x + rnd.choice((-1, 1)) * rnd.uniform(2.0, 2.8), y0 + d * rnd.uniform(2, 9), 'run' if rnd.random() < 0.5 else 'walk')
    for side in (-1, 1):  # onlookers along both edges of the lane, facing in
        yy = y0 - 60
        while yy < y0 + 40:
            yy += rnd.uniform(0.7, 1.4); px = x + side * rnd.uniform(2.2, 2.9)
            if T.near_cam((px, yy), cams, 2.0): continue
            k = pick(rnd, MIX['monzen'][0])
            spawn(k, rnd.choice([p for p in ('stand', 'stand', 'bow', 'talk') if has(k, p)] or ['stand']), px, yy, T.hz(px, yy) + 0.02, (-side, 0), height_of(k, rnd), col, None, rnd)
