"""3D people for the filmed town. A figure is modelled from a pose: every garment is a loft that is worked out again for each
frame (so cloth hangs from the arms and legs instead of being bent like rubber), head, hands and feet are sculpted solids.
Everything carries its painted colours per vertex and goes through the same light and brush pass as the town (look.py, paint.py).

    fig = Samurai(collection)              # builds the meshes once
    fig.pose(P.walk(t), matrix)            # t in cycles; writes the vertices for this frame
    fig.face('calm')                       # one of the painted faces in FACES

Figure space: metres, feet at z = 0, facing -Y, +X is the figure's own left. Never imports inklib (that would wipe the open file)."""
import math, os, numpy as np, bpy
from mathutils import Matrix
from skimage.measure import marching_cubes
f32 = np.float32
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.environ.get('INK_P3D', os.path.join(HERE, 'p3d_cache'))
INDEX = 19100      # pass index of the parts: 19100 + 100 per person + part, so paint.py draws a fine line where one part meets another

# ------------------------------------------------------------------ little maths
def V(*a): return np.array(a, float)
def unit(a): a = np.asarray(a, float); return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def lerp(a, b, t): return a + (b - a) * t
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]
def frame(x, up):     # rotation whose first column is x and whose third leans to up
    x = unit(x); y = unit(np.cross(up, x)); return np.stack([x, y, np.cross(x, y)], 1)
def table(rows, z):   # smooth interpolation of a table of cross-sections
    r = np.array(rows, float); i = np.clip(np.searchsorted(r[:, 0], z) - 1, 0, len(r) - 2); t = np.clip((z - r[i, 0]) / (r[i + 1, 0] - r[i, 0]), 0, 1); d = np.gradient(r[:, 1:], r[:, 0], axis=0); h = (r[i + 1, 0] - r[i, 0])[..., None]; t = t[..., None]
    return (2 * t**3 - 3 * t**2 + 1) * r[i, 1:] + (t**3 - 2 * t**2 + t) * h * d[i] + (-2 * t**3 + 3 * t**2) * r[i + 1, 1:] + (t**3 - t**2) * h * d[i + 1]
def spline(pts, n):   # Catmull-Rom through points
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, len(p) - 3 - 1e-6, n); i = u.astype(int); t = (u - i)[:, None]; a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
def ik(a, c, l1, l2, pole):   # two bones from a to c; the joint leans to pole
    d = c - a; L = np.linalg.norm(d); L2 = min(L, (l1 + l2) * 0.9995); d = d / (L + 1e-9); c = a + d * L2; x = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = math.sqrt(max(l1 * l1 - x * x, 0)); p = pole - (pole @ d) * d
    return a + d * x + unit(p) * h, c

# ------------------------------------------------------------------ sculpting with distance fields
def ell(p, c, r, R=None):
    q = p - np.array(c, f32); q = q @ np.asarray(R, f32) if R is not None else q; r = np.array(r, f32); k = np.linalg.norm(q / r, axis=-1); return k * (k - 1) / (np.linalg.norm(q / r**2, axis=-1) + 1e-9)
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = np.array(a, f32), np.array(b, f32); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def rbox(p, c, h, r, R=None):
    q = p - np.array(c, f32); q = q @ np.asarray(R, f32) if R is not None else q; q = np.abs(q) - (np.array(h, f32) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def su(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)     # smooth union
def sd(a, b, k): return -su(-a, b, k)                                                                  # a with b smoothly cut away
def sculpt(name, f, lo, hi, step):
    """Mesh of f(p) = 0, kept in a cache folder (the shape only depends on this file)."""
    import hashlib; key = hashlib.md5(open(__file__, 'rb').read()).hexdigest()[:10]; fn = f'{CACHE}/{name}_{key}.npz'
    if os.path.exists(fn): d = np.load(fn); return d['v'], d['f']
    ax = [np.arange(lo[i], hi[i] + step, step, dtype=f32) for i in range(3)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); vol = np.concatenate([f(s) for s in np.array_split(g, 24)], 0)
    v, fa, _, _ = marching_cubes(vol, 0.0, spacing=(step,) * 3, gradient_direction='ascent'); v = v + np.array(lo); t = v[fa]; fa = fa if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > 0 else fa[:, ::-1]; os.makedirs(CACHE, exist_ok=True); np.savez(fn, v=v.astype(f32), f=fa.astype(np.int32)); return v, fa

# ------------------------------------------------------------------ colours (sRGB, painted per vertex)
SKIN, SKIN_SH, BLUSH, PATE = V(.945, .765, .625), V(.80, .55, .45), V(.93, .60, .50), V(.70, .665, .655)
HAIR, HAIR_HI, WHITE = V(.115, .10, .125), V(.27, .26, .34), V(.965, .945, .90)
NAVY, NAVY_D, RED, GREY, GREY_D = V(.245, .285, .395), V(.14, .16, .25), V(.77, .19, .145), V(.60, .585, .575), V(.36, .345, .37)
STRAW, LACQ, GOLD = V(.80, .66, .41), V(.17, .085, .085), V(.82, .63, .28)

# ------------------------------------------------------------------ head, hair, hands, feet
KNOT = V(0, .078, .083)
def f_head(p):
    X = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)     # symmetric: one side is enough
    d = ell(p, (0, .016, .034), (.0785, .097, .088)); d = su(d, ell(p, (0, -.020, -.020), (.0655, .074, .080)), .03)
    d = su(d, ell(p, (0, -.036, -.072), (.0400, .046, .036)), .028); d = su(d, ell(p, (0, -.0655, -.0985), (.019, .0165, .0145)), .022)
    d = su(d, cap(X, (.050, .006, -.046), (.022, -.044, -.0905), .0145), .020)            # jaw line
    d = su(d, ell(X, (.041, -.060, -.022), (.024, .022, .022)), .025)                   # cheekbones
    d = su(d, cap(X, (.013, -.0855, .0225), (.050, -.0665, .0235), .0088), .014)        # brow
    d = sd(d, ell(X, (.0325, -.0985, .0005), (.0175, .0135, .0105)), .014)              # eye sockets
    d = su(d, ell(X, (.0320, -.0700, .0000), (.0175, .0150, .0125)), .006)              # eyeballs under the lids
    d = su(d, cap(p, (0, -.0860, .0160), (0, -.1040, -.0285), .0060, .0085), .012); d = su(d, ell(X, (.0095, -.0975, -.0325), (.0072, .0090, .0062)), .006)     # nose
    d = su(d, ell(p, (0, -.0885, -.0592), (.0220, .0080, .0042)), .006); d = su(d, ell(p, (0, -.0868, -.0680), (.0165, .0082, .0050)), .006); d = sd(d, ell(p, (0, -.0985, -.0635), (.022, .0055, .0011)), .003)     # lips
    ear = ell(X, (.0815, .012, -.010), (.0085, .0195, .0310), rot('z', 18) @ rot('x', 10)); ear = sd(ear, ell(X, (.0905, .008, -.007), (.0065, .0115, .0195), rot('z', 18) @ rot('x', 10)), .005); d = su(d, ear, .006)
    return su(d, cap(p, (0, .026, -.060), (0, .037, -.215), .0455, .053), .012)
