"""Real 3D scenery and hand-held things for one shot (film.py builds them after the cast stands, and removes them with the shot).

In an episode, a shot lists them:  "sets": [{"set": "fort", "x": 0, "d": 2.5, "rot": 0, ...options}]   and a cast member holds one: "hold": "spear".
A story's own objects go into <episode>/sets.py as functions  def set_NAME(a, q): ...  (scenery; q = the entry with its options)
or  def held_NAME(a): ...  (origin where the hand grips, z up, x to the front). `a` is the Api below. Local axes of scenery: x right, y away from
the camera, z up, metres, origin on the ground. See docs/film_reference.md.
"""
import bpy, math, random, importlib.util, os
from mathutils import Vector, Matrix
C = dict(wood=(.56, .42, .28), wood_dark=(.33, .24, .18), wood_light=(.76, .62, .43), stone=(.62, .62, .60), stone_dark=(.42, .42, .43), earth=(.55, .43, .31), grass=(.50, .60, .33), straw=(.80, .66, .40), rope=(.78, .64, .40), iron=(.20, .20, .24), steel=(.80, .83, .87),
         black=(.12, .10, .12), white=(.96, .94, .88), red=(.75, .18, .15), blue=(.20, .36, .58), gold=(.88, .68, .26), water=(.17, .33, .43), foam=(.72, .84, .86), plaster=(.95, .92, .84), tile=(.28, .33, .43), bamboo=(.72, .68, .40), dust=(.97, .93, .83), smoke=(.52, .50, .54), spray=(.80, .90, .92), paper=(.97, .92, .78), hole=(.05, .05, .07), leaf=(.36, .50, .28))
_M = {}; NIGHT = False


