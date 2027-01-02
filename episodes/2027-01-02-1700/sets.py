"""The mountain whale stall: counter, standing sign, clay stove and iron pot, the straw-wrapped load with four furry legs, a wild boar, a whale, a lord's palanquin, bowls, a straw hat."""
import math
TAU = math.tau
FUR, FUR2, HIDE, SEA = (.42, .28, .19), (.28, .18, .13), (.86, .55, .48), (.16, .27, .42)
GLYPH = {'yama': [[(.5, .96), (.5, .08)], [(.12, .62), (.12, .08), (.88, .08), (.88, .62)]], 'ku': [[(.68, .95), (.27, .50), (.70, .05)]],
         'ji': [[(.34, .95), (.33, .36), (.42, .12), (.58, .07), (.82, .27)], [(.60, .84), (.68, .70)], [(.78, .92), (.86, .78)]], 'ra': [[(.38, .98), (.60, .86)], [(.34, .74), (.29, .36), (.48, .52), (.68, .50), (.80, .34), (.70, .14), (.40, .03)]]}


def M(a, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    X = a.film.Matrix; return X.Translation((x, y, z)) @ X.Rotation(rz, 4, 'Z') @ X.Rotation(ry, 4, 'Y') @ X.Rotation(rx, 4, 'X') @ X.Scale(s, 4)
def ride(a, keys, soft=.08):
    """Keys [[t, v0, v1, ...], ...] -> f(frame): the same easing as the cast's paths, so that things and people move together."""
    import moves; R = moves.smooth(keys, int(a.n) + 2, 24, a.dur, soft); return lambda f: R[max(0, min(len(R) - 1, int(f)))]
def boing(s, k=7, w=22):      # 0 -> 1 with a spring (s = seconds since it began)
    return 0 if s <= 0 else 1 - math.exp(-k * s) * math.cos(w * s)
def flat(a, pts, y, col): a.mesh([(x, y, z) for x, z in pts], [tuple(range(len(pts)))], col, line=False)
def write(a, names, x, z, s, y, col='black', w=.085):
    for i, k in enumerate(names):
        for st in GLYPH[k]: a.tube([(x + (u - .5) * s, y, z - i * s * 1.10 + (v - 1) * s) for u, v in st], s * w, col, 6, line=False)
WHALE = [(-.50, .02), (-.47, .16), (-.36, .25), (-.16, .27), (.06, .22), (.24, .13), (.35, .14), (.40, .30), (.53, .34), (.50, .22), (.58, .12), (.47, .07), (.37, .03), (.22, -.04), (.0, -.12), (-.25, -.13), (-.42, -.08)]
def whale_mark(a, x, z, s, y, col=SEA):
    flat(a, [(x + u * s, z + v * s) for u, v in WHALE], y, col); flat(a, [(x + (-.34 + .025 * math.cos(TAU * k / 10)) * s, z + (.10 + .03 * math.sin(TAU * k / 10)) * s) for k in range(10)], y - .006, 'white')
    for d in (-1, 1): a.tube([(x - .25 * s, y, z + .29 * s), (x + (-.25 + d * .05) * s, y, z + .42 * s), (x + (-.25 + d * .15) * s, y, z + .40 * s)], .022 * s, col, 6, line=False)
def board(a, x, y, h):        # the big white standing sign: a mountain, a whale, and the words yama-kujira
    for s in (-1, 1): a.box((x + s * .36, y, h / 2 + .05), (.07, .09, h + .10), 'wood_dark')
    for z in (.16, h + .06): a.box((x, y, z), (.84, .11, .08), 'wood_dark')
    a.box((x, y, (h + .16) / 2 + .02), (.67, .05, h - .12), 'paper'); f = y - .034
    flat(a, [(x - .28, h - .52), (x - .05, h - .14), (x + .02, h - .21), (x + .08, h - .15), (x + .28, h - .52)], f, 'red'); flat(a, [(x - .113, h - .244), (x - .05, h - .14), (x + .02, h - .21), (x + .08, h - .15), (x + .136, h - .25), (x + .07, h - .23), (x + .02, h - .28), (x - .05, h - .22)], f - .004, 'white')
    whale_mark(a, x - .02, h - .56, .52, f - .008)
    write(a, ('yama', 'ku', 'ji', 'ra'), x, h - .72, .26, f - .006)
    a.box((x, y, h + .14), (.96, .20, .05), 'white', j=.01)          # snow on top
def set_stall(a, q):
    """Counter x -1.00 .. .45 (top .50), stove and pot at x .92, the sign behind it at x -.66, d .98. "fire": [[t, size 0..1], ...]; "steam": how thick (0 none); "toss": times a piece of meat flies into the pot; "bump": the counter jumps."""
    T = a.T; f0 = a.frame(q['bump']) if 'bump' in q else 1e9
    def make():
        a.box((-.275, 0, .47), (1.52, .62, .07), 'wood_light', j=.006)
        for k in range(6): a.box((-.85 + k * .23, -.25, .22), (.215, .04, .44), a.tint('wood'))
        a.box((-.275, -.215, .22), (1.42, .03, .43), 'wood_dark')          # no daylight between the boards
        for s in (-1.0, .45): a.box((s, .0, .22), (.07, .52, .44), 'wood_dark')
        a.box((-.275, -.285, .35), (1.48, .03, .06), 'wood_dark')
        a.box((-.68, .18, .525), (.60, .22, .045), 'white', j=.012)          # a little snow left on the counter
    ob = a.group(make)
    def mv(f, t): s = (f - f0) / 24; k = 0 if s < 0 else math.exp(-7 * s) * math.sin(s * 34); a.pose(ob, T @ M(a, 0, 0, abs(k) * .09, ry=k * .05))
    a.anims.append(mv); mv(0, 0)
    if q.get('sign', 1): board(a, q.get('sx', -.66), q.get('sd', .98), 2.32)
    X = .92; fire = q.get('fire', 1)
    a.lathe([(.001, .0), (.36, .0), (.38, .10), (.37, .36), (.30, .40), (.001, .40)], (.72, .50, .36), at=(X, 0, 0)); n = 12
    flat(a, [(X + .17 * math.cos(math.pi * k / n), .04 + .25 * math.sin(math.pi * k / n)) for k in range(n + 1)], -.385, 'hole')
    for k in range(3): a.tube([(X - .14 + k * .13, -.66, .04), (X - .05 + k * .05, -.34, .08)], .032, 'wood_dark')
    a.lathe([(.001, .40), (.26, .41), (.40, .52), (.43, .70), (.45, .74), (.41, .75), (.38, .69), (.001, .69)], 'iron', at=(X, 0, 0))
    a.mesh([(X + .385 * math.cos(TAU * k / 20), .385 * math.sin(TAU * k / 20), .705) for k in range(20)], [tuple(range(20))], (.66, .40, .22), line=False)
    for k in range(13 if q.get('food', 1) else 0): an = k * 2.4; r = .07 + .022 * k; a.box((X + r * math.cos(an), r * math.sin(an), .72), (.10, .07, .05), ('white', HIDE, (.55, .72, .38))[k % 3], rot=(0, .2, an))
    for s in (-1, 1): a.tube([(X + s * .44, 0, .68), (X + s * .53, 0, .74), (X + s * .44, 0, .80)], .022, 'iron')
    import sets as S; K = fire if isinstance(fire, list) else [[0, fire]]
    old = a.anims; a.anims = []; S.flame(a, (X, -.43, .03), .42); S.flame(a, (X - .34, -.10, .02), .26); S.flame(a, (X + .34, -.10, .02), .26); fl = a.anims; a.anims = old
    obs = [o for o in a.coll.objects if 'flame' in o.name and not o.get('mine')]
    for o in obs: o['mine'] = 1
    def burn(f, t):
        g = S.key(K, t)
        for fn in fl: fn(f, t)
        for o in obs:
            o.hide_render = g < .03; L = o.matrix_basis.translation.copy(); B = T @ a.V((X, -.2, .02)); R = o.matrix_basis.to_3x3(); R = R @ a.film.Matrix.Scale(max(.03, g), 3); N = R.to_4x4(); N.translation = B + (L - B) * (.45 + .55 * g); o.matrix_basis = N
    a.anims.append(burn); burn(0, 0)
    st = q.get('steam', 1)
    if st:
        k = -18
        while k < a.n: a.puff(k, (X + a.r.uniform(-.14, .14), .66, .80), .17 * st * a.r.uniform(.8, 1.2), (.97, .97, .99), (a.r.uniform(-.1, .25) + q.get('wind', 0), 0, 1.25), 30, 2); k += 8 / st
    for t in q.get('toss', []): toss(a, q, t, X)
def toss(a, q, t, X):
    def make(): a.rock((0, 0, 0), (.22, .16, .13), (.78, .26, .22)); a.box((0, 0, .055), (.19, .13, .035), 'white', j=.01)
    ob = a.group(make); f1 = a.frame(t); f0 = f1 - 11; T = a.T; P = a.V(q.get('from', (.84, .20, .95)))
    def mv(f, _):
        u = (f - f0) / 11
        for o in ob: o.hide_render = not 0 <= u < 1
        if 0 <= u < 1: p = P.lerp(a.V((X, 0, .74)), u); a.pose(ob, T @ M(a, p.x, p.y, p.z + 1.3 * u * (1 - u), rx=u * 7, ry=u * 9))
    a.anims.append(mv); mv(0, 0); a.splash(t, (X, 0, .74), .17, 'earth', 16)


def leg(a, L=.42, k=1.0, up=1):
    """One boar's leg from the origin, L long, straight up (up=1) or down (-1): thick thigh, thin shank, tufts, a cloven black hoof."""
    a.tube([(0, 0, -.06 * up), (.02, 0, up * L * .30), (.055, 0, up * L * .52)], .100 * k, FUR, 12, r1=.056 * k); a.tube([(.055, 0, up * L * .46), (.035, 0, up * L * .74), (.0, 0, up * L)], .050 * k, FUR, 10, r1=.038 * k)
    for j in range(7): an = TAU * j / 7; r = .072 * k; x, y = .05 + r * math.cos(an), r * math.sin(an); a.mesh([(x - .03 * math.sin(an), y + .03 * math.cos(an), up * L * .44), (x + .03 * math.sin(an), y - .03 * math.cos(an), up * L * .44), (x * 1.15, y * 1.25, up * L * .60)], [(0, 1, 2)], FUR2)
    for s in (-1, 1): a.tube([(.0, s * .022, up * L * .97), (.012, s * .026, up * (L + .05)), (.045, s * .018, up * (L + .11))], .036 * k, (.13, .11, .13), 8, r1=.018 * k)
def set_load(a, q):
    """The "whale": a big bundle in straw mats tied with rope. "keys": [[t, x, d, z], ...] where it is (z = its underside). "legs": t, four furry legs pop out of it; "push": t, one of them is pushed back and springs out again."""
    at = ride(a, q.get('keys', [[0, 0, 0, 0]]), q.get('soft', .05)); T = a.T; n = 18; k_ = q.get('size', .78); f0 = a.frame(q['legs']) if 'legs' in q else 1e9; fb = a.frame(q['land']) if 'land' in q else 1e9
    def body():
        pr = [(.001, -.62), (.10, -.61), (.17, -.55), (.25, -.44), (.29, -.20), (.30, .0), (.29, .22), (.25, .44), (.17, .55), (.10, .61), (.001, .62)]
        vs = [(z, r * math.cos(TAU * k / n), .30 + r * 1.0 * math.sin(TAU * k / n)) for r, z in pr for k in range(n)]
        a.mesh(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pr) - 1) for k in range(n)], 'straw', True)
        for s in (-.40, -.14, .14, .40): rr = .305 if abs(s) < .3 else .272; a.tube([(s + .012 * math.sin(k * 2), rr * math.cos(TAU * k / 20), .30 + rr * math.sin(TAU * k / 20)) for k in range(21)], .019, 'rope')
        for k in range(26):          # the weave of the mats, and straw ends
            an = math.pi * (k % 13 + .5) / 13 + math.pi; x = -.34 + (k % 7) * .11; a.tube([(x, .302 * math.cos(an), .30 + .302 * math.sin(-an)), (x + .09, .302 * math.cos(an), .30 + .302 * math.sin(-an))], .006, (.62, .48, .27), 4, line=False)
        for s in (-1, 1):
            for k in range(7): an = TAU * k / 7; a.tube([(s * .58, .07 * math.cos(an), .30 + .07 * math.sin(an)), (s * .72, .15 * math.cos(an), .30 + .15 * math.sin(an))], .017, 'straw', 5, r1=.006)
    b = a.group(body); ft = a.frame(q['tear']) if 'tear' in q else 1e9
    def patch():
        a.rock((0, 0, 0), (.44, .10, .30), FUR)
        for k in range(20): an = TAU * k / 20; r = a.r.uniform(.9, 1.15); a.mesh([(.17 * math.cos(an) + .03 * math.sin(an), -.055, .11 * math.sin(an) - .03 * math.cos(an)), (.17 * math.cos(an) - .03 * math.sin(an), -.055, .11 * math.sin(an) + .03 * math.cos(an)), (.27 * r * math.cos(an), -.075, .185 * r * math.sin(an))], [(0, 1, 2)], 'straw')
        for k in range(12): x, z = a.r.uniform(-.13, .11), a.r.uniform(-.08, .07); a.mesh([(x, -.062, z + .02), (x, -.062, z - .02), (x + .07, -.085, z - .035)], [(0, 1, 2)], FUR2)
    W = a.group(patch); L = []
    for i, (x, y, tilt) in enumerate(((-.36, -.12, -.35), (-.22, .12, -.12), (.20, -.12, .14), (.36, .12, .36))): L.append((a.group(lambda: leg(a, .46, 1.05)), x, y, tilt, i * 2.5))
    def mv(f, t):
        x, y, z = at(f); s = (f - fb) / 24; w = 0 if s < 0 else math.exp(-8 * s) * math.sin(s * 30); B = T @ M(a, x, y, z, rz=q.get('turn', 0), s=k_); sq = B @ a.film.Matrix.Diagonal((1 + .10 * w, 1, 1 - .22 * w, 1)); a.pose(b, sq)
        g = boing((f - ft) / 24, 9, 26)
        for o in W: o.hide_render = f <= ft
        if f > ft: a.pose(W, B @ M(a, .02, -.27, .30, rx=-.12, s=max(.05, g)))
        for ob, lx, ly, tilt, lag in L:
            s = (f - f0 - lag) / 24; g = boing(s)
            for o in ob: o.hide_render = s <= 0
            if s > 0: a.pose(ob, B @ M(a, lx, ly, .44, ry=tilt + .5 * math.exp(-3 * s) * math.sin(s * 19)) @ a.film.Matrix.Diagonal((1, 1, max(.05, g), 1)))
    a.anims.append(mv); mv(0, 0)


