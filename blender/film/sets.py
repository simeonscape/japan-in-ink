"""Real 3D scenery and hand-held things for one shot (film.py builds them after the cast stands, and removes them with the shot).

In an episode, a shot lists them:  "sets": [{"set": "fort", "x": 0, "d": 2.5, "rot": 0, ...options}]   and a cast member holds one: "hold": "spear".
A story's own objects go into <episode>/sets.py as functions  def set_NAME(a, q): ...  (scenery; q = the entry with its options)
or  def held_NAME(a): ...  (origin where the hand grips, z up, x to the front). `a` is the Api below. Local axes of scenery: x right, y away from
the camera, z up, metres, origin on the ground. See docs/film_reference.md.
"""
import bpy, math, random, importlib.util, os
from mathutils import Vector, Matrix
C = dict(wood=(.56, .42, .28), wood_dark=(.33, .24, .18), wood_light=(.76, .62, .43), stone=(.62, .62, .60), stone_dark=(.42, .42, .43), earth=(.55, .43, .31), grass=(.50, .60, .33), straw=(.80, .66, .40), rope=(.78, .64, .40), iron=(.20, .20, .24), steel=(.80, .83, .87),
         black=(.12, .10, .12), white=(.96, .94, .88), red=(.75, .18, .15), blue=(.20, .36, .58), gold=(.88, .68, .26), water=(.17, .33, .43), foam=(.72, .84, .86), plaster=(.95, .92, .84), tile=(.28, .33, .43), bamboo=(.72, .68, .40), paper=(.97, .92, .78), hole=(.05, .05, .07), leaf=(.36, .50, .28))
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