class Api:
    """Little modelling kit: every call adds one object to the shot, placed in the local axes of the set that is being built."""
    def __init__(self, film, extra=None):
        self.film, self.coll, self.anims, self.r, self.T, self.extra = film, None, [], random.Random(3), Matrix(), None
        if extra and os.path.exists(extra): sp = importlib.util.spec_from_file_location('episode_sets', extra); self.extra = importlib.util.module_from_spec(sp); sp.loader.exec_module(self.extra)
        self.C, self.V, self.math = C, Vector, math
    def start(self, coll): self.coll, self.anims, self.r = coll, [], random.Random(3)
    def animate(self, f, t):
        for fn in self.anims: fn(f, t)
    def mat(self, col, name=None, glow=False):
        """A flat painted colour: a name of C, or an (r, g, b)."""
        k = name or (col if isinstance(col, str) else 'c%02d%02d%02d' % tuple(int(v * 99) for v in col)); k += '_lamp' if glow else ''
        if k not in _M:
            rgb = C[col] if isinstance(col, str) else col
            if NIGHT and not glow: q = (.42, .50, .62) if rgb[1] > rgb[0] * 1.08 else (.80, .82, .90); rgb = tuple(a * b for a, b in zip(rgb, q))      # plants and water sink into the dark
            _M[k] = self.film.plain('set_' + k, rgb, glow)
        return _M[k]
    def tint(self, col, spread=.06):
        """The colour a little lighter or darker (six steps), so that boards and stones are not all the same."""
        k = self.r.randrange(6) / 5 * 2 - 1; c = C[col] if isinstance(col, str) else col; return self.mat(tuple(max(0, min(1, v * (1 + k * spread * 2))) for v in c), (col if isinstance(col, str) else 'c%02d%02d%02d' % tuple(int(v * 99) for v in col)) + f'_{int(k * 5 + 5)}')
    def mesh(self, verts, faces, mat, smooth=False, line=True, name='set'):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.materials.append(mat if not isinstance(mat, (str, tuple)) else self.mat(mat))
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(name if line else 'noline_' + name, me); self.coll.objects.link(o); o.pass_index = 1 + random.randrange(18000); o.matrix_world = self.T; return o
    def box(self, c, s, mat, rot=(0, 0, 0), j=0.0, name='box'):
        """Box of size s = (x, y, z) round the point c; j: corners knocked out of true by that much."""
        R = Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X'); r = self.r
        vs = [Vector(c) + R @ Vector((x * s[0] / 2 + r.uniform(-j, j), y * s[1] / 2 + r.uniform(-j, j), z * s[2] / 2 + r.uniform(-j, j))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        return self.mesh(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, name=name)
    def tube(self, pts, r, mat, n=8, r1=None, line=True, name='tube'):
        """A round rod or rope through the points."""
        P = [Vector(p) for p in pts]; vs, fs = [], []; up = Vector((0, 0, 1))
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); b = d.cross(a); q = r + ((r1 if r1 is not None else r) - r) * i / (len(P) - 1)
            vs += [p + (a * math.cos(math.tau * k / n) + b * math.sin(math.tau * k / n)) * q for k in range(n)]
        for i in range(len(P) - 1): fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range(len(vs) - n, len(vs)))]; return self.mesh(vs, fs, mat, True, line, name)
    def lathe(self, prof, mat, at=(0, 0, 0), n=24, name='lathe'):
        """A turned form: profile [(radius, z), ...] round the z axis."""
        vs = [Vector(at) + Vector((r * math.cos(math.tau * k / n), r * math.sin(math.tau * k / n), z)) for r, z in prof for k in range(n)]
        return self.mesh(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)], mat, True, name=name)
    def rock(self, c, s, mat, name='rock'):
        """A rough stone."""
        r = self.r; n, m = 9, 5; ph = [r.uniform(.80, 1.12) for _ in range(n * m)]; vs = [Vector(c) + Vector((0, 0, -s[2] / 2))]
        for i in range(m): a = math.pi * (i + 1) / (m + 1); vs += [Vector(c) + Vector((math.sin(a) ** .6 * math.cos(math.tau * k / n) * s[0] / 2 * ph[i * n + k], math.sin(a) ** .6 * math.sin(math.tau * k / n) * s[1] / 2 * ph[i * n + k], -math.cos(a) * s[2] / 2)) for k in range(n)]
        vs.append(Vector(c) + Vector((0, 0, s[2] / 2))); e = len(vs) - 1
        fs = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)] + [(1 + i * n + k, 1 + i * n + (k + 1) % n, 1 + (i + 1) * n + (k + 1) % n, 1 + (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [(e - n + k, e - n + (k + 1) % n, e) for k in range(n)]; return self.mesh(vs, fs, mat, True, name=name)
    def cloth(self, c, w, h, mat, wave=.05, axis='x', name='cloth'):
        """A hanging cloth, top left corner c, that ripples."""
        nu, nv = 10, 8; o = self.mesh([Vector(c) + Vector((w * i / nu, 0, -h * j / nv)) for j in range(nv + 1) for i in range(nu + 1)], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], mat, True, name=name); ph = self.r.random() * 6
        def move(f, t):
            for j in range(nv + 1):
                for i in range(nu + 1): v = o.data.vertices[j * (nu + 1) + i].co; v.y = c[1] + wave * (i / nu) * math.sin(f * .28 + ph - i * .8 + j * .3) * (1.5 if i > nu - 3 else 1)
            o.data.update()
        self.anims.append(move); return o


    # -------- things that move
    dur, n = 3.0, 72
    def frame(self, t): return t * self.dur * 24
    def group(self, make):
        """Everything `make()` builds, built round the origin: a list of objects to move as one."""
        old = set(self.coll.objects); T = self.T; self.T = Matrix(); make(); self.T = T; return [o for o in self.coll.objects if o not in old]
    def pose(self, objs, M):
        for o in objs: o.matrix_basis = M
    def throw(self, objs, t0, p, v, spin=(0, 0, 0), rest=None, floor=0.0, r=.05, bounce=.35, lie=None, water=None, roll=False, stop=2.2):
        """Real flight: at time t0 the things leave point p with speed v (m/s), turning by `spin` (turns a second round x, y, z); they fall, bounce on `floor` and come to rest.
        rest: matrix or rotation (x, y, z) before that. lie: the rotation they end up in. water: they sink below that height. roll: keep rolling along the ground."""
        T = self.T.copy(); f0 = self.frame(t0); R0 = Matrix.Identity(4) if rest is None else Matrix.Rotation(rest[2], 4, 'Z') @ Matrix.Rotation(rest[1], 4, 'Y') @ Matrix.Rotation(rest[0], 4, 'X') if not isinstance(rest, Matrix) else rest
        P, V, A, W = Vector(p), Vector(v), Vector((0, 0, 0)), Vector(spin) * math.tau; K = []; h = 1 / 24 / 6; down = 0
        for k in range(min(0, int(f0)), int(self.n + 3)):      # t0 may lie before the take: then they have landed already
            if k >= 0: K.append((P.copy(), A.copy(), down))
            if k < f0: continue
            for _ in range(6):
                V.z -= 9.8 * h; P += V * h; A += W * h
                if water is not None and P.z < water: V *= .93; V.z += 9.0 * h; W *= .94
                elif P.z < floor + r:
                    P.z = floor + r
                    if V.z < -.6: V.z *= -bounce; V.x *= .78; V.y *= .78; W *= .62; down += .34
                    else: V.z = 0; q = math.exp(-stop * h); V.x *= q; V.y *= q; down = min(1, down + 7 * h); W = Vector((-V.y / r, V.x / r, 0)) if roll else W * math.exp(-9 * h)
        L = None if lie is None else Vector(lie)
        def mv(f, t):
            P, A, d = K[max(0, min(len(K) - 1, int(f)))]
            if L is not None and not roll: B = Vector([x + (math.tau * round((x - y) / math.tau) + y - x) * min(1, d) for x, y in zip(A, L)]); A = B
            self.pose(objs, T @ Matrix.Translation(P) @ Matrix.Rotation(A.z, 4, 'Z') @ Matrix.Rotation(A.y, 4, 'Y') @ Matrix.Rotation(A.x, 4, 'X') @ R0)
        self.anims.append(mv); mv(0, 0); return K
    def billow(self, name, tones, lobes):
        """A flat drawn cloud of overlapping rounds, always turned to the camera: [(x, y, radius, tone)], no shadow, no light on it."""
        m = 18; vs, fs, mt = [], [], []
        for i, (x, y, r, k) in enumerate(lobes): vs += [(x, y, -.03 * k)] * m; fs.append(tuple(range(i * m, i * m + m))); mt.append(k)
        o = self.mesh(vs, fs, tones[0], line=False, name=name); [o.data.materials.append(t) for t in tones[1:]]; o.data.polygons.foreach_set('material_index', mt)
        o.pass_index = 20004; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; ring_ = [(math.cos(math.tau * j / m), math.sin(math.tau * j / m)) for j in range(m)]
        def draw(grow):      # grow(i) -> the size of round i now
            co = []
            for i, (x, y, r, k) in enumerate(lobes):
                g = r * max(1e-4, grow(i))
                for c, s in ring_: co += (x + c * g, y + s * g, -.03 * k)
            o.data.vertices.foreach_set('co', co); o.data.update()
        return o, draw
    def puff(self, f0, p, size=.3, col='dust', drift=(0, 0, .5), life=15, k=3, world=False):
        """A puff of dust, smoke or spray, drawn as in a cartoon: one cloud of a few rounds that bursts out, drifts, and breaks up into shrinking dots."""
        T = Matrix() if world else self.T.copy(); r = self.r; c_ = C[col] if isinstance(col, str) else col; dark = (.50, .56, .74) if NIGHT else (1, 1, 1)
        tone = [self.mat(tuple(v * d * s for v, d, s in zip(c_, dark, sh)), 'puff_%s%d%d' % (col, j, NIGHT), True) for j, sh in enumerate(((.97, .95, .93), (.80, .76, .75)))]
        n = 2 + k; lobes = [((i / (n - 1) - .5) * 1.5 + r.uniform(-.1, .1), r.uniform(-.04, .16) + .22 * math.sin(math.pi * i / (n - 1)), r.uniform(.24, .34) + .14 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
        o, draw = self.billow('puff', tone, [(x + .05, y - .09, q * 1.04, 1) for x, y, q in lobes] + [(x, y, q, 0) for x, y, q in lobes]); l = life * r.uniform(.85, 1.15); q = Vector(p) if not callable(p) else None; late = [r.uniform(0, .35) for _ in range(n)]
        def mv(f, t):
            u = (f - f0) / l; o.hide_render = not 0 <= u < 1
            if o.hide_render: return
            b = q if q is not None else p(); e = 1 - (1 - u) ** 3; w = size * (.45 + .95 * e); draw(lambda i: min(1, max(0, (1 - u) / (.62 - late[i % n]))) ** .8)
            cam = bpy.context.scene.camera.rotation_euler.to_matrix(); o.matrix_world = Matrix.Translation(T @ (b + Vector(drift) * size * u * 2.2) + Vector((0, 0, w * .25))) @ cam.to_4x4() @ Matrix.Scale(w, 4)
        self.anims.append(mv); o.hide_render = True
    def splash(self, t0, p, size=1.0, col='foam', n=26):
        """A splash: bright drops thrown up in a crown, stretched along their flight, and rings running outward."""
        T = self.T.copy(); f0 = self.frame(t0); r = self.r; water = col in ('foam', 'spray', 'white'); dim = (.62, .74, .92) if NIGHT else (1, 1, 1); lit = [(.97, .99, 1.0), (.76, .88, .95)] if water else [C[col], tuple(v * .8 for v in C[col])]
        tone = [self.mat(tuple(a * b for a, b in zip(c, dim)), 'drop_%s%d%d' % (col, j, NIGHT), True) for j, c in enumerate(lit)]
        for i in range(n):
            o = self.lathe([(.001, -.5), (.34, -.36), (.46, -.12), (.36, .14), (.15, .48), (.001, .8)], tone[i % 3 == 0], n=10, name='noline_drop'); o.pass_index = 20004; o.visible_shadow = False
            an = r.uniform(0, math.tau); up = r.uniform(1.6, 4.2) * math.sqrt(size); out = r.uniform(.25, 1.25) * math.sqrt(size); w = r.uniform(.045, .11) * size ** .7
            def mv(f, t, o=o, an=an, up=up, out=out, w=w):
                s = (f - f0) / 24; z = up * s - 4.9 * s * s; o.hide_render = not (0 <= s and z > -.05)
                if not o.hide_render: v = Vector((math.cos(an) * out, math.sin(an) * out, up - 9.8 * s)); o.matrix_basis = T @ Matrix.Translation((p[0] + v.x * s, p[1] + v.y * s, p[2] + z)) @ (-v).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w * .8, w * .8, w * (.9 + .16 * v.length), 1))
            self.anims.append(mv); o.hide_render = True
        for k in range(3): self.ring(f0 + k * 5, p, size * 1.5, 34)
    def ring(self, f0, p, size, life=30, col='foam'):
        T = self.T.copy(); m = 28; o = self.mesh([(math.cos(math.tau * i / m) * q, math.sin(math.tau * i / m) * q, 0) for q in (1, .90) for i in range(m)], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], col, line=False)
        def mv(f, t):
            u = (f - f0) / life; o.hide_render = not 0 <= u < 1; w = size * (.15 + .85 * (1 - (1 - max(0, min(1, u))) ** 2)); o.matrix_basis = T @ Matrix.Translation((p[0], p[1], p[2] + .012)) @ Matrix.Diagonal((w, w * .85, 1, 1))
        self.anims.append(mv); o.hide_render = True
    def sparks(self, t0, p, n=16, power=1.0):
        T = self.T.copy(); f0 = self.frame(t0); r = self.r
        for i in range(n):
            o = self.rock((0, 0, 0), (1, 1, 1), self.mat((1.0, .72, .24), 'spark', True), name='noline_spark'); v = Vector((r.uniform(-1, 1), r.uniform(-.6, .6), r.uniform(1.4, 3.4))) * power; w = r.uniform(.018, .04); b = r.uniform(0, 5)
            def mv(f, t, o=o, v=v, w=w, b=b): s = (f - f0 - b) / 24; o.hide_render = not 0 <= s < .9; o.matrix_basis = T @ Matrix.Translation(Vector(p) + v * s + Vector((math.sin(s * 9 + b) * .06, 0, -1.6 * s * s))) @ Matrix.Scale(w * max(.05, 1 - s / .9), 4)
            self.anims.append(mv); o.hide_render = True


def veil(m, alpha=.62):
    """Make a flat material see-through (dust, smoke)."""
    if m.get('veil'): return
    m['veil'] = 1; N, L = m.node_tree.nodes, m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs['Surface'].links[0].from_socket; mx = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); mx.inputs[0].default_value = alpha; L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])