def set_boar(a, q):
    """A live wild boar, 0.8 high, looking right ("left": 1 the other way). "keys": [[t, x, d], ...] it trots; "sign": t, a board with a whale drops round its neck; "hop": [t, ...] it hops with fright; "size" of it."""
    z_ = q.get('size', .78); K = [[k[0], k[1] / z_, k[2] / z_] for k in q.get('keys', [[0, 0, 0], [1, 0, 0]])]; at = ride(a, K, .08); a.T = T = a.T @ a.film.Matrix.Scale(z_, 4); fs = a.frame(q['sign']) if 'sign' in q else 1e9; hops = [a.frame(t) for t in q.get('hop', [])]; n = 16
    def body():
        pr = [(-.56, .05, .60), (-.52, .17, .60), (-.40, .255, .60), (-.18, .285, .61), (.04, .30, .64), (.24, .30, .66), (.38, .24, .65), (.47, .17, .62)]
        vs = [(x, r * .82 * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for x, r, z in pr for k in range(n)]; a.mesh(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(len(pr) - 1) for k in range(n)] + [tuple(range(n))], FUR, True)
        for k in range(15): x = -.44 + k * .055; z = .60 + .30 + .045 * math.sin(k / 14 * math.pi); a.mesh([(x - .045, 0, z - .07), (x + .045, 0, z - .07), (x - .075, 0, z + .10)], [(0, 1, 2)], FUR2)          # the bristles along its back
        a.tube([(-.55, 0, .68), (-.66, 0, .66), (-.70, 0, .54), (-.68, 0, .44)], .020, FUR2); a.rock((-.68, 0, .41), (.07, .06, .10), FUR2)
    def head():
        pr = [(-.30, .15, -.01), (-.14, .232, -.005), (.0, .236, .0), (.14, .195, -.02), (.25, .135, -.05), (.37, .100, -.07), (.43, .098, -.07)]
        vs = [(x, r * .92 * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for x, r, z in pr for k in range(n)]; a.mesh(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(len(pr) - 1) for k in range(n)], FUR, True)
        a.mesh([(.436, .102 * math.cos(TAU * k / n), -.07 + .104 * math.sin(TAU * k / n)) for k in range(n)], [tuple(range(n))], HIDE)
        a.lathe([(.001, -.012), (.100, -.012), (.100, .012), (.001, .012)], HIDE, at=(0, 0, 0)).matrix_world = M(a, .435, 0, -.07, ry=math.pi / 2)
        for s in (-1, 1):
            a.rock((.452, s * .036, -.06), (.014, .030, .044), 'black'); a.tube([(.28, s * .115, -.10), (.34, s * .165, -.06), (.35, s * .165, .03)], .022, 'white', 7, r1=.005)
            a.rock((.165, s * .185, .065), (.085, .045, .100), 'white'); a.rock((.180, s * .205, .060), (.042, .020, .055), 'black'); a.tube([(.10, s * .19, .145), (.23, s * .165, .125)], .016, FUR2, 6)
            a.mesh([(-.06, s * .10, .17), (.06, s * .15, .15), (-.05, s * .22, .33)], [(0, 1, 2)], FUR2); a.mesh([(-.05, s * .095, .16), (.05, s * .145, .145), (-.05, s * .212, .315)], [(2, 1, 0)], HIDE)
    B = a.group(body); H = a.group(head); legs = [(a.group(lambda: leg(a, .33, 1.0, -1)), x, y, p) for x, y, p in ((-.36, -.13, 0), (-.36, .13, 3.1), (.26, -.13, 3.1), (.26, .13, 0))]
    def plate():
        a.box((0, 0, 0), (.74, .035, .46), 'paper'); [a.box((0, -.004, s * .235), (.80, .05, .05), 'wood_dark') for s in (-1, 1)]; [a.box((s * .385, -.004, 0), (.05, .05, .50), 'wood_dark') for s in (-1, 1)]; whale_mark(a, -.02, -.06, .58, -.030)
        for s in (-1, 1): a.tube([(s * .30, 0, .23), (s * .14, .10, .42), (0, .18, .50)], .016, 'rope')
    P = a.group(plate) if 'sign' in q else []; mir = a.film.Matrix.Scale(-1, 4, (1, 0, 0)) if q.get('left') else a.film.Matrix()
    def mv(f, t):
        x, y = at(f)[:2]; x0, y0 = at(f - 2)[:2]; sp = math.hypot(x - x0, y - y0) * 12; go = min(1, sp / .6); ph = f * .95
        h = sum(max(0, 2.1 * s - 4.9 * s * s) for s in ((f - f_) / 24 for f_ in hops) if s > 0); bob = go * abs(math.sin(ph)) * .05 + h; br = .010 * math.sin(f * .2); R = T @ M(a, x, y, bob) @ mir
        sh = 0 if f < fs else .10 * math.exp(-5 * (f - fs) / 24); a.pose(B, R @ M(a, 0, 0, br - sh, ry=-.03 * go * math.sin(ph))); a.pose(H, R @ M(a, .50, 0, .66 + br - sh + .02 * math.sin(f * .31) * (1 - go), ry=.16 + .07 * math.sin(f * .17) + go * .06 * math.sin(ph * 2) + sh * 2, rz=q.get('look', -.30)))
        for ob, lx, ly, p in legs: a.pose(ob, R @ M(a, lx, ly, .44, ry=go * .65 * math.sin(ph + p) + min(1, h * 6) * (.5 if lx > 0 else -.5)))
        for o in P: o.hide_render = f < fs - 7
        if P: u = min(1, max(0, (f - fs + 7) / 7)); s = max(0, (f - fs) / 24); a.pose(P, R @ M(a, .04, -.345 - .5 * (1 - u), .56 + 1.1 * (1 - u) * (1 - u), ry=(.35 * math.exp(-3 * s) * math.sin(s * 15) if f >= fs else .5 * (1 - u))) @ mir)
    a.anims.append(mv); mv(0, 0)
    for t in q.get('puffs', []): a.puff(a.frame(t), (at(a.frame(t))[0], at(a.frame(t))[1] - .2, .05), .26, (.96, .97, 1.0), (0, 0, .5), 15, 3)