def grip(q, hand, cam, front):
    """A held thing goes to the drawn fist: x towards the person's front, tilted forward by "tilt" degrees."""
    o = q['hold']; to = Vector((cam.x - hand.x, cam.y - hand.y, 0)).normalized(); x = Vector((front.x, front.y, 0)).normalized(); up = Vector((0, 0, 1)); tl = math.radians(q['c'].get('tilt', 0))
    z = up * math.cos(tl) + x * math.sin(tl); x2 = x * math.cos(tl) - up * math.sin(tl); y = z.cross(x2)
    o.matrix_world = Matrix.LocRotScale(hand + to * 0.05, Matrix((x2, y, z)).transposed(), Vector((1, 1, 1)))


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
def flame(a, at, h):
    """A small flame that flickers (torch, camp fire, brazier): red outside, gold inside."""
    for ox, k in ((0, 1.0), (-.20, .58), (.21, .66)):        # one tall tongue, two short ones; each paler tongue stands in front of the darker one
        for rad, hh, col, dy in ((.24, 1.0, (.90, .30, .10), 0), (.165, .72, (1.0, .60, .16), -.13), (.09, .45, (1.0, .92, .60), -.23)):
            n = 14; o = a.lathe([(.001, 0), (rad * .55, .04), (rad * .86, .12), (rad, .24), (rad * .92, .38), (rad * .70, .54), (rad * .44, .70), (rad * .20, .86), (.001, 1.0)], a.mat(col, 'fl%d' % int(rad * 1000), True), n=n, name='noline_flame'); ph = a.r.random() * 6; o['b'] = 1
            base = a.T @ Matrix.Translation((at[0] + ox * h, at[1] + (dy * k + (.05 if ox else 0)) * h, at[2])); hk = h * k
            def fl(f, t, o=o, base=base, ph=ph, hh=hh, hk=hk, ox=ox): o.matrix_basis = base @ Matrix.Rotation(ox * .9 + .14 * math.sin(f * .7 + ph), 4, 'Y') @ Matrix.Diagonal((hk * (1 + .10 * math.sin(f * 1.1 + ph)), hk, hk * hh * (1 + .18 * math.sin(f * .9 + ph * 2)), 1))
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
        if k % 9 == 4: a.box((x, y, (z1 + 2.12) / 2), (.232, .06, 2.12 - z1), a.tint('wood')); a.box((x, y, (2.46 + top) / 2), (.232, .06, top - 2.46), a.tint('wood'))
        else: a.box((x, y, (z1 + top) / 2), (.232, .06, top - z1), a.tint('wood'))
    for z in (1.95, 2.60): a.box((0, y - .06, z), (W, .07, .11), 'wood_dark')
    for k in range(int(W / 2.2) + 1): a.box((-W / 2 + k * 2.2, y - .08, (z1 + 2.95) / 2), (.17, .17, 2.95 - z1), 'wood_dark')
    if g:       # the drain: a stone-lined mouth, a trickle, the grille pushed aside
        for s in (-1, 1): a.box((s * .56, .12, .45), (.20, .85, .92), a.tint('stone'), j=.02)
        a.box((0, .12, 1.0), (1.36, .85, .24), a.tint('stone'), j=.02); a.mesh([(-.5, .60, 0), (.5, .60, 0), (.5, .60, .92), (-.5, .60, .92)], [(0, 1, 2, 3)], 'hole')
        a.mesh([(-.20, .6, .012), (.22, .6, .012), (.34, -.5, .012), (.75, -1.7, .012), (.2, -1.8, .012), (-.26, -.5, .012)], [(0, 1, 2, 3, 4, 5)], 'water', name='noline_trickle')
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
        (xa, ya), (xb, yb) = q['swim']; b = a.T.copy()
        for k in range(4):
            n = 26; o = a.mesh([(math.cos(math.tau * i / n) * rr, math.sin(math.tau * i / n) * rr * .8, 0) for rr in (1, .93) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'foam', line=False)
            def ring(f, t, o=o, k=k): u = (f / 26 + k / 4) % 1; w = .30 + .75 * u; o.matrix_basis = b @ Matrix.Translation((xa + (xb - xa) * t - .25 * u, ya + (yb - ya) * t, lv + .012)) @ Matrix.Diagonal((w, w, 1, 1)); o.hide_render = u > .93
            a.anims.append(ring); ring(0, 0)
    for rx in q.get('ropes', []): clapper_rope(a, rx, lv)
def clapper_rope(a, rx, lv):
    y0, y1 = -3.2, 5.6; top = lv + 1.0; sag = lambda y: top - .30 * (1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2)
    for y in (y0, y1): a.tube([(rx, y, lv - .3), (rx, y, top + .35)], .06, 'wood_dark')
    a.tube([(rx, y0 + (y1 - y0) * k / 24, sag(y0 + (y1 - y0) * k / 24)) for k in range(25)], .022, 'rope')
    for k in range(1, 12):      # naruko: a board with two sticks that knock on it
        y = y0 + (y1 - y0) * k / 12; z = sag(y); n = set(a.coll.objects); T = a.T; a.T = Matrix()
        a.tube([(0, 0, 0), (0, 0, -.10)], .006, 'rope'); a.box((0, 0, -.21), (.035, .22, .22), a.tint('wood_light')); [a.tube([(-.035, s * .055, -.11), (-.04, s * .055, -.33)], .016, 'bamboo') for s in (-1, 1)]; a.T = T; ob = [o for o in a.coll.objects if o not in n]; ph = a.r.random() * 6
        def sw(f, t, ob=ob, y=y, z=z, ph=ph):
            M = T @ Matrix.Translation((rx, y, z)) @ Matrix.Rotation(.10 * math.sin(f * .16 + ph), 4, 'X') @ Matrix.Rotation(.10 * math.sin(f * .13 + ph), 4, 'Y')
            for o in ob: o.matrix_basis = M
        a.anims.append(sw); sw(0, 0)
    for k in range(1, 30): y = y0 + (y1 - y0) * k / 30; a.tube([(rx, y, sag(y)), (rx, y + .15, lv - .02)], .005, 'rope', 4, line=False); a.tube([(rx, y, sag(y)), (rx, y - .15, lv - .02)], .005, 'rope', 4, line=False)
def set_wood(a, q):         # a stack of straw bales and a chest: something to stand between
    for k in range(3): a.lathe([(.001, -.45), (.24, -.45), (.27, -.2), (.27, .2), (.24, .45), (.001, .45)], 'straw', at=(k * .56, 0, .45))