def key(K, t):
    """[[t, value], ...] -> the value now, eased."""
    if not isinstance(K, (list, tuple)): return K
    if t <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: u = (t - a) / max(1e-6, b - a); u = u * u * (3 - 2 * u); return p + (q - p) * u
    return K[-1][1]


def life(a, S, people, hands):
    """What the cast stirs up: dust under running, landing and skidding feet, and the ropes that lead somebody."""
    a.T = Matrix(); U = .001486
    for q in people:
        c = q['c']; hd = hands.get(c['who'], {}).get(c['pose']) if c.get('clip') else None
        if not hd or c.get('dust') == 0 or c.get('up', 0) < -.05: continue
        for k, (f, off, w) in enumerate(hd.get('marks', [])[:24]):
            def here(q=q, off=off, st={}, f=f):
                if f not in st: st[f] = q['e'].location + q.get('fv', Vector((1, 0, 0))) * q.get('dir', 1) * off * U + Vector((0, -.02, .05))
                return st[f]
            v = (q['b'] - q['a']); v = v.normalized() * -.7 if v.length > .1 else Vector((0, 0, 0)); a.puff(f, here, .13 * w * c.get('dust', 1), c.get('dustcol', 'dust'), (v.x, v.y, .55), 13, 3 if w > 1 else 2, True)
    for rp in S.get('ropes', []):
        A, B = [next((q for q in people if q['c'].get('as', q['c']['who']) == w), None) for w in (rp['a'], rp['b'])]
        if not A or not B: continue
        m, n = 14, 6; o = a.tube([(k * .1, 0, 0) for k in range(m)], .018, 'rope', n)
        def ends(q, z, own):
            hd = q['hands']; L = q['e'].location
            if own or not isinstance(hd, dict): return L + Vector((0, 0, z * q['h']))
            k = min(hd['n'] - 1, a.f); hx, hy = hd['hand'][k]; cw, ch, cy = hd['size']; return L + q.get('fv', Vector((1, 0, 0))) * q.get('dir', 1) * ((hx - cw / 2) * 1500 / ch * U) + Vector((0, 0, (cy - hy) * 1500 / ch * U))
        def mv(f, t, o=o, A=A, B=B, rp=rp):
            a.f = f; p, r = ends(A, .36, True), ends(B, .5, False); d = (r - p); sag = max(.03, rp.get('len', 1.5) - d.length) * .5; P = [p + d * (k / (m - 1)) - Vector((0, 0, sag * 4 * (k / (m - 1)) * (1 - k / (m - 1)))) for k in range(m)]
            for i, c_ in enumerate(P):
                e = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); x = e.cross(Vector((0, 0, 1))).normalized(); y = e.cross(x)
                for k in range(n): o.data.vertices[i * n + k].co = c_ + (x * math.cos(math.tau * k / n) + y * math.sin(math.tau * k / n)) * .018
            o.data.update(); o.matrix_basis = Matrix()
        a.anims.append(mv)