def set_whale(a, q):
    """A right whale leaps out of the sea at "t" (its middle in the air), "level" the height of the water, "s" its length / 5."""
    T = a.T; f1 = a.frame(q.get('t', .5)); lv = q.get('level', 0); s_ = q.get('s', 1); n = 20
    def make():
        pr = [(2.5, .10, .0), (2.40, .45, .0), (2.0, .78, -.02), (1.3, .96, -.03), (.5, .98, -.02), (-.5, .80, .02), (-1.3, .52, .08), (-1.95, .25, .14), (-2.35, .13, .18)]
        vs = [(x, r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for x, r, z in pr for k in range(n)]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pr) - 1) for k in range(n)] + [tuple(range(n))[::-1]]
        o = a.mesh(vs, F, SEA, True); o.data.materials.append(a.mat((.90, .92, .93)))
        for p in o.data.polygons:
            c = sum((a.V(vs[i]) for i in p.vertices), a.V((0, 0, 0))) / len(p.vertices)
            if c.z < -.32 and c.x > -1.2: p.material_index = 1
        for k in range(5): y = -.34 + k * .17; a.tube([(2.25, y * .7, -.52), (1.5, y * 1.25, -.90), (.4, y * 1.3, -.93)], .016, (.55, .62, .70), 5, line=False)
        for s in (-1, 1):
            a.mesh([(-2.25, 0, .20), (-2.55, s * .35, .24), (-3.05, s * 1.05, .22), (-2.75, s * .55, .20), (-2.72, 0, .18)], [(0, 1, 2, 3, 4)], SEA); a.mesh([(1.15, s * .86, -.30), (.75, s * 1.0, -.38), (.35, s * 1.85, -.75), (.72, s * 1.75, -.62)], [(0, 1, 2, 3)], SEA)
            a.rock((1.95, s * .78, -.08), (.16, .10, .18), 'white'); a.rock((1.97, s * .83, -.08), (.09, .05, .10), 'black'); a.tube([(2.44, s * .30, -.10), (2.1, s * .72, -.34), (1.6, s * .93, -.30)], .022, (.08, .14, .24), 5, line=False)
    ob = a.group(make); vz = q.get('vz', 7.2); up = vz * vz / 19.6
    def mv(f, t):
        s = (f - f1) / 24 * q.get('slow', .8); z = lv - .5 * s_ + up * .66 - 4.9 * s * s; x = s * 2.6; an = math.atan2(vz * -s * 1.5, 3.2); a.pose(ob, T @ M(a, x, 0, z, rx=.5 * s, ry=-an - .15, rz=q.get('yaw3', -.45), s=s_))
        for o in ob: o.hide_render = z < lv - 3.4 * s_
    a.anims.append(mv); mv(0, 0); d = math.sqrt((up * .66 + .6) / 4.9) / q.get('slow', .8) * 24; N = max(1, a.n)
    for k, x in ((f1 - d, -1.7), (f1 - d + 3, -1.2), (f1 + d, 1.7), (f1 + d + 2, 2.2)): a.splash(max(0, k) / N, (x, 0, lv), 3.6 * s_, 'foam', 34)
