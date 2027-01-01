"""This story's own things: an empty rice bowl, straw rice sacks burnt black, and the ropes the guards lead him on."""
import math
def held_bowl(a):
    a.lathe([(.001, -.02), (.05, -.02), (.05, .0), (.11, .05), (.135, .13), (.122, .13), (.10, .06), (.001, .03)], 'red'); a.tube([(-.10, -.02, .15), (.17, .02, .19)], .007, 'wood_light'); a.tube([(-.10, .03, .15), (.17, .05, .18)], .007, 'wood_light')
def set_burnt(a, q):
    for x, y, z in ((-.52, 0, .27), (.52, -.05, .27), (-.02, .1, .74)):
        n = 14; pr = [(.001, -.48), (.20, -.48), (.27, -.30), (.28, 0), (.27, .30), (.20, .48), (.001, .48)]; vs = [(x + zz, y + r * math.cos(math.tau * k / n), z + r * math.sin(math.tau * k / n)) for r, zz in pr for k in range(n)]
        a.mesh(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pr) - 1) for k in range(n)], a.tint((.34, .27, .20)), True)
        for s in (-.28, .28): a.tube([(x + s, y + .285 * math.cos(math.tau * k / 14), z + .285 * math.sin(math.tau * k / 14)) for k in range(15)], .014, 'rope')
    import sys; S = sys.modules['sets']; g = q.get('grow')      # "grow": [t0, t1]: the fire catches and spreads then
    for at, h in (((-.30, 0, .98), .6), ((.55, .0, .50), .8), ((.05, -.2, .30), .55)): S.flame(a, at, h, g)
def set_bowl(a, q):      # the empty bowl slips from his hands, lands on its rim and rolls away
    def make():
        T = a.T; a.lathe([(.001, -.02), (.05, -.02), (.05, .0), (.11, .05), (.135, .13), (.122, .13), (.10, .06), (.001, .03)], 'red')
    ob = a.group(make); f0 = a.frame(q.get('show', 0))
    def seen(f, t):
        for o in ob: o.hide_render = f < f0
    a.anims.append(seen); a.throw(ob, q['t'], (0, 0, q.get('z', .62)), (.55, -.35, .5), (0, .8, 0), lie=(1.45, 0, .5), r=.12, bounce=.45, stop=1.2)
def set_log(a, q):       # a drifting log: "from" x to "at" x (it bumps something at t)
    T = a.T @ a.film.Matrix.Translation((0, 0, q.get('z', .55))); f1 = a.frame(q['t']); x0 = q['from']; v = -x0 / max(1, f1 or 1)
    def make():
        n = 12; a.tube([(-.75, 0, 0), (-.3, .02, .01), (.3, 0, 0), (.75, .01, .01)], .15, 'wood_dark', n); a.tube([(.752, .01, .01), (.76, .01, .01)], .12, 'wood_light', n); a.tube([(-.2, 0, .1), (-.32, .02, .34)], .035, 'wood_dark')
    ob = a.group(make)
    def mv(f, t):
        s = (f - f1) / 24; x = x0 + v * f if s < 0 else -.30 * (1 - math.exp(-3 * s)) * math.cos(s * 2); r = 0 if s < 0 else .5 * math.exp(-2 * s) * math.sin(s * 9); a.pose(ob, T @ a.film.Matrix.Translation((x, .06 * math.sin(f * .1), .02 + .02 * math.sin(f * .22) + abs(r) * .1)) @ a.film.Matrix.Rotation(.12 + r * .5, 4, 'Z') @ a.film.Matrix.Rotation(r, 4, 'X'))
    a.anims.append(mv); mv(0, 0)
def set_boat(a, q):      # a guard's flat river boat, afloat at "z"
    T = a.T @ a.film.Matrix.Translation((0, 0, q.get('z', .55)))
    def make():
        a.box((0, 0, .04), (2.3, .72, .08), 'wood')
        for s in (-1, 1): a.box((0, s * .38, .15), (2.5, .07, .30), 'wood_dark'); a.box((s * 1.22, 0, .19), (.10, .72, .34), 'wood_dark')
    ob = a.group(make)
    def mv(f, t): a.pose(ob, T @ a.film.Matrix.Translation((0, 0, .02 * a.math.sin(f * .16))) @ a.film.Matrix.Rotation(.02 * a.math.sin(f * .13), 4, 'Y'))
    a.anims.append(mv); mv(0, 0)
