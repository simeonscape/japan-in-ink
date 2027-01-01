"""How people and the camera travel through a take (kit.py uses this for stickman episodes). Everything is worked out per film frame, in metres from the spot.

Times: 0..1 along the take, or a cue: "@clappers" = when the voice says that word, "@bump+.3" = 0.3 s later, "@the#2" = the second "the", "1.2s" = seconds into the take.
Person   "path": [[t, x, d, up], ...]   he walks or runs by himself, at the speed the path asks for; "jump": [[t, height], ...] real jumps (he crouches, flies, lands)
Camera   "keys": [[t, [x, d, z], [x, d, z], lens], ...] (place, looks at), "follow": "hero" (all of it moves along with him), "kick": [[t, amount]] a jolt, "hand": 1 a held camera's life
"""
import math, re

G = 9.0


def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())


def cues(o, words, dur, miss):
    """Replace every time cue in a nested list or dict by its place 0..1 in the take. words = [(word, seconds from the start of the take), ...]"""
    if isinstance(o, dict): return {k: cues(v, words, dur, miss) for k, v in o.items()}
    if isinstance(o, list): return [cues(v, words, dur, miss) for v in o]
    if isinstance(o, str):
        m = re.fullmatch(r'@([^#+\-]+)(?:#(\d+))?([+-][\d.]+)?', o)
        if m:
            hit = [s for w, s in words if w == norm(m[1])]; k = int(m[2] or 1) - 1
            if k >= len(hit): miss.append(o); return 0
            return round(min(1, max(0, (hit[k] + float(m[3] or 0)) / dur)), 4)
        m = re.fullmatch(r'(-?[\d.]+)s', o)
        if m: return round(float(m[1]) / dur, 4)
    return o


def smooth(keys, n, fps, dur, sigma):
    """Keys [[t, v0, v1, ...], ...] -> one row per frame: straight between the keys, corners rounded over about sigma seconds, so that things start, turn and stop with weight."""
    m = len(keys[0]) - 1; pad = max(1, round(sigma * 3 * fps)); K = [(k[0] * dur, k[1:]) for k in keys]
    def at(s):
        if len(K) == 1: return K[0][1]
        i = 0
        while i < len(K) - 2 and s > K[i + 1][0]: i += 1
        (a, p), (b, q) = K[i], K[i + 1]; u = (s - a) / max(1e-6, b - a)
        if s > K[-1][0] and s <= dur + 1e-6 or s < K[0][0] and s >= 0: u = min(1, max(0, u))          # before the first and after the last key: stands still
        elif s > dur: u = u if K[-1][0] >= dur - 1e-3 else 1.0                                       # beyond the cut he keeps the speed he had
        elif s < 0: u = u if K[0][0] <= 1e-3 else 0.0
        return [x + (y - x) * u for x, y in zip(p, q)]
    raw = [at(i / fps) for i in range(-pad, n + pad)]; w = [math.exp(-.5 * (i / fps / sigma) ** 2) for i in range(-pad, pad + 1)] if sigma > 0 else [1.0]; W = sum(w); h = len(w) // 2
    return [[sum(raw[pad + f + j - h][c] * w[j] for j in range(len(w))) / W for c in range(m)] for f in range(n)]


def track(c, n, fps, dur):
    """One cast member: [[x, d, up, jump], ...] per frame."""
    p = c.get('path')
    if not p:
        a = [c.get('x', 0), c.get('d', 0), c.get('up', 0)]; p = [[0, *a]]
        if 'to' in c: p.append([1, *c['to'][:2], c.get('up_to', a[2])])
    up = 0; K = []
    for k in p: up = k[3] if len(k) > 3 else (K[-1][3] if K else c.get('up', 0)); K.append([k[0], k[1], k[2], up])
    T = [r + [0.0] for r in smooth(K, n, fps, dur, c.get('soft', .10))]
    for t0, h, *_ in c.get('jump', []):
        s0 = t0 * dur; v = math.sqrt(2 * G * h)
        for f in range(n):
            s = f / fps - s0
            if 0 < s < 2 * v / G: T[f][3] = max(T[f][3], v * s - G * s * s / 2)
    return [[round(v, 4) for v in r] for r in T]


def camera(cam, n, fps, dur, tracks, seed=1):
    """[[x, d, z, look x, look d, look z, lens], ...] per frame."""
    keys = cam.get('keys') or [[0, cam['at'], cam['look']]] + ([[1, cam.get('to', cam['at']), cam.get('look_to', cam['look'])]] if 'to' in cam or 'look_to' in cam else [])
    lens = cam.get('lens', 28); K = []
    for k in keys: lens = k[3] if len(k) > 3 else lens; K.append([k[0], *k[1], *k[2], lens])
    R = smooth(K, n, fps, dur, cam.get('soft', .16))
    fw = cam.get('follow')
    if fw and fw in tracks:
        T = tracks[fw]; Z = smooth([[i / max(1, n - 1), *T[i][:3]] for i in range(n)] if n > 1 else [[0, *T[0][:3]]], n, fps, dur, .22)
        for f in range(n):
            q = Z[max(0, f - 2)]; dx, dd, du = q[0], q[1], q[2] * cam.get('rise', 1)
            for i, v in enumerate((dx, dd, du, dx, dd, du)): R[f][i] += v
    h = cam.get('hand', 1)
    for f in range(n):
        s = f / fps; a = [math.sin(s * 1.9 + seed) + .5 * math.sin(s * 4.3 + seed * 2), math.sin(s * 1.6 + seed * 3) + .5 * math.sin(s * 3.7 + seed)]
        R[f][3] += .010 * h * a[0]; R[f][5] += .009 * h * a[1]
        for t0, amp in cam.get('kick', []):
            u = s - t0 * dur
            if 0 <= u < .8: e = amp * math.exp(-6 * u); R[f][3] += e * .10 * math.sin(u * 61 + 1); R[f][5] += e * .13 * math.sin(u * 74); R[f][2] += e * .03 * math.sin(u * 70)
    return [[round(v, 4) for v in r] for r in R]
