"""Render the avenue in the current look or in the test look.

    python look.py street.blend OUT.jpg --look v1|v2 [--res 720] [--samples 12] [--frames 1-72 --step 2] [--cast DIR --pose walk --at x,y --to x,y] [--cam x,y,z,tx,ty,tz,lens]
v1 = blender/ink_post.py exactly as the daily Shorts use it. v2 = sun and shadow pass, new ground, mountains and finish."""
import bpy, sys, os, math, random, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'blender'); sys.path.insert(0, HERE); sys.path.insert(0, BL)
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
V2 = opt('--look', 'v2') == 'v2'; res = int(opt('--res', 720)); SUN = Vector((-0.56, -0.46, 0.60)).normalized()
def srgb(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=A[0]); sc = bpy.context.scene

sc.frame_set(int(opt('--frames', '36-36').split('-')[0])); bpy.context.view_layer.update()
# ---- people right in front of the camera make room for the shot's own character (the same ones in both looks)
for o in list(bpy.data.objects):
    if o.instance_type == 'COLLECTION' and o.instance_collection and o.instance_collection.name.startswith('crowd_'):
        p = o.matrix_world.translation
        if abs(p.x) < 6 and 84 < p.y < float(opt('--clear', 107)): bpy.data.objects.remove(o)

# ------------------------------------------------------------------ v2 scene pieces
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); return m, N, m.node_tree.links
class G:
    """Tiny helper to write shader maths as expressions."""
    def __init__(s, N, L): s.N, s.L = N, L
    def m(s, op, *a):
        n = s.N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate(a):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: s.L.new(x, n.inputs[i])
        return n.outputs[0]
    def ramp(s, v, a, b, c=0.0, d=1.0):
        n = s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; s.L.new(v, n.inputs['Value'])
        for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d)): n.inputs[k].default_value = x
        return n.outputs['Result']
    def mix(s, f, a, b):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'
        for k, x in (('Factor', f), ('A', a), ('B', b)):
            if isinstance(x, tuple): n.inputs[k].default_value = (*srgb(x), 1)
            elif isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: s.L.new(x, n.inputs[k])
        return n.outputs['Result']
    def noise(s, vec, scale, detail=3, rough=0.55):
        n = s.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; s.L.new(vec, n.inputs['Vector']); return n.outputs['Fac']
    def scale(s, vec, k):
        n = s.N.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; s.L.new(vec, n.inputs[0]); n.inputs[1].default_value = k; return n.outputs[0]
def surface(m, N, L, col):
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(col, em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface'])
def add_mesh(name, vs, fs, mat, idx):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); me.materials.append(mat); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.pass_index = idx; return o

def earth():
    m, N, L = nodes('v2_earth'); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; sep = N.new('ShaderNodeSeparateXYZ'); L.new(pos, sep.inputs[0])
    x = g.m('ADD', sep.outputs['X'], g.m('MULTIPLY', g.m('SUBTRACT', g.noise(pos, 0.10, 2), 0.5), 0.7))
    col = g.mix(g.ramp(g.noise(pos, 0.35, 5), 0.35, 0.68), (0.86, 0.815, 0.725), (0.81, 0.755, 0.655))
    long_ = g.scale(pos, (3.2, 0.22, 1)); streak = g.ramp(g.noise(long_, 1.6, 4), 0.52, 0.70)      # sweeping marks along the street
    col = g.mix(g.m('MULTIPLY', streak, 0.30), col, (0.73, 0.65, 0.53))
    for c in (-1.75, -0.45, 0.95, 2.25):                                                             # cart ruts: narrow broken grooves
        d = g.m('ABSOLUTE', g.m('SUBTRACT', x, c)); k = g.m('MULTIPLY', g.ramp(d, 0.015, 0.075, 1, 0), g.ramp(g.noise(g.scale(pos, (1.5, 0.5, 1)), 0.9, 4), 0.42, 0.58)); col = g.mix(g.m('MULTIPLY', k, 0.30), col, (0.60, 0.52, 0.43))
    dab = g.ramp(g.noise(g.scale(pos, (1.0, 3.2, 1)), 2.6, 5, 0.65), 0.60, 0.66); col = g.mix(g.m('MULTIPLY', dab, 0.30), col, (0.66, 0.58, 0.47))    # dry-brush dabs: footprints and scuffs
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 4.2; L.new(pos, vo.inputs['Vector']); cs = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], cs.inputs[0])   # a few pebbles, each with a lit top
    size = g.m('MULTIPLY', g.ramp(cs.outputs['Red'], 0.60, 1.0), 0.10); d = vo.outputs['Distance']; col = g.mix(g.m('MULTIPLY', g.m('LESS_THAN', d, size), 0.6), col, (0.50, 0.44, 0.38))
    edge = g.ramp(g.m('ADD', g.m('ABSOLUTE', sep.outputs['X']), g.m('MULTIPLY', g.noise(pos, 1.2, 3), 0.9)), 3.3, 4.3); col = g.mix(g.m('MULTIPLY', edge, 0.6), col, (0.63, 0.57, 0.48))
    surface(m, N, L, col); return m