def set_sea(a, q):            # open water with moving glints: "level", its near edge at the set's own d
    lv = q.get('level', .02); W = 90; r = a.r; a.mesh([(-W, 0, lv), (W, 0, lv), (W, 120, lv), (-W, 120, lv)], [(0, 1, 2, 3)], (.24, .47, .62), name='water_set')
    a.mesh([(-W, -.5, lv + .004)] + [(-W + k * 1.5, -.12 * math.sin(k * 1.7) - .1, lv + .004) for k in range(int(W * 2 / 1.5) + 1)] + [(W, .35, lv + .004), (-W, .35, lv + .004)], [tuple(range(int(W * 2 / 1.5) + 4))], 'foam', line=False)
    for k in range(70):
        x, y = r.uniform(-14, 14), r.uniform(.8, 26); w = r.uniform(.3, 1.1) * (1 + y * .04); o = a.mesh([(-w / 2, 0, 0), (0, -.03 - y * .002, 0), (w / 2, 0, 0), (0, .03 + y * .002, 0)], [(0, 1, 2, 3)], 'foam', line=False); b = a.T.copy()
        def mv(f, t, o=o, b=b, x=x, y=y, k=k): o.matrix_basis = b @ M(a, (x + f * .015 + 14) % 28 - 14, y, lv + .012)
        a.anims.append(mv); mv(0, 0)


