"""Japan in Ink prop library: about 100 Edo-period things a Short is likely to need, modelled in the same ink-wash style as
the town (flat washes, fake sun, brush outlines from the ink pass).

Every prop is built at the origin, front facing -y, standing on z = 0, at real size in metres, into its own collection
'prop: <name>'. props/build.py puts them all in one .blend (marked as assets, so they can be dragged in from Blender's
Asset Browser) and renders a catalogue sheet.

Add a prop: write a function that builds it from the helpers below, and decorate it with @prop(category, note).
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
from inklib import ink, C, INK, box, cyl, sphere, poly, Capture, srgb, link
from inklib import seg as rod

PROPS = {}      # name -> (fn, category, note)
CATS = ['money', 'containers', 'weapons', 'household', 'food', 'tools', 'shrine']

def prop(cat, note=''):
    def deco(fn):
        PROPS[fn.__name__] = (fn, cat, note); return fn
    return deco

# ------------------------------------------------------------------ materials
_M = {}
def m(name):
    if not _M:
        W = 'wood'
        _M.update(
            wood=ink('p_wood', (0.55, 0.44, 0.33), shade=0.3, grain=W), wood_light=ink('p_wood_l', (0.72, 0.61, 0.47), shade=0.3, grain=W),
            wood_dark=ink('p_wood_d', (0.32, 0.26, 0.22), shade=0.25, grain=W), cypress=ink('p_hinoki', (0.83, 0.73, 0.57), shade=0.3, grain=W),
            lacquer=ink('p_lacq', (0.13, 0.12, 0.12), shade=0.35, wash=0.05, hi=0.55, tight=0.93), lacquer_red=ink('p_lacq_r', (0.62, 0.15, 0.12), shade=0.35, wash=0.06, hi=0.5, tight=0.93),
            gold=ink('p_gold', (0.86, 0.70, 0.32), shade=0.45, wash=0.05, hi=0.8, tight=0.88), brass=ink('p_brass', (0.70, 0.58, 0.32), shade=0.45, hi=0.6, tight=0.90),
            bronze=ink('p_bronze', (0.38, 0.40, 0.33), shade=0.4, grain='granite', hi=0.35, tight=0.90), copper=ink('p_copper', (0.55, 0.38, 0.26), shade=0.4, hi=0.5, tight=0.90),
            iron=ink('p_iron', (0.24, 0.24, 0.25), shade=0.35, hi=0.35, tight=0.91), steel=ink('p_steel', (0.78, 0.81, 0.84), shade=0.55, wash=0.03, hi=0.9, tight=0.86),
            silver=ink('p_silver', (0.80, 0.80, 0.78), shade=0.5, hi=0.8, tight=0.88), stone=ink('p_stone', (0.68, 0.67, 0.64), shade=0.35, grain='granite'),
            straw=ink('p_straw', C['straw'], shade=0.35, grain='thatch'), rope=ink('p_rope', (0.62, 0.54, 0.40), shade=0.3),
            bamboo=ink('p_bamboo', (0.70, 0.68, 0.45), shade=0.35), bamboo_green=ink('p_bamboo_g', (0.50, 0.60, 0.40), shade=0.35),
            paper=ink('p_paper', (0.95, 0.93, 0.87), shade=0.15), paper_old=ink('p_paper_o', (0.88, 0.82, 0.68), shade=0.18),
            ink=INK(), white=ink('p_white', (0.94, 0.93, 0.89), shade=0.25), red=ink('p_red', C['red'], shade=0.3),
            indigo=ink('p_indigo', C['indigo'], shade=0.3, wash=0.15), indigo_dark=ink('p_indigo_d', (0.20, 0.24, 0.34), shade=0.3),
            brown_cloth=ink('p_brown', (0.48, 0.34, 0.25), shade=0.3, wash=0.15), green_cloth=ink('p_green', (0.36, 0.46, 0.36), shade=0.3, wash=0.15),
            purple=ink('p_purple', (0.40, 0.28, 0.42), shade=0.3, wash=0.15), silk_gold=ink('p_silkg', (0.82, 0.68, 0.38), shade=0.3),
            celadon=ink('p_celadon', (0.66, 0.76, 0.68), shade=0.45, wash=0.05, hi=0.7, tight=0.95), glaze_brown=ink('p_glaze_b', (0.40, 0.27, 0.18), shade=0.45, wash=0.08, hi=0.6, tight=0.95),
            glaze_white=ink('p_glaze_w', (0.90, 0.89, 0.84), shade=0.4, hi=0.8, tight=0.95), glaze_blue=ink('p_glaze_bl', (0.28, 0.38, 0.58), shade=0.45, hi=0.65, tight=0.95),
            clay=ink('p_clay', (0.62, 0.45, 0.33), shade=0.35, grain='plaster'), plaster=ink('p_plaster', (0.88, 0.85, 0.78), shade=0.3, grain='plaster'),
            rice=ink('p_rice', (0.96, 0.95, 0.91), shade=0.2), nori=ink('p_nori', (0.12, 0.15, 0.12), shade=0.2),
            fish=ink('p_fish', (0.62, 0.66, 0.70), shade=0.45, hi=0.6, tight=0.92), fish_red=ink('p_fish_r', (0.85, 0.42, 0.34), shade=0.4, hi=0.5, tight=0.93),
            salmon=ink('p_salmon', (0.93, 0.55, 0.40), shade=0.3, hi=0.4, tight=0.94), tuna=ink('p_tuna', (0.70, 0.20, 0.20), shade=0.3, hi=0.4, tight=0.94),
            egg=ink('p_egg', (0.98, 0.84, 0.40), shade=0.3, hi=0.4, tight=0.94), leaf=ink('p_leaf', (0.40, 0.56, 0.36), shade=0.35),
            leaf_light=ink('p_leaf_l', (0.62, 0.72, 0.48), shade=0.35), daikon=ink('p_daikon', (0.95, 0.94, 0.90), shade=0.35, hi=0.3, tight=0.95),
            persimmon=ink('p_kaki', (0.93, 0.52, 0.18), shade=0.4, hi=0.55, tight=0.95), soba=ink('p_soba', (0.56, 0.47, 0.38), shade=0.3),
            broth=ink('p_broth', (0.48, 0.32, 0.18), shade=0.2, hi=0.5, tight=0.95), dango_w=ink('p_dango_w', (0.96, 0.94, 0.90), shade=0.3),
            dango_p=ink('p_dango_p', (0.95, 0.72, 0.76), shade=0.3), dango_g=ink('p_dango_g', (0.62, 0.74, 0.46), shade=0.3),
            ember=ink('p_ember', (0.95, 0.45, 0.18), shade=0.0, wash=0.2), ash=ink('p_ash', (0.70, 0.68, 0.65), shade=0.2),
            flame=ink('p_flame', (1.0, 0.86, 0.45), shade=0.0), tatami=ink('p_tatami', C['tatami'], shade=0.3, grain='thatch'),
            water=ink('p_water', (0.62, 0.72, 0.78), shade=0.15, wash=0.12, hi=0.5, tight=0.95), lacquer_gold=ink('p_lacq_g', (0.74, 0.58, 0.28), shade=0.4, hi=0.6, tight=0.90),
            feather=ink('p_feather', (0.92, 0.90, 0.84), shade=0.25), hair=ink('p_hair', (0.12, 0.11, 0.11), shade=0.2),
            vermilion=ink('p_verm', C['vermilion'], shade=0.3), shell=ink('p_shell', (0.92, 0.85, 0.74), shade=0.45),
        )
    return _M[name]

# ------------------------------------------------------------------ shape helpers
def _mesh(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot
    return link(ob)

def lathe(name, prof, mat, loc=(0, 0, 0), seg=24, rot=(0, 0, 0), closed=False, sx=1.0, sy=1.0):
    """Surface of revolution round z from a profile [(r, z), ...]; r = 0 points close the ends. sx/sy squash it (ovals)."""
    seg = seg * 3 // 2 if seg >= 10 else seg     # round things must look round close up
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        if r <= 1e-5: rings.append([bm.verts.new((0, 0, z))]); continue
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg) * sx, r * math.sin(2 * math.pi * k / seg) * sy, z)) for k in range(seg)])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        if len(a) == 1 and len(b) == 1: continue
        for k in range(seg):
            if len(a) == 1: bm.faces.new((a[0], b[(k + 1) % seg], b[k]))
            elif len(b) == 1: bm.faces.new((a[k], a[(k + 1) % seg], b[0]))
            else: bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, mat, loc, rot)

def ring(name, R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=28, seg2=6, sx=1.0, sy=1.0):
    """A hoop (torus): major radius R, tube radius r."""
    prof = [(R + r * math.cos(2 * math.pi * k / seg2), r * math.sin(2 * math.pi * k / seg2)) for k in range(seg2)]
    return lathe(name, prof, mat, loc, seg, rot, closed=True, sx=sx, sy=sy)

def prism(name, pts, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), plane='xz', smooth=False):
    """Extrude a 2D outline [(u, v), ...] by depth (centred). plane 'xz': outline in x/z, thickness along y."""
    bm = bmesh.new(); h = depth / 2
    def P(u, v, w): return (u, w, v) if plane == 'xz' else (u, v, w) if plane == 'xy' else (w, u, v)
    a = [bm.verts.new(P(u, v, -h)) for u, v in pts]; b = [bm.verts.new(P(u, v, h)) for u, v in pts]
    bm.faces.new(a[::-1]); bm.faces.new(b); n = len(pts)
    for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, mat, loc, rot, smooth)

def tube(name, pts, r, mat, seg=8, r1=None):
    """A rope or rod along a polyline of 3D points (radius r, tapering to r1)."""
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []; n = len(pts); r1 = r if r1 is None else r1
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized(); v = t.cross(u); rr = r + (r1 - r) * i / max(1, n - 1)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * rr) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, mat)

def arc(c, R, a0, a1, n=12, z=0.0, plane='xz'):
    out = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n; u, v = c[0] + R * math.cos(a), c[1] + R * math.sin(a)
        out.append((u, z, v) if plane == 'xz' else (u, v, z))
    return out

def bx(name, loc, size, mat, rot=(0, 0, 0), bevel=None):
    """A box of full size (w, d, h) centred on loc, its edges eased off with a small two-step bevel, as worn wood is:
    the soft fake sun then catches every edge, which reads as craft at close range."""
    w, d, h = size; b = min(w, d, h) * 0.18 if bevel is None else bevel; b = min(b, 0.012)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h))
    if b > 0.0008:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=b, segments=2, affect='EDGES', profile=0.5, clamp_overlap=True)
    return _mesh(name, bm, mat, loc, rot, smooth=False)

def cy(name, loc, r, h, mat, rot=(0, 0, 0), seg=20, r2=None):
    return cyl(name, loc, r, h, mat, rot, seg=seg, r2=r2)

def stave_bucket(name, r0, r1, h, mat, hoops=(0.15, 0.8), bottom=0.02, seg=26, wall=0.012, hoop_mat=None, staves=True):
    """Coopered bucket/tub: tapered wall with thickness, a sunk bottom, bamboo or copper hoops, stave seams."""
    prof = [(r0 - wall * 0.5, 0.0)] + [(r0, 0.0), (r1, h), (r1 - wall, h), (r0 - wall + (r1 - r0) * 0.06, bottom + 0.01), (0, bottom + 0.01)]
    obs = [lathe(name, [(0, 0.0)] + prof, mat, seg=seg)]
    for i, t in enumerate(hoops):
        z = h * t; rr = r0 + (r1 - r0) * t + 0.004
        obs.append(ring(f'{name}_hoop{i}', rr, 0.009 * max(1, h / 0.3) ** 0.4, hoop_mat or m('bamboo'), loc=(0, 0, z), seg2=5, sy=1.0))
    if staves:  # thin dark seams between the staves
        n = 14 if r1 < 0.25 else 22
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            p0 = Vector((math.cos(a) * (r0 + 0.001), math.sin(a) * (r0 + 0.001), 0.01)); p1 = Vector((math.cos(a) * (r1 + 0.001), math.sin(a) * (r1 + 0.001), h - 0.005))
            obs.append(rod(f'{name}_st{k}', p0, p1, 0.0018, m('wood_dark'), segs=3))
    return obs

def pillow(name, w, d, h, mat, loc=(0, 0, 0), square=0.32, rz=0.0):
    """A puffy square cushion or bag: a sphere pushed out towards a rounded square (superellipsoid)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        sx = math.copysign(abs(x) ** square, x); sy = math.copysign(abs(y) ** square, y)
        k = 1 - 0.12 * (1 - abs(z))  # edges pinch in a little, the middle bulges
        v.co = Vector((sx * w / 2 * k, sy * d / 2 * k, z * h / 2))
    return _mesh(name, bm, mat, (loc[0], loc[1], loc[2] + h / 2), (0, 0, rz))