def build(a, q):
    x, y, z = q['at']; a.T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(q.get('yaw', 0)), 4, 'Z') @ Matrix.Scale(q.get('s', 1), 4)
    fn = getattr(a.extra, 'set_' + q['set'], None) or globals().get('set_' + q['set'])
    if not fn: print('  WARNING: no set called', q['set']); return
    fn(a, q); a.T = Matrix()


def held(a, name):
    root = bpy.data.objects.new('held_' + name, None); a.coll.objects.link(root); n = set(a.coll.objects); a.T = Matrix()
    fn = getattr(a.extra, 'held_' + name, None) or globals().get('held_' + name); fn(a)
    for o in a.coll.objects:
        if o not in n: o.parent = root
    return root


def grip(q, hand, cam, front, f=0):
    """A held thing goes to the drawn fist: x towards the person's front, tilted forward by "tilt" degrees."""
    o = q['hold']; to = Vector((cam.x - hand.x, cam.y - hand.y, 0)).normalized(); x = Vector((front.x, front.y, 0)).normalized(); up = Vector((0, 0, 1)); tl = math.radians(key(q['c'].get('tilt', 0), f / max(1, q.get('nf', 72) - 1)))
    z = up * math.cos(tl) + x * math.sin(tl); x2 = x * math.cos(tl) - up * math.sin(tl); y = z.cross(x2)
    go = q['c'].get('throw') or ([q['c']['drop'], .3, .6, .4] if 'drop' in q['c'] else None); f0 = go and go[0] * (q.get('nf', 72) - 1)
    if go and f >= f0:
        M, F, z0 = q.setdefault('free', (o.matrix_world.copy(), x.copy(), q['e'].location.z)); s = (f - f0) / 24; v = go[2]; h0 = M.translation.z - z0 - .06; fall = (v + math.sqrt(v * v + 19.6 * max(.01, h0))) / 9.8; s1 = min(s, fall); s2 = max(0, s - fall); b = 0
        if s2 > 0: tb = v2 = 0; v2 = 1.5; tb = 2 * v2 / 9.8; b = max(0, v2 * s2 - 4.9 * s2 * s2) if s2 < tb else 0
        P = M.translation + F * go[1] * (s1 + .3 * (1 - math.exp(-3 * s2))) + Vector((0, 0, v * s1 - 4.9 * s1 * s1 + b)); side = Vector((-F.y, F.x, 0)); A = math.tau * go[3] * s1; e = min(1, s1 / fall) ** 2
        flat = math.pi / 2 - math.atan2(M.col[2].to_3d().dot(F), M.col[2].z); A = A + (flat + math.tau * round((A - flat) / math.tau) - A) * e; o.matrix_world = Matrix.Translation(P) @ Matrix.Rotation(A, 4, side) @ M.to_3x3().to_4x4(); return
    side = abs((hand - q['e'].location).dot(x)) > .20 and q['c'].get('hold') in ('spear', 'torch', 'warfan', 'sword', 'banner')      # beside the body the fist closes over the shaft; in front of the body the thing is in front
    o.matrix_world = Matrix.LocRotScale(hand + to * (-.035 if side else .05), Matrix((x2, y, z)).transposed(), Vector((1, 1, 1)))


# ------------------------------------------------------------------ in the hand
def held_spear(a):
    a.tube([(0, 0, -.95), (0, 0, 1.25)], .021, 'red'); a.tube([(0, 0, 1.22), (0, 0, 1.30)], .030, 'gold'); a.mesh([(-.012, -.012, 1.29), (.012, -.012, 1.29), (.012, .012, 1.29), (-.012, .012, 1.29), (-.042, 0, 1.38), (.042, 0, 1.38), (0, .014, 1.38), (0, -.014, 1.38), (0, 0, 1.68)],
      [(4, 7, 8), (7, 5, 8), (5, 6, 8), (6, 4, 8), (0, 1, 7), (0, 7, 4), (1, 5, 7), (2, 6, 5), (3, 4, 6)], 'steel')
def held_sword(a):
    a.tube([(0, 0, -.13), (0, 0, .13)], .019, 'blue'); a.lathe([(.001, .13), (.055, .13), (.055, .145), (.001, .145)], 'gold')
    n = 12; vs = []
    for i in range(n + 1): u = i / n; x = -.10 * u * u; z = .145 + .72 * u; w = .030 * (1 if u < .9 else (1 - u) * 10); vs += [(x - w * .45, 0, z), (x + w * .55, .006, z), (x + w, 0, z), (x + w * .55, -.006, z)]
    a.mesh(vs, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n) for k in range(4)], 'steel')
def held_warfan(a):      # gunbai: the general's stiff fan
    a.tube([(0, 0, -.12), (0, 0, .36)], .013, 'black'); pr = [(0, .08), (.075, .09), (.115, .15), (.11, .22), (.065, .255), (.105, .30), (.075, .37), (0, .385)]; pts = [(x, z) for x, z in pr] + [(-x, z) for x, z in pr[-2:0:-1]]; n = len(pts)
    a.mesh([(x, -.008, z) for x, z in pts] + [(x, .008, z) for x, z in pts], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'red')
    for s in (-.0095, .0095): k = 20; a.mesh([(math.cos(math.tau * i / k) * .040, s, .155 + math.sin(math.tau * i / k) * .040) for i in range(k)], [tuple(range(k)) if s < 0 else tuple(range(k))[::-1]], 'gold')
    a.tube([(0, 0, -.12), (.02, 0, -.22), (.0, 0, -.30)], .012, 'red')