def set_kago(a, q):
    """A lord's lacquered palanquin. "keys": [[t, x, d, z], ...]: z = 0 when it hangs from the bearers' shoulders (pole at 1.0), + how far it is lifted. Its near side is an open window: put the lord inside (h 1.15, up = z + .12)."""
    at = ride(a, q['keys'], .10); T = a.T
    def make():
        L = (.17, .13, .17); a.box((0, 0, .11), (1.10, .80, .06), L); a.box((0, .38, .50), (1.06, .04, .76), (.62, .22, .20)); a.box((0, -.385, .24), (1.06, .04, .26), L)
        for s in (-1, 1): a.box((s * .53, 0, .50), (.05, .78, .76), L); a.box((s * .495, -.385, .62), (.08, .05, .54), L); a.box((s * .46, -.41, .24), (.05, .03, .24), 'gold')
        for z in (.365, .12): a.box((0, -.41, z), (1.06, .03, .035), 'gold')
        n = 20; a.mesh([(.085 * math.cos(TAU * k / n), -.413, .243 + .085 * math.sin(TAU * k / n)) for k in range(n)], [tuple(range(n))], 'gold')
        a.mesh([(-.68, -.54, .88), (.68, -.54, .88), (.68, .54, .88), (-.68, .54, .88), (-.52, 0, 1.12), (.52, 0, 1.12)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], L); a.tube([(-.68, -.54, .88), (.68, -.54, .88)], .024, 'gold')
        a.box((0, 0, 1.0), (3.5, .10, .11), 'black'); [a.box((s * 1.75, 0, 1.0), (.05, .12, .13), 'gold') for s in (-1, 1)]
    ob = a.group(make)
    def mv(f, t): x, y, z = at(f); x0 = at(f - 2)[0]; g = min(1, abs(x - x0) * 12); a.pose(ob, T @ M(a, x, y, z + .02 * g * math.sin(f * .9), ry=.018 * g * math.sin(f * .45)))
    a.anims.append(mv); mv(0, 0)


