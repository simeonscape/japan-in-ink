"""This story's own things: an empty rice bowl, straw rice sacks burnt black, and the ropes the guards lead him on."""
import math
def held_bowl(a):
    a.lathe([(.001, -.02), (.05, -.02), (.05, .0), (.11, .05), (.135, .13), (.122, .13), (.10, .06), (.001, .03)], 'red'); a.tube([(-.10, -.02, .15), (.17, .02, .19)], .007, 'wood_light'); a.tube([(-.10, .03, .15), (.17, .05, .18)], .007, 'wood_light')
def set_burnt(a, q):
    for x, y, z in ((-.52, 0, .27), (.52, -.05, .27), (-.02, .1, .74)):
        n = 14; pr = [(.001, -.48), (.20, -.48), (.27, -.30), (.28, 0), (.27, .30), (.20, .48), (.001, .48)]; vs = [(x + zz, y + r * math.cos(math.tau * k / n), z + r * math.sin(math.tau * k / n)) for r, zz in pr for k in range(n)]
        a.mesh(vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pr) - 1) for k in range(n)], a.tint((.34, .27, .20)), True)
        for s in (-.28, .28): a.tube([(x + s, y + .285 * math.cos(math.tau * k / 14), z + .285 * math.sin(math.tau * k / 14)) for k in range(15)], .014, 'rope')
    a.film.random.seed(4); import sys; S = sys.modules['sets']; S.flame(a, (-.30, 0, .98), .6); S.flame(a, (.55, .0, .50), .8)