def f_hair(p):
    X = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); q = p - KNOT; q = q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-6)
    phi = np.arctan2(q[..., 0], -q[..., 2] - .25 * q[..., 1]); groove = .0011 * np.sin(phi * 34) + .0008 * np.sin(phi * 61 + 1)       # combed to the knot
    d = ell(p, (0, .017, .032), (.0885, .1065, .0955)); d = su(d, ell(p, (0, .082, -.026), (.058, .036, .046)), .035); d = su(d, ell(X, (.070, .020, .022), (.0245, .058, .045)), .02); d = d + groove
    pate = cap(p, (0, -.10, .125), (0, .030, .150), .078, .064); d = sd(d, pate, .010)                       # shaved crown
    front = (p[..., 1] + .034 + .20 * np.maximum(p[..., 2] - .01, 0) + .35 * np.maximum(-p[..., 2] - .010, 0)); d = sd(d, front, .006)        # hairline at the temples
    d = sd(d, ell(X, (.092, .010, -.022), (.030, .0245, .0330)), .006); d = np.maximum(d, -(p[..., 2] + .078 - .25 * np.maximum(.05 - p[..., 1], 0) * 1.6))        # room for the ear, nape
    k = cap(p, (0, .095, .070), (0, .078, .112), .0165, .0125); k = su(k, cap(p, (0, .078, .112), (0, .040, .1300), .0125, .0145), .008); k = su(k, cap(p, (0, .040, .1300), (0, -.030, .1215), .0145, .0165), .010)       # the folded queue
    k = np.maximum(k, -(p[..., 1] + .034)) + .0009 * np.sin(p[..., 0] * 1500); return np.minimum(d, k)
def f_tie(p): return np.minimum(cap(p, (0, .0835, .0985), (0, .0800, .1070), .0168), cap(p, (0, .0600, .1190), (0, .0545, .1220), .0165))
FING = [(.084, .026, 5, .072, .0090), (.088, .0075, 1, .080, .0094), (.085, -.0110, -3, .074, .0090), (.078, -.0285, -9, .059, .0080)]      # base x, y, splay, length, radius
HANDS = {   # curl of the four fingers (degrees per joint), thumb (swing, curl)
    'rest': ([20, 25, 30, 34], (32, 12)), 'open': ([5, 3, 4, 8], (48, 4)), 'point': ([2, 78, 82, 84], (22, 45)), 'grip': ([66, 70, 72, 74], (20, 50)), 'fist': ([80, 82, 82, 84], (16, 58)) }
def f_hand(kind):
    curl, (tsw, tcu) = HANDS[kind]; segs = []
    for (bx, by, sp, L, r), cu in zip(FING, curl):
        b = V(bx, by, 0); a = 0.0
        for i, (fr, k) in enumerate(((.46, .8), (.30, 1.15), (.24, .8))):
            a += cu * k; d = rot('z', sp) @ rot('y', a) @ V(1, 0, 0); e = b + d * L * fr; segs.append((b, e, r * (1 - .09 * i), r * (1 - .09 * (i + 1)))); b = e
    b = V(.024, .026, -.004); a = 0
    for fr, k in ((.40, .3), (.33, 1), (.27, 1)): a += tcu * k; d = rot('z', tsw - a * .55) @ rot('y', 14 + a * .55) @ V(1, 0, 0); e = b + d * .078 * fr; segs.append((b, e, .0128 - .0015 * len(segs) * 0, .0100)); b = e
    def f(p):
        d = rbox(p, (.046, -.001, 0), (.043, .0375, .0135), .0132); d = su(d, cap(p, (-.05, 0, 0), (.02, 0, 0), .0255, .0235), .022); d = su(d, ell(p, (.030, .021, -.007), (.029, .015, .013)), .014)
        fi = None
        for i, s in enumerate(segs):
            c = cap(p, *s); j = i // 3
            if i % 3 == 0: cur = c
            else: cur = su(cur, c, .004)
            if i % 3 == 2: fi = cur if fi is None else np.minimum(fi, cur); d = su(d, cur, .009) if j == 4 else d
        four = None
        for j in range(4):
            c = np.minimum.reduce([cap(p, *segs[j * 3 + i]) for i in range(3)]); four = c if four is None else su(four, c, .0016)
        return su(d, four, .008)
    return f
def f_foot(p):     # tabi sock with the split toe; ankle joint at the origin, sole at z = -.085, toes to -Y
    d = cap(p, (0, .012, .10), (0, .012, -.030), .043, .038); d = su(d, ell(p, (0, .036, -.052), (.033, .036, .033)), .03); d = su(d, cap(p, (0, -.010, -.035), (-.002, -.100, -.062), .036, .026), .035)
    toe = lambda s: np.minimum(ell(p, (.021, -.128, -.0655), (.0165, .036, .0175)), 9); big = toe(1); rest = ell(p, (-.0165, -.114, -.0665), (.0235, .041, .0165)); d = su(su(d, big, .022), rest, .022); d = sd(d, cap(p, (.0045, -.185, -.055), (.0045, -.118, -.055), .0022), .006)
    return np.maximum(d, -(p[..., 2] + .085))

# ------------------------------------------------------------------ mesh builders: a part = vertices, faces, colours
def grid_faces(n, m, closed=True):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if closed else m - 1), indexing='ij'); j2 = (j + 1) % m; a = i * m; return np.stack([a + j, a + j2, a + m + j2, a + m + j], -1).reshape(-1, 4)
class Part:
    def __init__(s, name, faces, col, idx, smooth=True, mat=None, coll=None):
        s.n = len(col); me = bpy.data.meshes.new('p3_' + name); fc = np.asarray(faces, np.int32); k = fc.shape[1]
        me.vertices.add(s.n); me.loops.add(fc.size); me.polygons.add(len(fc)); me.loops.foreach_set('vertex_index', fc.ravel()); me.polygons.foreach_set('loop_start', np.arange(len(fc), dtype=np.int32) * k)
        me.polygons.foreach_set('use_smooth', np.full(len(fc), smooth)); me.update(calc_edges=True); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.clip(np.asarray(col, float), 0, 1); c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        at.data.foreach_set('color', np.c_[c, np.ones(s.n)].astype(f32).ravel()); me.materials.append(mat or material()); s.me = me; s.ob = bpy.data.objects.new('p3_' + name, me); s.ob.pass_index = INDEX + idx; (coll or bpy.context.scene.collection).objects.link(s.ob)
    def set(s, v): s.me.vertices.foreach_set('co', np.asarray(v, f32).ravel()); s.me.update()
