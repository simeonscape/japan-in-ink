"""Look at a stickman episode's shots before anything is filmed: who is cut off at the edge, hidden behind somebody, or too small to read.
python3 blender/film/framing.py EPISODE_DIR   (also run by scripts/check.mjs). It works from the numbers alone, in a second. "ERROR" lines must be fixed; "warn" lines are worth a look."""
import math, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HEAD, RAD, HALF_W, HALF_H = 1.22, 0.27, 13.225 * 9 / 16, 13.225      # head centre and radius in metres; half the picture at lens 1 (mm)


def project(cam, look, lens, p):
    f = [look[i] - cam[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [f[1], -f[0], 0]; m = math.hypot(*r[:2]); r = [v / m for v in r]; u = [r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    q = [p[i] - cam[i] for i in range(3)]; z = sum(a * b for a, b in zip(q, f))
    if z < 0.25: return None
    return sum(a * b for a, b in zip(q, r)) / z * lens / HALF_W, sum(a * b for a, b in zip(q, u)) / z * lens / HALF_H, RAD / z * lens / HALF_W, z      # x, y and head radius: 1 = the edge of the picture


def clashes(s, hero, same):
    """Followed through the whole take (every 2nd film frame): a face behind somebody's body for longer than half a second, and a spear in front of a face."""
    N = len(s['camf']); cover = Counter(); pole = Counter(); step = 2; lim = .5 * 24 / step; seen = Counter()
    for k in range(0, N, step):
        cam, look, lens = s['camf'][k]; P = []
        fx, fy = look[0] - cam[0], look[1] - cam[1]; m = math.hypot(fx, fy) or 1; rx, ry = fy / m, -fx / m
        for c in s['cast']:
            x, y, u, j = c['track'][min(k, len(c['track']) - 1)]; x0, y0 = c['track'][max(0, min(k, len(c['track']) - 1) - 2)][:2]; v = (x - x0) * rx + (y - y0) * ry; z = u + j
            dr = math.copysign(1, v) if abs(v) > .02 else (1 if not isinstance(c.get('face'), list) or c['face'][0] * rx + c['face'][1] * ry >= 0 else -1); crowd = same[c['pose']] > 1
            P.append(dict(c=c, crowd=crowd, head=project(cam, look, lens, (x, y, HEAD + z)), low=project(cam, look, lens, (x, y, .45 + z)), dr=dr, at=(x, y, z)))
        D = lambda a, b: math.hypot(a[0] - b[0], (a[1] - b[1]) * 16 / 9)
        def seg(p, a, b):
            ax, ay, bx, by, px, py = a[0], a[1] * 16 / 9, b[0], b[1] * 16 / 9, p[0], p[1] * 16 / 9; t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / max(1e-9, (bx - ax) ** 2 + (by - ay) ** 2))); return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)), a[3] + t * (b[3] - a[3])
        for i, q in enumerate(P):
            h = q['head']
            if q['crowd'] or not h or abs(h[0]) > .95 or abs(h[1]) > 1 or h[2] < .07 or q['c'].get('back'): continue
            w = q['c']['who']; seen[i, w] += 1
            for j, o in enumerate(P):
                if i == j or not o['head'] or not o['low']: continue
                if o['head'][3] < h[3] - .05 and min(D(h, o['head']) / o['head'][2] / 1.35, abs(h[0] - o['head'][0]) / o['head'][2] / 1.0 if o['low'][1] < h[1] < o['head'][1] else 9) < .8: cover[i, w, o['c']['who']] += 1
                if o['c'].get('hold') == 'spear' and not isinstance(o['c'].get('tilt'), list) and 'throw' not in o['c'] and 'drop' not in o['c']:
                    tl = math.radians(o['c'].get('tilt') or 0) * o['dr']; x, y, z = o['at']; hx = .43 * o['dr']; E = [project(cam, look, lens, (x + rx * (hx + math.sin(tl) * l), y + ry * (hx + math.sin(tl) * l), z + .70 + math.cos(tl) * l)) for l in (-.95, 1.6)]
                    if E[0] and E[1]:
                        d, dep = seg(h, *E)
                        if dep < h[3] and d < h[2] * .7: pole[i, w, o['c']['who']] += 1
    R = [(w != hero or k < lim * 2, f"{w} has his face behind {o} for {k * step / 24:.1f} s: move one of them sideways") for (i, w, o), k in cover.items() if k > lim]
    return R + [(True, f"the spear of {o} crosses the face of {w} for {k * step / 24:.1f} s: change its side or tilt") for (i, w, o), k in pole.items() if k > lim]