def bowl(a): a.lathe([(.001, -.02), (.055, -.02), (.055, .0), (.115, .05), (.145, .13), (.130, .13), (.10, .06), (.001, .05)], 'red')
def held_bowl(a): a.T = M(a, .05, 0, .02); bowl(a); a.mesh([(.128 * math.cos(TAU * k / 16), .128 * math.sin(TAU * k / 16), .112) for k in range(16)], [tuple(range(16))], (.72, .46, .26), line=False); [a.box((.07 * math.cos(k * 2.1), .07 * math.sin(k * 2.1), .13), (.07, .05, .05), ('white', HIDE, (.55, .72, .38))[k], rot=(0, 0, k)) for k in range(3)]; a.T = M(a)
def held_empty(a): a.T = M(a, .05, 0, .02); bowl(a); a.T = M(a)
def held_ladle(a): a.tube([(0, 0, .30), (0, 0, -.12), (.03, 0, -.34)], .017, 'bamboo'); a.lathe([(.001, -.42), (.07, -.41), (.095, -.35), (.095, -.31), (.085, -.31), (.07, -.38), (.001, -.39)], 'wood_light', at=(.09, 0, 0))
def held_fan(a): a.tube([(0, 0, -.10), (0, 0, .10)], .014, 'bamboo'); n = 14; a.mesh([(.17 * math.cos(TAU * k / n), 0, .24 + .15 * math.sin(TAU * k / n)) for k in range(n)], [tuple(range(n))], 'paper'); [a.tube([(0, -.006, .10), (u, -.006, .36)], .004, 'red', 4, line=False) for u in (-.09, -.03, .03, .09)]
def held_purse(a): a.lathe([(.001, -.24), (.09, -.22), (.13, -.13), (.10, -.03), (.035, .0), (.07, .05), (.05, .055), (.001, .02)], (.90, .70, .30)); a.tube([(-.04, 0, 0), (-.09, 0, -.10)], .008, 'red')
def fishy(a):
    P = [(-.30, .0), (-.24, .07), (-.10, .105), (.06, .09), (.19, .035), (.31, .11), (.285, 0), (.31, -.11), (.19, -.035), (.06, -.085), (-.10, -.095), (-.24, -.06)]; n = len(P); R = (.88, .32, .26)
    a.mesh([(x, -.035, z) for x, z in P] + [(x, .035, z) for x, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], R); flat(a, [(x * .9, z - .035) for x, z in ((-.28, .0), (-.1, .0), (.12, .01), (.06, -.045), (-.10, -.055), (-.23, -.02))], -.040, (.98, .86, .78))
    a.rock((-.21, -.038, .025), (.045, .012, .045), 'white'); a.rock((-.212, -.045, .025), (.022, .010, .022), 'black'); a.mesh([(-.10, 0, .10), (.05, 0, .085), (.0, 0, .17)], [(0, 1, 2)], R)