def pivot(name, objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Parent the top-level objects of a prop part under one empty, so the part turns as one piece."""
    piv = bpy.data.objects.new(name, None); link(piv)
    for o in objs:
        if o.parent is None and o is not piv: o.parent = piv
    piv.location = loc; piv.rotation_euler = rot; return piv

def cloth_drape(name, w, d, h, mat, loc=(0, 0, 0), knot=True):
    """A wrapped bundle (furoshiki): a soft box with a knot on top."""
    obs = [sphere(name, (loc[0], loc[1], loc[2] + h / 2), 0.5, mat, scale=(w, d, h), sub=3)]
    if knot:
        obs.append(sphere(name + '_knot', (loc[0], loc[1], loc[2] + h * 0.98), 0.05, mat, scale=(1.4, 1, 0.8), sub=2))
        for s in (-1, 1): obs.append(sphere(name + f'_ear{s}', (loc[0] + s * 0.06, loc[1], loc[2] + h * 1.02), 0.04, mat, scale=(1.3, 0.6, 0.5), sub=2))
    return obs


# ================================================================== MONEY AND TRADE
@prop('money', 'oval gold koban coins, stacked on a lacquer tray (sanbo-style stand)')
def koban_tray():
    lathe('kt_stand', [(0, 0), (0.10, 0), (0.10, 0.012), (0.07, 0.03), (0.07, 0.085), (0, 0.085)], m('cypress'), seg=4, rot=(0, 0, math.pi / 4))
    bx('kt_tray', (0, 0, 0.095), (0.30, 0.22, 0.02), m('cypress'))
    for s in (-1, 1):
        bx(f'kt_rimx{s}', (0, s * 0.105, 0.115), (0.30, 0.01, 0.024), m('cypress')); bx(f'kt_rimy{s}', (s * 0.145, 0, 0.115), (0.01, 0.22, 0.024), m('cypress'))
    bx('kt_paper', (0, 0, 0.106), (0.26, 0.18, 0.002), m('paper'))
    for c in range(4):
        for k in range(5 + c % 2):
            koban(f'kt_k{c}_{k}', (-0.09 + c * 0.06, 0.0, 0.108 + k * 0.004), lean=0)
    for k in range(3): koban(f'kt_top{k}', (-0.05 + k * 0.05, -0.04, 0.135 + k * 0.002), lean=0.25)

def koban(name, loc, lean=0.0, rz=0.0):
    ob = lathe(name, [(0, -0.0015), (0.034, -0.0015), (0.036, 0), (0.034, 0.0015), (0, 0.0015)], m('gold'), seg=20, sx=0.55, sy=1.0)
    ob.location = loc; ob.rotation_euler = (lean, 0, rz)
    for k in range(-3, 4):  # hammered ridges
        r = rod(name + f'_r{k}', (k * 0.004 - 0.0005, -0.024, 0.0017), (k * 0.004 - 0.0005, 0.024, 0.0017), 0.0006, m('brass'), segs=3); r.parent = ob; r.location = r.location
    return ob

@prop('money', 'single koban gold coin at hand-prop size (for close-ups)')
def koban_coin():
    k = koban('kc', (0, 0, 0.002)); k.scale = (1, 1, 1)
    bx('kc_stamp', (0, -0.012, 0.0018), (0.010, 0.006, 0.0004), m('brass')); bx('kc_stamp2', (0, 0.012, 0.0018), (0.010, 0.006, 0.0004), m('brass'))

def mon(name, loc, rot=(0, 0, 0)):
    o = lathe(name, [(0.0035, -0.0007), (0.0122, -0.0007), (0.0122, 0.0007), (0.0035, 0.0007)], m('copper'), seg=18, closed=True)
    o.location = loc; o.rotation_euler = rot; return o

@prop('money', 'pile of copper mon coins (square-holed), loose on a cloth')
def mon_pile():
    rnd = random.Random(3); cy('mp_cloth', (0, 0, 0.002), 0.16, 0.004, m('indigo_dark'), seg=10)
    for i in range(90):
        a = rnd.uniform(0, 6.283); r = 0.11 * math.sqrt(rnd.random()); z = 0.006 + 0.03 * max(0, 1 - r / 0.11) * rnd.random()
        mon(f'mp{i}', (math.cos(a) * r, math.sin(a) * r, z), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6)))

@prop('money', 'zeni-sashi: a string of 96 mon threaded on straw cord, as merchants carried them')
def zeni_string():
    n = 96; rnd = random.Random(1)
    path = [Vector(((t - 0.5) * 0.27, 0.07 * math.sin(t * math.pi) ** 1.5, 0.0125)) for t in [k / (n - 1) for k in range(n)]]
    for k, p in enumerate(path):
        d = (path[min(k + 1, n - 1)] - path[max(k - 1, 0)]).normalized()
        o = mon(f'zs{k}', p); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.rotation_euler.z += rnd.uniform(-0.3, 0.3)
    tube('zs_cord', [path[0] - Vector((0.02, 0, 0))] + path[::6] + [path[-1] + Vector((0.025, 0, 0.0))], 0.0016, m('rope'))
    sphere('zs_knot', path[-1] + Vector((0.03, 0, 0)), 0.006, m('rope'))

@prop('money', 'senryobako: iron-bound money chest for a thousand ryo, lid closed, with lock')
def money_chest():
    W, D, H = 0.42, 0.26, 0.24
    bx('mc_body', (0, 0, H / 2), (W, D, H * 0.82), m('wood_dark')); bx('mc_lid', (0, 0, H * 0.91), (W + 0.01, D + 0.01, H * 0.16), m('wood_dark'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.03, H * 0.9):
                bx(f'mc_c{sx}{sy}{z:.2f}', (sx * (W / 2 - 0.02), sy * (D / 2 - 0.02), z), (0.05, 0.05, 0.05), m('iron'))
    for x in (-0.12, 0.12): bx(f'mc_band{x}', (x, 0, H / 2), (0.025, D + 0.006, H + 0.004), m('iron'))
    bx('mc_hasp', (0, -D / 2 - 0.006, H * 0.78), (0.05, 0.01, 0.09), m('iron'))
    bx('mc_lock', (0, -D / 2 - 0.025, H * 0.70), (0.07, 0.03, 0.045), m('brass')); ring('mc_shackle', 0.018, 0.004, m('brass'), loc=(0, -D / 2 - 0.025, H * 0.74), rot=(math.pi / 2, 0, 0), seg=12)
    for x in (-W / 2 - 0.006, W / 2 + 0.006):  # carrying handles
        ring(f'mc_h{x}', 0.03, 0.005, m('iron'), loc=(x, 0, H * 0.62), rot=(0, math.pi / 2, 0), seg=12)

@prop('money', 'open money chest packed with rows of paper-wrapped koban rolls (25 ryo each) and loose gold')
def money_chest_open():
    W, D, H = 0.42, 0.26, 0.20
    for s, (x, y, w, d) in enumerate([(0, -D / 2, W, 0.02), (0, D / 2, W, 0.02), (-W / 2, 0, 0.02, D), (W / 2, 0, 0.02, D)]):
        bx(f'mo_w{s}', (x, y, H / 2), (w, d, H), m('wood_dark'))
    bx('mo_floor', (0, 0, 0.01), (W, D, 0.02), m('wood_dark'))
    lid = bx('mo_lid', (0, D / 2 + 0.07, H + 0.10), (W + 0.01, 0.02, 0.22), m('wood_dark'), rot=(-0.35, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'mo_c{sx}{sy}', (sx * (W / 2 - 0.01), sy * (D / 2 - 0.01), H - 0.025), (0.045, 0.045, 0.05), m('iron'))
    for i in range(7):
        for j in range(3):
            cy(f'mo_roll{i}{j}', (-0.165 + i * 0.055, -0.07 + j * 0.07, H - 0.035), 0.022, 0.06, m('paper'), rot=(math.pi / 2, 0, 0), seg=12)
            cy(f'mo_band{i}{j}', (-0.165 + i * 0.055, -0.07 + j * 0.07, H - 0.035), 0.0225, 0.01, m('red'), rot=(math.pi / 2, 0, 0), seg=12)
    for k in range(6): koban(f'mo_k{k}', (-0.12 + k * 0.05, -0.10, H - 0.008 + 0.002 * k), lean=0.3, rz=0.2 * k)

@prop('money', 'chogin: lumps of stamped silver, used with koban by weight; on a small scale pan')
def silver_chogin():
    cy('sc_pan', (0, 0, 0.006), 0.11, 0.012, m('brass'), r2=0.12)
    rnd = random.Random(4)
    for k in range(5):
        o = sphere(f'sc_{k}', (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.02 + k * 0.004), 0.05, m('silver'), scale=(0.42, 1.0, 0.22), sub=3)
        o.rotation_euler = (0, 0, rnd.uniform(0, 3.14))

@prop('money', 'soroban abacus, hardwood frame, beads on bamboo rods')
def soroban():
    W, D = 0.34, 0.09
    for s in (-1, 1):
        bx(f'sb_long{s}', (0, s * D / 2, 0.01), (W, 0.012, 0.02), m('wood_dark')); bx(f'sb_end{s}', (s * W / 2, 0, 0.01), (0.012, D + 0.012, 0.02), m('wood_dark'))
    bar_y = D / 2 - 0.028; bx('sb_beam', (0, bar_y, 0.01), (W, 0.008, 0.02), m('wood_dark'))
    rnd = random.Random(2)
    for i in range(15):
        x = -W / 2 + 0.02 + i * (W - 0.04) / 14; rod(f'sb_rod{i}', (x, -D / 2, 0.01), (x, D / 2, 0.01), 0.0015, m('bamboo'), segs=4)
        up = rnd.random() < 0.3
        lathe(f'sb_h{i}', [(0, -0.006), (0.004, -0.006), (0.009, 0), (0.004, 0.006), (0, 0.006)], m('wood'), loc=(x, bar_y + (0.012 if up else 0.019), 0.01), rot=(math.pi / 2, 0, 0), seg=10)
        k_up = rnd.randint(0, 4)
        for j in range(4):
            y = -D / 2 + 0.012 + j * 0.0125 + (0.012 if j >= 4 - k_up else 0)
            lathe(f'sb_b{i}{j}', [(0, -0.006), (0.004, -0.006), (0.009, 0), (0.004, 0.006), (0, 0.006)], m('wood'), loc=(x, y, 0.01), rot=(math.pi / 2, 0, 0), seg=10)

@prop('money', 'tenbin: a merchant\'s balance with two hanging pans and weights, for weighing silver')
def balance_scale():
    bx('bs_base', (0, 0, 0.02), (0.34, 0.18, 0.04), m('wood_dark')); rod('bs_post', (0, 0, 0.04), (0, 0, 0.46), 0.012, m('wood_dark'), segs=8)
    bx('bs_beam', (0, 0, 0.45), (0.42, 0.012, 0.016), m('brass'), rot=(0, 0.05, 0)); sphere('bs_pivot', (0, 0, 0.45), 0.014, m('brass'))
    for s in (-1, 1):
        x = s * 0.2; z = 0.45 - s * 0.01
        for a in range(3):
            aa = a * 2.094; rod(f'bs_cord{s}{a}', (x, 0, z), (x + 0.06 * math.cos(aa), 0.06 * math.sin(aa), 0.17), 0.0012, m('rope'), segs=3)
        lathe(f'bs_pan{s}', [(0, 0.16), (0.065, 0.16), (0.07, 0.175), (0.066, 0.176), (0, 0.168)], m('brass'), loc=(x, 0, -0.005 * s), seg=18)
    for k, (x, r) in enumerate([(-0.2, 0.012), (-0.21, 0.009)]):
        lathe(f'bs_w{k}', [(0, 0), (r, 0), (r * 0.7, r * 1.5), (r * 0.35, r * 1.6), (0, r * 1.6)], m('brass'), loc=(x + 0.02 * k, 0.01 * k, 0.18), seg=10)
    sphere('bs_silver', (0.2, 0, 0.19), 0.03, m('silver'), scale=(1, 0.5, 0.3))

@prop('money', 'daifukucho: the thick account ledger every shop hung by the counter, string-bound')
def ledger():
    bx('lg_pages', (0, 0, 0.035), (0.17, 0.25, 0.07), m('paper_old')); bx('lg_cover_t', (0, 0, 0.071), (0.175, 0.255, 0.003), m('indigo_dark'))
    bx('lg_cover_b', (0, 0, 0.0015), (0.175, 0.255, 0.003), m('indigo_dark')); bx('lg_label', (0.02, 0, 0.0735), (0.04, 0.17, 0.001), m('paper'))
    for k in range(4):
        y = -0.09 + k * 0.06; rod(f'lg_st{k}', (-0.075, y, 0.0), (-0.075, y, 0.074), 0.0018, m('white'), segs=4)
        rod(f'lg_sw{k}', (-0.088, y, 0.074), (-0.075, y, 0.074), 0.0018, m('white'), segs=4)
    for k in range(4): bx(f'lg_char{k}', (0.02, -0.06 + k * 0.032, 0.0742), (0.016, 0.018, 0.0005), m('ink'))

@prop('money', 'choba: the shop counter corner: low lattice screen, writing desk, ledger, abacus, brush box')
def shop_counter():
    bx('cb_floor', (0, 0, 0.01), (1.3, 0.9, 0.02), m('tatami'))
    for k in range(3):
        x = -0.55 + k * 0.55; bx(f'cb_panel{k}', (x, -0.35, 0.25), (0.5, 0.02, 0.46), m('wood_dark'))
        for j in range(9): rod(f'cb_bar{k}{j}', (x - 0.22 + j * 0.055, -0.36, 0.02), (x - 0.22 + j * 0.055, -0.36, 0.5), 0.006, m('wood_dark'), segs=4)
    bx('cb_desk', (0.05, 0.0, 0.2), (0.7, 0.32, 0.03), m('wood'))
    for sx in (-1, 1): bx(f'cb_leg{sx}', (0.05 + sx * 0.32, 0, 0.1), (0.03, 0.3, 0.18), m('wood'))
    with Capture() as cp: soroban()
    for o in cp.objs:
        if o.parent is None: o.location = o.location + Vector((-0.05, 0.02, 0.215))
    with Capture() as cp2: ledger()
    for o in cp2.objs:
        if o.parent is None: o.location = o.location + Vector((0.28, 0.02, 0.215))
    bx('cb_brushbox', (0.25, -0.11, 0.24), (0.18, 0.06, 0.05), m('lacquer'))
    sphere('cb_cushion', (0.05, 0.3, 0.05), 0.5, m('indigo'), scale=(0.5, 0.5, 0.08))

@prop('money', 'tawara: straw rice bales, the unit samurai stipends were paid in (one koku = 2.5 bales)')
def rice_bales():
    def bale(name, loc, rot):
        L, R = 0.78, 0.23; o = lathe(name, [(0.0, -L / 2), (R * 0.75, -L / 2), (R * 0.95, -L / 2 + 0.04), (R, -L / 4), (R * 1.02, 0), (R, L / 4), (R * 0.95, L / 2 - 0.04), (R * 0.75, L / 2), (0, L / 2)], m('straw'), seg=22)
        o.location = loc; o.rotation_euler = rot
        for k, t in enumerate((-0.30, -0.1, 0.1, 0.30)):  # rope ties
            r_ = ring(name + f'_tie{k}', R * (1.02 if abs(t) < 0.2 else 0.99), 0.009, m('rope'), loc=(0, 0, t * L), seg=22, seg2=4); r_.parent = o
        for s in (-1, 1):
            c = lathe(name + f'_cap{s}', [(0, 0), (R * 0.8, 0), (R * 0.82, 0.03 * s), (0, 0.05 * s)], m('straw'), loc=(0, 0, s * L / 2), seg=16); c.parent = o
        return o
    for k, (x, z) in enumerate([(-0.24, 0.23), (0.24, 0.23), (0.0, 0.62)]): bale(f'rb{k}', (x, 0, z), (math.pi / 2, 0, 0))


# ================================================================== CONTAINERS
@prop('containers', 'oke: everyday wooden bucket with bamboo hoops and a cross-bar handle')
def bucket():
    stave_bucket('bk', 0.13, 0.15, 0.26, m('cypress'))
    for s in (-1, 1): bx(f'bk_ear{s}', (s * 0.145, 0, 0.30), (0.03, 0.05, 0.12), m('cypress'))
    rod('bk_bar', (-0.16, 0, 0.34), (0.16, 0, 0.34), 0.014, m('cypress'), segs=6)
    cy('bk_water', (0, 0, 0.21), 0.142, 0.004, m('water'), seg=24)

@prop('containers', 'tsurube: well bucket hanging from its rope')
def well_bucket():
    stave_bucket('wb', 0.12, 0.13, 0.24, m('wood'), hoop_mat=m('iron'))
    tube('wb_bail', [(-0.13, 0, 0.22), (-0.10, 0, 0.32), (0, 0, 0.36), (0.10, 0, 0.32), (0.13, 0, 0.22)], 0.006, m('iron'))
    tube('wb_rope', [(0, 0, 0.36), (0.0, 0.0, 0.6), (0.01, 0.0, 1.0)], 0.007, m('rope'))

@prop('containers', 'a pair of water buckets on a shoulder pole (tenbin-bo), as water sellers carried them')
def shoulder_buckets():
    rod('sb_pole', (-0.75, 0, 1.25), (0.75, 0, 1.25), 0.018, m('bamboo'), segs=8)
    for s in (-1, 1):
        x = s * 0.65
        for o in stave_bucket(f'sbk{s}', 0.15, 0.17, 0.3, m('cypress')): o.location = o.location + Vector((x, 0, 0.05))
        for a in (0, 1):
            rod(f'sb_rope{s}{a}', (x, 0, 1.24), (x + (a * 2 - 1) * 0.16, 0, 0.34), 0.004, m('rope'), segs=4)
        cy(f'sb_wat{s}', (x, 0, 0.31), 0.16, 0.004, m('water'), seg=24)

@prop('containers', 'tarai: wide shallow washtub with copper hoops, a washboard and wet cloth')
def wash_tub():
    stave_bucket('wt', 0.32, 0.36, 0.2, m('cypress'), hoops=(0.25, 0.75), hoop_mat=m('copper'))
    cy('wt_water', (0, 0, 0.15), 0.345, 0.004, m('water'), seg=28)
    bx('wt_board', (0.2, 0.0, 0.2), (0.22, 0.5, 0.02), m('wood_light'), rot=(0, -0.7, 0.2))
    sphere('wt_cloth', (-0.08, 0.05, 0.16), 0.5, m('indigo'), scale=(0.22, 0.16, 0.04))

@prop('containers', 'komodaru: sake barrel wrapped in straw matting with a brewer\'s brushed label and rope')
def sake_barrel():
    R, H = 0.27, 0.62
    lathe('sk', [(0, 0), (R, 0), (R + 0.02, 0.06), (R + 0.03, H / 2), (R + 0.02, H - 0.06), (R, H), (0, H)], m('straw'), seg=28)
    for k, z in enumerate((0.07, 0.2, 0.42, 0.55)): ring(f'sk_r{k}', R + 0.025, 0.011, m('rope'), loc=(0, 0, z), seg=28, seg2=4)
    for k in range(6):
        a = k * math.pi / 3; rod(f'sk_v{k}', (math.cos(a) * (R + 0.03), math.sin(a) * (R + 0.03), 0.06), (math.cos(a) * (R + 0.03), math.sin(a) * (R + 0.03), H - 0.06), 0.008, m('rope'), segs=4)
    poly('sk_label', [(-0.16, -R - 0.034, 0.22), (0.16, -R - 0.034, 0.22), (0.16, -R - 0.034, 0.48), (-0.16, -R - 0.034, 0.48)], [(0, 1, 2, 3)], m('paper'))
    poly('sk_crest', [(-0.06, -R - 0.036, 0.30), (0.06, -R - 0.036, 0.30), (0.06, -R - 0.036, 0.42), (-0.06, -R - 0.036, 0.42)], [(0, 1, 2, 3)], m('red'))
    for k in range(3): bx(f'sk_ch{k}', (0, -R - 0.037, 0.255 + k * 0.004), (0.18 - k * 0.05, 0.001, 0.008), m('ink'))
    cy('sk_lid', (0, 0, H + 0.006), R - 0.02, 0.012, m('cypress'))
    for s in (-1, 1): tube(f'sk_hand{s}', [(s * (R - 0.05), -0.05, H), (s * (R - 0.02), 0, H + 0.08), (s * (R - 0.05), 0.05, H)], 0.009, m('rope'))

@prop('containers', 'tokkuri sake flasks and ochoko cups on a small lacquered tray')
def sake_set():
    bx('ss_tray', (0, 0, 0.012), (0.3, 0.22, 0.024), m('lacquer_red'))
    for k, (x, c) in enumerate([(-0.07, 'glaze_white'), (0.0, 'glaze_brown')]):
        lathe(f'ss_tk{k}', [(0, 0.024), (0.03, 0.024), (0.045, 0.06), (0.044, 0.10), (0.018, 0.15), (0.012, 0.17), (0.016, 0.18), (0, 0.18)], m(c), loc=(x, 0.03, 0), seg=20)
        lathe(f'ss_tkb{k}', [(0.0447, 0.08), (0.0447, 0.088)], m('glaze_blue'), loc=(x, 0.03, 0), seg=20)
    for k in range(3):
        lathe(f'ss_cup{k}', [(0, 0.024), (0.014, 0.024), (0.014, 0.03), (0.026, 0.055), (0.022, 0.055), (0.006, 0.034), (0, 0.034)], m('glaze_white'), loc=(0.07 + 0.0 * k, -0.06 + k * 0.05, 0), seg=18)

@prop('containers', 'mizugame: big glazed water jar with a wooden lid and a bamboo ladle')
def water_jar():
    lathe('wj', [(0, 0), (0.17, 0), (0.24, 0.12), (0.26, 0.28), (0.22, 0.46), (0.17, 0.52), (0.18, 0.55), (0.16, 0.55), (0.0, 0.5)], m('glaze_brown'), seg=28)
    lathe('wj_drip', [(0.262, 0.27), (0.258, 0.32), (0.235, 0.42), (0.22, 0.46)], m('celadon'), seg=28)
    cy('wj_lid', (0, 0, 0.565), 0.2, 0.02, m('cypress'), seg=24); bx('wj_knob', (0, 0, 0.585), (0.18, 0.03, 0.02), m('cypress'))
    rod('wj_ladle_h', (0.0, -0.05, 0.59), (0.24, -0.18, 0.6), 0.008, m('bamboo'), segs=6)
    cy('wj_ladle_c', (-0.02, -0.04, 0.615), 0.04, 0.05, m('bamboo'), seg=14)

@prop('containers', 'woven bamboo carrying basket with a bent handle')
def basket():
    lathe('bs', [(0, 0), (0.14, 0), (0.18, 0.05), (0.2, 0.16), (0.19, 0.17), (0.17, 0.06), (0.13, 0.015), (0, 0.015)], m('bamboo'), seg=28)
    for k in range(7): ring(f'bs_w{k}', 0.15 + k * 0.0075, 0.004, m('wood_light'), loc=(0, 0, 0.02 + k * 0.021), seg=28, seg2=4)
    ring('bs_rim', 0.2, 0.01, m('wood_light'), loc=(0, 0, 0.165), seg=28, seg2=5)
    tube('bs_handle', arc((0, 0.165), 0.2, 0, math.pi, 14), 0.009, m('bamboo'))

@prop('containers', 'seoi-kago: tall basket worn on the back, with straw shoulder straps, full of firewood')
def back_basket():
    lathe('bb', [(0, 0), (0.16, 0), (0.2, 0.2), (0.25, 0.62), (0.24, 0.63), (0.19, 0.2), (0.15, 0.015), (0, 0.015)], m('bamboo'), seg=24, sy=0.75)
    for k in range(9): ring(f'bb_w{k}', 0.165 + k * 0.01, 0.004, m('wood_light'), loc=(0, 0, 0.04 + k * 0.07), seg=24, seg2=4, sy=0.75)
    for s in (-1, 1): tube(f'bb_strap{s}', [(s * 0.1, 0.18, 0.55), (s * 0.12, 0.3, 0.45), (s * 0.12, 0.28, 0.15), (s * 0.1, 0.16, 0.1)], 0.012, m('straw'))
    rnd = random.Random(5)
    for k in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.15)
        rod(f'bb_wood{k}', (math.cos(a) * r, math.sin(a) * r * 0.7, 0.3), (math.cos(a) * r * 1.1 + rnd.uniform(-0.04, 0.04), math.sin(a) * r * 0.7, 0.85 + rnd.uniform(-0.1, 0.1)), 0.017, m('wood'), segs=6)

@prop('containers', 'mi: bamboo winnowing basket with rice in it')
def winnowing_basket():
    pts = [(math.cos(a) * 0.3 * (1 - 0.25 * max(0, math.sin(a))), math.sin(a) * 0.28) for a in [k * 6.283 / 24 for k in range(24)]]
    prism('wn_base', pts, 0.008, m('bamboo'), loc=(0, 0, 0.004), plane='xy')
    tube('wn_rim', [(p[0], p[1], 0.04 * (1 - max(0, -p[1]) / 0.28) + 0.01) for p in pts if p[1] > -0.2], 0.012, m('wood_light'))
    sphere('wn_rice', (0, 0.06, 0.012), 0.5, m('rice'), scale=(0.3, 0.2, 0.025))

@prop('containers', 'wooden shipping crate, lid nailed, roped, with a brushed merchant\'s mark')
def crate():
    bx('cr', (0, 0, 0.2), (0.6, 0.4, 0.4), m('wood_light'))
    for z in (0.05, 0.2, 0.35): bx(f'cr_slat{z}', (0, -0.201, z), (0.6, 0.004, 0.008), m('wood_dark'))
    for x in (-0.15, 0.15): bx(f'cr_rope{x}', (x, 0, 0.2), (0.016, 0.415, 0.415), m('rope'))
    for k in range(2): bx(f'cr_mark{k}', (0.0, -0.203, 0.22 + k * 0.03), (0.12 - k * 0.04, 0.002, 0.012), m('ink'))
    ring('cr_markc', 0.05, 0.006, m('ink'), loc=(0, -0.204, 0.22), rot=(math.pi / 2, 0, 0), seg=20, seg2=4)

@prop('containers', 'jubako: stacked lacquer food boxes wrapped for an outing')
def jubako():
    for k in range(3):
        bx(f'jb{k}', (0, 0, 0.04 + k * 0.075), (0.21, 0.21, 0.07), m('lacquer'))
        bx(f'jb_in{k}', (0, 0, 0.074 + k * 0.075), (0.215, 0.215, 0.006), m('lacquer_red'))
        for s in (-1, 1): bx(f'jb_gold{k}{s}', (s * 0.04, -0.106, 0.04 + k * 0.075), (0.04, 0.002, 0.02), m('lacquer_gold'))
    bx('jb_lid', (0, 0, 0.245), (0.215, 0.215, 0.025), m('lacquer'))
    bx('jb_cloth1', (0, 0, 0.13), (0.222, 0.06, 0.27), m('purple')); bx('jb_cloth2', (0, 0, 0.13), (0.06, 0.222, 0.27), m('purple'))
    cloth_drape('jb_knot', 0.06, 0.04, 0.06, m('purple'), loc=(0, 0, 0.24))

@prop('containers', 'furoshiki: a traveller\'s bundle knotted in indigo cloth')
def bundle():
    cloth_drape('fr', 0.36, 0.26, 0.2, m('indigo'))
    for k in range(5): ring(f'fr_pat{k}', 0.025, 0.003, m('white'), loc=(-0.1 + k * 0.05, -0.128, 0.1), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)

@prop('containers', 'tansu: chest of drawers with black iron fittings')
def tansu():
    W, D, H = 0.9, 0.42, 1.0
    bx('ts', (0, 0, H / 2), (W, D, H), m('wood')); rows = [(0.08, 0.2, [0.0]), (0.3, 0.2, [-0.22, 0.22]), (0.52, 0.2, [-0.22, 0.22]), (0.76, 0.24, [0.0])]
    for i, (z, h, xs) in enumerate(rows):
        n = len(xs); w = (W - 0.06) / n
        for j, x in enumerate(xs):
            bx(f'ts_d{i}{j}', (x, -D / 2 - 0.004, z + h / 2), (w - 0.02, 0.01, h - 0.02), m('wood_light'))
            ring(f'ts_pull{i}{j}', 0.03, 0.005, m('iron'), loc=(x, -D / 2 - 0.016, z + h / 2 - 0.02), rot=(math.pi / 2, 0, 0), seg=14, sy=0.6)
            bx(f'ts_plate{i}{j}', (x, -D / 2 - 0.011, z + h / 2 + 0.01), (0.07, 0.004, 0.05), m('iron'))
    for sx in (-1, 1):
        for z in (0.02, H - 0.02): bx(f'ts_corner{sx}{z}', (sx * (W / 2 - 0.03), -D / 2 - 0.005, z), (0.07, 0.012, 0.04), m('iron'))
        ring(f'ts_handle{sx}', 0.05, 0.007, m('iron'), loc=(sx * (W / 2 + 0.006), 0, H * 0.75), rot=(0, math.pi / 2, 0), seg=14)

@prop('containers', 'nagamochi: long clothes chest carried on a pole through its iron loops')
def long_chest():
    W, D, H = 1.6, 0.7, 0.75
    bx('nm', (0, 0, H / 2), (W, D, H), m('wood_dark')); bx('nm_lid', (0, 0, H + 0.03), (W + 0.03, D + 0.03, 0.06), m('wood_dark'))
    for x in (-0.6, -0.2, 0.2, 0.6): bx(f'nm_band{x}', (x, 0, H / 2), (0.03, D + 0.006, H + 0.006), m('iron'))
    for sx in (-1, 1):
        bx(f'nm_loop{sx}', (sx * (W / 2 + 0.04), 0, H * 0.7), (0.08, 0.12, 0.12), m('iron')); rod(f'nm_pole{sx}', (sx * W / 2, 0, H * 0.7), (sx * (W / 2 + 0.6), 0, H * 0.7), 0.035, m('wood'), segs=8)
    bx('nm_crest', (0, -D / 2 - 0.004, H * 0.6), (0.14, 0.004, 0.14), m('lacquer_gold'))

@prop('containers', 'hyotan: dried-gourd water flask with a cord and stopper, as travellers hung at the hip')
def gourd():
    lathe('gd', [(0, 0), (0.06, 0.005), (0.075, 0.05), (0.06, 0.1), (0.03, 0.125), (0.04, 0.155), (0.04, 0.18), (0.02, 0.2), (0.012, 0.21), (0, 0.21)], m('wood_light'), seg=22)
    cy('gd_cork', (0, 0, 0.215), 0.011, 0.02, m('wood_dark'), seg=10); ring('gd_cord', 0.033, 0.004, m('red'), loc=(0, 0, 0.125), seg=20, seg2=4)
    tube('gd_tail', [(0.033, 0, 0.125), (0.06, 0, 0.12), (0.07, 0, 0.06)], 0.004, m('red'))


# ================================================================== WEAPONS AND ARMOUR
def _sword(name, blade, hilt, curve, saya=True, loc=(0, 0, 0), rot=(0, 0, 0), tsuba_r=0.04, saya_mat='lacquer', drawn_out=0.0):
    """A Japanese sword lying along +x: hilt from x = 0 back to -hilt, blade (or scabbard) to +blade, curving up by `curve`.
    Built from real parts: kashira, cord-wrapped tsuka with menuki, tsuba guard, habaki collar, then a lacquered saya with its
    kurikata knob and sageo cord, or the bare blade with its ridge line and pale tempered edge."""
    with Capture() as cp:
        n = 16
        def spine(t): return Vector((t * blade, 0, curve * (t ** 1.6)))
        lathe(name + '_kashira', [(0, -0.012), (0.014, -0.012), (0.016, 0.0), (0, 0.0)], m('iron'), loc=(-hilt, 0, 0), rot=(0, math.pi / 2, 0), seg=10, sx=0.75)
        lathe(name + '_tsuka', [(0, 0), (0.016, 0), (0.0145, hilt * 0.5), (0.016, hilt), (0, hilt)], m('silk_gold' if 'w' in name else 'ink'), loc=(-hilt, 0, 0), rot=(0, math.pi / 2, 0), seg=10, sx=0.72)
        for k in range(int(hilt / 0.026)):  # diamond wrap of the cord (tsuka-ito) over the white rayskin
            x = -hilt + 0.02 + k * 0.026; rod(f'{name}_ito{k}a', (x, -0.012, -0.012), (x + 0.02, 0.012, 0.012), 0.0035, m('ink' if 'w' not in name else 'brown_cloth'), segs=4)
            rod(f'{name}_ito{k}b', (x, 0.012, -0.012), (x + 0.02, -0.012, 0.012), 0.0035, m('ink' if 'w' not in name else 'brown_cloth'), segs=4)
            sphere(f'{name}_same{k}', (x + 0.01, 0, 0.0), 0.0075, m('white'), scale=(0.8, 1.6, 1.6), sub=1)
        sphere(name + '_menuki', (-hilt * 0.55, -0.014, 0), 0.008, m('gold'), scale=(1.8, 0.5, 1))
        lathe(name + '_fuchi', [(0, 0), (0.017, 0), (0.017, 0.012), (0, 0.012)], m('iron'), loc=(-0.012, 0, 0), rot=(0, math.pi / 2, 0), seg=10, sx=0.72)
        lathe(name + '_tsuba', [(0, -0.003), (tsuba_r, -0.003), (tsuba_r + 0.002, 0), (tsuba_r, 0.003), (0, 0.003)], m('iron'), loc=(0.003, 0, 0), rot=(0, math.pi / 2, 0), seg=14, sx=0.85)
        lathe(name + '_seppa', [(0, -0.005), (0.02, -0.005), (0.02, 0.005), (0, 0.005)], m('gold'), loc=(0.003, 0, 0), rot=(0, math.pi / 2, 0), seg=10, sx=0.7)
        if saya:
            pts = [spine(k / n) for k in range(n + 1)]
            tube(name + '_saya', [Vector((0.012 + drawn_out, 0, 0))] + pts[1:], 0.017, m(saya_mat), seg=10, r1=0.014)
            lathe(name + '_koiguchi', [(0, 0), (0.018, 0), (0.018, 0.015), (0, 0.015)], m('wood_dark'), loc=(0.01 + drawn_out, 0, 0), rot=(0, math.pi / 2, 0), seg=10, sx=0.7)
            sphere(name + '_kojiri', pts[-1], 0.016, m('iron'), scale=(1.3, 0.85, 0.85))
            sphere(name + '_kurikata', spine(0.13) + Vector((0, 0, -0.02)), 0.01, m('wood_dark'), scale=(1.6, 0.8, 1))
            p0 = spine(0.13) + Vector((0, 0, -0.025))
            tube(name + '_sageo', [p0, p0 + Vector((0.05, 0.01, -0.04)), p0 + Vector((0.14, 0.02, -0.05)), p0 + Vector((0.24, 0.0, -0.03))], 0.004, m('indigo'))
            if drawn_out > 0:
                tube(name + '_bladeout', [Vector((0.012, 0, 0)), Vector((0.012 + drawn_out, 0, 0))], 0.012, m('steel'), seg=4)
        else:
            lathe(name + '_habaki', [(0, 0), (0.014, 0), (0.013, 0.03), (0, 0.03)], m('gold'), loc=(0.006, 0, 0), rot=(0, math.pi / 2, 0), seg=8, sx=0.5)
            w0, w1 = 0.016, 0.012; out = []; inner = []
            for k in range(n + 1):
                t = k / n; p = spine(t); w = w0 + (w1 - w0) * t
                out.append((p.x, p.z - w * 0.45)); inner.append((p.x, p.z + w * 0.55))
            tip = spine(1.0) + Vector((0.045, 0, 0.012))
            outline = out + [(tip.x, tip.z)] + inner[::-1]
            prism(name + '_blade', outline, 0.006, m('steel'), plane='xz')
            edge = [(x, z) for (x, z) in out] + [(tip.x, tip.z)] + [(x, z + 0.0055) for (x, z) in out[::-1]]
            prism(name + '_hamon', edge, 0.0064, m('white'), plane='xz')
            tube(name + '_shinogi', [(p[0], 0, p[1] - 0.001) for p in inner[1::2]], 0.0012, m('silver'), seg=4)
    piv = bpy.data.objects.new(name, None); link(piv); piv.location = loc; piv.rotation_euler = rot
    for o in cp.objs:
        if o.parent is None: o.parent = piv
    return piv

@prop('weapons', 'katana in its black lacquer scabbard (lying flat, edge up as it is worn)')
def katana():
    _sword('ka', 0.75, 0.27, 0.025, loc=(-0.24, 0, 0.022))

@prop('weapons', 'katana drawn: bare blade with temper line (hamon), ridge line and gold collar')
def katana_drawn():
    _sword('kd', 0.71, 0.26, 0.022, saya=False, loc=(-0.22, 0, 0.02))

@prop('weapons', 'wakizashi, the short companion sword, in a brown lacquer scabbard')
def wakizashi():
    _sword('wk', 0.5, 0.18, 0.014, loc=(-0.15, 0, 0.02), tsuba_r=0.034, saya_mat='lacquer_red')

@prop('weapons', 'tanto dagger, plain wooden mount (shirasaya-style scabbard with cord)')
def tanto():
    _sword('tn', 0.26, 0.11, 0.004, loc=(-0.08, 0, 0.016), tsuba_r=0.022, saya_mat='lacquer')

@prop('weapons', 'katana-kake: lacquered sword stand holding a daisho (long and short sword) pair')
def sword_rack():
    for s in (-1, 1):
        prism(f'sr_side{s}', [(-0.12, 0), (0.12, 0), (0.08, 0.04), (0.05, 0.38), (0.0, 0.42), (-0.05, 0.38), (-0.08, 0.04)], 0.03, m('lacquer'), loc=(s * 0.36, 0, 0), rot=(0, 0, math.pi / 2), plane='xz')
        for k, z in enumerate((0.2, 0.32)):
            bx(f'sr_hook{s}{k}', (s * 0.36, -0.04, z), (0.035, 0.06, 0.02), m('lacquer'))
    bx('sr_base', (0, 0, 0.015), (0.8, 0.16, 0.03), m('lacquer'))
    for s in (-1, 1): bx(f'sr_gold{s}', (s * 0.36, -0.016, 0.1), (0.032, 0.002, 0.03), m('lacquer_gold'))
    _sword('sr_ka', 0.66, 0.24, 0.022, loc=(-0.3, -0.05, 0.22), rot=(0, 0.04, 0))
    _sword('sr_wk', 0.44, 0.16, 0.012, loc=(-0.18, -0.05, 0.34), rot=(0, 0.02, 0), tsuba_r=0.032)

@prop('weapons', 'yari: straight spear, lacquered shaft with iron butt cap and a sheathed head')
def spear():
    L = 2.7
    rod('yr_shaft', (0, 0, 0), (0, 0, L), 0.015, m('lacquer'), segs=10); cy('yr_ishizuki', (0, 0, 0.05), 0.017, 0.1, m('iron'), seg=10)
    lathe('yr_collar', [(0, 0), (0.019, 0), (0.019, 0.06), (0.014, 0.08), (0, 0.08)], m('brass'), loc=(0, 0, L), seg=10)
    lathe('yr_head', [(0, 0), (0.012, 0), (0.014, 0.05), (0.009, 0.18), (0, 0.24)], m('steel'), loc=(0, 0, L + 0.08), seg=4, sx=1.0, sy=0.35)
    for k in range(6): ring(f'yr_bind{k}', 0.0165, 0.003, m('rope'), loc=(0, 0, 1.2 + k * 0.03), seg=12, seg2=3)

@prop('weapons', 'yari with a black feather sheath (keyari) as daimyo processions carried them')
def spear_procession():
    L = 2.9; rod('yp_shaft', (0, 0, 0), (0, 0, L), 0.016, m('lacquer_red'), segs=10)
    lathe('yp_sheath', [(0, 0), (0.06, 0.02), (0.11, 0.12), (0.12, 0.26), (0.08, 0.38), (0, 0.44)], m('hair'), loc=(0, 0, L - 0.05), seg=18)
    rnd = random.Random(6)
    for k in range(24):
        a = rnd.uniform(0, 6.28); z = L + rnd.uniform(0.0, 0.32); r = 0.1
        rod(f'yp_f{k}', (math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, z), (math.cos(a) * r * 1.35, math.sin(a) * r * 1.35, z - 0.08), 0.006, m('hair'), segs=3, r2=0.001)

@prop('weapons', 'naginata: curved glaive on a long oval shaft, with a black lacquer blade cover beside it')
def naginata():
    L = 1.8
    rod('ng_shaft', (0, 0, 0), (0, 0, L), 0.017, m('lacquer'), segs=10); cy('ng_butt', (0, 0, 0.06), 0.019, 0.12, m('iron'), seg=10)
    for k in range(5): ring(f'ng_ring{k}', 0.018, 0.003, m('brass'), loc=(0, 0, L - 0.25 + k * 0.05), seg=12, seg2=3)
    lathe('ng_habaki', [(0, 0), (0.02, 0), (0.019, 0.04), (0, 0.04)], m('gold'), loc=(0, 0, L), seg=10, sx=0.6)
    lathe('ng_tsuba', [(0, -0.004), (0.035, -0.004), (0.035, 0.004), (0, 0.004)], m('iron'), loc=(0, 0, L - 0.005), seg=12, sx=0.7)
    out = [(0.012 + 0.0, L + 0.04)]; inn = [(-0.016, L + 0.04)]
    for k in range(1, 13):
        t = k / 12; z = L + 0.04 + 0.52 * t; bend = 0.11 * t ** 2.2; w = 0.045 * (1 - 0.35 * t) + 0.02 * math.sin(t * 3.1)
        out.append((0.012 + bend, z)); inn.append((0.012 + bend - w, z))
    tip = (0.012 + 0.11 + 0.05, L + 0.04 + 0.6)
    prism('ng_blade', out + [tip] + inn[::-1], 0.007, m('steel'), plane='xz')
    prism('ng_hamon', out + [tip] + [(x - 0.012, z) for (x, z) in out[::-1]], 0.0074, m('white'), plane='xz')

@prop('weapons', 'yumi: tall asymmetric bamboo longbow, rattan-bound, strung, with its leather grip')
def bow():
    H = 2.2; g = 0.75  # grip a third of the way up
    pts = []
    for k in range(25):
        t = k / 24; z = t * H; d = (z - g) / (H - g) if z > g else (g - z) / g
        x = -0.09 * (1 - d ** 2) + 0.06 * d ** 6
        pts.append((x, 0, z))
    tube('bw_limb', pts, 0.012, m('lacquer'), seg=8, r1=0.008)
    for k in range(0, 24, 2): ring(f'bw_wrap{k}', 0.0125, 0.0025, m('rope'), loc=(pts[k][0], 0, pts[k][2]), seg=10, seg2=3)
    cy('bw_grip', (pts[8][0] - 0.0, 0, g), 0.015, 0.14, m('brown_cloth'), seg=10)
    rod('bw_string', (pts[0][0] + 0.04, 0, 0.04), (pts[-1][0] + 0.05, 0, H - 0.04), 0.0016, m('white'), segs=3)

@prop('weapons', 'yazutsu: lacquered quiver with a bundle of feathered arrows')
def quiver():
    lathe('qv', [(0, 0), (0.05, 0), (0.055, 0.6), (0.06, 0.62), (0, 0.62)], m('lacquer'), seg=16, sx=1.0, sy=0.7)
    for z in (0.12, 0.3, 0.5): ring(f'qv_b{z}', 0.054, 0.004, m('lacquer_gold'), loc=(0, 0, z), seg=16, seg2=3, sy=0.7)
    bx('qv_mon', (0, -0.04, 0.38), (0.04, 0.004, 0.04), m('lacquer_gold'))
    rnd = random.Random(8)
    for k in range(9):
        x, y = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.02, 0.02); top = 0.95 + rnd.uniform(-0.02, 0.02)
        rod(f'qv_ar{k}', (x, y, 0.5), (x * 1.6, y * 1.6, top), 0.004, m('bamboo'), segs=4)
        for f in range(3):
            a = f * 2.09 + rnd.uniform(0, 1)
            prism(f'qv_fl{k}{f}', [(0, 0), (0.016, 0.01), (0.016, 0.13), (0, 0.14)], 0.001, m('feather' if k % 3 else 'wood_dark'), loc=(x * 1.6, y * 1.6, top - 0.15), rot=(0, 0, a), plane='xz')

@prop('weapons', 'single arrow (ya): bamboo shaft, three hawk-feather fletchings, iron arrowhead')
def arrow():
    rod('ar_shaft', (-0.45, 0, 0.01), (0.45, 0, 0.01), 0.0045, m('bamboo'), segs=6)
    lathe('ar_head', [(0, 0), (0.006, 0), (0.008, 0.02), (0, 0.06)], m('iron'), loc=(0.45, 0, 0.01), rot=(0, math.pi / 2, 0), seg=4, sy=0.3)
    for f in range(3):
        a = f * 2.094; prism(f'ar_f{f}', [(-0.43, 0), (-0.42, 0.018), (-0.28, 0.018), (-0.27, 0)], 0.001, m('feather' if f else 'wood_dark'), loc=(0, 0, 0.01), rot=(a, 0, 0), plane='xz')
    for x in (-0.44, -0.26): ring(f'ar_bind{x}', 0.005, 0.0015, m('red'), loc=(x, 0, 0.01), rot=(0, math.pi / 2, 0), seg=8, seg2=3)

@prop('weapons', 'tanegashima: matchlock musket, hardwood stock, brass fittings, smouldering match cord')
def matchlock():
    L = 1.3
    prism('ml_stock', [(-0.32, -0.03), (0.6, 0.0), (0.6, 0.03), (-0.1, 0.035), (-0.32, 0.03)], 0.04, m('wood'), plane='xz')
    rod('ml_barrel', (-0.05, 0, 0.045), (L - 0.32, 0, 0.045), 0.014, m('iron'), segs=8, r2=0.012)
    for k, x in enumerate((0.1, 0.35, 0.58)): ring(f'ml_band{k}', 0.02, 0.004, m('brass'), loc=(x, 0, 0.03), rot=(0, math.pi / 2, 0), seg=10, seg2=3, sx=1.2)
    bx('ml_lock', (-0.02, -0.022, 0.03), (0.11, 0.006, 0.03), m('brass')); bx('ml_pan', (0.03, -0.025, 0.05), (0.02, 0.02, 0.006), m('brass'))
    tube('ml_serp', [(-0.02, -0.026, 0.03), (-0.04, -0.03, 0.07), (0.0, -0.03, 0.085), (0.025, -0.028, 0.06)], 0.003, m('brass'))
    tube('ml_cord', [(0.025, -0.028, 0.06), (0.0, -0.06, 0.05), (-0.15, -0.07, 0.0), (-0.3, -0.05, 0.0)], 0.004, m('rope'))
    sphere('ml_ember', (0.025, -0.028, 0.065), 0.005, m('ember'))
    rod('ml_rod', (0.05, 0, 0.012), (0.95, 0, 0.012), 0.004, m('wood_dark'), segs=4)
    bx('ml_trigger', (-0.12, 0, -0.03), (0.008, 0.006, 0.03), m('brass')); sphere('ml_sight', (L - 0.33, 0, 0.062), 0.004, m('brass'))

@prop('weapons', 'yoroi: a samurai\'s armour displayed on its box stand: lacquered plates laced in blue, helmet, mask')
def armour_stand():
    bx('ay_box', (0, 0, 0.18), (0.6, 0.45, 0.36), m('lacquer')); bx('ay_boxgold', (0, -0.227, 0.18), (0.16, 0.002, 0.16), m('lacquer_gold'))
    rod('ay_post', (0, 0, 0.36), (0, 0, 1.2), 0.02, m('wood_dark'))
    for row in range(5):  # cuirass: rows of lacquered plates laced in indigo
        z = 0.62 + row * 0.07; r = 0.2 - (0.02 if row > 2 else 0)
        lathe(f'ay_do{row}', [(r, z), (r + 0.01, z + 0.06), (r, z + 0.065)], m('lacquer'), seg=20, sy=0.75)
        for k in range(10):
            a = -math.pi / 2 + (k - 4.5) * 0.18; rod(f'ay_lace{row}{k}', (math.cos(a) * (r + 0.012), math.sin(a) * (r + 0.012) * 0.75, z + 0.005), (math.cos(a) * (r + 0.012), math.sin(a) * (r + 0.012) * 0.75, z + 0.06), 0.004, m('indigo'), segs=3)
    for side in (-1, 0, 1):  # kusazuri skirt panels
        for row in range(4):
            a = -math.pi / 2 + side * 0.65; cxy = (math.cos(a) * 0.21, math.sin(a) * 0.17)
            bx(f'ay_sk{side}{row}', (cxy[0], cxy[1] - 0.01 * row, 0.58 - row * 0.06), (0.17, 0.02, 0.05), m('lacquer'), rot=(0.12 * row, 0, a + math.pi / 2))
            bx(f'ay_skl{side}{row}', (cxy[0], cxy[1] - 0.012 - 0.01 * row, 0.58 - row * 0.06), (0.15, 0.004, 0.012), m('indigo'), rot=(0.12 * row, 0, a + math.pi / 2))
    for s in (-1, 1):  # sode shoulder guards
        for row in range(5):
            bx(f'ay_sode{s}{row}', (s * 0.27, -0.02, 0.96 - row * 0.065), (0.04, 0.2, 0.055), m('lacquer'), rot=(0, s * 0.25, 0))
            bx(f'ay_sodel{s}{row}', (s * 0.293, -0.02, 0.96 - row * 0.065), (0.006, 0.18, 0.012), m('indigo'), rot=(0, s * 0.25, 0))
    kabuto_at('ay_kb', (0, 0, 1.12))
    lathe('ay_menpo', [(0, 0), (0.07, 0.0), (0.085, 0.05), (0.07, 0.1), (0, 0.11)], m('lacquer_red'), loc=(0, -0.06, 1.02), seg=16, sy=0.6)
    sphere('ay_menpo_nose', (0, -0.115, 1.08), 0.018, m('lacquer_red'), scale=(0.8, 1.2, 1.2))

def kabuto_at(name, loc):
    x, y, z = loc
    lathe(name, [(0, 0.18), (0.08, 0.17), (0.13, 0.12), (0.145, 0.05), (0.145, 0.0), (0, 0)], m('iron'), loc=loc, seg=24)
    for k in range(16):  # riveted ridges (suji)
        a = k * math.pi / 8; rod(f'{name}_suji{k}', (x + math.cos(a) * 0.146, y + math.sin(a) * 0.146, z + 0.01), (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, z + 0.177), 0.0035, m('iron'), segs=3)
    cy(name + '_tehen', (x, y, z + 0.18), 0.025, 0.012, m('gold'), seg=12)
    for row in range(4):  # shikoro neck guard flaring out
        lathe(f'{name}_shik{row}', [(0.16 + row * 0.035, -0.01 - row * 0.04), (0.19 + row * 0.035, -0.05 - row * 0.04)], m('lacquer'), loc=loc, seg=24)
    for s in (-1, 1):
        bx(f'{name}_fuki{s}', (x + s * 0.17, y - 0.12, z - 0.02), (0.07, 0.02, 0.09), m('lacquer'), rot=(0, 0, s * 0.6))
    lathe(name + '_peak', [(0.145, 0.0), (0.17, -0.005)], m('iron'), loc=loc, seg=24)
    for s in (-1, 1):  # kuwagata horns
        prism(f'{name}_horn{s}', [(0, 0), (0.025, 0), (0.06 * s * 0 + 0.07, 0.2), (0.09, 0.24), (0.06, 0.22), (0.01, 0.05)], 0.004, m('gold'), loc=(x + s * 0.02, y - 0.15, z + 0.06), rot=(0, 0, 0) if s > 0 else (0, 0, math.pi), plane='xz')
    bx(name + '_maedate', (x, y - 0.152, z + 0.07), (0.04, 0.006, 0.04), m('gold'))

@prop('weapons', 'kabuto: ridged iron helmet with flaring neck guard and gilt horns, on its own')
def kabuto():
    kabuto_at('kb', (0, 0, 0.2))
    for s in (-1, 1): rod(f'kb_cord{s}', (s * 0.12, -0.04, 0.18), (s * 0.03, -0.12, 0.0), 0.004, m('red'), segs=3)

@prop('weapons', 'jingasa: lacquered conical war hat of foot soldiers, with the lord\'s crest')
def jingasa():
    lathe('jg', [(0, 0.12), (0.06, 0.11), (0.2, 0.04), (0.26, 0.0), (0.255, -0.005), (0.19, 0.03), (0.0, 0.10)], m('lacquer'), loc=(0, 0, 0.02), seg=26)
    ring('jg_crest', 0.04, 0.006, m('gold'), loc=(0, -0.12, 0.11), rot=(1.0, 0, 0), seg=18, seg2=3)
    bx('jg_crest_bar', (0, -0.125, 0.11), (0.07, 0.006, 0.006), m('gold'), rot=(1.0, 0, 0))

@prop('weapons', 'yari-kake: wall rack with three spears, under a lacquered hood')
def spear_rack():
    for s in (-1, 1): bx(f'yk_post{s}', (s * 0.4, 0, 1.2), (0.06, 0.06, 2.4), m('wood_dark'))
    for z in (0.3, 2.0): bx(f'yk_rail{z}', (0, 0, z), (0.9, 0.08, 0.06), m('wood_dark'))
    for k in range(3):
        x = -0.25 + k * 0.25
        rod(f'yk_s{k}', (x, -0.06, 0.05), (x, -0.06, 2.6), 0.014, m('lacquer'), segs=8)
        lathe(f'yk_h{k}', [(0, 0), (0.024, 0.0), (0.03, 0.15), (0.0, 0.28)], m('lacquer'), loc=(x, -0.06, 2.6), seg=12)
    bx('yk_hood', (0, 0, 2.45), (1.0, 0.16, 0.04), m('wood_dark'))

@prop('weapons', 'tate: tall wooden field shield with a brace leg and a painted crest')
def field_shield():
    bx('td', (0, 0, 0.75), (0.7, 0.05, 1.5), m('wood_light'))
    for z in (0.3, 1.2): bx(f'td_bar{z}', (0, 0.035, z), (0.72, 0.03, 0.06), m('wood'))
    rod('td_leg', (0, 0.05, 1.1), (0, 0.6, 0), 0.025, m('wood'))
    ring('td_crest', 0.18, 0.025, m('ink'), loc=(0, -0.027, 0.85), rot=(math.pi / 2, 0, 0), seg=24, seg2=4)
    for k in range(3): bx(f'td_bars{k}', (0, -0.027, 0.78 + k * 0.07), (0.22, 0.004, 0.03), m('ink'))

@prop('weapons', 'nobori: tall war banner on its L-shaped pole, white with a black crest')
def war_banner():
    rod('nb_pole', (0, 0, 0), (0, 0, 3.6), 0.02, m('bamboo'), segs=8); rod('nb_arm', (0, 0, 3.55), (0.5, 0, 3.55), 0.012, m('bamboo'), segs=6)
    poly('nb_cloth', [(0.02, 0, 1.4), (0.5, 0, 1.4), (0.5, 0, 3.53), (0.02, 0, 3.53)], [(0, 1, 2, 3)], m('white'))
    for z in (1.6, 2.1, 2.6, 3.1, 3.45): ring(f'nb_loop{z}', 0.022, 0.004, m('white'), loc=(0, 0, z), seg=10, seg2=3)
    for k, z in enumerate((2.9, 2.3)):
        ring(f'nb_mon{k}', 0.1, 0.018, m('ink'), loc=(0.26, -0.004, z), rot=(math.pi / 2, 0, 0), seg=20, seg2=4)
        sphere(f'nb_mon_c{k}', (0.26, -0.006, z), 0.05, m('ink'), scale=(1, 0.08, 1))
    poly('nb_stripe', [(0.02, -0.002, 3.25), (0.5, -0.002, 3.25), (0.5, -0.002, 3.53), (0.02, -0.002, 3.53)], [(0, 1, 2, 3)], m('red'))

@prop('weapons', 'jindaiko: big war drum on a wooden stand, with two beaters')
def war_drum():
    R, L = 0.38, 0.55
    lathe('wd', [(0, -L / 2), (R, -L / 2), (R + 0.04, -L / 4), (R + 0.05, 0), (R + 0.04, L / 4), (R, L / 2), (0, L / 2)], m('lacquer_red'), loc=(0, 0, 0.75), rot=(math.pi / 2, 0, 0), seg=28)
    for s in (-1, 1):
        cy(f'wd_skin{s}', (0, s * L / 2, 0.75), R + 0.03, 0.01, m('paper_old'), rot=(math.pi / 2, 0, 0), seg=28)
        for k in range(24):
            a = k * math.pi / 12; sphere(f'wd_tack{s}{k}', (math.cos(a) * (R + 0.015), s * (L / 2 - 0.02), 0.75 + math.sin(a) * (R + 0.015)), 0.008, m('gold'), sub=1)
        ring(f'wd_ring{s}', 0.05, 0.008, m('iron'), loc=(s * (R + 0.05), 0, 0.75), rot=(0, math.pi / 2, 0), seg=12)
    ring('wd_tomoe', 0.12, 0.02, m('ink'), loc=(0, -L / 2 - 0.007, 0.75), rot=(math.pi / 2, 0, 0), seg=20, seg2=4)
    for s in (-1, 1):
        rod(f'wd_leg{s}a', (s * 0.4, -0.2, 0), (s * 0.3, 0, 0.55), 0.035, m('wood_dark')); rod(f'wd_leg{s}b', (s * 0.4, 0.2, 0), (s * 0.3, 0, 0.55), 0.035, m('wood_dark'))
        bx(f'wd_cradle{s}', (s * 0.3, 0, 0.55), (0.08, 0.3, 0.05), m('wood_dark'))
    for k in range(2): rod(f'wd_bachi{k}', (0.3 + k * 0.05, -0.35, 0.02), (0.0 + k * 0.05, -0.6, 0.02), 0.016, m('cypress'), segs=8)

@prop('weapons', 'horagai: conch-shell war trumpet with its brass mouthpiece and braided cord')
def conch():
    with Capture() as cp:
        L = 0.34   # the shell lies along x: spire tip at x = 0 (with the brass mouthpiece), body whorl widening to the lip
        lathe('cc_body', [(0, 0.0), (0.02, 0.03), (0.04, 0.08), (0.075, 0.16), (0.1, 0.24), (0.095, 0.29), (0.05, 0.33), (0, L)], m('shell'), seg=24)
        for k in range(60):  # the spiral suture winding down the spire, with knobs
            t = k / 59; z = 0.03 + t * 0.24; r = 0.02 + (0.1 - 0.02) * min(1, (z - 0.03) / 0.21); a = t * 5.5 * 2 * math.pi
            sphere(f'cc_knob{k}', (math.cos(a) * r, math.sin(a) * r, z), 0.006 + 0.012 * t, m('shell'), scale=(1, 1, 0.7), sub=1)
        tube('cc_suture', [(math.cos(t * 11 * math.pi) * (0.021 + 0.08 * t), math.sin(t * 11 * math.pi) * (0.021 + 0.08 * t), 0.03 + t * 0.24) for t in [k / 80 for k in range(81)]], 0.003, m('clay'), seg=4)
        prism('cc_lip', [(0.0, 0.12), (0.12, 0.2), (0.13, 0.3), (0.06, 0.34), (0.0, 0.3)], 0.012, m('fish_red'), loc=(0.0, -0.085, 0.0), plane='xz', smooth=True)
        lathe('cc_mouth', [(0, -0.06), (0.012, -0.06), (0.016, -0.02), (0.02, 0.0), (0.016, 0.02), (0, 0.02)], m('brass'), seg=12)
        for z in (0.04, 0.1): ring(f'cc_net{z}', 0.03 + z * 0.4, 0.004, m('purple'), loc=(0, 0, z), seg=16, seg2=3)
    pivot('cc', cp.objs, (0.0, 0, 0.1), (0, math.pi / 2, 0))
    tube('cc_cord', [(0.04, 0.0, 0.13), (0.1, -0.13, 0.03), (0.22, -0.16, 0.01), (0.3, -0.12, 0.01)], 0.005, m('purple'))
    for k in range(5): rod(f'cc_tassel{k}', (0.3, -0.12, 0.01), (0.36, -0.15 + k * 0.012, 0.005), 0.003, m('purple'), segs=3)

@prop('weapons', 'jitte: the iron truncheon with a side hook carried by town police (okappiki), red tassel')
def jitte():
    rod('jt_rod', (0, 0, 0.01), (0.42, 0, 0.01), 0.008, m('iron'), segs=6, r2=0.006)
    tube('jt_hook', [(0.14, 0, 0.01), (0.15, 0.0, 0.04), (0.24, 0.0, 0.045)], 0.005, m('iron'))
    cy('jt_grip', (-0.05, 0, 0.01), 0.011, 0.13, m('lacquer_red'), rot=(0, math.pi / 2, 0), seg=10)
    tube('jt_cord', [(-0.11, 0, 0.01), (-0.15, -0.02, 0.005), (-0.2, -0.01, 0.005)], 0.004, m('red'))
    for k in range(5): rod(f'jt_tas{k}', (-0.2, -0.01, 0.005), (-0.27, -0.03 + k * 0.012, 0.002), 0.003, m('red'), segs=3)

@prop('weapons', 'bokken and fukuro-shinai: oak practice sword and leather-covered bamboo sword on a dojo rack')
def practice_swords():
    for s in (-1, 1): bx(f'bkr_post{s}', (s * 0.3, 0, 0.45), (0.05, 0.05, 0.9), m('wood'))
    for k, z in enumerate((0.45, 0.75)):
        bx(f'bkr_rail{k}', (0, 0, z), (0.7, 0.07, 0.03), m('wood'))
    for k, (z, mat, L) in enumerate([(0.48, 'wood', 1.0), (0.78, 'clay', 1.15)]):
        tube(f'bkr_sw{k}', [(-0.5, -0.04, z + 0.015), (0.0, -0.04, z + 0.02), (0.5, -0.04, z + 0.04)], 0.015, m(mat), seg=8, r1=0.012)
        if k == 0: lathe('bkr_tsuba', [(0, -0.005), (0.035, -0.005), (0.035, 0.005), (0, 0.005)], m('ink'), loc=(-0.24, -0.04, z + 0.017), rot=(0, math.pi / 2, 0), seg=12)
        else:
            for j in range(4): ring(f'bkr_tie{j}', 0.016, 0.003, m('ink'), loc=(-0.3 + j * 0.25, -0.04, z + 0.02 + j * 0.005), rot=(0, math.pi / 2, 0), seg=10, seg2=3)

@prop('weapons', 'mato: archery target, paper rings on a wooden drum, set on the sand bank (azuchi)')
def archery_target():
    bx('mt_sand', (0, 0.25, 0.12), (1.0, 0.5, 0.24), m('clay'))
    with Capture() as cp:
        R = 0.18; cy('mt', (0, 0.035, 0), R, 0.07, m('wood_light'), rot=(math.pi / 2, 0, 0), seg=32)
        for k, (r, c) in enumerate([(0.175, 'white'), (0.155, 'ink'), (0.125, 'white'), (0.1, 'ink'), (0.07, 'white'), (0.045, 'ink')]):
            cy(f'mt_r{k}', (0, -0.001 - 0.0012 * k, 0), r, 0.002, m(c), rot=(math.pi / 2, 0, 0), seg=32)
        for k, (x, z) in enumerate([(0.03, 0.05), (-0.06, -0.02), (0.08, -0.09)]):
            rod(f'mt_arrow{k}', (x, 0.03, z), (x - 0.02, -0.55, z + 0.04), 0.004, m('bamboo'), segs=4)
            for f in range(3): prism(f'mt_fl{k}{f}', [(0, 0), (0.12, 0.0), (0.12, 0.016), (0.0, 0.016)], 0.001, m('feather' if f else 'wood_dark'), loc=(x - 0.02, -0.42, z + 0.035), rot=(f * 2.09, 0, -1.57), plane='xz')
    pivot('mt_p', cp.objs, (0, 0, 0.45), (-0.12, 0, 0))
    for s in (-1, 1): rod(f'mt_leg{s}', (s * 0.12, 0.08, 0.0), (s * 0.08, 0.03, 0.4), 0.012, m('wood'), segs=6)

@prop('weapons', 'tessen: iron war fan, closed, with ribs and a tassel')
def war_fan():
    for k in range(8):
        prism(f'tf{k}', [(0, -0.008), (0.3, -0.014), (0.3, 0.014), (0, 0.008)], 0.0025, m('iron' if k in (0, 7) else 'lacquer'), loc=(0, 0, 0.004 + k * 0.0026), plane='xy')
    cy('tf_rivet', (0.01, 0, 0.015), 0.008, 0.026, m('brass'), seg=10)
    tube('tf_cord', [(0.0, 0, 0.015), (-0.03, 0, 0.01), (-0.06, -0.01, 0.004)], 0.003, m('purple'))
    for k in range(4): rod(f'tf_tas{k}', (-0.06, -0.01, 0.004), (-0.11, -0.025 + k * 0.01, 0.002), 0.003, m('purple'), segs=3)


# ================================================================== HOUSEHOLD
@prop('household', 'andon: paper floor lantern on a wooden frame, lit from inside (oil dish and wick)')
def andon():
    H, W = 0.78, 0.3
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'an_post{sx}{sy}', (sx * W / 2, sy * W / 2, H / 2), (0.022, 0.022, H), m('wood_dark'))
    for z in (0.22, 0.24 + 0.46, H): 
        for s in (-1, 1): bx(f'an_rx{z}{s}', (0, s * W / 2, z), (W, 0.02, 0.02), m('wood_dark')); bx(f'an_ry{z}{s}', (s * W / 2, 0, z), (0.02, W, 0.02), m('wood_dark'))
    for s in (-1, 1):
        poly(f'an_px{s}', [(-W / 2 + 0.01, s * (W / 2 - 0.004), 0.23), (W / 2 - 0.01, s * (W / 2 - 0.004), 0.23), (W / 2 - 0.01, s * (W / 2 - 0.004), 0.69), (-W / 2 + 0.01, s * (W / 2 - 0.004), 0.69)], [(0, 1, 2, 3)], ink('p_andon', (1.0, 0.93, 0.74), shade=0.0, wash=0.06))
        poly(f'an_py{s}', [(s * (W / 2 - 0.004), -W / 2 + 0.01, 0.23), (s * (W / 2 - 0.004), W / 2 - 0.01, 0.23), (s * (W / 2 - 0.004), W / 2 - 0.01, 0.69), (s * (W / 2 - 0.004), -W / 2 + 0.01, 0.69)], [(0, 1, 2, 3)], ink('p_andon', (1.0, 0.93, 0.74), shade=0.0, wash=0.06))
        for k in range(1, 4):
            z = 0.23 + k * 0.115; bx(f'an_lat{s}{k}', (0, s * (W / 2 + 0.002), z), (W, 0.006, 0.006), m('wood_dark'))
    bx('an_shelf', (0, 0, 0.22), (W, W, 0.015), m('wood_dark')); cy('an_dish', (0, 0, 0.24), 0.05, 0.012, m('clay'), seg=16)
    rod('an_wick', (0.03, 0, 0.245), (0.05, 0, 0.26), 0.003, m('ink'), segs=3); sphere('an_flame', (0.052, 0, 0.275), 0.01, m('flame'), scale=(0.7, 0.7, 1.6))
    tube('an_handle', [(-W / 2, 0, H), (-0.1, 0, H + 0.12), (0.1, 0, H + 0.12), (W / 2, 0, H)], 0.008, m('wood_dark'))

@prop('household', 'chochin: folding paper lantern with ribs, black caps and a painted crest, on a carrying stick')
def chochin():
    R, H = 0.14, 0.42
    prof = [(R * math.sqrt(max(0.06, 1 - ((z / H) * 2 - 1) ** 2)), z) for z in [k * H / 20 for k in range(21)]]
    lathe('ch', [(0, 0)] + prof + [(0, H)], ink('p_chochin', (0.98, 0.93, 0.78), shade=0.1, wash=0.08), loc=(0, 0, 0.1), seg=24)
    for k in range(1, 20, 2): ring(f'ch_rib{k}', prof[k][0] + 0.002, 0.0018, m('wood_dark'), loc=(0, 0, 0.1 + prof[k][1]), seg=24, seg2=3)
    for z in (0.09, 0.1 + H + 0.01): cy(f'ch_cap{z}', (0, 0, z), 0.07, 0.03, m('lacquer'), seg=20)
    ring('ch_mon', 0.06, 0.008, m('red'), loc=(0, -R - 0.002, 0.1 + H / 2), rot=(math.pi / 2, 0, 0), seg=20, seg2=4)
    for k in range(3): bx(f'ch_char{k}', (0.0, -R + 0.01, 0.17 + k * 0.03), (0.035, 0.001, 0.008), m('ink'), rot=(0.4, 0, 0))
    rod('ch_hang', (0, 0, H + 0.125), (0, 0, H + 0.2), 0.003, m('rope'), segs=3); ring('ch_hook', 0.02, 0.004, m('iron'), loc=(0, 0, H + 0.22), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)
    for k in range(4): rod(f'ch_tas{k}', (0, 0, 0.085), (0.01 * (k - 1.5), 0, 0.0), 0.003, m('red'), segs=3)

@prop('household', 'shokudai: tall iron candle stand with a lit candle and drip pan')
def candle_stand():
    for k in range(3):
        a = k * 2.094; tube(f'cs_leg{k}', [(0, 0, 0.1), (math.cos(a) * 0.07, math.sin(a) * 0.07, 0.05), (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.008)], 0.008, m('iron'), r1=0.006)
        sphere(f'cs_toe{k}', (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.008), 0.012, m('iron'), scale=(1, 1, 0.6), sub=1)
    lathe('cs_foot', [(0, 0.06), (0.025, 0.06), (0.02, 0.1), (0, 0.1)], m('iron'), seg=12)
    rod('cs_stem', (0, 0, 0.06), (0, 0, 0.62), 0.009, m('iron'), segs=8)
    lathe('cs_pan', [(0, 0.6), (0.06, 0.6), (0.065, 0.615), (0.06, 0.616), (0, 0.61)], m('iron'), seg=16)
    cy('cs_candle', (0, 0, 0.67), 0.016, 0.11, ink('p_candle', (0.95, 0.92, 0.84), shade=0.2), seg=12, r2=0.02)
    sphere('cs_flame', (0, 0, 0.745), 0.012, m('flame'), scale=(0.7, 0.7, 1.9))

@prop('household', 'hibachi: round ceramic brazier with glowing charcoal, iron trivet and a tetsubin kettle')
def hibachi():
    lathe('hb', [(0, 0), (0.2, 0), (0.22, 0.05), (0.22, 0.24), (0.2, 0.27), (0.18, 0.27), (0.18, 0.06), (0, 0.06)], m('glaze_blue'), seg=28)
    lathe('hb_band', [(0.2205, 0.12), (0.2205, 0.16)], m('glaze_white'), seg=28)
    cy('hb_ash', (0, 0, 0.2), 0.18, 0.01, m('ash'), seg=24)
    rnd = random.Random(9)
    for k in range(7): sphere(f'hb_coal{k}', (rnd.uniform(-0.07, 0.07), rnd.uniform(-0.07, 0.07), 0.21), 0.025, m('ember' if k % 2 else 'ink'), scale=(1.4, 1, 0.8))
    for k in range(3):
        a = k * 2.094; rod(f'hb_tri{k}', (math.cos(a) * 0.09, math.sin(a) * 0.09, 0.2), (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.26), 0.006, m('iron'), segs=4)
    ring('hb_triring', 0.07, 0.006, m('iron'), loc=(0, 0, 0.26), seg=16, seg2=4)
    tetsubin_at('hb_kettle', (0, 0, 0.265))
    rod('hb_tongs', (0.12, 0.05, 0.2), (0.3, 0.12, 0.33), 0.004, m('iron'), segs=4); rod('hb_tongs2', (0.12, 0.07, 0.2), (0.3, 0.13, 0.33), 0.004, m('iron'), segs=4)

def tetsubin_at(name, loc):
    x, y, z = loc
    lathe(name, [(0, 0), (0.07, 0.0), (0.1, 0.04), (0.1, 0.08), (0.07, 0.12), (0.035, 0.125), (0, 0.125)], m('iron'), loc=loc, seg=22)
    for k in range(5):  # hobnail texture (arare)
        for j in range(12):
            a = j * math.pi / 6 + k * 0.26; rr = 0.1 if 1 <= k <= 3 else 0.088; sphere(f'{name}_ar{k}{j}', (x + math.cos(a) * rr, y + math.sin(a) * rr, z + 0.025 + k * 0.018), 0.005, m('iron'), sub=1)
    cy(name + '_lid', (x, y, z + 0.13), 0.04, 0.012, m('iron'), seg=14); sphere(name + '_knob', (x, y, z + 0.145), 0.01, m('brass'), sub=1)
    tube(name + '_spout', [(x + 0.09, y, z + 0.05), (x + 0.13, y, z + 0.08), (x + 0.15, y, z + 0.11)], 0.012, m('iron'), r1=0.008)
    tube(name + '_bail', [(x - 0.06, y, z + 0.12)] + [(x + math.cos(a) * 0.06, y, z + 0.12 + math.sin(a) * 0.08) for a in [math.pi - t * math.pi / 8 for t in range(1, 8)]] + [(x + 0.06, y, z + 0.12)], 0.006, m('iron'))

@prop('household', 'irori: sunken floor hearth with a jizai-kagi pot hook, iron pot, fire and fish on skewers')
def irori():
    S = 1.0
    for s in (-1, 1):
        bx(f'ir_fx{s}', (0, s * S / 2, 0.04), (S + 0.1, 0.1, 0.08), m('wood_dark')); bx(f'ir_fy{s}', (s * S / 2, 0, 0.04), (0.1, S + 0.1, 0.08), m('wood_dark'))
    bx('ir_ash', (0, 0, 0.02), (S - 0.05, S - 0.05, 0.04), m('ash'))
    rnd = random.Random(10)
    for k in range(6): rod(f'ir_log{k}', (math.cos(k) * 0.3, math.sin(k) * 0.3, 0.05), (math.cos(k) * 0.05, math.sin(k) * 0.05, 0.09), 0.025, m('wood_dark'), segs=6)
    for k in range(5): sphere(f'ir_flame{k}', (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.14 + k * 0.02), 0.04 - k * 0.006, m('flame' if k % 2 else 'ember'), scale=(1, 1, 1.8))
    rod('ir_hook', (0, 0, 1.6), (0, 0, 0.7), 0.022, m('bamboo'), segs=8)
    prism('ir_fish', [(-0.12, 0), (0.1, 0.0), (0.16, 0.05), (0.1, 0.1), (-0.12, 0.08), (-0.2, 0.13), (-0.2, -0.04)], 0.04, m('wood_dark'), loc=(0.0, 0, 1.0), plane='xz', smooth=True)
    rod('ir_chain', (0, 0, 0.7), (0, 0, 0.5), 0.006, m('iron'), segs=4)
    lathe('ir_pot', [(0, 0.28), (0.1, 0.28), (0.17, 0.33), (0.17, 0.45), (0.15, 0.48), (0, 0.48)], m('iron'), seg=22)
    tube('ir_bail', [(-0.16, 0, 0.47), (-0.1, 0, 0.5), (0, 0, 0.51), (0.1, 0, 0.5), (0.16, 0, 0.47)], 0.006, m('iron'))
    for k in range(4):
        a = k * math.pi / 2 + 0.4; p = (math.cos(a) * 0.4, math.sin(a) * 0.4)
        rod(f'ir_skew{k}', (p[0], p[1], 0.03), (p[0] * 0.6, p[1] * 0.6, 0.35), 0.004, m('bamboo'), segs=3)
        o = sphere(f'ir_ayu{k}', (p[0] * 0.65, p[1] * 0.65, 0.3), 0.06, m('fish'), scale=(0.3, 0.12, 1.0)); o.rotation_euler = (0, 0, a)

@prop('household', 'kamado: clay cooking range with two fire mouths, rice pot with wooden lid, kettle')
def kamado():
    bx('km', (0, 0, 0.32), (1.2, 0.6, 0.64), m('plaster')); bx('km_top', (0, 0, 0.65), (1.24, 0.64, 0.04), m('clay'))
    for k, x in enumerate((-0.3, 0.3)):
        prism(f'km_mouth{k}', [(-0.12, 0), (0.12, 0), (0.12, 0.14), (0, 0.2), (-0.12, 0.14)], 0.02, m('ink'), loc=(x, -0.301, 0.08), plane='xz')
        for j in range(3): sphere(f'km_ember{k}{j}', (x - 0.05 + j * 0.05, -0.3, 0.12), 0.025, m('ember'), scale=(1, 0.3, 0.7))
    lathe('km_pot', [(0, 0.66), (0.17, 0.66), (0.2, 0.74), (0.26, 0.76), (0.26, 0.77), (0.2, 0.78), (0.18, 0.86), (0, 0.86)], m('iron'), loc=(-0.3, 0, 0), seg=24)
    cy('km_lid', (-0.3, 0, 0.875), 0.2, 0.03, m('cypress'), seg=24); bx('km_lidbar', (-0.3, 0, 0.9), (0.24, 0.04, 0.03), m('cypress'))
    tetsubin_at('km_kettle', (0.3, 0, 0.67))
    bx('km_floor', (0, -0.6, 0.005), (1.4, 0.6, 0.01), m('clay'))
    for k in range(5): rod(f'km_wood{k}', (0.5 + k * 0.04, -0.55, 0.03), (0.55 + k * 0.04, -0.9, 0.03), 0.025, m('wood'), segs=6)

@prop('household', 'tea ceremony set: kama kettle on a brazier, tea bowl, whisk, tea caddy, bamboo scoop, water jar')
def tea_set():
    lathe('tsf', [(0, 0), (0.16, 0), (0.17, 0.14), (0.15, 0.15), (0.0, 0.15)], m('clay'), seg=24)
    lathe('tsk', [(0, 0.15), (0.08, 0.15), (0.14, 0.2), (0.15, 0.26), (0.11, 0.31), (0.06, 0.32), (0, 0.32)], m('iron'), seg=24)
    cy('tsk_lid', (0, 0, 0.325), 0.06, 0.01, m('bronze'), seg=16)
    for s in (-1, 1): ring(f'tsk_ear{s}', 0.025, 0.005, m('iron'), loc=(s * 0.13, 0, 0.29), rot=(math.pi / 2, 0, 0), seg=10, seg2=3)
    lathe('tsb', [(0, 0), (0.035, 0), (0.035, 0.01), (0.055, 0.02), (0.065, 0.075), (0.06, 0.075), (0.05, 0.02), (0, 0.016)], m('glaze_brown'), loc=(0.3, -0.12, 0), seg=22)
    cy('tsb_tea', (0.3, -0.12, 0.05), 0.052, 0.004, ink('p_matcha', (0.45, 0.62, 0.32), shade=0.2), seg=20)
    lathe('tsw', [(0, 0.0), (0.02, 0.0), (0.028, 0.04), (0.012, 0.05), (0.008, 0.11), (0, 0.11)], m('bamboo'), loc=(0.42, -0.06, 0), seg=16)
    lathe('tsc', [(0, 0), (0.03, 0), (0.035, 0.03), (0.032, 0.06), (0.03, 0.065), (0, 0.065)], m('lacquer'), loc=(0.42, 0.1, 0), seg=18)
    rod('tssc', (0.3, 0.06, 0.005), (0.48, 0.0, 0.005), 0.004, m('bamboo'), segs=4)
    lathe('tsmz', [(0, 0), (0.1, 0), (0.11, 0.18), (0.1, 0.19), (0, 0.19)], m('celadon'), loc=(-0.3, 0.15, 0), seg=22)
    cy('tsmz_lid', (-0.3, 0.15, 0.195), 0.1, 0.012, m('lacquer'), seg=22)

@prop('household', 'dobin teapot with a bamboo handle and two yunomi cups')
def teapot():
    lathe('tp', [(0, 0), (0.06, 0), (0.085, 0.04), (0.08, 0.08), (0.05, 0.11), (0, 0.11)], m('glaze_brown'), seg=22)
    cy('tp_lid', (0, 0, 0.115), 0.045, 0.012, m('glaze_brown'), seg=16); sphere('tp_knob', (0, 0, 0.13), 0.01, m('glaze_brown'), sub=1)
    tube('tp_spout', [(0.075, 0, 0.04), (0.11, 0, 0.07), (0.13, 0, 0.1)], 0.012, m('glaze_brown'), r1=0.007)
    tube('tp_handle', [(-0.05, 0, 0.1), (-0.05, 0, 0.17), (0.05, 0, 0.17), (0.05, 0, 0.1)], 0.007, m('bamboo'))
    for k in range(2): lathe(f'tp_cup{k}', [(0, 0), (0.025, 0), (0.033, 0.075), (0.03, 0.075), (0.022, 0.006), (0, 0.006)], m('glaze_white' if k else 'celadon'), loc=(0.16 + k * 0.08, -0.08, 0), seg=18)

@prop('household', 'zen: individual lacquered meal tray on legs with rice, soup, pickles and grilled fish')
def meal_tray():
    bx('zn', (0, 0, 0.17), (0.36, 0.36, 0.03), m('lacquer_red'))
    for s in (-1, 1): bx(f'zn_leg{s}', (s * 0.15, 0, 0.08), (0.03, 0.34, 0.16), m('lacquer_red'))
    lathe('zn_rice', [(0, 0.185), (0.03, 0.185), (0.055, 0.25), (0.052, 0.25), (0, 0.27)], m('lacquer'), loc=(-0.08, -0.07, 0), seg=18)
    sphere('zn_ricet', (-0.08, -0.07, 0.25), 0.05, m('rice'), scale=(1, 1, 0.45))
    lathe('zn_soup', [(0, 0.185), (0.03, 0.185), (0.05, 0.25), (0, 0.25)], m('lacquer_red'), loc=(0.08, -0.07, 0), seg=18)
    cy('zn_lid', (0.08, -0.07, 0.255), 0.05, 0.012, m('lacquer'), seg=18)
    bx('zn_plate', (0.0, 0.09, 0.19), (0.2, 0.1, 0.012), m('glaze_white'))
    sphere('zn_fish', (0.0, 0.09, 0.205), 0.08, m('fish_red'), scale=(1, 0.28, 0.18))
    lathe('zn_pickle', [(0, 0.185), (0.03, 0.185), (0.03, 0.2), (0, 0.2)], m('celadon'), loc=(0.13, 0.12, 0), seg=14)
    sphere('zn_pk', (0.13, 0.12, 0.205), 0.02, m('egg'), scale=(1.2, 0.6, 0.5))
    for k in range(2): rod(f'zn_hashi{k}', (-0.16, -0.155 + k * 0.012, 0.19), (0.07, -0.155 + k * 0.012, 0.19), 0.0035, m('lacquer'), segs=4, r2=0.002)

@prop('household', 'byobu: six-panel folding screen painted with pines and gold clouds')
def folding_screen():
    n = 6; pw = 0.36; H = 1.5
    for k in range(n):
        a = 0.35 if k % 2 else -0.35; x = (k - n / 2 + 0.5) * pw * math.cos(0.35)
        y = 0.06 if k % 2 else -0.06
        bx(f'by{k}', (x, y, H / 2 + 0.02), (pw, 0.018, H), m('lacquer'), rot=(0, 0, a))
        o = bx(f'by_gold{k}', (x, y - 0.011, H / 2 + 0.02), (pw - 0.04, 0.003, H - 0.06), m('lacquer_gold'), rot=(0, 0, a))
        for j in range(3):
            o2 = sphere(f'by_pine{k}{j}', (x + (j - 1) * 0.08, y - 0.016, 0.5 + 0.25 * ((k + j) % 3)), 0.09, m('green_cloth'), scale=(1.4, 0.05, 0.45)); o2.rotation_euler = (0, 0, a)
        o3 = sphere(f'by_cloud{k}', (x, y - 0.015, 1.25), 0.12, m('gold'), scale=(1.2, 0.05, 0.3)); o3.rotation_euler = (0, 0, a)

@prop('household', 'futon rolled up with its quilt, and a buckwheat pillow')
def futon():
    cy('ft', (0, 0, 0.17), 0.17, 1.0, m('indigo'), rot=(0, math.pi / 2, 0), seg=22); cy('ft_in', (0, 0, 0.17), 0.12, 1.006, m('white'), rot=(0, math.pi / 2, 0), seg=22)
    for x in (-0.3, 0.3): ring(f'ft_tie{x}', 0.172, 0.01, m('rope'), loc=(x, 0, 0.17), rot=(0, math.pi / 2, 0), seg=22, seg2=4)
    for k in range(6): ring(f'ft_pat{k}', 0.04, 0.004, m('white'), loc=(-0.4 + k * 0.16, -0.171, 0.22), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)
    cy('ft_pillow', (0.0, -0.35, 0.06), 0.06, 0.3, m('brown_cloth'), rot=(0, math.pi / 2, 0), seg=16)

@prop('household', 'zabuton floor cushions, stacked, with corner tassels')
def cushions():
    for k in range(3):
        rz = k * 0.09 - 0.05; pillow(f'zb{k}', 0.55, 0.55, 0.085, m(['indigo', 'purple', 'brown_cloth'][k]), loc=(0, 0, k * 0.075), rz=rz)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy_ = sx * 0.235, sy * 0.235; x = cx * math.cos(rz) - cy_ * math.sin(rz); y = cx * math.sin(rz) + cy_ * math.cos(rz)
                sphere(f'zb_t{k}{sx}{sy}', (x, y, 0.04 + k * 0.075), 0.012, m('white'), sub=1)
        sphere(f'zb_tuft{k}', (0, 0, 0.08 + k * 0.075), 0.012, m('white'), scale=(1, 1, 0.4), sub=1)

@prop('household', 'writing desk (bundai) with inkstone, ink stick, brushes on a rest, paper weight and a letter')
def writing_desk():
    bx('wd_top', (0, 0, 0.3), (0.7, 0.32, 0.025), m('lacquer'))
    for s in (-1, 1):
        prism(f'wd_leg{s}', [(-0.14, 0), (0.14, 0), (0.12, 0.02), (0.02, 0.06), (0.02, 0.29), (-0.02, 0.29), (-0.02, 0.06), (-0.12, 0.02)], 0.02, m('lacquer'), loc=(s * 0.31, 0, 0), rot=(0, 0, math.pi / 2), plane='xz')
        bx(f'wd_gold{s}', (s * 0.2, -0.161, 0.3), (0.12, 0.002, 0.012), m('lacquer_gold'))
    bx('wd_stone', (-0.2, 0.02, 0.325), (0.1, 0.18, 0.025), m('stone')); bx('wd_well', (-0.2, 0.08, 0.338), (0.08, 0.05, 0.002), m('ink'))
    bx('wd_stick', (-0.12, 0.08, 0.322), (0.02, 0.08, 0.012), m('ink'))
    bx('wd_paper', (0.12, 0.0, 0.3135), (0.34, 0.24, 0.002), m('paper'))
    for k in range(4): bx(f'wd_line{k}', (0.24 - k * 0.05, 0.0, 0.315), (0.01, 0.15 - k * 0.02, 0.0006), m('ink'))
    bx('wd_rest', (0.0, -0.12, 0.325), (0.18, 0.02, 0.025), m('lacquer_red'))
    for k in range(3):
        rod(f'wd_brush{k}', (-0.08 + k * 0.03, -0.12, 0.34), (-0.08 + k * 0.03 + 0.02, -0.12 - 0.17, 0.32), 0.006, m('bamboo'), segs=6)
        lathe(f'wd_tip{k}', [(0, 0), (0.007, 0), (0.0045, 0.03), (0, 0.04)], m('ink'), loc=(-0.06 + k * 0.03, -0.29, 0.32), rot=(math.pi / 2 + 0.1, 0, 0), seg=8)
    bx('wd_weight', (0.12, 0.13, 0.322), (0.3, 0.025, 0.02), m('bronze'))

@prop('household', 'makimono: hand scrolls, one rolled and tied, one half open showing brushed text')
def scrolls():
    cy('scr1', (-0.12, 0.08, 0.03), 0.03, 0.3, m('silk_gold'), rot=(0, math.pi / 2, 0), seg=16)
    for s in (-1, 1): cy(f'scr1_rod{s}', (-0.12 + s * 0.16, 0.08, 0.03), 0.01, 0.03, m('lacquer'), rot=(0, math.pi / 2, 0), seg=10)
    ring('scr1_tie', 0.031, 0.004, m('purple'), loc=(-0.12, 0.08, 0.03), rot=(0, math.pi / 2, 0), seg=16, seg2=3)
    cy('scr2', (-0.1, -0.12, 0.025), 0.025, 0.28, m('paper_old'), rot=(math.pi / 2, 0, 0), seg=16)
    bx('scr2_sheet', (0.12, -0.12, 0.002), (0.42, 0.28, 0.002), m('paper_old'))
    for k in range(8): bx(f'scr2_l{k}', (0.3 - k * 0.045, -0.12, 0.0035), (0.012, 0.2 - (k % 3) * 0.03, 0.0005), m('ink'))
    bx('scr2_seal', (0.0, -0.06, 0.0035), (0.02, 0.02, 0.0006), m('red'))

@prop('household', 'kakejiku: hanging scroll with an ink landscape, silk border and weighted roller')
def hanging_scroll():
    W, H = 0.45, 1.6
    poly('hs_silk', [(-W / 2, 0, 0.0), (W / 2, 0, 0.0), (W / 2, 0, H), (-W / 2, 0, H)], [(0, 1, 2, 3)], m('green_cloth'))
    poly('hs_paper', [(-W / 2 + 0.05, -0.002, 0.3), (W / 2 - 0.05, -0.002, 0.3), (W / 2 - 0.05, -0.002, 1.25), (-W / 2 + 0.05, -0.002, 1.25)], [(0, 1, 2, 3)], m('paper_old'))
    for k, (x, z, w, h) in enumerate([(-0.05, 0.75, 0.22, 0.3), (0.08, 0.62, 0.16, 0.2), (-0.1, 0.5, 0.12, 0.08)]):
        prism(f'hs_mtn{k}', [(x - w / 2, z - h / 2), (x, z + h / 2), (x + w / 2, z - h / 2)], 0.001, ink(f'p_wash{k}', (0.35 + k * 0.15, 0.37 + k * 0.15, 0.40 + k * 0.15), shade=0.0, wash=0.2), loc=(0, -0.003, 0), plane='xz')
    sphere('hs_moon', (0.1, -0.003, 1.1), 0.03, m('paper'), scale=(1, 0.05, 1))
    cy('hs_roller', (0, 0, 0.0), 0.014, W + 0.08, m('lacquer'), rot=(0, math.pi / 2, 0), seg=12)
    for s in (-1, 1): cy(f'hs_end{s}', (s * (W / 2 + 0.05), 0, 0), 0.018, 0.03, m('lacquer_gold'), rot=(0, math.pi / 2, 0), seg=12)
    bx('hs_top', (0, 0, H), (W, 0.012, 0.02), m('wood_dark')); tube('hs_cord', [(-0.1, 0, H), (0, 0, H + 0.12), (0.1, 0, H)], 0.003, m('purple'))
    for s in (-1, 1): poly(f'hs_futai{s}', [(s * 0.08 - 0.015, -0.004, 1.1), (s * 0.08 + 0.015, -0.004, 1.1), (s * 0.08 + 0.015, -0.004, H), (s * 0.08 - 0.015, -0.004, H)], [(0, 1, 2, 3)], m('silk_gold'))
    for o in [ob for ob in bpy.data.objects if ob.name.startswith('hs_')]: o.location.z += 0.2

def wagasa_at(name, loc, open_=True, mat='red'):
    x, y, z = loc; R = 0.5
    if open_:
        lathe(name, [(0, 0.85), (R * 0.4, 0.82), (R * 0.8, 0.74), (R, 0.68), (R - 0.01, 0.675), (0, 0.84)], m(mat), loc=loc, seg=32)
        for k in range(32):
            a = k * math.pi / 16; rod(f'{name}_rib{k}', (x + math.cos(a) * 0.04, y + math.sin(a) * 0.04, z + 0.84), (x + math.cos(a) * R, y + math.sin(a) * R, z + 0.675), 0.0025, m('bamboo'), segs=3)
            rod(f'{name}_str{k}', (x + math.cos(a) * 0.02, y + math.sin(a) * 0.02, z + 0.55), (x + math.cos(a) * R * 0.55, y + math.sin(a) * R * 0.55, z + 0.79), 0.0018, m('bamboo'), segs=3)
        ring(name + '_band', R * 0.35, 0.012, m('white'), loc=(x, y, z + 0.825), seg=32, seg2=3)
        cy(name + '_top', (x, y, z + 0.86), 0.04, 0.03, m('lacquer'), seg=12)
        rod(name + '_shaft', (x, y, z), (x, y, z + 0.86), 0.01, m('bamboo'), segs=8)
        for k in range(4): ring(f'{name}_wrap{k}', 0.011, 0.002, m('rope'), loc=(x, y, z + 0.05 + k * 0.03), seg=10, seg2=3)
    else:
        lathe(name, [(0, 0.12), (0.035, 0.2), (0.04, 0.5), (0.03, 0.85), (0, 0.9)], m(mat), loc=loc, seg=16)
        for k in range(8):
            a = k * math.pi / 4; rod(f'{name}_fold{k}', (x + math.cos(a) * 0.034, y + math.sin(a) * 0.034, z + 0.2), (x + math.cos(a) * 0.028, y + math.sin(a) * 0.028, z + 0.85), 0.003, m(mat), segs=3)
        rod(name + '_shaft', (x, y, z), (x, y, z + 0.2), 0.01, m('bamboo'), segs=8); ring(name + '_tie', 0.04, 0.004, m('white'), loc=(x, y, z + 0.5), seg=14, seg2=3)
        cy(name + '_top', (x, y, z + 0.9), 0.02, 0.04, m('lacquer'), seg=10)

@prop('household', 'wagasa: oiled-paper umbrella, open, red with a white ring (janome style)')
def umbrella_open():
    wagasa_at('wg', (0, 0, 0))

@prop('household', 'wagasa: two closed umbrellas leaning together, indigo and oil-brown')
def umbrella_closed():
    with Capture() as c1: wagasa_at('wgc1', (0, 0, 0), open_=False, mat='indigo')
    pivot('wgc1_p', c1.objs, (-0.05, 0, 0), (0, 0.12, 0))
    with Capture() as c2: wagasa_at('wgc2', (0, 0, 0), open_=False, mat='brown_cloth')
    pivot('wgc2_p', c2.objs, (0.12, 0, 0), (0, -0.1, 0))

@prop('household', 'sensu: folding fan, open, gold leaf with a painted wave, and one closed')
def fans():
    n = 15; R0, R1 = 0.05, 0.26
    for k in range(n):
        a0 = math.radians(20 + 140 * k / n); a1 = math.radians(20 + 140 * (k + 1) / n)
        v = [(math.cos(a0) * R0, 0, math.sin(a0) * R0), (math.cos(a0) * R1, 0, math.sin(a0) * R1), (math.cos(a1) * R1, -0.01 * (k % 2), math.sin(a1) * R1), (math.cos(a1) * R0, -0.005 * (k % 2), math.sin(a1) * R0)]
        poly(f'fn{k}', v, [(0, 1, 2, 3)], m('lacquer_gold' if k % 3 else 'gold'))
        rod(f'fn_rib{k}', (0, 0, 0), (math.cos(a0) * R0 * 1.1, 0.002, math.sin(a0) * R0 * 1.1), 0.0025, m('bamboo'), segs=3)
    tube('fn_wave', [(math.cos(math.radians(a)) * 0.17, -0.012, math.sin(math.radians(a)) * 0.17 + 0.015 * math.sin(a / 8)) for a in range(30, 155, 8)], 0.006, m('indigo'))
    sphere('fn_sun', (0.0, -0.012, 0.2), 0.03, m('red'), scale=(1, 0.1, 1))
    cy('fn_rivet', (0, 0, 0), 0.008, 0.01, m('brass'), rot=(math.pi / 2, 0, 0), seg=10)
    for o in [ob for ob in bpy.data.objects if ob.name.startswith('fn')]: o.location.z += 0.03
    for k in range(10): prism(f'fc{k}', [(0, -0.006), (0.25, -0.011), (0.25, 0.011), (0, 0.006)], 0.0022, m('bamboo' if k in (0, 9) else 'paper'), loc=(0.15, -0.15, 0.003 + k * 0.0023), plane='xy')

@prop('household', 'footwear: wooden geta with red thongs, and straw waraji sandals')
def footwear():
    for s in (-1, 1):
        x = s * 0.07
        bx(f'gt{s}', (x, 0.0, 0.065), (0.1, 0.23, 0.02), m('cypress'))
        for y in (-0.06, 0.06): bx(f'gt_tooth{s}{y}', (x, y, 0.03), (0.1, 0.02, 0.05), m('cypress'))
        tube(f'gt_strap{s}', [(x - 0.045, 0.03, 0.075), (x - 0.02, -0.04, 0.1), (x, -0.07, 0.076)], 0.006, m('red')); tube(f'gt_strap2{s}', [(x + 0.045, 0.03, 0.075), (x + 0.02, -0.04, 0.1), (x, -0.07, 0.076)], 0.006, m('red'))
        x2 = 0.3 + s * 0.07
        o = sphere(f'wj{s}', (x2, 0.0, 0.008), 0.5, m('straw'), scale=(0.09, 0.24, 0.016), sub=2)
        for k in range(4): rod(f'wj_r{s}{k}', (x2 - 0.04, -0.08 + k * 0.05, 0.016), (x2 + 0.04, -0.08 + k * 0.05, 0.016), 0.003, m('rope'), segs=3)
        tube(f'wj_tie{s}', [(x2, -0.11, 0.018), (x2 - 0.05, -0.02, 0.05), (x2 + 0.05, 0.05, 0.05), (x2, 0.1, 0.018)], 0.004, m('rope'))

@prop('household', 'kyodai: lady\'s lacquered mirror stand with a round bronze mirror, comb and hairpins')
def mirror_stand():
    bx('kd_box', (0, 0, 0.1), (0.3, 0.22, 0.2), m('lacquer'))
    for k in range(2): bx(f'kd_dr{k}', (0, -0.111, 0.05 + k * 0.09), (0.26, 0.004, 0.07), m('lacquer_red')); ring(f'kd_pull{k}', 0.012, 0.002, m('gold'), loc=(0, -0.116, 0.05 + k * 0.09), rot=(math.pi / 2, 0, 0), seg=10, seg2=3)
    for s in (-1, 1): rod(f'kd_post{s}', (s * 0.1, 0.04, 0.2), (s * 0.1, 0.04, 0.5), 0.008, m('lacquer'), segs=6)
    cy('kd_mirror', (0, 0.03, 0.43), 0.11, 0.012, m('bronze'), rot=(math.pi / 2 - 0.2, 0, 0), seg=28)
    cy('kd_face', (0, 0.022, 0.43), 0.1, 0.004, m('silver'), rot=(math.pi / 2 - 0.2, 0, 0), seg=28)
    prism('kd_comb', [(-0.05, 0), (0.05, 0), (0.05, 0.03), (0.0, 0.04), (-0.05, 0.03)], 0.008, m('lacquer_red'), loc=(0.2, -0.05, 0.0), plane='xz', rot=(math.pi / 2, 0, 0.3))
    for k in range(2): rod(f'kd_pin{k}', (0.18, -0.12 + k * 0.02, 0.004), (0.32, -0.1 + k * 0.02, 0.004), 0.002, m('gold'), segs=3); sphere(f'kd_pinb{k}', (0.32, -0.1 + k * 0.02, 0.006), 0.008, m('red'), sub=1)

@prop('household', 'tabako-bon: smoking box with a little ash pot, ember pot and a long kiseru pipe')
def smoking_set():
    bx('tb', (0, 0, 0.06), (0.26, 0.17, 0.12), m('wood')); tube('tb_handle', [(-0.12, 0, 0.12), (-0.12, 0, 0.22), (0.12, 0, 0.22), (0.12, 0, 0.12)], 0.008, m('wood'))
    lathe('tb_hi', [(0, 0.12), (0.045, 0.12), (0.05, 0.18), (0.045, 0.18), (0, 0.16)], m('celadon'), loc=(-0.05, 0, 0), seg=18)
    for k in range(3): sphere(f'tb_ember{k}', (-0.05 + k * 0.01, 0, 0.17), 0.012, m('ember'), sub=1)
    cy('tb_ash', (0.06, 0, 0.15), 0.025, 0.07, m('bamboo'), seg=12)
    rod('tb_kiseru', (-0.15, -0.1, 0.02), (0.25, -0.12, 0.02), 0.005, m('bamboo'), segs=6)
    lathe('tb_bowl', [(0, 0), (0.006, 0), (0.01, 0.015), (0.012, 0.02), (0, 0.02)], m('brass'), loc=(0.25, -0.12, 0.02), seg=10)
    cy('tb_mouth', (-0.17, -0.1, 0.02), 0.006, 0.05, m('brass'), rot=(0, math.pi / 2, 0), seg=8)

@prop('household', 'broom and dustpan: a bundle of sorghum straw on a bamboo handle, a woven dustpan')
def broom():
    rod('br_handle', (0, 0, 0.35), (0, 0, 1.3), 0.012, m('bamboo'), segs=8)
    lathe('br_head', [(0.0, 0.0), (0.12, 0.0), (0.09, 0.2), (0.035, 0.38), (0, 0.4)], m('straw'), seg=18, sx=1.0, sy=0.35)
    for k in range(3): ring(f'br_tie{k}', 0.04 + k * 0.012, 0.004, m('red'), loc=(0, 0, 0.33 - k * 0.05), seg=14, seg2=3, sy=0.4)
    prism('br_pan', [(-0.15, 0), (0.15, 0), (0.12, 0.25), (-0.12, 0.25)], 0.01, m('bamboo'), loc=(0.4, 0, 0.005), plane='xy')
    for s in (-1, 1): bx(f'br_pside{s}', (0.4 + s * 0.135, 0.12, 0.04), (0.01, 0.25, 0.08), m('bamboo'), rot=(0, 0, s * 0.12))
    bx('br_pback', (0.4, 0.245, 0.05), (0.25, 0.01, 0.1), m('bamboo'))

@prop('household', 'oke-buro: round cedar bathtub with steam, a wooden stool and a bucket (sento or home)')
def bathtub():
    stave_bucket('ob', 0.42, 0.44, 0.72, m('cypress'), hoops=(0.12, 0.5, 0.88), hoop_mat=m('copper'))
    cy('ob_water', (0, 0, 0.62), 0.42, 0.005, m('water'), seg=28)
    for k in range(3): sphere(f'ob_steam{k}', (-0.1 + k * 0.1, 0.0, 0.85 + k * 0.08), 0.12, ink('p_steam', (0.95, 0.95, 0.94), shade=0.0, wash=0.05), scale=(1.4, 0.6, 0.7))
    bx('ob_stool', (0.62, -0.1, 0.15), (0.28, 0.18, 0.03), m('cypress'))
    for s in (-1, 1): bx(f'ob_stleg{s}', (0.62 + s * 0.11, -0.1, 0.07), (0.03, 0.18, 0.14), m('cypress'))
    for o in stave_bucket('ob_bk', 0.1, 0.11, 0.14, m('cypress'), hoops=(0.2, 0.8)): o.location = o.location + Vector((0.62, -0.1, 0.165))


# ================================================================== FOOD
@prop('food', 'rice bowl heaped with rice, chopsticks laid on a chopstick rest')
def rice_bowl():
    lathe('rb', [(0, 0), (0.025, 0), (0.025, 0.01), (0.06, 0.06), (0.055, 0.06), (0, 0.012)], m('glaze_white'), seg=22)
    lathe('rb_band', [(0.058, 0.05), (0.0605, 0.058)], m('glaze_blue'), seg=22)
    sphere('rb_rice', (0, 0, 0.055), 0.055, m('rice'), scale=(1, 1, 0.55), sub=3)
    rnd = random.Random(2)
    for k in range(30):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.05); sphere(f'rb_g{k}', (math.cos(a) * r, math.sin(a) * r, 0.055 + 0.028 * (1 - (r / 0.055) ** 2)), 0.004, m('rice'), scale=(1.6, 0.8, 0.8), sub=1)
    bx('rb_rest', (0.09, -0.06, 0.006), (0.02, 0.03, 0.012), m('celadon'))
    for k in range(2): rod(f'rb_hashi{k}', (0.09, -0.068 + k * 0.012, 0.014), (-0.12, -0.075 + k * 0.012, 0.004), 0.0035, m('lacquer_red'), segs=4, r2=0.002)

@prop('food', 'kake soba: buckwheat noodles in hot broth with spring onion, in a deep lacquer bowl')
def soba_bowl():
    lathe('sbw', [(0, 0), (0.035, 0), (0.035, 0.012), (0.08, 0.07), (0.075, 0.07), (0, 0.016)], m('lacquer_red'), seg=24)
    lathe('sbw_out', [(0.0805, 0.069), (0.036, 0.014)], m('lacquer'), seg=24)
    cy('sbw_broth', (0, 0, 0.058), 0.068, 0.004, m('broth'), seg=24)
    rnd = random.Random(3)
    for k in range(14):
        a = rnd.uniform(0, 6.28); tube(f'sbw_n{k}', [(math.cos(a + t) * 0.05 * (0.4 + t), math.sin(a + t) * 0.05 * (0.4 + t), 0.061) for t in (0, 0.3, 0.6, 0.9)], 0.0025, m('soba'), seg=4)
    for k in range(6): cy(f'sbw_negi{k}', (0.02 + rnd.uniform(-0.02, 0.02), 0.01 + rnd.uniform(-0.02, 0.02), 0.064), 0.005, 0.003, m('leaf_light'), seg=8)
    bx('sbw_kama', (-0.02, -0.02, 0.063), (0.04, 0.012, 0.006), m('white')); bx('sbw_kama2', (-0.02, -0.02, 0.064), (0.03, 0.006, 0.0062), m('red'))

@prop('food', 'Edo-style nigiri sushi (big, as street stalls sold them) on a wooden geta board, with ginger')
def sushi():
    bx('su_board', (0, 0, 0.03), (0.3, 0.14, 0.02), m('cypress'))
    for s in (-1, 1): bx(f'su_leg{s}', (s * 0.1, 0, 0.01), (0.02, 0.14, 0.02), m('cypress'))
    tops = [('tuna', None), ('fish', None), ('egg', 'nori'), ('salmon', None), ('fish_red', None)]
    for k, (t, band) in enumerate(tops):
        x = -0.11 + k * 0.055
        sphere(f'su_rice{k}', (x, 0, 0.055), 0.5, m('rice'), scale=(0.035, 0.065, 0.032), sub=3)
        o = sphere(f'su_top{k}', (x, 0, 0.068), 0.5, m(t), scale=(0.042, 0.085, 0.014), sub=3)
        if band: bx(f'su_band{k}', (x, 0, 0.062), (0.044, 0.014, 0.03), m(band))
    for k in range(3): sphere(f'su_ginger{k}', (0.13, 0.03 - k * 0.012, 0.045), 0.012, ink('p_gari', (0.96, 0.82, 0.78), shade=0.3), scale=(1.2, 1.0, 0.3))
    o = prism('su_leaf', [(-0.03, 0), (0.0, 0.04), (0.04, 0.0), (0.0, -0.035)], 0.002, m('leaf'), loc=(0.135, 0.0, 0.041), plane='xy')

@prop('food', 'onigiri rice balls wrapped in nori, on a bamboo-sheath wrapper with a pickled plum')
def onigiri():
    prism('og_leaf', [(-0.16, -0.08), (0.16, -0.08), (0.2, 0.0), (0.16, 0.08), (-0.16, 0.08), (-0.2, 0.0)], 0.003, m('bamboo'), loc=(0, 0, 0.0015), plane='xy')
    for k in range(3):
        x = -0.08 + k * 0.08
        prism(f'og{k}', [(-0.04, 0), (0.04, 0), (0.045, 0.012), (0.012, 0.07), (-0.012, 0.07), (-0.045, 0.012)], 0.035, m('rice'), loc=(x, 0, 0.003), rot=(0, 0, 0), plane='xz', smooth=True)
        bx(f'og_nori{k}', (x, 0, 0.02), (0.092, 0.037, 0.035), m('nori'))
    sphere('og_ume', (0.13, 0.03, 0.012), 0.012, m('fish_red'), scale=(1, 1, 0.8))
    for k in range(2): sphere(f'og_takuan{k}', (0.12, -0.03 + k * 0.015, 0.008), 0.016, m('egg'), scale=(1, 0.3, 0.4))

@prop('food', 'fish on a cutting board with a deba knife: a sea bream half filleted')
def fish_board():
    bx('fb', (0, 0, 0.03), (0.55, 0.3, 0.06), m('cypress'))
    o = lathe('fb_fish', [(0, -0.2), (0.03, -0.17), (0.055, -0.06), (0.05, 0.06), (0.025, 0.14), (0.006, 0.18), (0, 0.18)], m('fish_red'), loc=(0, 0.02, 0.09), rot=(0, math.pi / 2, 0), seg=16, sx=1.0, sy=0.42)
    prism('fb_tail', [(0.18, 0), (0.26, 0.05), (0.24, 0.0), (0.26, -0.05)], 0.004, m('fish_red'), loc=(0, 0.02, 0.09), plane='xz')
    sphere('fb_eye', (-0.16, -0.005, 0.1), 0.008, m('ink'), sub=1)
    prism('fb_fin', [(-0.05, 0.04), (0.08, 0.04), (0.04, 0.075), (-0.04, 0.07)], 0.003, m('fish_red'), loc=(0, 0.02, 0.09), plane='xz')
    bx('fb_fillet', (0.08, -0.08, 0.065), (0.18, 0.06, 0.01), ink('p_flesh', (0.95, 0.85, 0.80), shade=0.3))
    prism('fb_blade', [(0, 0), (0.17, 0.0), (0.18, 0.012), (0.0, 0.045)], 0.004, m('steel'), loc=(0.05, 0.1, 0.064), plane='xy', rot=(0, 0, 0.2))
    rod('fb_handle', (0.06, 0.12, 0.066), (-0.07, 0.09, 0.066), 0.012, m('wood_light'), segs=8)

@prop('food', 'daikon radishes tied in a bunch, with their leaves, and a basket of eggplants')
def vegetables():
    for k in range(4):
        a = (k - 1.5) * 0.12
        o = lathe(f'dk{k}', [(0, -0.42), (0.012, -0.38), (0.035, -0.2), (0.042, -0.02), (0.035, 0.0), (0, 0.0)], m('daikon'), loc=(0.0 + k * 0.06, 0, 0.04), rot=(0, math.pi / 2 + a * 0.2, 0), seg=14)
        for j in range(4):
            rod(f'dk_leaf{k}{j}', (k * 0.06 - 0.0, 0.0, 0.04), (k * 0.06 + 0.25 + j * 0.03, (j - 1.5) * 0.05, 0.08 + j * 0.01), 0.018, m('leaf'), segs=5, r2=0.004)
    ring('dk_tie', 0.06, 0.006, m('rope'), loc=(0.07, 0, 0.04), rot=(0, math.pi / 2, 0), seg=14, seg2=3)
    lathe('ve_basket', [(0, 0), (0.12, 0), (0.15, 0.08), (0.14, 0.08), (0.11, 0.01), (0, 0.01)], m('bamboo'), loc=(0.0, 0.3, 0), seg=22)
    for k in range(6):
        a = k * 1.05; o = sphere(f've_nasu{k}', (math.cos(a) * 0.06, 0.3 + math.sin(a) * 0.06, 0.07), 0.035, m('purple'), scale=(1.8, 1, 1)); o.rotation_euler = (0, 0, a)

@prop('food', 'dried persimmons (hoshigaki) hanging on a straw cord, and fresh ones in a basket')
def persimmons():
    rod('ps_bar', (-0.4, 0, 1.4), (0.4, 0, 1.4), 0.012, m('bamboo'), segs=6)
    for c in range(4):
        x = -0.3 + c * 0.2; rod(f'ps_cord{c}', (x, 0, 1.4), (x, 0, 0.55), 0.003, m('rope'), segs=3)
        for k in range(7): sphere(f'ps_dry{c}{k}', (x, 0, 1.3 - k * 0.11), 0.03, ink('p_hoshigaki', (0.72, 0.36, 0.16), shade=0.35), scale=(1, 1, 1.3), sub=2)
    lathe('ps_basket', [(0, 0), (0.15, 0), (0.18, 0.1), (0.17, 0.1), (0.14, 0.01), (0, 0.01)], m('bamboo'), loc=(0.0, -0.4, 0), seg=22)
    for k in range(7):
        a = k * 0.9; sphere(f'ps_fresh{k}', (math.cos(a) * 0.08 * (k > 0), -0.4 + math.sin(a) * 0.08 * (k > 0), 0.09 + 0.03 * (k == 0)), 0.04, m('persimmon'), scale=(1, 1, 0.8))
        bx(f'ps_calyx{k}', (math.cos(a) * 0.08 * (k > 0), -0.4 + math.sin(a) * 0.08 * (k > 0), 0.12 + 0.03 * (k == 0)), (0.025, 0.025, 0.006), m('leaf'))

@prop('food', 'dango: three-coloured rice dumplings on skewers, on a plate, as teahouses served them')
def dango():
    cy('dg_plate', (0, 0, 0.008), 0.11, 0.016, m('celadon'), seg=22)
    for k in range(3):
        y = -0.04 + k * 0.04; rod(f'dg_stick{k}', (-0.12, y, 0.03), (0.1, y, 0.03), 0.0025, m('bamboo'), segs=4)
        for j, c in enumerate(('dango_p', 'dango_w', 'dango_g')): sphere(f'dg{k}{j}', (-0.04 + j * 0.034, y, 0.032), 0.017, m(c), sub=2)
    o = cy('dg_tea', (0.16, 0.03, 0.04), 0.035, 0.08, m('glaze_brown'), seg=18)

@prop('food', 'usu and kine: stone mortar and wooden mallet for pounding New Year mochi, rice inside')
def mochi_mortar():
    lathe('mu', [(0, 0), (0.28, 0), (0.25, 0.1), (0.26, 0.4), (0.3, 0.5), (0.18, 0.5), (0.08, 0.38), (0, 0.37)], m('wood'), seg=28)
    for z in (0.15, 0.4): ring(f'mu_hoop{z}', 0.262 if z < 0.3 else 0.282, 0.01, m('iron'), loc=(0, 0, z), seg=28, seg2=4)
    sphere('mu_mochi', (0, 0, 0.42), 0.16, m('rice'), scale=(1, 1, 0.5))
    rod('mu_kine_h', (0.35, -0.2, 0.0), (0.35, -0.2, 0.95), 0.02, m('wood_light'), segs=8)
    cy('mu_kine', (0.35, -0.2, 0.95), 0.09, 0.32, m('wood_light'), rot=(0, math.pi / 2, 0), seg=18)

@prop('food', 'tsukemono-oke: pickle barrel weighted with a river stone, daikon pickles inside')
def pickle_barrel():
    stave_bucket('pk', 0.28, 0.3, 0.5, m('cypress'), hoops=(0.15, 0.85))
    cy('pk_lid', (0, 0, 0.42), 0.26, 0.03, m('cypress'), seg=24)
    sphere('pk_stone', (0, 0, 0.52), 0.15, m('stone'), scale=(1.2, 1.0, 0.65), sub=3)
    for k in range(3): cy(f'pk_takuan{k}', (0.27 + k * 0.05, -0.2, 0.02), 0.025, 0.04, m('egg'), seg=12)


# ================================================================== TOOLS AND WORK
@prop('tools', 'kuwa: farmer\'s hoe with a wide iron blade on an oak handle')
def hoe():
    rod('hoe_h', (0, 0, 0.02), (1.15, 0, 0.12), 0.017, m('wood_light'), segs=8)
    prism('hoe_blade', [(-0.09, 0), (0.09, 0), (0.08, 0.2), (-0.08, 0.2)], 0.006, m('iron'), loc=(1.15, -0.02, 0.0), rot=(0.25, 0, 0), plane='xz')
    bx('hoe_socket', (1.15, 0, 0.17), (0.06, 0.05, 0.08), m('wood_dark'))

@prop('tools', 'kama: rice sickle with a thin hooked blade')
def sickle():
    rod('sk_h', (0, 0, 0.012), (0.3, 0, 0.012), 0.012, m('wood_light'), segs=8)
    prism('sk_blade', [(0.0, 0.0), (0.03, 0.0), (0.12, 0.05), (0.2, 0.14), (0.19, 0.15), (0.1, 0.07), (0.0, 0.025)], 0.002, m('steel'), loc=(0.3, 0, 0.012), rot=(math.pi / 2, 0, 0), plane='xz')
    ring('sk_ring', 0.013, 0.003, m('iron'), loc=(0.29, 0, 0.012), rot=(0, math.pi / 2, 0), seg=10, seg2=3)

@prop('tools', 'ono: woodcutter\'s axe stuck in a chopping block, split firewood round it')
def axe_block():
    cy('ax_block', (0, 0, 0.22), 0.22, 0.44, m('wood'), seg=20); cy('ax_top', (0, 0, 0.441), 0.215, 0.004, m('wood_light'), seg=20)
    for k in range(4): ring(f'ax_ring{k}', 0.05 + k * 0.04, 0.0025, m('wood_dark'), loc=(0, 0, 0.443), seg=20, seg2=3)
    prism('ax_head', [(0, 0), (0.12, -0.03), (0.16, -0.06), (0.16, 0.06), (0.12, 0.03), (0, 0.02)], 0.03, m('iron'), loc=(-0.02, 0, 0.46), rot=(0, math.pi / 2, 0), plane='xz')
    rod('ax_handle', (0.0, 0, 0.5), (0.0, -0.55, 0.85), 0.017, m('wood_light'), segs=8)
    rnd = random.Random(11)
    for k in range(8):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.32, 0.5)
        prism(f'ax_split{k}', [(0, 0), (0.08, 0), (0.04, 0.07)], 0.35, m('wood_light'), loc=(math.cos(a) * r, math.sin(a) * r, 0.0), rot=(math.pi / 2, 0, a), plane='xz')

@prop('tools', 'carpenter\'s box: pull saw, plane, chisels, hammer, ink line reel (sumitsubo) and square')
def carpenter_box():
    bx('cbx', (0, 0, 0.09), (0.7, 0.24, 0.18), m('wood_light')); bx('cbx_handle', (0, 0, 0.32), (0.66, 0.03, 0.03), m('wood_light'))
    for s in (-1, 1): bx(f'cbx_end{s}', (s * 0.34, 0, 0.18), (0.02, 0.24, 0.32), m('wood_light'))
    prism('cbx_saw', [(0, 0), (0.32, 0.0), (0.33, 0.09), (0.0, 0.05)], 0.003, m('steel'), loc=(-0.25, 0.04, 0.17), plane='xz')
    for k in range(32): prism(f'cbx_tooth{k}', [(k * 0.01, 0), (k * 0.01 + 0.005, -0.006), (k * 0.01 + 0.01, 0)], 0.003, m('steel'), loc=(-0.25, 0.04, 0.17), plane='xz')
    rod('cbx_sawh', (-0.25, 0.04, 0.2), (-0.5, 0.04, 0.24), 0.012, m('rope'), segs=8)
    bx('cbx_plane', (0.15, -0.06, 0.21), (0.24, 0.07, 0.05), m('cypress')); bx('cbx_iron', (0.13, -0.06, 0.24), (0.02, 0.05, 0.03), m('iron'), rot=(0, -0.6, 0))
    for k in range(3): rod(f'cbx_chisel{k}', (-0.1 + k * 0.05, -0.07, 0.19), (-0.1 + k * 0.05, -0.07, 0.36), 0.01, m('wood'), segs=6); bx(f'cbx_cb{k}', (-0.1 + k * 0.05, -0.07, 0.17), (0.015, 0.004, 0.06), m('iron'))
    cy('cbx_hammer', (0.42, -0.2, 0.03), 0.025, 0.12, m('iron'), rot=(0, math.pi / 2, 0), seg=12); rod('cbx_hh', (0.42, -0.2, 0.03), (0.42, -0.5, 0.02), 0.011, m('wood_light'), segs=6)
    lathe('cbx_sumi', [(0, 0), (0.04, 0), (0.05, 0.03), (0.04, 0.06), (0, 0.06)], m('wood_dark'), loc=(-0.45, -0.2, 0), seg=16, sx=1.6)
    cy('cbx_reel', (-0.42, -0.2, 0.05), 0.03, 0.02, m('wood'), rot=(math.pi / 2, 0, 0), seg=14)
    prism('cbx_square', [(0, 0), (0.3, 0), (0.3, 0.015), (0.015, 0.015), (0.015, 0.15), (0, 0.15)], 0.002, m('steel'), loc=(0.0, -0.32, 0.001), plane='xy')

@prop('tools', 'fishing gear: rod of bamboo with line, a bamboo fish trap and a creel basket')
def fishing_gear():
    tube('fg_rod', [(0, 0, 0.02), (0.8, 0, 0.12), (1.6, 0, 0.35), (2.2, 0, 0.6)], 0.012, m('bamboo'), r1=0.004)
    for k in range(6): ring(f'fg_node{k}', 0.012 - k * 0.0013, 0.002, m('wood_dark'), loc=(0.2 + k * 0.35, 0, 0.04 + k * 0.08), rot=(0, math.pi / 2, 0), seg=8, seg2=3)
    tube('fg_line', [(2.2, 0, 0.6), (2.25, 0, 0.4), (2.27, 0, 0.1)], 0.0008, m('ink'), seg=3)
    lathe('fg_trap', [(0, 0.0), (0.12, 0.02), (0.16, 0.3), (0.12, 0.62), (0.06, 0.7), (0.0, 0.66)], m('bamboo'), loc=(-0.4, 0.4, 0.16), rot=(0, math.pi / 2, 0), seg=16)
    for k in range(6): ring(f'fg_trapr{k}', [0.12, 0.15, 0.16, 0.15, 0.12, 0.08][k], 0.004, m('wood_light'), loc=(-0.4 + 0.02 + k * 0.12, 0.4, 0.16), rot=(0, math.pi / 2, 0), seg=16, seg2=3)
    lathe('fg_creel', [(0, 0), (0.09, 0.0), (0.12, 0.08), (0.08, 0.2), (0.04, 0.22), (0, 0.22)], m('bamboo'), loc=(0.3, -0.35, 0), seg=18, sy=0.7)
    tube('fg_strap', [(0.22, -0.35, 0.15), (0.3, -0.35, 0.45), (0.38, -0.35, 0.15)], 0.006, m('rope'))

@prop('tools', 'ro: long sculling oar of a river boat, with its rope loop, and a pole (sao)')
def oar():
    rod('ro_loom', (0, 0, 0.03), (2.0, 0, 0.03), 0.03, m('wood'), segs=8)
    prism('ro_blade', [(0, -0.07), (1.6, -0.1), (1.7, 0.0), (1.6, 0.1), (0, 0.07)], 0.03, m('wood_light'), loc=(2.0, 0, 0.03), plane='xy')
    bx('ro_handle', (-0.05, 0, 0.1), (0.04, 0.04, 0.18), m('wood_dark')); ring('ro_loop', 0.06, 0.008, m('rope'), loc=(0.1, 0, 0.12), seg=14, seg2=4)
    rod('ro_sao', (0, 0.3, 0.02), (3.6, 0.3, 0.02), 0.022, m('bamboo'), segs=8)

@prop('tools', 'ikari: four-pronged iron grapnel anchor with a coil of straw rope')
def anchor():
    rod('an_shank', (0, 0, 0.05), (0, 0, 0.75), 0.02, m('iron'), segs=8); ring('an_eye', 0.04, 0.01, m('iron'), loc=(0, 0, 0.78), rot=(math.pi / 2, 0, 0), seg=14)
    for k in range(4):
        a = k * math.pi / 2; tube(f'an_arm{k}', [(0, 0, 0.1), (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.12), (math.cos(a) * 0.26, math.sin(a) * 0.26, 0.3)], 0.018, m('iron'), r1=0.008)
    for k in range(5): ring(f'an_coil{k}', 0.25, 0.018, m('rope'), loc=(0.55, 0.0, 0.018 + k * 0.034), seg=26, seg2=5)
    tube('an_rope', [(0, 0, 0.8), (0.15, 0, 0.6), (0.35, 0, 0.2), (0.55, 0.25, 0.17)], 0.018, m('rope'))

@prop('tools', 'wooden ladder lashed with rope, as fire watchmen and builders used')
def ladder():
    for s in (-1, 1): rod(f'ld_rail{s}', (s * 0.22, 0, 0), (s * 0.18, 0.0, 3.0), 0.025, m('bamboo'), segs=8)
    for k in range(10):
        z = 0.25 + k * 0.29; w = 0.22 - 0.04 * z / 3.0
        rod(f'ld_rung{k}', (-w, 0, z), (w, 0, z), 0.016, m('wood_light'), segs=6)
        for s in (-1, 1): ring(f'ld_lash{k}{s}', 0.03, 0.005, m('rope'), loc=(s * w, 0, z), seg=10, seg2=3)

@prop('tools', 'hata: a home weaving loom with warp threads and half-woven indigo cloth')
def loom():
    for sx in (-1, 1):
        for y in (-0.6, 0.6): bx(f'lm_post{sx}{y}', (sx * 0.45, y, 0.5 if y > 0 else 0.35), (0.06, 0.06, 1.0 if y > 0 else 0.7), m('wood'))
        bx(f'lm_rail{sx}', (sx * 0.45, 0, 0.62), (0.06, 1.3, 0.05), m('wood'))
    rod('lm_beam_f', (-0.45, -0.55, 0.62), (0.45, -0.55, 0.62), 0.04, m('wood_light'), segs=10); rod('lm_beam_b', (-0.45, 0.55, 0.95), (0.45, 0.55, 0.95), 0.04, m('wood_light'), segs=10)
    for k in range(40): rod(f'lm_warp{k}', (-0.38 + k * 0.0195, -0.2, 0.66), (-0.38 + k * 0.0195, 0.55, 0.95), 0.0012, m('white'), segs=3)
    poly('lm_cloth', [(-0.4, -0.55, 0.66), (0.4, -0.55, 0.66), (0.4, -0.2, 0.66), (-0.4, -0.2, 0.66)], [(0, 1, 2, 3)], m('indigo'))
    for k in range(12): bx(f'lm_kasuri{k}', (-0.32 + (k % 4) * 0.2, -0.5 + (k // 4) * 0.1, 0.661), (0.04, 0.03, 0.001), m('white'))
    bx('lm_reed', (0, -0.15, 0.72), (0.86, 0.04, 0.14), m('wood_dark')); bx('lm_shuttle', (0.1, -0.22, 0.67), (0.2, 0.04, 0.03), m('wood_light'))
    bx('lm_seat', (0, -0.95, 0.35), (0.6, 0.3, 0.04), m('wood')); bx('lm_seatleg', (0, -0.95, 0.17), (0.5, 0.25, 0.34), m('wood'))

@prop('tools', 'ishi-usu: stone hand mill for grinding buckwheat and soy, with its wooden handle and a sack')
def millstone():
    cy('ms_base', (0, 0, 0.12), 0.3, 0.24, m('stone'), seg=24); cy('ms_top', (0, 0, 0.32), 0.28, 0.16, m('stone'), seg=24)
    cy('ms_eye', (0, 0, 0.405), 0.04, 0.005, m('ink'), seg=12); rod('ms_handle', (0.22, 0, 0.32), (0.22, 0, 0.6), 0.02, m('wood'), segs=8)
    lathe('ms_tray', [(0, 0.0), (0.36, 0.0), (0.38, 0.06), (0.36, 0.06), (0.34, 0.01), (0, 0.01)], m('wood_light'), seg=24)
    sphere('ms_flour', (0.3, -0.15, 0.03), 0.06, m('rice'), scale=(1.6, 1, 0.4))
    sphere('ms_sack', (-0.45, 0.2, 0.2), 0.5, m('straw'), scale=(0.35, 0.3, 0.42), sub=3)

@prop('tools', 'fire brigade (hikeshi): matoi standard, tobiguchi fire hooks and a stack of fire buckets')
def fire_brigade():
    rod('fb_pole', (0, 0, 0), (0, 0, 2.2), 0.025, m('wood_dark'), segs=8)
    sphere('fb_head', (0, 0, 2.45), 0.14, m('white'), scale=(1, 1, 1.0)); cy('fb_box', (0, 0, 2.32), 0.15, 0.12, m('white'), seg=4)
    for k in range(18):
        a = k * math.pi / 9; poly(f'fb_baren{k}', [(math.cos(a) * 0.15, math.sin(a) * 0.15, 2.22), (math.cos(a + 0.12) * 0.15, math.sin(a + 0.12) * 0.15, 2.22), (math.cos(a + 0.12) * 0.17, math.sin(a + 0.12) * 0.17, 1.62), (math.cos(a) * 0.17, math.sin(a) * 0.17, 1.62)], [(0, 1, 2, 3)], m('white'))
    for k in range(3): bx(f'fb_mark{k}', (0, -0.142, 2.3 + k * 0.06 - 0.06), (0.12 - k * 0.03, 0.004, 0.02), m('ink'))
    for k in range(2):
        rod(f'fb_hook{k}', (0.4 + k * 0.12, -0.3, 0), (0.4 + k * 0.12, -0.25, 1.8), 0.017, m('wood'), segs=6)
        tube(f'fb_hk{k}', [(0.4 + k * 0.12, -0.25, 1.78), (0.4 + k * 0.12, -0.32, 1.86), (0.4 + k * 0.12, -0.35, 1.8)], 0.012, m('iron'), r1=0.004)
    for row, n in enumerate((4, 3, 2, 1)):
        for k in range(n):
            for o in stave_bucket(f'fb_b{row}{k}', 0.11, 0.12, 0.2, m('wood'), hoops=(0.2, 0.8), staves=False):
                o.location = o.location + Vector((-0.6 + (k - n / 2 + 0.5) * 0.25, 0.3, 0.32 + row * 0.2))
            bx(f'fb_bm{row}{k}', (-0.6 + (k - n / 2 + 0.5) * 0.25, 0.3 - 0.122, 0.42 + row * 0.2), (0.06, 0.002, 0.05), m('red'))
    bx('fb_rack', (-0.6, 0.3, 0.16), (1.1, 0.3, 0.32), m('wood_dark'))
    stave_bucket('fb_tub', 0.32, 0.34, 0.4, m('wood'), hoops=(0.2, 0.8))

@prop('tools', 'karasuki: ox-drawn wooden plough with an iron share')
def plough():
    tube('pl_beam', [(0, 0, 0.45), (0.8, 0, 0.6), (1.8, 0, 0.75)], 0.04, m('wood'))
    prism('pl_sole', [(-0.3, 0), (0.25, 0), (0.15, 0.08), (-0.3, 0.08)], 0.08, m('wood'), plane='xz')
    prism('pl_share', [(0.25, 0), (0.42, 0.02), (0.25, 0.09)], 0.1, m('iron'), plane='xz')
    rod('pl_handle', (-0.25, 0, 0.05), (-0.55, 0, 1.0), 0.03, m('wood'), segs=8); rod('pl_grip', (-0.55, -0.15, 1.0), (-0.55, 0.15, 1.0), 0.02, m('wood'), segs=6)
    rod('pl_post', (0.0, 0, 0.08), (0.05, 0, 0.5), 0.03, m('wood'), segs=6)

@prop('tools', 'shoulder pole (tenbin-bo) with two loaded baskets of vegetables, set down at rest')
def vendor_load():
    rod('vl_pole', (-0.85, 0, 0.52), (0.85, 0, 0.62), 0.02, m('bamboo'), segs=8)
    for s in (-1, 1):
        x = s * 0.65; lathe(f'vl_b{s}', [(0, 0), (0.18, 0), (0.22, 0.2), (0.21, 0.2), (0.17, 0.01), (0, 0.01)], m('bamboo'), loc=(x, 0, 0), seg=22)
        for a in range(4): rod(f'vl_r{s}{a}', (x, 0, 0.57 + s * 0.03), (x + math.cos(a * 1.57) * 0.2, math.sin(a * 1.57) * 0.2, 0.2), 0.004, m('rope'), segs=3)
    rnd = random.Random(12)
    for k in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.12)
        lathe(f'vl_dk{k}', [(0, 0), (0.035, 0.0), (0.03, 0.15), (0, 0.3)], m('daikon'), loc=(-0.65 + math.cos(a) * r, math.sin(a) * r, 0.05), rot=(0.4, 0.3 * (k - 4), a), seg=10)
    for k in range(10):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.14); sphere(f'vl_kb{k}', (0.65 + math.cos(a) * r, math.sin(a) * r, 0.2 + rnd.uniform(0, 0.06)), 0.06, m('leaf_light'), scale=(1, 1, 0.8))


# ================================================================== SHRINE AND TEMPLE
@prop('shrine', 'saisen-bako: slatted offering box before a shrine, coins thrown in, with the bell rope above')
def offering_box():
    W = 1.0; bx('ob', (0, 0, 0.3), (W, 0.5, 0.6), m('wood'))
    for k in range(10): prism(f'ob_slat{k}', [(-0.04, 0), (0.04, 0), (0, 0.05)], W - 0.04, m('wood_light'), loc=(0, -0.2 + k * 0.045, 0.6), rot=(0, 0, math.pi / 2), plane='xz')
    for k in range(4): bx(f'ob_ch{k}', (-0.2 + k * 0.13, -0.251, 0.35), (0.08, 0.004, 0.12), m('ink'))
    for k in range(5): mon(f'ob_coin{k}', (-0.3 + k * 0.15, -0.1, 0.66), (0.4, 0, k))
    tube('ob_rope', [(0, 0.5, 2.6), (0.02, 0.5, 1.8), (0.0, 0.45, 1.0)], 0.035, m('red'))
    for k in range(3): tube(f'ob_rope{k}', [(0.03 * (k - 1), 0.5, 2.6), (0.03 * (k - 1) + 0.02, 0.5, 1.8), (0.03 * (k - 1), 0.45, 1.0)], 0.02, m(['white', 'purple', 'white'][k]))
    lathe('ob_bell', [(0, 0), (0.09, 0.02), (0.12, 0.1), (0.1, 0.2), (0.03, 0.24), (0, 0.24)], m('brass'), loc=(0, 0.5, 2.55), seg=20)
    bx('ob_beam', (0, 0.5, 2.85), (1.4, 0.15, 0.12), m('wood_dark'))

@prop('shrine', 'Jizo: small stone guardian of children and travellers, with red bib and cap, offerings at his feet')
def jizo():
    cy('jz_base', (0, 0, 0.08), 0.22, 0.16, m('stone'), seg=8); lathe('jz_lotus', [(0, 0.16), (0.17, 0.16), (0.2, 0.22), (0.15, 0.25), (0, 0.25)], m('stone'), seg=12)
    lathe('jz_body', [(0, 0.25), (0.13, 0.25), (0.14, 0.45), (0.11, 0.62), (0, 0.66)], m('stone'), seg=20, sy=0.8)
    sphere('jz_head', (0, 0, 0.73), 0.09, m('stone'), scale=(1, 0.95, 1.08))
    lathe('jz_bib', [(0.145, 0.6), (0.18, 0.45), (0.16, 0.42), (0.12, 0.6)], m('red'), seg=20, sy=0.8)
    lathe('jz_cap', [(0, 0.86), (0.07, 0.83), (0.095, 0.77), (0.088, 0.76), (0, 0.8)], m('red'), seg=18)
    rod('jz_staff', (0.12, -0.08, 0.25), (0.14, -0.1, 0.9), 0.008, m('stone'), segs=6); ring('jz_staffr', 0.03, 0.006, m('stone'), loc=(0.14, -0.1, 0.93), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)
    sphere('jz_jewel', (-0.04, -0.1, 0.5), 0.03, m('stone'))
    for k in range(2): sphere(f'jz_onigiri{k}', (-0.12 + k * 0.08, -0.2, 0.18), 0.03, m('rice'))
    lathe('jz_cup', [(0, 0.16), (0.03, 0.16), (0.035, 0.21), (0, 0.18)], m('glaze_white'), loc=(0.12, -0.18, 0), seg=14)
    for k in range(3): rod(f'jz_flower{k}', (0.16, -0.12, 0.16), (0.16 + (k - 1) * 0.04, -0.12, 0.35), 0.003, m('leaf'), segs=3); sphere(f'jz_fl{k}', (0.16 + (k - 1) * 0.04, -0.12, 0.36), 0.015, m('persimmon'), sub=1)

@prop('shrine', 'ema rack: wooden votive plaques with painted horses and wishes, hung on a roofed board')
def ema_rack():
    for s in (-1, 1): bx(f'er_post{s}', (s * 0.75, 0, 0.8), (0.08, 0.08, 1.6), m('wood'))
    for z in (0.9, 1.25): bx(f'er_bar{z}', (0, 0, z), (1.6, 0.04, 0.04), m('wood'))
    for s in (-1, 1): bx(f'er_roof{s}', (0, s * 0.14, 1.66), (1.8, 0.3, 0.03), m('wood_dark'), rot=(s * 0.45, 0, 0))
    rnd = random.Random(13)
    for row, z in enumerate((0.82, 1.17)):
        for k in range(12):
            x = -0.66 + k * 0.12 + rnd.uniform(-0.01, 0.01); a = rnd.uniform(-0.12, 0.12)
            prism(f'er_ema{row}{k}', [(-0.05, 0), (0.05, 0), (0.05, 0.05), (0, 0.075), (-0.05, 0.05)], 0.008, m('cypress'), loc=(x, -0.03, z - 0.08), rot=(0, a, 0), plane='xz')
            if k % 3 == 0: sphere(f'er_horse{row}{k}', (x, -0.036, z - 0.05), 0.02, m('ink' if k % 2 else 'red'), scale=(1, 0.05, 0.7))
            else: bx(f'er_txt{row}{k}', (x, -0.036, z - 0.05), (0.006, 0.001, 0.04), m('ink'))
            rod(f'er_cord{row}{k}', (x, -0.03, z - 0.005), (x, -0.025, z + 0.02), 0.002, m('red'), segs=3)

@prop('shrine', 'omikuji: fortune slips tied to a line, and the hexagonal draw box with its sticks')
def omikuji():
    for s in (-1, 1): bx(f'om_post{s}', (s * 0.6, 0, 0.6), (0.05, 0.05, 1.2), m('wood'))
    for z in (0.9, 1.05): rod(f'om_line{z}', (-0.6, 0, z), (0.6, 0, z), 0.004, m('rope'), segs=3)
    rnd = random.Random(14)
    for z in (0.9, 1.05):
        for k in range(26):
            x = -0.56 + k * 0.045; prism(f'om_slip{z}{k}', [(-0.008, 0), (0.008, 0), (0.008, 0.06), (-0.008, 0.06)], 0.01, m('paper'), loc=(x, 0, z - 0.03), rot=(rnd.uniform(-0.3, 0.3), 0, 0), plane='xz')
    lathe('om_box', [(0, 0), (0.07, 0.0), (0.07, 0.25), (0.01, 0.26), (0, 0.26)], m('lacquer_red'), loc=(0.9, -0.2, 0.0), seg=6)
    for k in range(5): rod(f'om_stick{k}', (0.9 + (k - 2) * 0.01, -0.2, 0.2), (0.9 + (k - 2) * 0.015, -0.2, 0.33), 0.003, m('bamboo'), segs=3)
    bx('om_stand', (0.9, -0.2, -0.0), (0.2, 0.2, 0.0), m('wood'))

@prop('shrine', 'jokoro: big bronze incense burner on legs before a temple hall, smoke rising')
def incense_burner():
    for k in range(3):
        a = k * 2.094 + 0.5; tube(f'ib_leg{k}', [(math.cos(a) * 0.3, math.sin(a) * 0.3, 0.45), (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.2), (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.0)], 0.045, m('bronze'), r1=0.06)
    lathe('ib_bowl', [(0, 0.35), (0.25, 0.37), (0.42, 0.5), (0.45, 0.66), (0.48, 0.7), (0.43, 0.7), (0.4, 0.62), (0, 0.6)], m('bronze'), seg=28)
    cy('ib_ash', (0, 0, 0.63), 0.4, 0.01, m('ash'), seg=24)
    for s in (-1, 1): ring(f'ib_ear{s}', 0.07, 0.018, m('bronze'), loc=(s * 0.48, 0, 0.73), rot=(0, math.pi / 2, 0), seg=14, seg2=5)
    rnd = random.Random(15)
    for k in range(14):
        x, y = rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2); rod(f'ib_stick{k}', (x, y, 0.62), (x * 1.05, y * 1.05, 0.8), 0.003, m('green_cloth'), segs=3)
    smoke = ink('p_smoke', (0.80, 0.80, 0.80), shade=0.0, wash=0.1)
    for k in range(4):  # thin wisps curling up, as brushed in the prints
        x0 = (k - 1.5) * 0.06
        tube(f'ib_smoke{k}', [(x0 + 0.05 * math.sin(t * 7 + k) * t, 0.03 * math.cos(t * 5 + k), 0.8 + t * 0.9) for t in [j / 16 for j in range(17)]], 0.006, smoke, seg=5, r1=0.0015)

@prop('shrine', 'shimenawa: sacred straw rope with zigzag paper streamers (shide), between two posts round a sacred rock')
def sacred_rope():
    sphere('sr_rock', (0, 0.1, 0.35), 0.5, m('stone'), scale=(1.3, 0.9, 0.8), sub=3)
    pts = [(-1.0 + 2.0 * t, -0.2, 1.4 - 0.25 * math.sin(math.pi * t)) for t in [k / 16 for k in range(17)]]
    tube('sr_rope', pts, 0.05, m('straw')); tube('sr_rope2', [(p[0], p[1] - 0.01, p[2] + 0.025 * math.sin(p[0] * 20)) for p in pts], 0.03, m('straw'))
    for s in (-1, 1): rod(f'sr_post{s}', (s * 1.05, -0.2, 0), (s * 1.05, -0.2, 1.55), 0.05, m('wood'), segs=8)
    for k in range(4):
        x = -0.6 + k * 0.4; z = 1.4 - 0.25 * math.sin(math.pi * (x + 1) / 2) - 0.05
        prism(f'sr_shide{k}', [(0, 0), (0.05, 0), (0.05, -0.06), (0.1, -0.06), (0.1, -0.13), (0.05, -0.13), (0.05, -0.2), (0.0, -0.2), (0.0, -0.13), (0.05, -0.13), (0.05, -0.06), (0.0, -0.06)][:8], 0.003, m('paper'), loc=(x, -0.22, z), plane='xz')
    for k in range(3): rod(f'sr_fringe{k}', (-0.3 + k * 0.3, -0.2, 1.25), (-0.3 + k * 0.3, -0.2, 1.0), 0.02, m('straw'), segs=5, r2=0.005)

@prop('shrine', 'butsudan: household Buddhist altar cabinet, doors open, gilded inside, candles and incense')
def house_altar():
    bx('bd', (0, 0, 0.55), (0.6, 0.45, 1.1), m('lacquer'))
    bx('bd_in', (0, -0.02, 0.62), (0.52, 0.42, 0.86), m('lacquer_gold'))
    for s in (-1, 1): bx(f'bd_door{s}', (s * 0.43, -0.33, 0.62), (0.28, 0.02, 0.86), m('lacquer'), rot=(0, 0, s * -1.1))
    for s in (-1, 1): bx(f'bd_dg{s}', (s * 0.43, -0.345, 0.62), (0.22, 0.002, 0.7), m('lacquer_gold'), rot=(0, 0, s * -1.1))
    for k in range(3): bx(f'bd_step{k}', (0, -0.1 + k * 0.07, 0.25 + k * 0.12), (0.48, 0.12, 0.03), m('lacquer'))
    lathe('bd_buddha', [(0, 0.62), (0.06, 0.62), (0.06, 0.72), (0.04, 0.8), (0.03, 0.84), (0.0, 0.86)], m('gold'), loc=(0, 0.06, 0), seg=14)
    sphere('bd_halo', (0, 0.1, 0.84), 0.07, m('gold'), scale=(1, 0.1, 1.3))
    for s in (-1, 1): cy(f'bd_candle{s}', (s * 0.14, -0.12, 0.33), 0.012, 0.1, m('white'), seg=10); sphere(f'bd_fl{s}', (s * 0.14, -0.12, 0.395), 0.009, m('flame'), scale=(0.7, 0.7, 1.8))
    lathe('bd_koro', [(0, 0.27), (0.04, 0.27), (0.05, 0.31), (0.045, 0.32), (0, 0.31)], m('brass'), loc=(0, -0.12, 0), seg=14)
    lathe('bd_rin', [(0, 0.27), (0.045, 0.28), (0.05, 0.33), (0.04, 0.33), (0, 0.29)], m('brass'), loc=(0.2, -0.3, -0.27 + 0.0), seg=16)
    sphere('bd_cushion', (0.2, -0.3, 0.02), 0.06, m('red'), scale=(1, 1, 0.3))

@prop('shrine', 'stone fox (kitsune) guardian of an Inari shrine, with a red bib and a scroll key in its mouth')
def stone_fox():
    bx('sf_base', (0, 0, 0.2), (0.4, 0.3, 0.4), m('stone')); bx('sf_cap', (0, 0, 0.42), (0.44, 0.34, 0.04), m('stone'))
    sphere('sf_body', (0, 0.02, 0.6), 0.14, m('stone'), scale=(0.8, 1.0, 1.25))
    sphere('sf_head', (0, -0.06, 0.82), 0.09, m('stone'), scale=(0.9, 1.1, 0.9))
    lathe('sf_snout', [(0, 0), (0.04, 0), (0.02, 0.09), (0, 0.1)], m('stone'), loc=(0, -0.13, 0.8), rot=(math.pi / 2 + 0.25, 0, 0), seg=12)
    for s in (-1, 1): lathe(f'sf_ear{s}', [(0, 0), (0.03, 0), (0, 0.09)], m('stone'), loc=(s * 0.045, -0.05, 0.88), rot=(0, s * 0.25, 0), seg=8)
    tube('sf_tail', [(0, 0.12, 0.5), (0.05, 0.22, 0.65), (0.0, 0.2, 0.85), (-0.04, 0.12, 0.95)], 0.05, m('stone'), r1=0.025)
    lathe('sf_bib', [(0.11, 0.7), (0.15, 0.58), (0.13, 0.56), (0.09, 0.7)], m('red'), loc=(0, -0.02, 0), seg=18, sy=0.8)
    rod('sf_key', (-0.07, -0.2, 0.78), (0.07, -0.2, 0.78), 0.012, m('stone'), segs=8)

@prop('shrine', 'hand bell (rin) and wooden fish drum (mokugyo) a monk strikes while chanting')
def temple_instruments():
    lathe('ti_rin', [(0, 0.06), (0.09, 0.07), (0.11, 0.14), (0.1, 0.18), (0.095, 0.18), (0.08, 0.1), (0, 0.08)], m('brass'), seg=26)
    sphere('ti_cushion', (0, 0, 0.04), 0.13, m('purple'), scale=(1, 1, 0.35))
    sphere('ti_moku', (0.35, 0, 0.13), 0.14, m('lacquer_red'), scale=(1.1, 1.0, 0.9))
    rod('ti_slit', (0.2, -0.0, 0.1), (0.5, 0.0, 0.1), 0.012, m('ink'), segs=6)
    for s in (-1, 1): sphere(f'ti_scale{s}', (0.35 + s * 0.08, -0.1, 0.2), 0.03, m('lacquer_gold'), scale=(1, 0.3, 0.6))
    rod('ti_mallet', (0.15, -0.25, 0.01), (0.4, -0.25, 0.01), 0.008, m('wood'), segs=6); sphere('ti_mh', (0.43, -0.25, 0.02), 0.025, m('brown_cloth'))
    rod('ti_stick', (-0.15, -0.2, 0.01), (0.05, -0.2, 0.01), 0.008, m('wood_light'), segs=6)


# the second detail pass (library_detail.py) runs after each base model
import library_detail as _D
for _n, (_fn, _cat, _note) in list(PROPS.items()):
    if _n in _D.MORE:
        PROPS[_n] = ((lambda f, g: (lambda: (f(), g())))(_fn, _D.MORE[_n]), _cat, _note)


# ================================================================== NATURE (ground dressing for the town and countryside)
CATS += ['nature', 'dressing']

def lump(name, loc, size, mat, seed=0, rough=0.22, sub=3, flat_bottom=True, rz=0.0):
    """An irregular rounded lump (rocks, bush masses): an icosphere pushed in and out by low-frequency noise."""
    rnd = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    waves = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.28)) for _ in range(5)]
    for v in bm.verts:
        n = v.co.normalized(); k = 1 + sum(rough * math.sin(n.dot(d) * f + p) / 3 for d, f, p in waves)
        v.co = Vector((n.x * size[0] / 2 * k, n.y * size[1] / 2 * k, n.z * size[2] / 2 * k))
        if flat_bottom and v.co.z < -size[2] * 0.25: v.co.z = -size[2] * 0.25
    o = _mesh(name, bm, mat, (loc[0], loc[1], loc[2] + size[2] * 0.25), (0, 0, rz), smooth=False)
    return o

@prop('nature', 'river rock, grey granite with a lichen patch')
def rock_small():
    lump('rs', (0, 0, 0), (0.6, 0.45, 0.35), m('stone'), seed=1)
    lump('rs_lichen', (0.05, -0.08, 0.18), (0.22, 0.16, 0.06), m('leaf_light'), seed=2, rough=0.3, sub=2)

@prop('nature', 'big boulder with moss on top and a smaller stone at its foot')
def rock_large():
    lump('rl', (0, 0, 0), (1.8, 1.3, 1.1), m('stone'), seed=3, rough=0.28)
    lump('rl_moss', (0.1, 0.05, 0.68), (1.0, 0.8, 0.22), m('leaf'), seed=4, rough=0.35, sub=2)
    lump('rl_b', (0.95, -0.5, 0), (0.5, 0.4, 0.3), m('stone'), seed=5)
    for k in range(5): lump(f'rl_tuft{k}', (math.cos(k) * 0.9, math.sin(k) * 0.7, 0), (0.25, 0.25, 0.12), m('leaf_light'), seed=10 + k, sub=1)

@prop('nature', 'a cluster of three rocks as set in a garden, with moss between')
def rock_group():
    for k, (x, y, s) in enumerate([(0, 0, 1.0), (0.7, 0.3, 0.6), (-0.5, 0.35, 0.45)]):
        lump(f'rg{k}', (x, y, 0), (0.9 * s, 0.7 * s, 0.75 * s), m('stone'), seed=20 + k, rough=0.25)
    lump('rg_moss', (0.1, 0.1, 0), (1.8, 1.2, 0.06), m('leaf'), seed=24, rough=0.4, sub=2)

def bush_at(name, loc, size, mat, seed, flowers=None, n=9):
    rnd = random.Random(seed); x, y, z = loc
    for k in range(n):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.35) * size[0]
        lump(f'{name}{k}', (x + math.cos(a) * r, y + math.sin(a) * r * size[1] / size[0], z + rnd.uniform(0, 0.25) * size[2]),
             (size[0] * rnd.uniform(0.45, 0.7), size[1] * rnd.uniform(0.45, 0.7), size[2] * rnd.uniform(0.5, 0.8)), mat, seed=seed * 31 + k, rough=0.35, sub=2)
    if flowers:
        for k in range(int(size[0] * size[1] * 60)):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.45) * size[0]
            sphere(f'{name}_fl{k}', (x + math.cos(a) * r, y + math.sin(a) * r * size[1] / size[0], z + size[2] * rnd.uniform(0.35, 0.75)), 0.035 * max(1, size[0]), m(flowers), sub=1)

@prop('nature', 'clipped round shrub (tamamono), dark evergreen')
def bush_round():
    bush_at('br', (0, 0, 0), (1.2, 1.1, 0.9), m('leaf'), 3)

@prop('nature', 'azalea bush in flower, pink-red')
def bush_azalea():
    bush_at('ba', (0, 0, 0), (1.4, 1.0, 0.8), m('leaf'), 5, flowers='dango_p')

@prop('nature', 'hydrangea bush with big blue flower heads')
def bush_hydrangea():
    bush_at('bh', (0, 0, 0), (1.2, 1.0, 1.0), m('leaf'), 7)
    rnd = random.Random(8)
    for k in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.1, 0.45)
        lump(f'bh_head{k}', (math.cos(a) * r, math.sin(a) * r * 0.8, rnd.uniform(0.45, 0.75)), (0.24, 0.24, 0.2), m('glaze_blue') if k % 3 else m('purple'), seed=40 + k, rough=0.3, sub=2)

@prop('nature', 'tuft of tall grass (susuki pampas) with feathery heads')
def grass_tuft():
    rnd = random.Random(9)
    for k in range(18):
        a = rnd.uniform(0, 6.28); h = rnd.uniform(0.5, 0.95); lean = rnd.uniform(0.1, 0.35)
        tube(f'gt{k}', [(0, 0, 0), (math.cos(a) * lean * 0.3, math.sin(a) * lean * 0.3, h * 0.5), (math.cos(a) * lean, math.sin(a) * lean, h)], 0.006, m('leaf_light' if k % 3 else 'leaf'), seg=3, r1=0.001)
        if k % 3 == 0:
            tube(f'gt_head{k}', [(math.cos(a) * lean, math.sin(a) * lean, h), (math.cos(a) * lean * 1.3, math.sin(a) * lean * 1.3, h + 0.15)], 0.015, m('straw'), seg=4, r1=0.003)

@prop('nature', 'low grass clump for verges and yards')
def grass_low():
    rnd = random.Random(10)
    for k in range(26):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.25); h = rnd.uniform(0.12, 0.3)
        tube(f'gl{k}', [(math.cos(a) * r, math.sin(a) * r, 0), (math.cos(a) * (r + 0.06), math.sin(a) * (r + 0.06), h)], 0.006, m('leaf_light' if k % 2 else 'leaf'), seg=3, r1=0.001)

@prop('nature', 'wild flowers: a patch of cosmos and bellflowers among grass')
def wildflowers():
    rnd = random.Random(11)
    for k in range(20):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.45); h = rnd.uniform(0.2, 0.55); x, y = math.cos(a) * r, math.sin(a) * r
        tube(f'wf{k}', [(x, y, 0), (x + 0.02, y, h)], 0.004, m('leaf'), seg=3)
        c = ['dango_p', 'white', 'purple', 'persimmon', 'dango_p'][k % 5]
        for j in range(5): sphere(f'wf_p{k}{j}', (x + 0.02 + math.cos(j * 1.26) * 0.025, y + math.sin(j * 1.26) * 0.025, h), 0.018, m(c), scale=(1, 1, 0.4), sub=1)
        sphere(f'wf_c{k}', (x + 0.02, y, h + 0.005), 0.01, m('egg'), sub=1)
    for k in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.5)
        tube(f'wf_g{k}', [(math.cos(a) * r, math.sin(a) * r, 0), (math.cos(a) * r + 0.04, math.sin(a) * r, 0.22)], 0.005, m('leaf_light'), seg=3, r1=0.001)

@prop('nature', 'irises in flower at the water\'s edge (hanashobu)')
def iris_clump():
    rnd = random.Random(12)
    for k in range(16):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.3); x, y = math.cos(a) * r, math.sin(a) * r; h = rnd.uniform(0.4, 0.7)
        prism(f'ir_leaf{k}', [(0, 0), (0.025, 0), (0.005, h)], 0.004, m('leaf'), loc=(x, y, 0), rot=(0, 0, a), plane='xz')
        if k % 3 == 0:
            tube(f'ir_stem{k}', [(x, y, 0), (x, y, h + 0.1)], 0.004, m('leaf'), seg=3)
            for j in range(3):
                o = sphere(f'ir_pet{k}{j}', (x + math.cos(j * 2.09) * 0.035, y + math.sin(j * 2.09) * 0.035, h + 0.1), 0.04, m('purple'), scale=(1, 0.4, 0.35), sub=1); o.rotation_euler = (0, 0, j * 2.09)
            sphere(f'ir_y{k}', (x, y, h + 0.11), 0.012, m('egg'), sub=1)

@prop('nature', 'reeds and rushes for river banks and ponds')
def reeds():
    rnd = random.Random(13)
    for k in range(30):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.5); x, y = math.cos(a) * r, math.sin(a) * r; h = rnd.uniform(0.8, 1.6)
        tube(f'rd{k}', [(x, y, 0), (x + 0.05, y, h * 0.6), (x + 0.12, y + 0.03, h)], 0.006, m('leaf_light' if k % 2 else 'straw'), seg=3, r1=0.002)
        if k % 4 == 0: cy(f'rd_head{k}', (x + 0.12, y + 0.03, h - 0.06), 0.012, 0.12, m('brown_cloth'), seg=6)

@prop('nature', 'fern clump for shady ground under trees')
def fern():
    rnd = random.Random(14)
    for k in range(9):
        a = k * 0.7 + rnd.uniform(0, 0.3); L_ = rnd.uniform(0.35, 0.55)
        pts = [(math.cos(a) * L_ * t, math.sin(a) * L_ * t, 0.3 * math.sin(math.pi * t * 0.8)) for t in [j / 6 for j in range(7)]]
        tube(f'fn{k}', pts, 0.004, m('leaf'), seg=3)
        for j in range(1, 6):
            px, py, pz = pts[j]
            for s in (-1, 1):
                o = sphere(f'fn_l{k}{j}{s}', (px - math.sin(a) * s * 0.04, py + math.cos(a) * s * 0.04, pz), 0.045 * (1 - j / 8), m('leaf'), scale=(0.35, 1, 0.12), sub=1); o.rotation_euler = (0, 0, a + s * 0.6)

@prop('nature', 'old tree stump with a cut top, roots and a mushroom cluster')
def stump():
    lathe('st', [(0, 0.0), (0.35, 0.0), (0.26, 0.08), (0.22, 0.3), (0.215, 0.45), (0, 0.45)], m('wood'), seg=14)
    cy('st_top', (0, 0, 0.452), 0.2, 0.004, m('wood_light'), seg=14)
    for k in range(4): ring(f'st_ring{k}', 0.04 + k * 0.04, 0.003, m('wood_dark'), loc=(0, 0, 0.455), seg=14, seg2=3)
    for k in range(5):
        a = k * 1.25; tube(f'st_root{k}', [(math.cos(a) * 0.18, math.sin(a) * 0.18, 0.16), (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.05), (math.cos(a) * 0.48, math.sin(a) * 0.48, -0.01)], 0.085, m('wood'), r1=0.035)
    for k in range(3): lathe(f'st_mush{k}', [(0, 0.0), (0.008, 0.0), (0.008, 0.04), (0.03, 0.04), (0.02, 0.055), (0, 0.06)], m('clay'), loc=(0.2 + k * 0.03, -0.1, 0.0), seg=10)

@prop('nature', 'fallen log, bark and a broken end, ferns at its side')
def log_fallen():
    cy('lf', (0, 0, 0.16), 0.16, 1.8, m('wood'), rot=(0, math.pi / 2, 0.1), seg=14)
    for s in (-1, 1): cy(f'lf_end{s}', (s * 0.9, s * 0.09, 0.16), 0.15, 0.01, m('wood_light'), rot=(0, math.pi / 2, 0.1), seg=14)
    for k in range(8): rod(f'lf_bark{k}', (-0.8 + k * 0.2, -0.16, 0.12), (-0.7 + k * 0.2, -0.155, 0.22), 0.006, m('wood_dark'), segs=3)
    lump('lf_moss', (0.2, 0.0, 0.26), (0.7, 0.25, 0.08), m('leaf'), seed=33, sub=2)

@prop('nature', 'stepping stones across moss, as in a temple garden')
def stepping_stones():
    for k in range(6):
        lump(f'ss{k}', (k * 0.55 - 1.4, 0.15 * math.sin(k * 1.3), -0.02), (0.42, 0.36, 0.12), m('stone'), seed=50 + k, rough=0.15, sub=2)
    lump('ss_moss', (0, 0, -0.03), (3.6, 1.0, 0.06), m('leaf'), seed=59, rough=0.4, sub=2)

@prop('nature', 'yotsume-gaki: low bamboo garden fence tied with black cord')
def bamboo_fence():
    L_ = 2.4
    for k in range(5): rod(f'bf_post{k}', (-L_ / 2 + k * L_ / 4, 0, 0), (-L_ / 2 + k * L_ / 4, 0, 1.0), 0.025, m('bamboo'), segs=8)
    for z in (0.3, 0.6, 0.9): rod(f'bf_rail{z}', (-L_ / 2, -0.03, z), (L_ / 2, -0.03, z), 0.014, m('bamboo'), segs=6)
    for k in range(9): rod(f'bf_v{k}', (-L_ / 2 + 0.15 + k * 0.265, 0.03, 0.05), (-L_ / 2 + 0.15 + k * 0.265, 0.03, 0.95), 0.012, m('bamboo'), segs=6)
    for k in range(5):
        for z in (0.3, 0.6, 0.9): ring(f'bf_tie{k}{z}', 0.03, 0.005, m('ink'), loc=(-L_ / 2 + k * L_ / 4, -0.01, z), rot=(math.pi / 2, 0, 0.6), seg=8, seg2=3)

@prop('nature', 'potted bonsai pine on a stand, and morning glories climbing a bamboo frame (an Edo craze)')
def potted_plants():
    bx('pp_shelf', (0, 0, 0.35), (1.1, 0.35, 0.04), m('wood'))
    for sx in (-1, 1): bx(f'pp_leg{sx}', (sx * 0.5, 0, 0.17), (0.04, 0.3, 0.34), m('wood'))
    bx('pp_pot', (-0.25, 0, 0.42), (0.3, 0.2, 0.1), m('glaze_blue'))
    tube('pp_trunk', [(-0.25, 0, 0.46), (-0.2, 0, 0.55), (-0.32, 0, 0.65), (-0.15, 0, 0.75)], 0.02, m('wood_dark'), r1=0.01)
    for k, (x, z) in enumerate([(-0.33, 0.67), (-0.15, 0.77), (-0.22, 0.6)]): lump(f'pp_pad{k}', (x, 0, z), (0.2, 0.15, 0.07), m('leaf'), seed=60 + k, sub=2)
    lathe('pp_pot2', [(0, 0.37), (0.08, 0.37), (0.11, 0.5), (0, 0.48)], m('clay'), loc=(0.28, 0, 0), seg=14)
    for k in range(3): rod(f'pp_cane{k}', (0.28 + (k - 1) * 0.06, 0, 0.48), (0.28 + (k - 1) * 0.04, 0, 1.15), 0.005, m('bamboo'), segs=4)
    ring('pp_hoop', 0.07, 0.004, m('bamboo'), loc=(0.28, 0, 1.05), seg=12, seg2=3)
    rnd = random.Random(61)
    for k in range(16):
        z = 0.55 + k * 0.035; a = k * 1.3
        lump(f'pp_mg{k}', (0.28 + math.cos(a) * 0.07, math.sin(a) * 0.07, z), (0.06, 0.06, 0.05), m('leaf'), seed=70 + k, sub=1)
        if k % 3 == 0: lathe(f'pp_mgf{k}', [(0, 0), (0.008, 0.0), (0.04, 0.035), (0, 0.03)], m(['glaze_blue', 'purple', 'dango_p'][k % 3]), loc=(0.28 + math.cos(a) * 0.09, math.sin(a) * 0.09 - 0.02, z), rot=(1.2, 0, a), seg=10)


# ================================================================== DRESSING (stacks, stalls and street furniture)
@prop('dressing', 'yatai food table: a low stall with trays of skewers, a charcoal grill, cups and a lantern')
def food_table():
    bx('ft_top', (0, 0, 0.72), (1.5, 0.7, 0.04), m('wood_light'))
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'ft_leg{sx}{sy}', (sx * 0.7, sy * 0.3, 0.36), (0.05, 0.05, 0.72), m('wood'))
    bx('ft_shelf', (0, 0, 0.2), (1.4, 0.6, 0.02), m('wood'))
    bx('ft_grill', (-0.4, 0.05, 0.8), (0.45, 0.25, 0.12), m('clay'))
    for k in range(8): rod(f'ft_bar{k}', (-0.6 + k * 0.055, -0.07, 0.865), (-0.6 + k * 0.055, 0.17, 0.865), 0.003, m('iron'), segs=3)
    for k in range(6):
        rod(f'ft_sk{k}', (-0.56 + k * 0.06, -0.1, 0.875), (-0.56 + k * 0.06, 0.2, 0.875), 0.0025, m('bamboo'), segs=3)
        for j in range(3): sphere(f'ft_mt{k}{j}', (-0.56 + k * 0.06, -0.02 + j * 0.05, 0.88), 0.016, m('broth' if k % 2 else 'fish'), scale=(1, 1.2, 0.8), sub=1)
    for k in range(4): sphere(f'ft_coal{k}', (-0.5 + k * 0.08, 0.05, 0.86), 0.025, m('ember'), scale=(1, 1, 0.5), sub=1)
    bx('ft_tray', (0.3, 0.05, 0.75), (0.45, 0.3, 0.02), m('lacquer_red'))
    for k in range(6):
        for j in range(2):
            rod(f'ft_dg{k}{j}', (0.12 + k * 0.07, -0.05 + j * 0.12, 0.765), (0.12 + k * 0.07, 0.05 + j * 0.12, 0.765), 0.002, m('bamboo'), segs=3)
            for c, cc in enumerate(('dango_p', 'dango_w', 'dango_g')): sphere(f'ft_d{k}{j}{c}', (0.12 + k * 0.07, -0.03 + j * 0.12 + c * 0.025, 0.775), 0.011, m(cc), sub=1)
    for k in range(4): lathe(f'ft_cup{k}', [(0, 0.74), (0.025, 0.74), (0.03, 0.8), (0, 0.75)], m('glaze_white'), loc=(0.6, -0.2 + k * 0.08, 0), seg=12)
    lathe('ft_jar', [(0, 0.22), (0.1, 0.22), (0.13, 0.35), (0.08, 0.45), (0, 0.45)], m('glaze_brown'), loc=(-0.3, 0, 0), seg=16)
    rod('ft_pole', (0.72, 0.3, 0.0), (0.72, 0.3, 1.9), 0.02, m('bamboo'), segs=6)
    lathe('ft_lantern', [(0, 0), (0.09, 0.02), (0.11, 0.15), (0.09, 0.28), (0, 0.3)], ink('p_lan_d', (0.98, 0.9, 0.7), shade=0.05), loc=(0.72, 0.3, 1.5), seg=14)
    for k in range(3): bx(f'ft_lch{k}', (0.72, 0.19, 1.6 + k * 0.05), (0.04, 0.002, 0.012), m('ink'), bevel=0)
    pillow('ft_noren', 1.5, 0.02, 0.3, m('indigo'), loc=(0, -0.36, 1.55))

@prop('dressing', 'teahouse bench (shogi) with red felt, tea tray and a big red parasol')
def tea_bench():
    bx('tb_seat', (0, 0, 0.42), (1.6, 0.6, 0.05), m('wood_light'))
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'tb_leg{sx}{sy}', (sx * 0.72, sy * 0.24, 0.2), (0.05, 0.05, 0.4), m('wood'))
    bx('tb_felt', (0, 0, 0.452), (1.5, 0.62, 0.012), m('red'), bevel=0.003)
    bx('tb_tray', (0.4, 0, 0.47), (0.3, 0.22, 0.02), m('lacquer'))
    for k in range(2): lathe(f'tb_cup{k}', [(0, 0.48), (0.025, 0.48), (0.03, 0.54), (0, 0.49)], m('glaze_white'), loc=(0.35 + k * 0.08, 0, 0), seg=12)
    with Capture() as cp: wagasa_at('tb_um', (0, 0, 0), mat='red')
    pv = pivot('tb_um_pv', cp.objs, loc=(-0.5, 0.35, 0)); pv.scale = (2.4, 2.4, 2.4)
    rod('tb_pole', (-0.5, 0.35, 0.0), (-0.5, 0.35, 2.05), 0.022, m('bamboo'), segs=8)
    cy('tb_pole_foot', (-0.5, 0.35, 0.06), 0.13, 0.12, m('stone'), seg=10)

@prop('dressing', 'stack of wooden crates, roped, with a merchant mark and a straw mat over the top')
def crate_stack():
    for k, (x, y, z, r) in enumerate([(0, 0, 0, 0), (0.62, 0.02, 0, 0.05), (0.3, 0, 0.4, -0.08), (-0.05, 0.45, 0, 0.1)]):
        bx(f'cs{k}', (x, y, z + 0.2), (0.6, 0.42, 0.4), m('wood_light'), rot=(0, 0, r))
        for zz in (0.08, 0.32): bx(f'cs_sl{k}{zz}', (x, y, z + zz), (0.61, 0.43, 0.015), m('wood'), rot=(0, 0, r), bevel=0.002)
        label(f'cs_lb{k}', (x, y - 0.215, z + 0.2), 0.12, 0.12, rot=(0, 0, r))
    bx('cs_mat', (0.3, 0, 0.81), (0.7, 0.5, 0.015), m('straw'), rot=(0, 0, -0.08), bevel=0.002)
    for x in (0.15, 0.45): bx(f'cs_rope{x}', (x, 0, 0.6), (0.016, 0.44, 0.42), m('rope'), rot=(0, 0, -0.08), bevel=0.002)

def label(name, loc, w, h, rot=(0, 0, 0)):
    bx(name, loc, (w, 0.002, h), m('paper'), rot, bevel=0)
    for k in range(2): bx(f'{name}_s{k}', (loc[0] + (k - 0.5) * w * 0.35, loc[1] - 0.0015, loc[2]), (w * 0.12, 0.001, h * 0.6), m('ink'), rot, bevel=0)

@prop('dressing', 'stacked sake and soy barrels on their sides, three high, wedged with chocks')
def barrel_stack():
    for row, n in enumerate((3, 2, 1)):
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.58; z = 0.27 + row * 0.47
            cy(f'bs{row}{k}', (x, 0, z), 0.27, 0.62, m('straw'), rot=(math.pi / 2, 0, 0), seg=20)
            for y in (-0.22, 0.0, 0.22): ring(f'bs_r{row}{k}{y}', 0.275, 0.01, m('rope'), loc=(x, y, z), rot=(math.pi / 2, 0, 0), seg=20, seg2=3)
            cy(f'bs_lid{row}{k}', (x, -0.31, z), 0.24, 0.01, m('cypress'), rot=(math.pi / 2, 0, 0), seg=20)
            label(f'bs_lb{row}{k}', (x, -0.318, z), 0.12, 0.16)
    for s in (-1, 1): bx(f'bs_chock{s}', (s * 0.88, 0, 0.06), (0.1, 0.5, 0.12), m('wood'))

@prop('dressing', 'tower of nested bamboo baskets and a winnowing basket leaning on it')
def basket_stack():
    for k in range(5):
        lathe(f'bks{k}', [(0, 0), (0.18 - k * 0.01, 0), (0.22 - k * 0.01, 0.12), (0.21 - k * 0.01, 0.12), (0.17 - k * 0.01, 0.01), (0, 0.01)], m('bamboo'), loc=(0, 0, k * 0.09), seg=22)
        ring(f'bks_rim{k}', 0.22 - k * 0.01, 0.007, m('wood_light'), loc=(0, 0, k * 0.09 + 0.12), seg=22, seg2=3)
    prism('bks_mi', [(math.cos(a) * 0.3, math.sin(a) * 0.28) for a in [k * 6.283 / 20 for k in range(20)]], 0.008, m('bamboo'), loc=(0.35, 0.1, 0.3), rot=(0, -1.2, 0), plane='xy')

@prop('dressing', 'firewood stack under a little shingle roof, split logs end-on')
def firewood_stack():
    for row in range(6):
        for k in range(9):
            x = -0.8 + k * 0.2 + (row % 2) * 0.1; z = 0.09 + row * 0.17
            prism(f'fw{row}{k}', [(0, 0), (0.17, 0), (0.12, 0.15), (0.03, 0.16)], 0.8, m('wood_light'), loc=(x, 0, z - 0.08), rot=(0, 0, math.pi / 2), plane='xz')
    for s in (-1, 1): bx(f'fw_post{s}', (s * 1.0, 0, 0.6), (0.06, 0.06, 1.2), m('wood_dark'))
    bx('fw_roof', (0, 0, 1.25), (2.2, 1.0, 0.04), m('wood_dark'), rot=(0.12, 0, 0))

@prop('dressing', 'bundles of rice straw stood up to dry, and a coil of straw rope')
def straw_bundles():
    rnd = random.Random(80)
    for k in range(6):
        x = -0.8 + k * 0.32 + rnd.uniform(-0.05, 0.05)
        lathe(f'sb{k}', [(0, 0), (0.14, 0.0), (0.08, 0.5), (0.1, 0.75), (0.02, 0.85), (0, 0.85)], m('straw'), loc=(x, 0, 0), seg=14, rot=(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0))
        ring(f'sb_tie{k}', 0.085, 0.01, m('rope'), loc=(x, 0, 0.5), seg=12, seg2=3)
    for k in range(4): ring(f'sb_coil{k}', 0.2, 0.02, m('rope'), loc=(0.2, -0.5, 0.02 + k * 0.035), seg=20, seg2=4)

@prop('dressing', 'laundry drying on a bamboo pole between two posts: kimono, towels, a child\'s jacket')
def laundry_pole():
    for s in (-1, 1): rod(f'lp_post{s}', (s * 1.4, 0, 0), (s * 1.4, 0, 1.9), 0.03, m('wood'), segs=6)
    rod('lp_pole', (-1.5, 0, 1.85), (1.5, 0, 1.85), 0.02, m('bamboo'), segs=6)
    pillow('lp_kimono', 1.3, 0.03, 1.1, m('indigo'), loc=(-0.5, 0, 0.72))
    for k in range(5): ring(f'lp_pat{k}', 0.06, 0.008, m('white'), loc=(-0.9 + k * 0.2, -0.018, 1.3 - (k % 2) * 0.3), rot=(math.pi / 2, 0, 0), seg=12, seg2=3)
    for k, (x, c) in enumerate([(0.4, 'white'), (0.65, 'white'), (1.05, 'red')]):
        pillow(f'lp_cloth{k}', 0.22 if k < 2 else 0.4, 0.02, 0.5 if k < 2 else 0.45, m(c), loc=(x, 0, 1.35 if k < 2 else 1.38))

@prop('dressing', 'tensui-oke: rain barrel on a stand with fire buckets stacked on top, as on every Edo street corner')
def rain_barrel():
    bx('rbw_stand', (0, 0, 0.2), (0.9, 0.9, 0.4), m('wood_dark'))
    stave_bucket('rbw', 0.4, 0.42, 0.7, m('wood'), hoops=(0.15, 0.5, 0.85))
    for o in [ob for ob in bpy.data.objects if ob.name.startswith('rbw') and ob.name != 'rbw_stand' and ob.parent is None]: o.location.z += 0.4
    cy('rbw_water', (0, 0, 1.03), 0.4, 0.005, m('water'), seg=24)
    for row, n in enumerate((3, 2, 1)):
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.24
            for o in stave_bucket(f'rbw_b{row}{k}', 0.1, 0.11, 0.18, m('wood'), hoops=(0.2, 0.8), staves=False): o.location = o.location + Vector((x, -0.0, 1.12 + row * 0.18))
            bx(f'rbw_bm{row}{k}', (x, -0.112, 1.21 + row * 0.18), (0.05, 0.002, 0.05), m('red'), bevel=0)
    label('rbw_lb', (0, -0.425, 0.75), 0.2, 0.25)

@prop('dressing', 'umbrella maker\'s yard: oiled paper umbrellas opened in rows to dry in the sun')
def umbrellas_drying():
    for k in range(6):
        with Capture() as cp: wagasa_at(f'ud{k}', (0, 0, 0), mat=['red', 'indigo', 'brown_cloth', 'egg', 'red', 'white'][k])
        piv = pivot(f'ud_p{k}', cp.objs, ((k % 3) * 1.1 - 1.1, (k // 3) * 1.0, -0.2), (1.25, 0, (k % 3) * 0.3 - 0.3))

@prop('dressing', 'greengrocer\'s display: tiered stand of baskets with daikon, eggplant, persimmons, gourds')
def vegetable_stall():
    for k in range(3): bx(f'vs_tier{k}', (0, k * 0.25, 0.2 + k * 0.25), (1.6, 0.3, 0.04), m('wood_light'))
    for sx in (-1, 1): prism(f'vs_side{sx}', [(0, 0), (0.75, 0), (0.75, 0.75)], 0.04, m('wood'), loc=(sx * 0.8, -0.15, 0), rot=(0, 0, math.pi / 2), plane='xz')
    rnd = random.Random(90)
    goods = [('persimmon', 0.04, (1, 1, 0.8)), ('purple', 0.035, (1.7, 1, 1)), ('daikon', 0.04, (5, 1, 1)), ('leaf_light', 0.06, (1, 1, 0.8)), ('egg', 0.05, (1, 1, 1.3)), ('dango_g', 0.05, (1.4, 1, 1))]
    for k in range(3):
        for j in range(5):
            x = -0.64 + j * 0.32; y = k * 0.25; z = 0.22 + k * 0.25
            lathe(f'vs_bk{k}{j}', [(0, 0), (0.1, 0), (0.13, 0.06), (0.12, 0.06), (0.09, 0.005), (0, 0.005)], m('bamboo'), loc=(x, y, z), seg=14)
            c, r, sc_ = goods[(k * 5 + j) % len(goods)]
            for q in range(5): o = sphere(f'vs_g{k}{j}{q}', (x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.04, 0.04), z + 0.06 + q * 0.01), r, m(c), scale=sc_, sub=1); o.rotation_euler = (0, 0, rnd.uniform(0, 3))

@prop('dressing', 'fishmonger\'s board: whole fish on ice-less wet boards, a tub of shellfish, a scale')
def fish_display():
    bx('fd_board', (0, 0, 0.55), (1.4, 0.7, 0.04), m('cypress'))
    for sx in (-1, 1): bx(f'fd_trestle{sx}', (sx * 0.6, 0, 0.27), (0.06, 0.6, 0.54), m('wood'))
    rnd = random.Random(91)
    for k in range(10):
        x = -0.55 + (k % 5) * 0.27; y = -0.15 + (k // 5) * 0.3
        o = lathe(f'fd_f{k}', [(0, -0.14), (0.02, -0.12), (0.035, -0.04), (0.03, 0.06), (0.012, 0.11), (0, 0.13)], m('fish' if k % 3 else 'fish_red'), loc=(x, y, 0.59), rot=(0, math.pi / 2, rnd.uniform(-0.3, 0.3)), seg=12, sy=0.45)
        prism(f'fd_tail{k}', [(0.12, 0), (0.18, 0.035), (0.17, 0.0), (0.18, -0.035)], 0.004, m('fish'), loc=(x, y, 0.59), rot=(math.pi / 2, 0, rnd.uniform(-0.3, 0.3)), plane='xz')
    stave_bucket('fd_tub', 0.22, 0.24, 0.2, m('cypress'), hoops=(0.3, 0.8))
    for o in [ob for ob in bpy.data.objects if ob.name.startswith('fd_tub') and ob.parent is None]: o.location = o.location + Vector((0.9, 0.2, 0))
    for k in range(12): sphere(f'fd_shell{k}', (0.9 + rnd.uniform(-0.15, 0.15), 0.2 + rnd.uniform(-0.15, 0.15), 0.18), 0.025, m('shell'), scale=(1, 0.7, 0.5), sub=1)

@prop('dressing', 'kanban: a standing shop sign board on a little roofed stand, brushed with the shop\'s goods')
def sign_stand():
    bx('ss_board', (0, 0, 0.85), (0.4, 0.06, 1.3), m('wood_light'))
    bx('ss_roof', (0, 0, 1.54), (0.55, 0.22, 0.05), m('wood_dark'), rot=(0, 0, 0))
    for s in (-1, 1): bx(f'ss_roofs{s}', (0, s * 0.08, 1.56), (0.58, 0.12, 0.03), m('wood_dark'), rot=(s * 0.4, 0, 0))
    bx('ss_foot', (0, 0, 0.1), (0.5, 0.4, 0.2), m('wood_dark'))
    for k in range(4): bx(f'ss_ch{k}', (0, -0.032, 1.25 - k * 0.22), (0.18, 0.002, 0.12), m('ink'), bevel=0)
    bx('ss_red', (0, -0.033, 0.3), (0.1, 0.002, 0.1), m('red'), bevel=0)

@prop('dressing', 'wooden water trough (mizuoke) on legs with ladles, at a well or shrine')
def water_trough():
    bx('wt_box', (0, 0, 0.55), (1.2, 0.45, 0.3), m('cypress'))
    bx('wt_water', (0, 0, 0.68), (1.12, 0.37, 0.01), m('water'), bevel=0)
    for sx in (-1, 1):
        for sy in (-1, 1): bx(f'wt_leg{sx}{sy}', (sx * 0.5, sy * 0.17, 0.2), (0.06, 0.06, 0.4), m('wood'))
    for k in range(4):
        rod(f'wt_ladle{k}', (-0.45 + k * 0.3, 0.12, 0.72), (-0.45 + k * 0.3, -0.25, 0.72), 0.006, m('bamboo'), segs=4)
        cy(f'wt_cup{k}', (-0.45 + k * 0.3, 0.16, 0.73), 0.035, 0.06, m('bamboo'), seg=10)
    tube('wt_spout', [(0.7, 0.0, 1.3), (0.55, 0, 1.2), (0.45, 0, 1.05)], 0.03, m('bamboo'))
    rod('wt_post', (0.75, 0, 0), (0.75, 0, 1.35), 0.04, m('wood'), segs=6)

@prop('dressing', 'loaded handcart (daihachi) piled with rice bales and boxes, roped down')
def handcart_loaded():
    bx('hl_bed', (0, 0, 0.62), (2.2, 0.9, 0.06), m('wood'))
    for s in (-1, 1):
        rod(f'hl_shaft{s}', (1.1, s * 0.4, 0.62), (2.2, s * 0.3, 0.45), 0.03, m('wood'), segs=6)
        ring(f'hl_wheel{s}', 0.55, 0.04, m('wood_dark'), loc=(-0.1, s * 0.5, 0.58), rot=(math.pi / 2, 0, 0), seg=24, seg2=5)
        for k in range(8):
            a = k * math.pi / 4; rod(f'hl_spoke{s}{k}', (-0.1, s * 0.5, 0.58), (-0.1 + math.cos(a) * 0.53, s * 0.5, 0.58 + math.sin(a) * 0.53), 0.016, m('wood'), segs=4)
        cy(f'hl_hub{s}', (-0.1, s * 0.5, 0.58), 0.08, 0.1, m('wood_dark'), rot=(math.pi / 2, 0, 0), seg=12)
    rod('hl_bar', (2.2, -0.35, 0.45), (2.2, 0.35, 0.45), 0.025, m('wood'), segs=6)
    for k, x in enumerate((-0.6, 0.0, 0.6)):
        cy(f'hl_bale{k}', (x, 0, 0.88), 0.21, 0.75, m('straw'), rot=(math.pi / 2, 0, 0), seg=16)
        for y in (-0.25, 0.25): ring(f'hl_tie{k}{y}', 0.215, 0.01, m('rope'), loc=(x, y, 0.88), rot=(math.pi / 2, 0, 0), seg=16, seg2=3)
    bx('hl_box', (-0.3, 0, 1.25), (0.5, 0.4, 0.3), m('wood_light'))
    for x in (-0.8, 0.8): tube(f'hl_rope{x}', [(x, -0.45, 0.65), (x * 0.5, -0.2, 1.4), (x * 0.5, 0.2, 1.4), (x, 0.45, 0.65)], 0.012, m('rope'))

import library_v2  # noqa: the December 2026 rebuild: new models and the finishing pass over every prop