def pavement():
    r = random.Random(4); tones = []
    for i, c in enumerate([(0.74, 0.73, 0.69), (0.66, 0.66, 0.64), (0.80, 0.77, 0.70), (0.60, 0.62, 0.62)]):
        m, N, L = nodes(f'v2_slab{i}'); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); n = g.noise(geo.outputs['Position'], 2.2, 5); surface(m, N, L, g.mix(g.ramp(n, 0.42, 0.72), c, tuple(v * 0.84 for v in c))); tones.append(m)
    kerb = tones[1]; dark, N, L = nodes('v2_gutter'); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); surface(dark, N, L, g.mix(g.noise(geo.outputs['Position'], 1.5), (0.22, 0.25, 0.27), (0.34, 0.37, 0.38)))
    B = [([], []) for _ in tones]
    def slab(t, x0, x1, y0, y1, z, h):
        V, F = B[t]; k = len(V); b = 0.03
        V += [(x0, y0, z - h), (x1, y0, z - h), (x1, y1, z - h), (x0, y1, z - h), (x0 + b, y0 + b, z), (x1 - b, y0 + b, z), (x1 - b, y1 - b, z), (x0 + b, y1 - b, z)]
        F += [tuple(k + i for i in f) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    for s in (-1, 1):
        y = 82.0
        while y < 236:
            L_ = r.uniform(0.7, 1.35); a, b_ = sorted((s * 3.98, s * 4.62)); slab(r.randrange(4), a, b_, y, y + L_ - 0.02, 0.10 + r.uniform(-.012, .012), 0.25); y += L_
        y = 82.0
        while y < 236: a, b_ = sorted((s * 3.46, s * 3.62)); slab(1, a, b_, y, y + 1.78, 0.05, 0.2); y += 1.8
        a, b_ = sorted((s * 3.6, s * 4.0)); add_mesh(f'noline_v2_gutter{s}', [(a, 82, 0.0), (b_, 82, 0.0), (b_, 236, 0.0), (a, 236, 0.0)], [(0, 1, 2, 3)], dark, 7000 + s)
    for i, (V, F) in enumerate(B): add_mesh(f'v2_slabs{i}', V, F, tones[i], 7010 + i)

def cherry(x, y, seed=3):
    """A street cherry in bloom: crooked trunk, limbs reaching over the road, thousands of small blossoms in three pinks."""
    r = random.Random(seed); V, F, B = [], [], []
    def limb(a, b, r0, r1, n=7):
        d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); k = len(V)
        for p, rr in ((a, r0), (b, r1)): V.extend([tuple(p + u * math.cos(t * 6.2832 / n) * rr + w * math.sin(t * 6.2832 / n) * rr) for t in range(n)])
        F.extend([(k + t, k + (t + 1) % n, k + n + (t + 1) % n, k + n + t) for t in range(n)])
    def grow(p, d, L, rad, depth):
        q = p
        for j in range(3):
            d = (d + Vector((r.uniform(-.28, .28), r.uniform(-.28, .28), r.uniform(-.12, .16)))).normalized(); e = q + d * L / 3; limb(q, e, rad * (1 - j * .16), rad * (1 - (j + 1) * .16)); q = e
            if depth <= 2: B.append(q.copy())
        if depth:
            for _ in range(3 if depth > 1 else 4):
                n = (d + Vector((r.uniform(-.95, .95), r.uniform(-.95, .95), r.uniform(-.35, .5)))).normalized(); grow(q, n, L * r.uniform(.6, .8), rad * .52, depth - 1)
        else: B.extend([q + Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.25, .1))) for _ in range(3)])
    base = Vector((x, y, 0.1)); fork = base + Vector((0.35, 0.1, 2.5)); limb(base, base + Vector((0.05, 0, 1.3)), 0.24, 0.19, 10); limb(base + Vector((0.05, 0, 1.3)), fork, 0.19, 0.16, 10)
    for d in ((0.95, -0.25, 0.75), (0.75, 0.75, 0.9), (-0.5, 0.5, 1.1), (0.15, -0.8, 1.0)): grow(fork, Vector(d).normalized(), 1.75, 0.115, 3)
    m, N, L = nodes('v2_bark'); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); surface(m, N, L, g.mix(g.ramp(g.noise(g.scale(geo.outputs['Position'], (1, 1, 3)), 5, 4), .4, .65), (0.36, 0.25, 0.23), (0.23, 0.16, 0.16))); add_mesh('v2_cherry', V, F, m, 7200)
    vs, fs = [], []
    for c in B:
        for _ in range(24):
            p = c + Vector((r.gauss(0, .16), r.gauss(0, .16), r.gauss(0, .12))); a = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(); u = a.orthogonal().normalized(); w = a.cross(u); s_ = r.uniform(.026, .046); k = len(vs)
            vs += [tuple(p + (u * math.cos(t * .31416) + w * math.sin(t * .31416)) * s_ * (.50, .92, 1.0, .92)[t % 4]) for t in range(20)]; fs.append(tuple(range(k, k + 20)))   # five round petals
    for _ in range(420):   # fallen petals on the street and in the gutter
        px, py = x + r.gauss(1.6, 2.2), y + r.gauss(0, 4.5)
        if abs(px) < 4.6: k = len(vs); t0 = r.uniform(0, 6.28); vs += [(px + math.cos(t0 + t * 1.57) * .035 * (1 if t % 2 else .6), py + math.sin(t0 + t * 1.57) * .035 * (1 if t % 2 else .6), -0.006 if abs(px) < 3.45 else 0.118) for t in range(4)]; fs.append((k, k + 1, k + 2, k + 3))
    m, N, L = nodes('v2_blossom'); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); q = geo.outputs['Random Per Island']; surface(m, N, L, g.mix(g.ramp(q, .55, .85), g.mix(g.ramp(q, .10, .35), (0.83, 0.53, 0.61), (0.955, 0.76, 0.79)), (0.995, 0.91, 0.90))); add_mesh('noline_v2_blossom', vs, fs, m, 28001)
    for i in range(70):   # petals drifting down across the street
        k0 = r.uniform(.022, .034); q = add_mesh(f'noline_v2_petal{i}', [(-k0, 0, 0), (0, -k0 * .6, 0), (k0, 0, .008), (0, k0 * .6, 0)], [(0, 1, 2, 3)], m, 28002); q.visible_shadow = False; p0 = Vector((r.uniform(-3.5, 2.0), r.uniform(100.5, 112), 0)); z0, T, f0 = r.uniform(4, 6), r.randint(110, 170), r.randint(-100, 60)
        for j in range(9):
            u_ = j / 8; q.location = p0 + Vector((u_ * 2.6 + .28 * math.sin(j * 1.9 + i), .2 * math.cos(j * 1.3 + i), z0 * (1 - u_) + .01)); q.rotation_euler = (j * 1.1 + i, j * .9, j * .7); q.keyframe_insert('location', frame=f0 + T * u_); q.keyframe_insert('rotation_euler', frame=f0 + T * u_)
    print('cherry', len(B), 'twigs', len(fs), 'petals', flush=True)