def held_fish(a): a.T = M(a, .10, 0, .02, ry=-.25); fishy(a); a.T = M(a)
def set_fish(a, q):           # a sea bream thrown: "t", "from" [x, y, z], "v"
    ob = a.group(lambda: fishy(a)); f0 = a.frame(q['t']); f1 = f0 + 24 * q.get('air', .5); T = a.T; P, Q = a.V(q['from']), a.V(q['to'])
    def mv(f, t):
        u = (f - f0) / (f1 - f0)
        for o in ob: o.hide_render = not 0 <= u < 1
        p = P.lerp(Q, max(0, min(1, u))); a.pose(ob, T @ M(a, p.x, p.y, p.z + q.get('arc', .5) * 4 * u * (1 - u), ry=TAU * u))
    a.anims.append(mv); mv(0, 0)
def set_hat(a, q):            # his straw hat sits on his head ("from"), flies off at "t" and comes down in the snow
    def make(): a.lathe([(.40, -.02), (.20, .11), (.02, .25), (.001, .255), (.02, .225), (.19, .09), (.39, -.035)], (.86, .71, .42)); a.lathe([(.395, -.032), (.41, -.02), (.395, -.008)], (.62, .48, .27))
    a.throw(a.group(make), q['t'], q.get('from', (0, 0, 1.38)), q.get('v', (-.9, -.9, 3.4)), (.3, 1.1, .2), lie=(0, .0, .4), r=.05, bounce=.35)