def held_torch(a):
    a.tube([(0, 0, -.30), (0, 0, .42)], .022, 'wood_dark'); a.lathe([(.024, .36), (.045, .40), (.045, .50), (.02, .52)], 'straw'); flame(a, (0, 0, .47), .42)
def held_lantern(a):
    a.tube([(-.05, 0, 0), (.34, 0, .05)], .012, 'wood'); a.tube([(.33, 0, .05), (.33, 0, -.05)], .004, 'black'); a.lathe([(.07, -.05), (.07, -.07), (.10, -.09), (.125, -.17), (.125, -.26), (.10, -.34), (.07, -.36), (.07, -.38)], a.mat((1.0, .84, .50), 'lantern', True), at=(.33, 0, 0))
    for z in (-.05, -.38): a.lathe([(.001, z + .012), (.074, z + .012), (.074, z - .012), (.001, z - .012)], 'black', at=(.33, 0, 0))
def held_bucket(a): a.lathe([(.001, -.40), (.12, -.40), (.15, -.12), (.135, -.12), (.11, -.37)], 'wood_light'); [a.lathe([(r, z), (r + .006, z), (r + .006, z + .02), (r, z + .02)], 'bamboo') for r, z in ((.127, -.35), (.146, -.18))]; a.tube([(-.14, 0, -.13), (-.10, 0, -.02), (0, 0, .01), (.10, 0, -.02), (.14, 0, -.13)], .008, 'rope')
def held_letter(a): a.mesh([(.01, 0, -.10), (.20, .01, -.12), (.22, 0, .12), (.02, -.01, .14)], [(0, 1, 2, 3)], 'paper'); [a.tube([(.05 + k * .035, -.012, .10), (.045 + k * .035, -.012, -.05 - .02 * (k % 2))], .005, 'black', 4, line=False) for k in range(4)]


# ------------------------------------------------------------------ scenery
def flame(a, at, h, grow=None, ride=None):
    """A small flame that flickers (torch, camp fire, brazier): red outside, gold inside. grow: [t0, t1] it catches and spreads in that time; ride: a function (f) -> matrix it travels with."""
    for ox, k in ((0, 1.0), (-.20, .58), (.21, .66)):        # one tall tongue, two short ones; each paler tongue stands in front of the darker one
        for rad, hh, col, dy in ((.24, 1.0, (.90, .30, .10), 0), (.165, .72, (1.0, .60, .16), -.13), (.09, .45, (1.0, .92, .60), -.23)):
            n = 14; o = a.lathe([(.001, 0), (rad * .55, .04), (rad * .86, .12), (rad, .24), (rad * .92, .38), (rad * .70, .54), (rad * .44, .70), (rad * .20, .86), (.001, 1.0)], a.mat(col, 'fl%d' % int(rad * 1000), True), n=n, name='noline_flame'); ph = a.r.random() * 6; o['b'] = 1
            base = a.T @ Matrix.Translation((at[0] + ox * h, at[1] + (dy * k + (.05 if ox else 0)) * h, at[2])); hk = h * k
            def fl(f, t, o=o, base=base, ph=ph, hh=hh, hk=hk, ox=ox): g_ = 1 if not grow else max(0, min(1, (t - grow[0]) / max(1e-6, grow[1] - grow[0]))); o.hide_render = g_ <= .02; g_ = max(.02, g_ * (2 - g_)); o.matrix_basis = (ride(f) if ride else Matrix()) @ base @ Matrix.Scale(g_, 4) @ Matrix.Rotation(ox * .9 + .14 * math.sin(f * .7 + ph), 4, 'Y') @ Matrix.Diagonal((hk * (1 + .10 * math.sin(f * 1.1 + ph)), hk, hk * hh * (1 + .18 * math.sin(f * .9 + ph * 2)), 1))
            a.anims.append(fl); fl(0, 0)
def set_campfire(a, q):
    for k in range(5): an = math.tau * k / 5; a.tube([(math.cos(an) * .34, math.sin(an) * .34, .04), (0, 0, .30)], .045, 'wood_dark')
    for k in range(9): an = math.tau * k / 9; a.rock((math.cos(an) * .46, math.sin(an) * .46, .05), (.20, .18, .15), a.tint('stone'))
    flame(a, (0, 0, .10), q.get('h', .9))
def set_brazier(a, q):      # an iron fire basket on three legs, as camps burned at night
    for k in range(3): an = math.tau * k / 3 + .5; a.tube([(math.cos(an) * .34, math.sin(an) * .34, 0), (math.cos(an) * .05, math.sin(an) * .05, 1.0), (-math.cos(an) * .14, -math.sin(an) * .14, 1.35)], .022, 'iron')
    for z, r in ((1.06, .12), (1.22, .20), (1.38, .24)): a.tube([(math.cos(math.tau * k / 16) * r, math.sin(math.tau * k / 16) * r, z) for k in range(17)], .012, 'iron', 6)
    for k in range(10): an = math.tau * k / 10; a.tube([(math.cos(an) * .11, math.sin(an) * .11, 1.05), (math.cos(an) * .24, math.sin(an) * .24, 1.39)], .010, 'iron', 5)
    flame(a, (0, 0, 1.22), .75)
def set_banner(a, q):       # nobori: a tall war banner; col, crest
    H = q.get('h', 4.2); a.tube([(0, 0, 0), (0, 0, H)], .035, 'bamboo'); a.tube([(-.04, 0, H - .08), (.62, 0, H - .08)], .022, 'bamboo'); a.cloth((.02, 0, H - .10), .56, H * .62, a.mat(q.get('col', 'white')), .07)
    cr = q.get('crest', 'black'); n = 24
    for k in range(3 if q.get('coins') else 1): z = H - .55 - k * .55; a.mesh([(.30 + math.cos(math.tau * i / n) * .17, -.10, z + math.sin(math.tau * i / n) * .17) for i in range(n)], [tuple(range(n))], a.mat(cr), line=False)