def material(name='p3_paint', image=None):
    """Colours come from the vertices (and a painted face on top), with a faint wash in them, like the town's ink materials."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; src = at.outputs['Color']
    if image:
        uv = N.new('ShaderNodeUVMap'); tx = N.new('ShaderNodeTexImage'); tx.image = image; tx.label = 'face'; tx.extension = 'CLIP'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(uv.outputs[0], tx.inputs[0]); L.new(tx.outputs['Alpha'], mx.inputs['Factor']); L.new(src, mx.inputs['A']); L.new(tx.outputs['Color'], mx.inputs['B']); src = mx.outputs['Result']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 3; mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .94; mr.inputs['To Max'].default_value = 1.05
    mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1; L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], mr.inputs['Value']); L.new(src, mu.inputs['A']); L.new(mr.outputs[0], mu.inputs['B']); L.new(mu.outputs['Result'], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface']); return m

# ------------------------------------------------------------------ the clothed body
TORSO = [(.78, .158, .122, .004, 2.2), (.90, .150, .114, .004, 2.2), (.98, .147, .110, .002, 2.2), (1.10, .160, .120, .000, 2.3), (1.22, .172, .124, .002, 2.4), (1.30, .170, .114, .008, 2.3), (1.355, .140, .096, .014, 2.1), (1.400, .096, .079, .018, 2.0), (1.435, .070, .066, .021, 2.0), (1.47, .060, .060, .023, 2.0)]
def torso_pt(th, z, off=0.0):    # th 0 = front, + to the figure's left; rest pose
    r = table(TORSO, z); n = r[..., 3]; c, s = np.cos(th), np.sin(th); k = (np.abs(c)**n + np.abs(s)**n)**(-1 / n); x = (r[..., 0] + off) * k * s; y = r[..., 2] - (r[..., 1] + off) * k * c; return np.stack([x, y, z], -1)
def front_pt(x, z, off):         # the point of the chest at this x
    r = table(TORSO, z); u = np.clip(np.abs(x) / (r[..., 0] + off), 0, .999); y = r[..., 2] - (r[..., 1] + off) * (1 - u**r[..., 3])**(1 / r[..., 3]); return np.stack([x, y, z], -1)
class Pose:
    """Joints of one moment. arms / legs: index 0 = right (-X), 1 = left (+X)."""
    def __init__(s, hip=(0, 0, 0), pelvis=0, lean=2, twist=0, side=0, head=(0, 0, 0), wrist=None, elbow=None, hand=('rest', 'rest'), palm=None, foot=None, sway=(0, 0), breath=0):
        s.hip, s.pelvis, s.lean, s.twist, s.side, s.head, s.hand, s.sway, s.breath = np.array(hip, float), pelvis, lean, twist, side, head, hand, sway, breath
        s.wrist = wrist or [(-.055, -.045, -.500), (.055, -.045, -.500)]; s.elbow = elbow or [(-.35, 1, -.2), (.35, 1, -.2)]; s.palm = palm or [None, None]; s.foot = foot or [((-.095, .01, 0), 0, 7), ((.095, -.02, 0), 0, 7)]      # foot: place, heel lift in degrees, turned out
        s.solve()
    def solve(s):
        s.Rp = rot('z', s.pelvis); s.Rc = rot('z', s.twist) @ rot('x', s.lean) @ rot('y', s.side); s.P0 = V(0, 0, .88) + s.hip
        s.neck = s.bend(V(0, .021, 1.43)); s.Rh = rot('z', s.twist * .4 + s.head[0]) @ rot('x', s.head[1] + s.lean * .3) @ rot('y', s.head[2]); s.J = []
        for i, sg in enumerate((-1, 1)):
            sh = s.bend(V(sg * .148, .010, 1.318)); w = sh + s.Rc @ np.array(s.wrist[i], float); e, w = ik(sh, w, .270, .245, s.Rc @ np.array(s.elbow[i], float)); s.J.append((sh, e, w))
        s.K = []
        for i, sg in enumerate((-1, 1)):
            (pl, lift, out) = s.foot[i]; Rf = rot('z', sg * out + s.pelvis * .5) @ rot('x', lift); toe = V(0, -.105, 0); a = np.array(pl, float) + rot('z', sg * out) @ toe + Rf @ (V(0, .105, .103)); hp = s.P0 + s.Rp @ V(sg * .088, 0, -.02); k, a2 = ik(hp, a, .386, .380, rot('z', sg * out * .8) @ V(0, -1, .1)); s.K.append((hp, k, a, Rf))
    def bend(s, p):      # rest-pose points of the trunk to this pose: the spine turns smoothly from hips to chest
        p = np.asarray(p, float); t = ss(p[..., 2], .92, 1.24)[..., None]; q = p - V(0, 0, .88); a, b = q @ s.Rp.T, V(0, 0, .10) + (q - V(0, 0, .10)) @ s.Rc.T; b = b + np.stack([np.zeros(q.shape[:-1]), -s.breath * .004 * ss(p[..., 2], 1.05, 1.25) * (p[..., 1] < 0), np.zeros(q.shape[:-1])], -1); return s.P0 + a * (1 - t) + b * t

NT, MT = 90, 144
def torso(P):
    z = np.linspace(.86, 1.462, NT)[:, None].repeat(MT, 1); th = (np.arange(MT) / MT * 2 * np.pi - np.pi)[None].repeat(NT, 0); fold = np.zeros_like(z)
    for a, z0, sl, w, am in ((.55, 1.06, .55, .030, .006), (-.6, 1.07, -.5, .028, .006), (.95, 1.12, .8, .032, .005), (-1.0, 1.13, -.8, .030, .005), (2.4, 1.10, .5, .035, .006), (-2.4, 1.12, -.5, .035, .006)): fold += am * np.exp(-((z - z0 - sl * .20 * (th - a)) / w)**2) * np.exp(-((th - a) / .55)**2)      # cloth pulled into the sash
    return P.bend(torso_pt(th, z, .010 + fold)), th, z
def strip(P, path, w, thick, up=None, taper=None):
    """A flat band of cloth along points that lie on the trunk (collars)."""
    n = len(path); T = unit(np.gradient(path, axis=0)); c = path.copy(); c[:, 0] = 0; c[:, 1] = .02; N = unit(path - c); N = unit(N - (N * T).sum(-1, keepdims=True) * T); W = np.cross(T, N); w = w * (taper if taper is not None else np.ones(n)); prof = [(-.5, 0), (-.5, .7), (-.42, 1), (.42, 1), (.5, .7), (.5, 0)]
    return P.bend(np.stack([path + W * (w * a)[:, None] + N * thick * b for a, b in prof], 1).reshape(-1, 3))
def collar_path(sg, off, dx=0.0, end=.985, n=70):
    back = [torso_pt(np.array(math.radians(a)) * sg, np.array(z), off) for a, z in ((180, 1.440), (140, 1.440), (105, 1.434), (80, 1.424))]
    fr = [front_pt(np.array(sg * (x + dx)), np.array(z), off + .003) for x, z in ((.066, 1.395), (.052, 1.345), (.030, 1.275), (.000, 1.200), (-.036, 1.125), (-.072, 1.050), (-.098, end))]; return spline(back + fr, n)
NS, MS = 74, 64
def sleeve(P, i):
    sg = (-1, 1)[i]; S, E, W = P.J[i]; inn = P.bend(V(sg * .085, .014, 1.352)); u = np.linspace(0, 1, NS); seg = np.linalg.norm(E - S), np.linalg.norm(W - E); c = spline([inn, S + (0, 0, .004), lerp(S, E, .55), lerp(E, lerp(S, W, .5), .10), lerp(E, W, .50), lerp(E, W, .86)], NS); a = unit(np.gradient(c, axis=0))
    g = V(0, 0, -1.0); m = g - (a @ g)[:, None] * a; k = 1 - np.linalg.norm(m, axis=1, keepdims=True); back = P.Rc @ V(sg * .10, 1, 0); lag = P.sway[i]; D = m + k * (.62 * back + .50 * g) + V(0, 1, 0) * lag; kk = np.array([1, 2, 4, 6, 4, 2, 1.]) / 20; D = np.stack([np.convolve(np.pad(D[:, j], 3, 'edge'), kk, 'valid') for j in range(3)], 1); D = unit(D); B = unit(np.cross(a, D)); A2 = np.cross(D, B)
    r = np.interp(u, [0, .18, .45, .75, 1], [.040, .062, .060, .057, .058]); d = np.interp(u, [0, .16, .34, .60, 1], [.045, .060, .125, .225, .285]); v = np.arange(MS) / MS; h = np.empty((NS, MS)); w = np.empty((NS, MS)); q = v * 2 % 1; side = np.where(v < .5, 1, -1)
    for j in range(MS):
        t = q[j] if side[j] > 0 else 1 - q[j]        # 0 = top of the arm, 1 = bottom edge of the bag
        an = np.clip(t / .35, 0, 1) * np.pi / 2; b = np.clip((t - .35) / .65, 0, 1); h[:, j] = np.where(t < .35, -r * np.cos(an), d * b); w[:, j] = side[j] * np.where(t < .35, r * np.sin(an), r * (1 - b)**.75 * .92 + .010 * (b < 1) * ss(1 - b, 0, .12) + (r * .08) * (1 - b))
    U = u[:, None]; hh = h / (d[:, None] + 1e-6); amp = ss(U, .10, .45) * ss(hh, -.25, .35) * (1 - .55 * ss(hh, .75, 1.0)); fold = .013 * np.sin(U * 15 - hh * 4.4 + sg) + .008 * np.sin(U * 26 - hh * 7 + 2.0 * sg); w = w + fold * amp; pin = .010 * np.exp(-((U - .52) / .035)**2) - .008 * np.exp(-((U - .58) / .03)**2) + .008 * np.exp(-((U - .45) / .03)**2); w = w + pin * np.sign(w) * ss(-hh, -.6, .2)
    p = c[:, None] + D[:, None] * h[..., None] + B[:, None] * w[..., None]; rim = p[-1]; ce = c[-1] + D[-1] * .10; ins = np.stack([rim + (ce - rim) * .035 - a[-1] * .001, rim + (ce - rim) * .05 - a[-1] * .008, rim + (ce - rim) * .55 - a[-1] * .16]); shade = np.vstack([(fold * amp * np.sign(w)), np.zeros((3, MS))]); return np.concatenate([p, ins]), shade, (c, a, D, B)
NH, MH = 96, 220
_H = {}
def hakama(P, i):
    """One wide trouser leg with knife pleats in front and soft folds behind; the hem trails behind the step."""
    sg = (-1, 1)[i]; hp, kn, an, Rf = P.K[i]; t = np.linspace(0, 1, NH); top = P.P0 + P.Rp @ V(sg * .050, .004, .058); lagv = V(0, P.sway[2 + i] if len(P.sway) > 2 else 0, 0)
    low = lerp(kn, an, .5) + lagv * .5; hem = V(an[0], an[1] + .012, max(an[2] - .020, .066)) + lagv; mid = lerp(top, kn, .55); c = spline([top, P.P0 + P.Rp @ V(sg * .078, .004, -.10), mid * .5 + lerp(top, hem, .36) * .5, lerp(kn, lerp(top, hem, .56), .35), low, hem], NH); T = unit(np.gradient(c, axis=0))
    yaw = P.Rp @ rot('z', sg * 5); fx = np.repeat((yaw @ V(1, 0, 0))[None], NH, 0); fx = unit(fx - (fx * T).sum(-1, keepdims=True) * T); fy = np.cross(T, fx) * 1.0; fy = np.where((fy @ (yaw @ V(0, 1, 0)))[:, None] < 0, -fy, fy)
    rx = np.interp(t, [0, .10, .25, .6, 1], [.108, .122, .134, .150, .172]); ry = np.interp(t, [0, .10, .25, .6, 1], [.123, .134, .142, .162, .190]); th = np.arange(MH) / MH * 2 * np.pi - np.pi; TH = th[None].repeat(NH, 0)
    if i not in _H:
        x = np.sin(th) * sg; f = (np.cos(th) > -.10); edges = np.array([-1.02, -.60, -.22, .16, .52, .86, 1.02]); k = np.clip(np.searchsorted(edges, x) - 1, 0, 5); q = (x - edges[k]) / (edges[k + 1] - edges[k]); knife = np.where(f, 1 - q**1.0 - .5 + .55 * np.exp(-((q - .0) / .10)**2) * 0, .55 * np.sin(th * 7 + sg) + .35 * np.sin(th * 11 + 2)); kk = np.exp(-np.arange(-4, 5)**2 / 3.2); kk /= kk.sum(); knife = np.convolve(np.pad(knife, 4, 'wrap'), kk, 'valid'); _H[i] = knife, q, f
    knife, q, f = _H[i]; A = np.interp(t, [0, .05, .3, 1], [.0025, .006, .012, .021])[:, None]; soft = .010 * np.sin(TH * 3 + t[:, None] * 5 + sg) * ss(t, .2, .9)[:, None] + .006 * np.sin(TH * 5 - t[:, None] * 9 + 2 * sg) * ss(t, .35, .8)[:, None]
    n = 2.5; co, si = np.cos(TH), np.sin(TH); k = (np.abs(co)**n + np.abs(si)**n)**(-1 / n); R = A * knife + soft; p = c[:, None] + fx[:, None] * ((rx[:, None] + R) * k * si)[..., None] - fy[:, None] * ((ry[:, None] + R) * k * co)[..., None]; p[..., 2] += (.010 * np.cos(TH - .3) - .006 * np.sin(TH * 5))* ss(t, .8, 1)[:, None]
    # nothing may poke through: push the cloth out round the knee
    kv = p - kn; dist = np.linalg.norm(kv, axis=-1, keepdims=True); p = p + kv / (dist + 1e-6) * np.clip(.078 - dist, 0, 1); p[..., 2] = np.maximum(p[..., 2], .030); rim = p[-1]; ce = rim.mean(0); ins = np.stack([rim + (ce - rim) * .03 + (0, 0, .002), rim + (ce - rim) * .10 + (0, 0, .035), rim + (ce - rim) * .55 + (0, 0, .06)]); return np.concatenate([p, ins])
def tube(path, r, ell_=(1, 1), up=V(0, 0, 1), m=16, cap_=True):
    path = np.asarray(path, float); n = len(path); T = unit(np.gradient(path, axis=0)); B = unit(np.cross(T, up)); N = np.cross(B, T); a = np.arange(m) / m * 2 * np.pi; r = np.broadcast_to(r, n)[:, None, None]; return (path[:, None] + r * (B[:, None] * np.cos(a)[None, :, None] * ell_[0] + N[:, None] * np.sin(a)[None, :, None] * ell_[1])).reshape(-1, 3)

FACES = ('calm', 'blink', 'talk', 'stern', 'smile', 'shock')
class Samurai:
    parts = None
    def __init__(s, coll=None, faces=None, scale=1.0, num=0):
        s.c = coll; s.q = {}; s.k = scale; mk = lambda n, f, c, i, **k: s.q.setdefault(n, Part(n, f, c, i + 100 * num, coll=coll, **k)); s.lo = {}
        # head: skin with painted blush, stubble on the shaved crown, darker in the folds
        v, f = sculpt('head', f_head, (-.105, -.125, -.225), (.105, .125, .135), .0016); x, y, z = v.T; col = np.repeat(SKIN[None], len(v), 0); mixin = lambda c, w: col.__setitem__(slice(None), col * (1 - w[:, None]) + c * w[:, None])
        mixin(BLUSH, .55 * np.exp(-((np.abs(x) - .044) / .020)**2 - ((z + .030) / .016)**2) * (y < -.03)); mixin(BLUSH, .45 * np.exp(-((np.abs(x) - .083) / .012)**2 - ((z + .010) / .03)**2)); mixin(BLUSH, .35 * np.exp(-(x / .012)**2 - ((z + .030) / .010)**2) * (y < -.09))
        mixin(SKIN_SH, .60 * ss(-z, .100, .135) * (1 - .45 * ss(-z, .15, .20))); mixin(V(.80, .47, .385), .62 * ss(-(np.hypot(x / .0215, np.minimum((z + .0630) / .0098, 9))), -1.0, -.72) * (y < -.080) * 1.0); d = cap(v.astype(f32), (0, -.10, .125), (0, .030, .150), .078, .064); mixin(PATE, .85 * ss(-d, -.004, .008) * ss(z, .035, .055))
        img = None
        if faces: s.faces = {n: bpy.data.images.load(f'{faces}/{n}.png', check_existing=True) for n in FACES if os.path.exists(f'{faces}/{n}.png')}; img = s.faces['calm']
        s.lo['head'] = v; s.soft = unit(np.c_[x, (y + .0) * .95 - .012, (z + .010) * .55]); s.softw = (.62 * (y < .03) * ss(z, -.130, -.095))[:, None]; h = mk('head', f, col, 0, mat=material('p3_face', img)); uv = h.me.uv_layers.new(name='UVMap'); li = np.empty(len(h.me.loops), np.int32); h.me.loops.foreach_get('vertex_index', li); front = np.where(y < -.03, 0, 5); uv.data.foreach_set('uv', np.c_[(x / .20 + .5 + front)[li], ((z + .0125) / .20 + .5)[li]].astype(f32).ravel())
        v, f = sculpt('hair', f_hair, (-.115, -.075, -.095), (.115, .135, .155), .0016); q = unit(v - KNOT); ph = np.arctan2(q[:, 0], -q[:, 2] - .25 * q[:, 1]); st = .5 + .5 * np.sin(ph * 34 - 1.0); hi = np.exp(-((v[:, 2] - .040) / .016)**2) * ss(np.abs(v[:, 0]), .04, .07) * (.35 + .65 * st); s.lo['hair'] = v; mk('hair', f, HAIR + (HAIR_HI - HAIR) * (np.clip(hi + .10 * st, 0, 1))[:, None], 1)
        v, f = sculpt('tie', f_tie, (-.03, .02, .07), (.03, .12, .15), .0014); s.lo['tie'] = v; mk('tie', f, np.repeat(WHITE[None], len(v), 0), 2)
        # hands of every kind, left; the right one is its mirror image
        s.hands = {}
        for kd in HANDS:
            v, f = sculpt('hand_' + kd, f_hand(kd), (-.06, -.075, -.125), (.19, .110, .045), .0017); d = SKIN[None] + (BLUSH - SKIN) * (.40 * ss(v[:, 0], .09, .16))[:, None]
            for i in (0, 1): s.hands[kd, i] = v * (1, (-1, 1)[i], 1); mk(f'hand_{kd}{i}', f[:, ::-1] if i == 0 else f, d, 3 + i)
        v, f = sculpt('foot', f_foot, (-.06, -.18, -.09), (.06, .09, .13), .0022)
        for i in (0, 1): s.lo['foot', i] = v * ((-1, 1)[i], 1, 1); mk(f'foot{i}', f[:, ::-1] if i == 0 else f, WHITE + (V(.80, .78, .80) - WHITE) * ss(-v[:, 2], .05, .085)[:, None], 5 + i)
        # sandals: straw sole with a dark edge, red thong
        a = np.arange(64) / 64 * 2 * np.pi; sx = .046 * np.sign(np.cos(a)) * np.abs(np.cos(a))**.75 * (1 + .10 * np.sin(-a)); sy = -.045 + .142 * np.sin(a); ring = lambda k, z: np.c_[sx * k, -.045 + (sy + .045) * k, np.full(64, z)]; so = np.concatenate([ring(.0, -.0855), ring(.6, -.0855), ring(.95, -.0855), ring(1, -.0875), ring(1, -.0935), ring(1, -.103), ring(.9, -.103)]); cs = np.repeat(np.array([STRAW, STRAW, STRAW, STRAW * .86, STRAW * .62, V(.30, .20, .15), V(.3, .2, .15)]), 64, 0)
        st = [np.concatenate([tube(spline([(.0045, -.120, -.086), (.0045, -.112, -.045), (sg * .030, -.075, -.032), (sg * .0445, -.030, -.070), (sg * .044, -.020, -.088)], 26), .0062, (1, .75), V(0, 1, .3), 10) for sg in (-1, 1)])]
        for i in (0, 1): m = ((-1, 1)[i], 1, 1); s.lo['sole', i] = so * m; mk(f'sole{i}', grid_faces(7, 64), cs, 7 + i); s.lo['strap', i] = st[0] * m; gf = grid_faces(26, 10); mk(f'strap{i}', np.r_[gf, gf + 260], np.repeat(RED[None], 520, 0), 9 + i)
        # kimono, collars, sash
        P = Pose(); v, th, z = torso(P); xr = torso_pt(th, z, .01)[..., 0]; gf = grid_faces(NT, MT); vline = np.where(np.abs(th) < 1.5, 1.205 + np.abs(xr + .002) * 3.55, 9); keep = ((z < vline) & (z < 1.418)).ravel(); gf = gf[keep[gf].any(1)]; base = NAVY[None, None] * (1 - .10 * ss(np.abs(th), 1.2, 2.2))[..., None]; mk('kimono', gf, base.reshape(-1, 3), 11)
        z2 = np.linspace(1.12, 1.47, 40)[:, None].repeat(72, 1); t2 = (np.arange(72) / 72 * 2 * np.pi - np.pi)[None].repeat(40, 0); s.chest = torso_pt(t2, z2, -.002); mk('chest', grid_faces(40, 72), (SKIN + (SKIN_SH - SKIN) * (.55 * ss(z2, 1.395, 1.44))[..., None]).reshape(-1, 3), 12); gs = grid_faces(70, 6, False)
        for n, sg, off, dx, w, c, k in (('under0', -1, .004, -.013, .030, WHITE, 13), ('under1', 1, .006, -.013, .030, WHITE, 14), ('eri0', -1, .010, .004, .044, NAVY_D, 15), ('eri1', 1, .015, .004, .044, NAVY_D, 16)): s.lo[n] = collar_path(sg, off, dx), w; mk(n, gs, np.repeat(c[None], 420, 0), k)
        z3 = np.linspace(.925, 1.035, 26)[:, None].repeat(120, 1); t3 = (np.arange(120) / 120 * 2 * np.pi - np.pi)[None].repeat(26, 0); e = (z3 - .98) / .055; s.obi = torso_pt(t3, z3, .024 * (1 - np.abs(e)**6 * .5) + .0022 * np.sin(z3 * 210 + 1.6 * np.sin(t3 * 2)) + .002 * np.sin(z3 * 120 + t3 * 3)); mk('obi', grid_faces(26, 120), (RED[None, None] * (1 - .20 * (.5 + .5 * np.sin(z3 * 210 + 1.6 * np.sin(t3 * 2) + 1.4)))[..., None]).reshape(-1, 3), 17)
        z4 = np.linspace(.898, .945, 12)[:, None].repeat(120, 1); t4 = (np.arange(120) / 120 * 2 * np.pi - np.pi)[None].repeat(12, 0); s.himo = torso_pt(t4, z4 + .010 * np.cos(t4), .034 - .010 * np.abs((z4 - .9215) / .0235)**4); mk('himo', grid_faces(12, 120), np.repeat((GREY * 1.13)[None], 1440, 0), 18)
        g = np.stack(np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 24), indexing='ij'), -1); zz = lerp(.905, 1.012, g[..., 0]); xx = g[..., 1] * lerp(.105, .070, g[..., 0]); b = front_pt(xx, zz, .034); b[..., 1] = .008 - b[..., 1]; o = b.copy(); o[..., 1] += .012; ed = (np.abs(g[..., 1]) > .9999) | (g[..., 0] > .999) | (g[..., 0] < .001); o[ed, 1] -= .010; s.ita = o; mk('ita', grid_faces(12, 24, False), np.repeat((GREY * 1.08)[None], 288, 0), 23)
        s.bow = [('knot', [(-.020, -.158, .930), (0, -.170, .934), (.022, -.158, .928)], [.013, .022, .013], (1, .8)), ('loopl', [(.012, -.160, .934), (.052, -.166, .952), (.086, -.156, .938), (.050, -.158, .922), (.012, -.158, .926)], .0085, (1.6, .6)), ('loopr', [(-.012, -.160, .934), (-.050, -.166, .950), (-.082, -.156, .934), (-.048, -.158, .920), (-.012, -.158, .926)], .0085, (1.6, .6)), ('taill', [(.008, -.164, .925), (.018, -.172, .870), (.026, -.178, .800), (.030, -.180, .725)], .0125, (1, .30)), ('tailr', [(-.008, -.164, .925), (-.020, -.172, .875), (-.030, -.178, .815), (-.036, -.180, .755)], .0125, (1, .30))]
        for j, (n, p, r, e) in enumerate(s.bow): mk(n, grid_faces(30, 14), np.repeat((GREY * 1.13)[None], 420, 0), 19 + j)
        # sleeves, forearms, trousers
        for i in (0, 1):
            _, sh, _ = sleeve(P, i); c = np.repeat(NAVY[None, None], NS + 3, 0).repeat(MS, 1) * (1 + np.clip(sh, -.02, .02) * 7)[..., None]; c[-3:] = V(.10, .11, .18); c[-3] = WHITE * .97; c[-4:-3] = NAVY * .8; mk(f'sleeve{i}', grid_faces(NS + 3, MS), c.reshape(-1, 3), 24 + i); mk(f'arm{i}', grid_faces(14, 24), np.repeat(SKIN[None], 336, 0), 26 + i)
            hakama(P, i); kn, q, f = _H[i]; c = np.repeat(GREY[None], MH, 0) * (1 + .07 * np.sin(np.arange(MH) / MH * 2 * np.pi * 55))[:, None]; dk = np.where(f, ss(1 - q, .0, .30) * 0 + ss(q, .66, 1.0), ss(-kn, .1, .8)); c = c + (GREY_D - c) * (.62 * dk)[:, None]; C = np.repeat(c[None], NH + 3, 0); C[-3:] = GREY_D * .55; C[:NH] *= (1.06 - .20 * np.linspace(0, 1, NH))[:, None, None]; mk(f'hakama{i}', grid_faces(NH + 3, MH), C.reshape(-1, 3), 28 + i)
        # crests on chest and sleeves
        g = np.linspace(-1, 1, 25); s.mg = np.stack(np.meshgrid(g, g, indexing='ij'), -1).reshape(-1, 2)
        for n, i in (('mon0', 0), ('mon1', 1), ('mon2', 2), ('mon3', 3)): mk(n, grid_faces(25, 25, False), np.repeat(WHITE[None], 625, 0), 30 + i, mat=mon_material())
        for n in ('mon0', 'mon1', 'mon2', 'mon3'): u = s.q[n].me.uv_layers.new(name='UVMap'); li = np.empty(len(s.q[n].me.loops), np.int32); s.q[n].me.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', (s.mg[li] * .5 + .5).astype(f32).ravel())
        s.swords(mk)
    def swords(s, mk):
        """Long and short sword in the sash, edge up. Built along +X of their own space with the guard at 0."""
        s.sw = {}
        for n, L, H, r, k in (('kat', .72, .245, .0165, 40), ('wak', .47, .165, .0145, 50)):
            arc = lambda x: np.c_[x, np.zeros_like(x), .11 * (x - .1)**2 - .0011]; x = np.linspace(.004, L, 70); saya = tube(arc(x), r * np.interp(x, [0, .02, L - .02, L], [1.10, 1.0, .92, .80]), (.72, 1.12), V(0, 0, 1), 28); c = np.repeat(LACQ[None], 70, 0); c[x > L - .035] = GOLD; c[x < .014] = V(.10, .07, .07); mk(n + '_saya', grid_faces(70, 28), np.repeat(c, 28, 0), k)
            x = np.linspace(-H, -.004, 150); mh = 40; hil = tube(arc(x), r * np.interp(x, [-H, -H * .5, 0], [1.03, .92, 1.03]), (.76, 1.05), V(0, 0, 1), mh); U = (x[:, None] / .030); W = np.arange(mh)[None] / mh * 4; dia = (np.abs((U + W) % 1 - .5) + np.abs((U - W) % 1 - .5)) ; c = np.where((dia < .30)[..., None], V(.93, .90, .82), V(.13, .12, .17)); c[(x < -H + .016) | (x > -.012)] = GOLD; mk(n + '_hilt', grid_faces(150, mh), c.reshape(-1, 3), k + 1)
            a = np.arange(40) / 40 * 2 * np.pi; rr = np.array([0, .8, 1, 1, .8, 0]) * r * 2.35; xx = np.array([-.003, -.003, -.0018, .0018, .003, .003]); q = 1 + .06 * np.cos(4 * a); ts = np.stack([np.repeat(xx[:, None], 40, 1), rr[:, None] * np.cos(a) * q * .92, rr[:, None] * np.sin(a) * q], -1).reshape(-1, 3); mk(n + '_tsuba', grid_faces(6, 40), np.repeat(GOLD[None] * .9, 240, 0), k + 2); s.sw[n] = saya, hil, ts
            for m, zc in ((n + '_end', x[0]), (n + '_tip', L)): e = tube(arc(np.array([zc - .004, zc, zc + .004])), [.0, r * (1.02 if m.endswith('end') else .79), 0], (.74, 1.08), V(0, 0, 1), 28); mk(m, grid_faces(3, 28), np.repeat(GOLD[None], 84, 0), k + 3); s.sw[m] = e
    def face(s, n):
        for nd in s.q['head'].me.materials[0].node_tree.nodes:
            if nd.label == 'face': nd.image = s.faces[n]
    def pose(s, P, M=None):
        M = np.eye(4) if M is None else np.array(M, float); k = s.k; out = lambda n, v: s.q[n].set((np.asarray(v).reshape(-1, 3) * k) @ M[:3, :3].T + M[:3, 3]); HS = 1.17
        for n in ('head', 'hair', 'tie'): out(n, P.neck + (s.lo[n] * HS + V(0, -.036, .163)) @ P.Rh.T)
        me = s.q['head'].me; n0 = np.empty(len(s.lo['head']) * 3, f32); me.vertices.foreach_get('normal', n0); R3 = M[:3, :3] / np.linalg.norm(M[:3, 0]); me.normals_split_custom_set_from_vertices(unit(n0.reshape(-1, 3) * (1 - s.softw) + (s.soft @ P.Rh.T @ R3.T) * s.softw).tolist())       # a calm face: light rolls over it, no blotches
        for i in (0, 1):
            S_, E_, W_ = P.J[i]; sg = (-1, 1)[i]; kd = P.hand[i]; fa = unit(W_ - E_); up = P.palm[i]; up = P.Rc @ (np.array(up, float) if up is not None else V(sg * 1.0, -.25, .1)); R = frame(fa, up)        # up = back of the hand
            for h in HANDS: s.q[f'hand_{h}{i}'].ob.hide_render = h != kd
            out(f'hand_{kd}{i}', W_ + (s.hands[kd, i] * .99) @ R.T); out(f'arm{i}', tube(lerp(E_, W_, np.linspace(.15, .99, 14)[:, None]), np.linspace(.038, .0275, 14), (1.05, .95), up, 24)); _, _, an, Rf = P.K[i]
            for n in ('foot', 'sole', 'strap'): out(f'{n}{i}', an + s.lo[n, i] @ Rf.T)
            p, _, (c, a, D, B) = sleeve(P, i); out(f'sleeve{i}', p); out(f'hakama{i}', hakama(P, i))
            j = 17; o = np.sign(B[j] @ (P.Rc @ V(sg, -.35, 0))); u = s.mg * .0235; g = c[j] + a[j] * u[:, 1:2] * 1.0 + D[j] * u[:, :1]; w = np.interp(np.abs(u[:, 0]), [0, .03], [1, .93]) * .0745; col = 0 if o > 0 else MS // 2; grid = p[:NS]; hcoord = D[j]
            pts = grid[8:30].reshape(-1, 3); 
            from scipy.spatial import cKDTree
            side = (grid[8:30] - c[8:30, None]) @ B[j] * o; ok = side.ravel() > .012; T = cKDTree(((pts[ok] - c[j]) @ np.stack([a[j], D[j]], 1))); dd, ii = T.query(np.c_[u[:, 1], u[:, 0] + .010], k=4); wt = 1 / (dd + 1e-4); wt /= wt.sum(1, keepdims=True); hgt = (.5 * (((pts[ok] - c[j]) @ (B[j] * o))[ii] * wt).sum(1) + .5 * ((pts[ok] - c[j]) @ (B[j] * o))[ii].max(1)); out(f'mon{2 + i}', c[j] + a[j] * u[:, 1:2] + D[j] * (u[:, :1] + .010) + (B[j] * o) * (hgt + .0045)[:, None])
            m = s.mg * .0215; out(f'mon{i}', P.bend(front_pt(sg * .098 + m[:, 0], 1.262 + m[:, 1], .0165)))
        out('kimono', torso(P)[0]); out('chest', P.bend(s.chest)); out('obi', P.bend(s.obi)); out('himo', P.bend(s.himo)); out('ita', P.bend(s.ita))
        for n in ('under0', 'under1', 'eri0', 'eri1'): pth, w = s.lo[n]; out(n, strip(P, pth, w, .0055 if n[0] == 'e' else .004))
        sw = (P.sway[4] if len(P.sway) > 4 else 0)
        for n, p, r, e in s.bow: q = np.array(p, float); q[:, 1] += np.clip(.92 - q[:, 2], 0, 1) * sw * -1; path = P.bend(q); path = spline(path, 30); rr = r if np.isscalar(r) else np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, len(r)), r); rr = rr * (np.r_[.02, np.ones(28), .02] if 'tail' in n or n == 'knot' else 1); out(n, tube(path, rr, e, P.Rp @ V(0, -1, .05), 14))
        for n, at, yaw, pit in (('kat', (.118, -.130, .965), 0, 0), ('wak', (.070, -.150, .985), 0, 0)):      # worn at the left hip, hilt forward
            d = unit(P.Rp @ (V(.40, .86, -.30) if n == 'kat' else V(.55, .78, -.26))); R = frame(d, V(0, 0, 1)); o = P.bend(np.array(at)); sa, hi, ts = s.sw[n]
            for m, v in ((n + '_saya', sa), (n + '_hilt', hi), (n + '_tsuba', ts), (n + '_end', s.sw[n + '_end']), (n + '_tip', s.sw[n + '_tip'])): out(m, o + v @ R.T)
def mon_material():
    """White family crest (ring with three commas), drawn with maths: transparent round it."""
    nm = 'p3_mon'
    if nm in bpy.data.materials: return bpy.data.materials[nm]
    n = 256; y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y); a = ((r < .97) & (r > .80)).astype(f32)
    for k in range(3): t = math.radians(90 + 120 * k); a = np.maximum(a, np.hypot(x - .34 * math.cos(t), y - .34 * math.sin(t)) < .27)
    from scipy import ndimage as ndi; a = ndi.gaussian_filter(a.astype(f32), 1.2); im = bpy.data.images.new('p3_mon', n, n, alpha=True); im.pixels.foreach_set(np.dstack([np.full((n, n), .96), np.full((n, n), .945), np.full((n, n), .90), a]).astype(f32).ravel()); im.pack()
    m = material(nm); N, L = m.node_tree.nodes, m.node_tree.links; out = next(q for q in N if q.type == 'OUTPUT_MATERIAL'); em = next(q for q in N if q.type == 'EMISSION'); tx = N.new('ShaderNodeTexImage'); tx.image = im; uv = N.new('ShaderNodeUVMap'); L.new(uv.outputs[0], tx.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(tx.outputs['Alpha'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m

# ------------------------------------------------------------------ moves
def stand(t=0):
    b = math.sin(t * 2 * math.pi); return Pose(hip=(0, 0, .004 * b), lean=1.5, breath=b, head=(0, 0, 0), wrist=[(-.075, -.050, -.497), (.075, -.045, -.498)], foot=[((-.105, .03, 0), 0, 12), ((.10, -.05, 0), 0, 9)])
def hilt(t=0):
    b = math.sin(t * 2 * math.pi); return Pose(hip=(0, .01, .003 * b - .012), lean=4, twist=-8, breath=b, head=(6, 2, 0), wrist=[(.115, -.335, -.235), (.055, -.150, -.425)], elbow=[(-1, .3, -.5), (.8, 1, 0)], hand=('grip', 'grip'), palm=[(-.3, -.8, .5), (.9, -.3, .3)], foot=[((-.115, -.10, 0), 0, 10), ((.12, .13, 0), 0, 24)])
def talk(t=0):
    b = math.sin(t * 2 * math.pi); return Pose(hip=(0, 0, .003 * b), lean=2, twist=6, breath=b, head=(-6, 0, 3), wrist=[(-.100 - .02 * b, -.345, -.175 + .025 * b), (.075, -.045, -.498)], elbow=[(-.55, .6, -1), (.35, 1, -.2)], hand=('open', 'rest'), palm=[(-.25, -.25, -1), None], foot=[((-.105, .0, 0), 0, 12), ((.10, .03, 0), 0, 12)])
STRIDE = .62     # metres per step; one cycle = two steps
def walk(t):
    foot, sw = [], []
    for i in (0, 1):
        p = (t + .5 * i) % 1; duty = .58; out = 5
        if p < duty: k = p / duty; y = lerp(-STRIDE * duty, STRIDE * duty, k); lift = -14 * (1 - ss(k, 0, .16)) + 34 * ss(k, .72, 1.0); z = 0.0        # heel strike, roll, push off
        else: k = (p - duty) / (1 - duty); e = k * k * (3 - 2 * k); y = lerp(STRIDE * duty, -STRIDE * duty, e); lift = lerp(34, -14, ss(k, .1, .95)); z = .060 * math.sin(math.pi * k)**1.2
        foot.append((((-1, 1)[i] * .068, y - .01, z), lift, out)); q = 2 * math.pi * (t + .5 * i); sw.append(.055 * math.cos(q + .5))
    a = 2 * math.pi * t; bob = .016 * math.cos(2 * a - .6) - .022; tw = 7 * math.cos(a); arm = lambda i: ((-1, 1)[i] * .085, -.050 + (-1, 1)[i] * -.125 * math.cos(a) * 1.0, -.485 + .02 * abs(math.cos(a)))
    return Pose(hip=(.012 * math.sin(a), 0, bob), pelvis=-tw * .8, lean=3.5, twist=tw, side=.8 * math.sin(a), head=(-tw * .4, 0, 0), wrist=[arm(0), arm(1)], foot=foot, sway=(.18 * math.sin(a), -.18 * math.sin(a), sw[0], sw[1], .25 * math.sin(2 * a)))