def set_smell(a, q):          # the smell of the stew drifts along: little clouds from "x0" to "x1" (from this set's spot), reaching the end at "till"
    x0, x1 = q.get('x0', 0), q['x1']; f0, f1 = a.frame(q.get('t', 0)), a.frame(q.get('till', 1)); n = q.get('n', 26)
    for k in range(n): u = k / (n - 1); a.puff(f0 + (f1 - f0) * u, (x0 + (x1 - x0) * u, .1 * math.sin(k * 1.3), 1.05 + .16 * math.sin(k * .9)), .17 * a.r.uniform(.8, 1.25), (1.0, .93, .80), (1.6, 0, .35), 34, 2)
def set_pile(a, q):           # empty bowls land on a pile, one at each of "times"; "z": the table
    T = a.T
    for i, t in enumerate(q['times']):
        ob = a.group(lambda: bowl(a)); f1 = a.frame(t); z = q.get('z', .51) + .02 + i * .085; j = a.r.uniform(-.02, .02)
        def mv(f, t, ob=ob, f1=f1, z=z, j=j, i=i):
            u = (f - f1 + 6) / 6; s = (f - f1) / 24; w = 0 if s < 0 else math.exp(-4 * s) * math.sin(s * 24)
            for o in ob: o.hide_render = u < 0
            u = min(1, max(0, u)); a.pose(ob, T @ M(a, j + (1 - u) * q.get('side', .5) + w * .01 * i, 0, z + (1 - u) * .10, ry=(1 - u) * .8 + w * .10))
        a.anims.append(mv); mv(0, 0)
def set_poof(a, q):           # a burst of snow dust at height z
    for k in range(q.get('n', 7)): u = k / max(1, q.get('n', 7) - 1) - .5; a.puff(a.frame(q['t']) + abs(u) * 3, (u * q.get('w', 1.2), -.1, q.get('z', .5)), q.get('size', .2) * a.r.uniform(.8, 1.2), (.97, .97, 1.0), (u * 2.5, -.2, .55), 15, 3)
def set_coin(a, q):           # one last copper coin falls out of the purse, bounces and rolls away
    def make(): n = 18; a.lathe([(.022, -.008), (.062, -.008), (.062, .008), (.022, .008)], (.80, .55, .25))
    ob = a.group(make); f0 = a.frame(q['t']); a.throw(ob, q['t'], q['from'], q.get('v', (.5, -.5, .6)), (1.5, .4, 0), lie=(0, 0, 0), r=.02, floor=q.get('floor', 0), bounce=.5, stop=1.5)
    def seen(f, t):
        for o in ob: o.hide_render = f < f0
    a.anims.append(seen); seen(0, 0)
def set_snowfall(a, q):       # a lump of snow slides down onto somebody's head at "t"
    f1 = a.frame(q['t']); T = a.T; z = q.get('z', 1.52); f0 = f1 - 8; fe = a.frame(q.get('till', 2))
    def make(): a.rock((0, 0, .06), (.46, .34, .22), 'white'); a.rock((.08, 0, .15), (.26, .24, .16), 'white')
    ob = a.group(make)
    def mv(f, t):
        u = min(1, max(0, (f - f0) / 8))
        for o in ob: o.hide_render = f < f0 or f > fe
        s = max(0, (f - f1) / 24); w = math.exp(-7 * s) * math.sin(26 * s) * .3 if f > f1 else 0; a.pose(ob, T @ M(a, 0, 0, z + 1.6 * (1 - u * u)) @ a.film.Matrix.Diagonal((1 + w, 1, 1 - w, 1)))
    a.anims.append(mv); mv(0, 0); [a.puff(f1 + i, (.2 * i - .2, -.1, z + .05), .22, (.98, .98, 1.0), (.5 * i - .5, 0, .5), 16, 3) for i in range(3)]