def fbm(n, seed, oct=6, base=3):
    r = np.random.default_rng(seed); x = np.linspace(0, 1, n); out = np.zeros(n)
    for o in range(oct): k = base * 2 ** o; out += np.interp(x * k, np.arange(k + 2), r.uniform(-1, 1, k + 2)) * 0.52 ** o
    return out
def mountain_mat(name, hi, lo, z0, z1, snow=None, trees=None):
    m, N, L = nodes(name); g = G(N, L); geo = N.new('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; sep = N.new('ShaderNodeSeparateXYZ'); L.new(pos, sep.inputs[0]); z = sep.outputs['Z']
    n = g.noise(g.scale(pos, (1, 0, 0.35)), 0.012, 7, 0.62)
    col = g.mix(g.ramp(n, 0.40, 0.62), tuple(min(1, v * 1.10) for v in hi), tuple(v * 0.86 for v in hi))
    if snow:   # ragged snow running down the gullies, blue in its shaded folds
        zz = g.m('ADD', z, g.m('MULTIPLY', g.m('SUBTRACT', g.noise(g.scale(pos, (1, 0, 0.10)), 0.016, 4, 0.55), 0.5), snow[1])); s = g.ramp(zz, snow[0] - 14, snow[0] + 14)
        col = g.mix(s, col, g.mix(g.ramp(n, 0.46, 0.60), (0.99, 0.98, 0.95), (0.80, 0.86, 0.93)))
    col = g.mix(g.ramp(g.m('ADD', z, g.m('MULTIPLY', n, (z1 - z0) * 0.35)), z0, z1), lo, col); surface(m, N, L, col); return m
def ridge2(name, x0, x1, y, prof, mat, idx, n=1400):
    xs = np.linspace(x0, x1, n); h = prof(xs); vs = []; [vs.extend([(x, y, -30), (x, y, float(q))]) for x, q in zip(xs, h)]
    add_mesh(name, vs, [(2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1) for i in range(1, n)], mat, idx)
def mountains():
    for o in list(bpy.data.objects):
        if o.name.startswith(('mt_north', 'mt_mid', 'mt_far')): bpy.data.objects.remove(o)
    mist = (0.965, 0.915, 0.83); n = 1400
    fx, H = -560.0, 830.0   # a Fuji-like cone far behind the castle hill, left of the keep
    def fuji(x): d = np.abs(x - fx); d = np.maximum(d - 62, 0); return H * np.exp(-d / 760) + np.where(d < 1, -9 + 7 * np.cos((x - fx) / 11), 0) + fbm(n, 2, 7, 12) * 6 - 30
    ridge2('mt_v2_fuji', -4200, 3600, 4200, fuji, mountain_mat('v2_fuji', (0.46, 0.57, 0.70), mist, 140, 620, snow=(560, 330)), 7101)
    ridge2('mt_v2_far', -4200, 4200, 3300, lambda x: 150 + 210 * np.exp(-((x - 980) / 520) ** 2) + 120 * np.exp(-((x + 1500) / 500) ** 2) + fbm(n, 5, 7, 9) * 48, mountain_mat('v2_far', (0.52, 0.65, 0.76), mist, 40, 300), 7102)
    ridge2('mt_v2_mid', -3600, 3600, 2500, lambda x: 96 + 95 * np.exp(-((x - 620) / 260) ** 2) + 60 * np.exp(-((x + 640) / 300) ** 2) + fbm(n, 9, 8, 14) * 26, mountain_mat('v2_mid', (0.38, 0.54, 0.58), mist, 20, 175), 7103)

def light_pass():
    """Every painted material also gets a plain white diffuse layer. It is rendered into its own pass, so the sun's light and cast
    shadows can be painted on as a wash (post_v2.py) without touching the flat ink colours."""
    n = 0
    for m in bpy.data.materials:
        if not m.node_tree: continue
        m.cycles.emission_sampling = 'NONE'; N, L = m.node_tree.nodes, m.node_tree.links
        for em in [x for x in N if x.type == 'EMISSION']:
            if not em.outputs[0].is_linked: continue
            st = em.inputs['Strength']   # painted colours are for the camera only: they must not light the street
            if not st.is_linked: lp = N.new('ShaderNodeLightPath'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = st.default_value; L.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); L.new(mu.outputs[0], st)
            if m.name.startswith(('crowd_shadow', 'v2_fuji', 'v2_far', 'v2_mid', 'v2_blossom')) or m.name.endswith('_sh'): continue
            tos = [l.to_socket for l in em.outputs[0].links]; df = N.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (1, 1, 1, 1); ad = N.new('ShaderNodeAddShader')
            L.new(em.outputs[0], ad.inputs[0]); L.new(df.outputs[0], ad.inputs[1]); [L.new(ad.outputs[0], t) for t in tos]; n += 1
        for r in [x for x in N if x.type == 'MAP_RANGE' and x.inputs['Value'].is_linked]:   # the old painted-on sun is turned down
            f = r.inputs['Value'].links[0].from_node
            if f.type == 'VECT_MATH' and f.operation == 'DOT_PRODUCT': r.inputs['To Min'].default_value = 1 - (1 - r.inputs['To Min'].default_value) * 0.35
    ld = bpy.data.lights.new('v2_sun', 'SUN'); ld.energy = math.pi; ld.angle = 0.006; lo = bpy.data.objects.new('v2_sun', ld); sc.collection.objects.link(lo); lo.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler()
    sc.world.cycles_visibility.diffuse = False; sc.world.cycles.sampling_method = 'NONE'; sc.cycles.use_light_tree = False; sc.world.light_settings.distance = 1.4
    vl = sc.view_layers[0]; vl.use_pass_emit = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_color = vl.use_pass_environment = vl.use_pass_ambient_occlusion = True

if V2:
    road = earth()
    for o in list(bpy.data.objects):
        if o.name.startswith('noline_drain_avenue_north'): bpy.data.objects.remove(o)
        elif o.name.startswith('noline_road_avenue_north'): o.data.materials[0] = road
    g0 = add_mesh('noline_v2_verge', [(-5.2, 82, -0.012), (5.2, 82, -0.012), (5.2, 236, -0.012), (-5.2, 236, -0.012)], [(0, 1, 2, 3)], road, 20011)
    pavement(); mountains(); cherry(-3.25, 103.2)

# ------------------------------------------------------------------ the shot's character: a card that plays drawn frames
if opt('--cast'):
    import cast_card; cast_card.add(sc, opt('--cast'), opt('--pose', 'walk'), tuple(map(float, opt('--at').split(','))), tuple(map(float, opt('--to', opt('--at')).split(','))), float(opt('--height', 1.72)), '--mirror' in A, int(opt('--first', 1)), int(opt('--last', 72)))
if V2: light_pass()

cam = bpy.data.objects['BM town/main_avenue']; sc.camera = cam
if opt('--cam'):
    x, y, z, tx, ty, tz, lens = map(float, opt('--cam').split(',')); cam.animation_data_clear(); cam.location = (x, y, z); cam.data.lens = lens; cam.rotation_euler = (Vector((tx, ty, tz)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9; sc.cycles.samples = int(opt('--samples', 12 if V2 else 6)); sc.cycles.transparent_max_bounces = 48; sc.render.use_persistent_data = True
vl = sc.view_layers[0]; vl.use_pass_z = vl.use_pass_normal = vl.use_pass_object_index = True
ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32' if not V2 else '32'
import ink_post
if V2: import post_v2
a, b = map(int, opt('--frames', '36-36').split('-')); print('ready', round(time.time() - t0), flush=True)
for f in range(a, b + 1, int(opt('--step', 1))):
    sc.frame_set(f)
    if 'cam' in bpy.data.objects: c = bpy.data.objects['cam']; c.animation_data_clear(); c.matrix_world = cam.matrix_world.copy()
    bpy.context.view_layer.update(); out = A[1] if a == b else os.path.join(A[1], f'{f:04d}.jpg'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    ex = out[:-4] + '.exr'; sc.render.filepath = ex; bpy.ops.render.render(write_still=True)
    if V2: post_v2.paint(ex, out, f)
    else: ink_post.ink(ex, out, f, sky='bokashi', mist=0.3, birds=2)
    if '--keep' not in A: os.remove(ex)
    print('frame', f, round(time.time() - t0), flush=True)