def set_banners(a, q):
    T = a.T
    for k in range(q.get('n', 6)): a.T = T @ Matrix.Translation(((k - (q.get('n', 6) - 1) / 2) * q.get('dx', 1.3) + a.r.uniform(-.2, .2), a.r.uniform(-.5, .5), 0)); set_banner(a, {**q, 'h': 4.2 + a.r.uniform(-.5, .6)})
    a.T = T
def _stones(a, x0, x1, z0, z1, y, gap=None, lean=.25):
    """A wall face of fitted stones from (x0, z0) to (x1, z1), leaning back; gap = (x, half width, height) stays open."""
    z = z0
    while z < z1 - .05:
        h = min(a.r.uniform(.30, .42), z1 - z); x = x0
        while x < x1:
            w = a.r.uniform(.38, .72); c = x + w / 2
            if not (gap and abs(c - gap[0]) < gap[1] + w * .35 and z < gap[2]): a.rock((c, y + (z + h / 2) * lean, z + h / 2), (w * 1.10, .42, h * 1.16), a.tint('stone', .09))
            x += w
        z += h
def set_fort(a, q):
    """A castle's outer wall in the 1570s: stone foot, plank wall with loopholes, a walkway behind it (people on it: "up": 1.75, d of the wall + 1.0), a watch tower.
    Options: w width, drain (the opening at the foot, x = 0), tower (x position, or 0 for none)."""
    W = q.get('w', 17); z1 = 1.75; g = (0, .50, .92) if q.get('drain') else None
    _stones(a, -W / 2, W / 2, 0, z1, 0, g); 
    if g: a.box((-(W / 4 + .27), .62, z1 / 2), (W / 2 - .54, .5, z1 - .1), 'stone_dark'); a.box((W / 4 + .27, .62, z1 / 2), (W / 2 - .54, .5, z1 - .1), 'stone_dark'); a.box((0, .70, 1.38), (1.2, .5, .75), 'stone_dark')
    else: a.box((0, .62, z1 / 2), (W, .5, z1 - .1), 'stone_dark')
    a.box((0, 1.9, z1 - .06), (W, 2.6, .12), 'wood'); y = .50
    for k in range(int(W / .24)):       # upright planks, a loophole every so often
        x = -W / 2 + .12 + k * .24; top = 2.72 + a.r.uniform(-.03, .03)
        if k % 9 == 4: a.box((x, y, (z1 + 2.12) / 2), (.232, .06, 2.12 - z1), a.tint('wood')); a.box((x, y, (2.46 + top) / 2), (.232, .06, top - 2.46), a.tint('wood')); a.box((x, y + .06, 2.29), (.25, .03, .36), 'black')      # shuttered, or the legs of the people behind show
        else: a.box((x, y, (z1 + top) / 2), (.232, .06, top - z1), a.tint('wood'))
    for z in (1.95, 2.60): a.box((0, y - .06, z), (W, .07, .11), 'wood_dark')
    for k in range(int(W / 2.2) + 1): a.box((-W / 2 + k * 2.2, y - .08, (z1 + 2.70) / 2), (.17, .17, 2.70 - z1), 'wood_dark')      # no higher than the planks: taller posts stood in front of the people on the walkway
    if g:       # the drain: a stone-lined mouth, a trickle, the grille pushed aside
        for s in (-1, 1): a.box((s * .56, .12, .45), (.20, .85, .92), a.tint('stone'), j=.02)
        a.box((0, .12, 1.0), (1.36, .85, .24), a.tint('stone'), j=.02); a.mesh([(-.5, .60, 0), (.5, .60, 0), (.5, .60, .92), (-.5, .60, .92)], [(0, 1, 2, 3)], 'hole')
        a.mesh([(-.20, .6, .012), (.22, .6, .012), (.34, -.5, .012), (.75, -1.7, .012), (.2, -1.8, .012), (-.26, -.5, .012)], [(0, 1, 2, 3, 4, 5)], 'water', name='noline_trickle')
        def bars():
            for k in range(5): a.tube([(-.40 + k * .20, 0, -.44), (-.40 + k * .20, 0, .44)], .024, 'iron')
            for z in (-.26, .26): a.tube([(-.44, 0, z), (.44, 0, z)], .024, 'iron')
        if 'kick' in q: a.throw(a.group(bars), q['kick'], (0, -.30, .46), q.get('kickv', (.75, -2.9, 1.9)), (1.1, .1, .15), r=.03, bounce=.3, lie=(math.pi / 2, 0, .3)); [a.puff(a.frame(q['kick']) + i, (.9 * i - .9, -.35, .05), .26, 'dust', (.6 * i - .6, -.4, .3), 14) for i in (0, 2)]
        else:
          for k in range(5): a.tube([(.92 + k * .15, -.42 + k * .03, .02), (.80 + k * .15, -.18 + k * .03, .92)], .022, 'iron')
          for z in (.2, .72): a.tube([(.88 - z * .1, -.40 + z * .26, z), (1.54 - z * .1, -.28 + z * .26, z)], .022, 'iron')
    tx = q.get('tower', 5.2)
    if tx:
        for sx in (-1, 1):
            for sy in (-1, 1): a.box((tx + sx * .95, 1.7 + sy * .8, 2.6), (.18, .18, 5.2), 'wood_dark')
        for s in (-1, 1): a.tube([(tx - .95 * s, .88, 1.9), (tx + .95 * s, .88, 3.8)], .05, 'wood')
        a.box((tx, 1.7, 3.95), (2.5, 2.2, .14), 'wood'); 
        for k in range(11): a.box((tx - 1.15 + k * .23, .62, 4.32), (.21, .05, .62), a.tint('wood'))
        rf = 5.2; a.mesh([(tx - 1.7, .1, rf), (tx + 1.7, .1, rf), (tx + 1.7, 3.3, rf), (tx - 1.7, 3.3, rf), (tx - .7, 1.7, rf + 1.0), (tx + .7, 1.7, rf + 1.0)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], 'straw'); a.tube([(tx - .8, 1.7, rf + 1.02), (tx + .8, 1.7, rf + 1.02)], .10, 'wood_dark')