def look_at(spec, hero, stamp=0):
    out = []
    for s in spec['shots']:
        if not s.get('cam_rel') or not s.get('cast'): continue
        n = f"shot {s['id'] + 1}"; k0, k1 = s['cam'][0], s['cam'][-1]; same = Counter(c['pose'] for c in s['cast']); seen = {}; empty = []
        TS = (0, .5, 1) if 'camf' not in s else (0, .25, .5, .75, 1)
        for t in TS:
            mix = lambda a, b: [x + (y - x) * t for x, y in zip(a, b)]
            cam, look, lens = mix(k0[1], k1[1]), mix(k0[2], k1[2]), s['lens'] + (s.get('lens_to', s['lens']) - s['lens']) * t; heads = []
            if 'camf' in s: cam, look, lens = s['camf'][round(t * (len(s['camf']) - 1))]
            somebody = 0
            for j, c in enumerate(s['cast']):
                x, y = mix(c['at'], c.get('to', c['at'])); z = c.get('up', 0)
                if 'track' in c: x, y, z, j_ = c['track'][round(t * (len(c['track']) - 1))]; z += j_
                q = project(cam, look, lens, (x, y, HEAD + z))
                somebody += q is not None and abs(q[0]) < .92 and abs(q[1]) < 1.05
                if same[c['pose']] > 1: continue          # one of a crowd
                heads.append((c['who'], j, q))
                sec = s['start'] + (s['end'] - s['start']) * t      # the place and year are written down the right side for the first 3.2 s
                if stamp and sec < 3.2 and q and q[0] + q[2] * .7 > .70 and abs(q[0]) < 1 and q[1] > .88 - stamp * .056: seen.setdefault((c['who'], 'warn', 'has the place and year written over his face: keep him left of the right edge'), []).append(t)
            if not somebody: empty.append(t)
            for who, j, q in heads:
                gone = q is None or abs(q[0]) - q[2] > 1 or abs(q[1]) > 1.1
                if who == hero and gone: seen.setdefault((who, 'ERROR', 'is out of the picture'), []).append(t)
                elif who == hero and not s['cast'][j].get('back') and abs(q[0]) + q[2] * .5 > 1: seen.setdefault((who, 'ERROR', 'has his face cut off at the edge'), []).append(t)
                elif not gone and abs(q[0]) > .97: seen.setdefault((who, 'warn', 'shows only a slice at the edge: move him in or out'), []).append(t)
                if q and not gone and q[2] < .07 and who == hero: seen.setdefault((who, 'warn', 'is tiny: come closer'), []).append(t)
                for w2, j2, p in heads:
                    if q and p and j2 != j and p[3] < q[3] - .1 and not gone and math.hypot(p[0] - q[0], (p[1] - q[1]) * 16 / 9) < p[2] * .9: seen.setdefault((who, 'warn', f'has his face hidden behind {w2}'), []).append(t)
        for m_ in clashes(s, hero, same) if 'camf' in s else []: out.append(('warn' if m_[0] else 'ERROR', f'{n}: {m_[1]}'))
        if 'camf' in s and {.75, 1} <= set(empty): out.append(('ERROR', f'{n}: the take ends on a picture with nobody in it: bring somebody in, so that something still happens'))
        for (who, lv, what), ts in seen.items():
            if 'camf' in s and lv == 'ERROR': lv = 'ERROR' if len(ts) >= 4 else 'warn'      # in a take people may come in and leave
            out.append((lv, f"{n}: {who} {what} (at {', '.join(f'{t * 100:.0f}%' for t in ts)} of the shot)"))
    return out


if __name__ == '__main__':
    import json, kit
    ep = json.load(open(os.path.join(sys.argv[1], 'episode.json'))); spec, _, err = kit.build(sys.argv[1], True)
    rows = [('ERROR', e) for e in err] + look_at(spec, ep.get('hero', 'hero'), len(str(ep.get('place', ''))) + 1 + len(str(ep.get('year', ''))) if ep.get('place') else 0)
    for lv, m in rows: print(f'{lv}: {m}')
    sys.exit(any(lv == 'ERROR' for lv, _ in rows))