def set_river(a, q):
    """A dark river across the picture (it flows to the right), its surface at level (default .55): a swimmer stands lower ("up": -.75). Ropes with wooden clappers and nets
    hang across it at the x positions "ropes"; reeds and stones on the far bank, d + 6."""
    lv = q.get('level', .55); W, D = 60, 13; a.mesh([(-W / 2, -7, lv), (W / 2, -7, lv), (W / 2, D - 7, lv), (-W / 2, D - 7, lv)], [(0, 1, 2, 3)], 'water', name='water_set'); r = a.r
    for k in range(46):         # moving glints
        x, y, w = r.uniform(-8, 8), r.uniform(-5, D - 7.3), r.uniform(.25, .9); o = a.mesh([(-w / 2, 0, 0), (0, -.022, 0), (w / 2, 0, 0), (0, .022, 0)], [(0, 1, 2, 3)], 'foam', line=False); b = a.T.copy()
        def mv(f, t, o=o, b=b, x=x, y=y, k=k): o.matrix_basis = b @ Matrix.Translation(((x + f * .022 + 8) % 16 - 8, y, lv + .006 + .004 * math.sin(f * .2 + k)))
        a.anims.append(mv); mv(0, 0)
    a.mesh([(-W / 2, D - 7.2, lv - .1), (W / 2, D - 7.2, lv - .1), (W / 2, D - 5.6, lv + .75), (-W / 2, D - 5.6, lv + .75), (W / 2, D + 8, lv + .9), (-W / 2, D + 8, lv + .9)], [(0, 1, 2, 3), (3, 2, 4, 5)], 'grass')
    for k in range(34): x = r.uniform(-9, 9); a.rock((x, D - 7.2 + r.uniform(-.2, .3), lv + .05), (r.uniform(.3, .8), .4, r.uniform(.2, .45)), a.tint('stone', .1))
    for k in range(70):         # reeds
        x, y, h = r.uniform(-9, 9), D - 6.9 + r.uniform(-.1, .5), r.uniform(.5, 1.3); l = r.uniform(-.25, .25); a.mesh([(x - .022, y, lv), (x + .022, y, lv), (x + l * .5 + .016, y, lv + h * .6), (x + l, y, lv + h)], [(0, 1, 2, 3)], a.tint('leaf', .12))
    if q.get('near') is not None:      # the bank on the camera's side
        n_ = q['near']; a.mesh([(-W / 2, n_, lv - .1), (W / 2, n_, lv - .1), (W / 2, n_ - .5, lv + .18), (-W / 2, n_ - .5, lv + .18), (W / 2, n_ - 7, lv + .22), (-W / 2, n_ - 7, lv + .22)], [(1, 0, 3, 2), (2, 3, 5, 4)], 'grass')
        for k in range(30): x, y, h = r.uniform(-5, 5), n_ + r.uniform(-.5, .15), r.uniform(.3, .7); l = r.uniform(-.2, .2); a.mesh([(x - .02, y, lv), (x + .02, y, lv), (x + l * .5 + .014, y, lv + h * .6), (x + l, y, lv + h)], [(0, 1, 2, 3)], a.tint('leaf', .12))
    if q.get('swim'):                  # rings spreading round a swimmer who goes from swim[0] to swim[1] (x, d of the set)
        sk = [(0, *q['swim'][0]), (1, *q['swim'][-1])] if len(q['swim'][0]) == 2 else q['swim']; b = a.T.copy(); sx, sy = [[k_[0], k_[1]] for k_ in sk], [[k_[0], k_[2]] for k_ in sk]
        for k in range(4):
            n = 26; o = a.mesh([(math.cos(math.tau * i / n) * rr, math.sin(math.tau * i / n) * rr * .8, 0) for rr in (1, .93) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'foam', line=False)
            def ring(f, t, o=o, k=k): u = (f / 26 + k / 4) % 1; w = .30 + .75 * u; o.matrix_basis = b @ Matrix.Translation((key(sx, max(0, t - u * 26 / a.n)), key(sy, max(0, t - u * 26 / a.n)), lv + .012)) @ Matrix.Diagonal((w, w, 1, 1)); o.hide_render = u > .93 or t < sk[0][0] + u * 26 / a.n * (sk[0][0] > 0)
            a.anims.append(ring); ring(0, 0)
    for rx in q.get('ropes', []): clapper_rope(a, rx, lv, q.get('alarm'), q.get('rope_from', -3.2))
def clapper_rope(a, rx, lv, alarm=None, y0=-3.2):      # alarm [t, y]: something hits the rope there and all the clappers knock
    y1 = 5.6; top = lv + 1.0; sag = lambda y: top - .30 * (1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2)
    for y in (y0, y1): a.tube([(rx, y, lv - .3), (rx, y, top + .35)], .06, 'wood_dark')
    a.tube([(rx, y0 + (y1 - y0) * k / 24, sag(y0 + (y1 - y0) * k / 24)) for k in range(25)], .022, 'rope')
    for k in range(1, 12):      # naruko: a board with two sticks that knock on it
        y = y0 + (y1 - y0) * k / 12; z = sag(y); n = set(a.coll.objects); T = a.T; a.T = Matrix()
        a.tube([(0, 0, 0), (0, 0, -.10)], .006, 'rope'); a.box((0, 0, -.21), (.035, .22, .22), a.tint('wood_light')); [a.tube([(-.035, s * .055, -.11), (-.04, s * .055, -.33)], .016, 'bamboo') for s in (-1, 1)]; a.T = T; ob = [o for o in a.coll.objects if o not in n]; ph = a.r.random() * 6
        def sw(f, t, ob=ob, y=y, z=z, ph=ph):
            s_ = -1 if not alarm else (f - a.frame(alarm[0])) / 24 - abs(y - alarm[1]) * .05; kn = 0 if s_ < 0 else math.exp(-1.7 * s_) * math.sin(s_ * 31)
            M = T @ Matrix.Translation((rx + kn * .05, y, z + abs(kn) * .05)) @ Matrix.Rotation(1.0 * kn, 4, 'X') @ Matrix.Rotation(.9 * kn, 4, 'Y') @ Matrix.Rotation(.10 * math.sin(f * .16 + ph), 4, 'X') @ Matrix.Rotation(.10 * math.sin(f * .13 + ph), 4, 'Y')
            for o in ob: o.matrix_basis = M
        a.anims.append(sw); sw(0, 0)
    for k in range(1, 30): y = y0 + (y1 - y0) * k / 30; a.tube([(rx, y, sag(y)), (rx, y + .15, lv - .02)], .005, 'rope', 4, line=False); a.tube([(rx, y, sag(y)), (rx, y - .15, lv - .02)], .005, 'rope', 4, line=False)
def set_wood(a, q):         # a stack of straw bales and a chest: something to stand between
    for k in range(3): a.lathe([(.001, -.45), (.24, -.45), (.27, -.2), (.27, .2), (.24, .45), (.001, .45)], 'straw', at=(k * .56, 0, .45))
def set_splash(a, q):       # something hits water (or mud: "col": "earth"): "t" when, "z" the height of the surface, "size"
    a.splash(q.get('t', 0), (0, 0, q.get('z', .55)), q.get('size', 1), q.get('col', 'foam'), q.get('n', 26))
def set_dust(a, q):         # a burst of dust ("t" when, "size"), or a rolling cloud behind an army ("t", "till", "w" wide)
    f0, f1 = a.frame(q.get('t', 0)), a.frame(q.get('till', q.get('t', 0))); n = q.get('n', 5 if 'till' not in q else 16)
    for k in range(n): u = k / max(1, n - 1); a.puff(f0 + (f1 - f0) * u, (a.r.uniform(-.5, .5) * q.get('w', .6), a.r.uniform(-.2, .2), .08), q.get('size', .3) * a.r.uniform(.8, 1.3), q.get('col', 'dust'), (a.r.uniform(-.8, .8), 0, .7), q.get('life', 18), 3)
def set_sparks(a, q):       # sparks fly up, as when a log drops on a fire
    a.sparks(q.get('t', 0), (0, 0, q.get('z', 1.4)), q.get('n', 18), q.get('power', 1))
def set_arrow(a, q):        # an arrow flies in and sticks: "from" [x, d, z] to "at" [x, d, z] (from this set's spot), arriving at "t"; "fire": 1 a fire arrow
    P0, P1 = Vector(q['from']), Vector(q.get('hit', [0, 0, .5])); fl = q.get('flight', .45) * 24; f1 = a.frame(q.get('t', .3)); f0 = f1 - fl; arc = q.get('arc', .5); T = a.T.copy()
    def make():
        if q.get('spear'): a.tube([(-2.2, 0, 0), (0, 0, 0)], .022, 'red'); a.tube([(0, 0, 0), (.10, 0, 0), (.36, 0, 0)], .04, 'steel', 6, .003); return
        a.tube([(-.80, 0, 0), (0, 0, 0)], .012, 'wood_light'); a.tube([(-.02, 0, 0), (.07, 0, 0)], .017, 'steel', r1=.002); [a.mesh([(-.80, 0, 0), (-.62, 0, 0), (-.66, .05 * s, .05 * c_), (-.82, .05 * s, .05 * c_)], [(0, 1, 2, 3)], 'white', line=False) for s, c_ in ((0, 1), (1, -.6), (-1, -.6))]
        if q.get('fire'): a.tube([(-.16, 0, 0), (-.04, 0, 0)], .035, 'wood_dark')
    ob = a.group(make)
    def M(f):
        u = max(0, min(1, (f - f0) / fl)); g = lambda u: P0.lerp(P1, u) + Vector((0, 0, arc * 4 * u * (1 - u))); d = (g(min(1, u + .02)) - g(min(1, u + .02) - .04)).normalized(); s_ = (f - f1) / 24; w = 0 if s_ < 0 else .16 * math.exp(-7 * s_) * math.sin(s_ * 70); return T @ Matrix.Translation(g(u)) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(w, 4, 'Y')
    def mv(f, t):
        for o in ob: o.matrix_basis = M(f); o.hide_render = f < f0
    a.anims.append(mv); mv(0, 0)
    if q.get('fire'): old = a.T; a.T = Matrix(); flame(a, (0, 0, 0), .34, [max(0, f0 / a.n), max(.001, f0 / a.n + .001)], lambda f: Matrix.Translation(M(f) @ Vector((-.10, 0, -.02)))); a.T = old
def set_ladder(a, q):       # a siege ladder against the wall; "push" t: it is shoved away and falls back
    H = q.get('h', 3.3); T = a.T.copy()
    def make():
        for s in (-.24, .24): a.tube([(s, 0, 0), (s, 0, H)], .035, 'bamboo')
        for k in range(9): a.tube([(-.30, 0, .25 + k * .35), (.30, 0, .25 + k * .35)], .024, 'wood')
    ob = a.group(make); f0 = a.frame(q.get('push', 9))
    def mv(f, t): s = max(0, (f - f0) / 24); an = min(math.pi / 2, -.30 + (.35 * s + 2.1 * s ** 2.4)); a.pose(ob, T @ Matrix.Rotation(an, 4, 'X'))
    a.anims.append(mv); mv(0, 0)
def set_roadside(a, q):     # grass, stones and marker posts on both sides of a road: they rush past a runner. "len" metres long, "near"/"far" how far from the road's middle
    L, r = q.get('len', 16), a.r
    for k in range(int(L * 5)):
        x = r.uniform(-L / 2, L / 2); y = -r.uniform(q.get('near', .75), 1.5) if k % 2 else r.uniform(q.get('far', .9), 2.6); h = r.uniform(.16, .42) * (.8 if y < 0 else 1.2)
        for j in range(4): l = r.uniform(-.14, .14); u = r.uniform(-.09, .09); a.mesh([(x + u - .018, y, 0), (x + u + .018, y, 0), (x + u + l * .5 + .012, y, h * .6), (x + u + l, y, h)], [(0, 1, 2, 3)], a.tint('leaf', .12))
        if k % 5 == 0: w = r.uniform(.10, .26); a.rock((x + .3, y, w * .3), (w, w * .8, w * .7), a.tint('stone', .1))
    for k in range(int(L / 2.6)): x = -L / 2 + k * 2.6 + r.uniform(-.3, .3); a.box((x, 1.15, .42), (.10, .10, .84), a.tint('wood_dark')); a.box((x, 1.15, .86), (.14, .14, .05), 'wood')
