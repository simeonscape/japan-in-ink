"""Shot kit: turn an episode's simple per-shot "film" notes into the film spec that blender/film/film.py renders in the town.

The writer never types coordinates. Each shot names a view of the town (a bookmark in blender/town/bookmarks.json, listed
with `--views`), a framing, a mood, and who stands where in screen terms. This file works out the cameras, the spots on
the ground (film.py drops them onto the terrain or floor), the mood groups, the shot times (from words.json) and the
cast sheet that cast_sprites.mjs draws.

    python blender/film/kit.py <episode dir> <out dir> [--fake-timing]    -> <out>/film_spec.json, <out>/cast.json
    python blender/film/kit.py --views                                   -> the views a shot can use

episode.json (art "film"):
  "film_cast": {"hero": {"type": "merchant", "robe": "#2c3e66", "obi": "#c9a23a", "pattern": "kasuri",
                         "faces": {"stand": "proud", "talk": "happy"}, "talks": ["talk"]}, ...}
  "film_mood": "day"                       default mood: day | rain | night | snow
  "umbrella_mark": "越"                    optional, painted on held umbrellas
  every shot: "film": {
     "view": "street/shopfront",           a view from --views
     "frame": "medium",                    insert (hands + object, 1.5 m) | close (face, 2.4 m) | medium (body, 4.5 m) | wide (group, 8 m)
                                           | establish (the view itself, no cast) | aerial (high views only)
     "angle": "front",                     front | left | right | low | high     (optional)
     "move": "push",                       push | pull | left | right | still   (optional, default push)
     "mood": "rain",                       optional, overrides film_mood
     "cast": [{"who": "hero", "pose": "point", "x": -0.5, "d": 0, "face": "right",
               "to": [0.5, 0], "hold": "open"}],
            x: -1 (left of frame) .. 1 (right); d: -1 (nearer) .. 1 (farther); to: walk there during the shot;
            face: cam | left | right | <another cast name>; hold: open | closed (a paper umbrella, poses *_h only)
     "props": [{"kind": "fire", "x": 0, "d": 1.5, "w": 5}]     fire | umbrella_closed | umbrella_open
  }
"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BM = json.load(open(os.path.join(ROOT, 'blender/town/bookmarks.json')))
POSES = json.load(open(os.path.join(HERE, 'cast_umbrellas.json')))['poses']
HIGH = re.compile(r'aerial|rooftops|overhead|keep_hero|rampart|grove_high|rice_fields|pagoda_up|moat_low|highway_hills|vista')
FRAMES = {   # camera distance to the spot, height, look height, lens, metres per unit of x and d
    'insert': dict(D=2.2, h=1.55, lh=1.65, lens=26, sx=0.3, sd=0.5),   # face + the thing in hand (an umbrella overhead, a tool)
    'close':  dict(D=2.4, h=1.45, lh=1.45, lens=32, sx=0.45, sd=0.8),
    'medium': dict(D=4.5, h=1.5, lh=1.2, lens=26, sx=1.1, sd=1.2),
    'wide':   dict(D=8.0, h=1.7, lh=1.3, lens=22, sx=2.4, sd=2.5)}
SPOT = {'town/river_bridge': (-24, -211.5),   # views whose middle is water or a house: the action happens here instead, on the bank or in the street
        'street/corner_reveal': (-2.6, -45.0), 'harbour/nets': (-291.7, -615.7), 'bamboo/basin': (618.6, 393.6),
        'harbour/sea_out': (-301, -622), 'town/riverside': (148.7, -248), 'village/waterwheel': (-699.5, 456, 3.7)}      # (x, y, camera height where the ground is raised)
MOODS = ('day', 'rain', 'night', 'snow')


def views():
    out = {}
    for k, keys in BM.items():
        (_, p, l, lens) = keys[0]; eye = not HIGH.search(k) and p[2] - l[2] < 6
        out[k] = dict(eye=eye, keys=keys)
    return out


def place(view):
    return view.replace('/', '_') if view.startswith('town/') else view.split('/')[0]


def many(c):
    """{"many": [columns, rows, dx, dd]} on a cast entry: a block of people doing the same thing."""
    if 'many' not in c: return [c]
    nx, nd, dx, dd = c['many']; vary = c.get('vary', 1)
    if 'path' in c or vary > 1: return [{**{k: v for k, v in c.items() if k not in ('many', 'vary')}, 'seed': c.get('seed', 0) + ((i * 3 + j) % vary), 'lag': c.get('lag', 0) + ((i * 3 + j) % vary) * .23, 'x': c.get('x', 0) + ox, 'd': c.get('d', 0) + j * dd, **({'path': [[q[0], q[1] + ox, q[2] + j * dd, *q[3:]] for q in c['path']]} if 'path' in c else {})} for j in range(nd) for i in range(nx) for ox in [(i - (nx - 1) / 2) * dx + (j % 2) * dx * .5]]
    return [{**{k: v for k, v in c.items() if k != 'many'}, 'x': c.get('x', 0) + (i - (nx - 1) / 2) * dx + (j % 2) * dx * .5, 'd': c.get('d', 0) + j * dd,
             **({'to': [c['to'][0] + (i - (nx - 1) / 2) * dx + (j % 2) * dx * .5, c['to'][1] + j * dd]} if 'to' in c else {})} for j in range(nd) for i in range(nx)]


def keep_apart(cast, nf, dur):
    """People are flat cards: two that stand at the same depth cut through each other. Whoever comes later in the list steps a little back (or forward) until every pair that meets is 0.24 m apart."""
    one = [c for c in cast if 'many' not in c]; T = [moves.track(c, nf, 24, dur) for c in one]
    for i, c in enumerate(one):
        def hit(s): return any(abs(a[0] - b[0]) < .62 and abs(a[1] + s - b[1]) < .2 and abs(a[2] + a[3] - b[2] - b[3]) < 1.2 for j in range(i) for a, b in zip(T[i], T[j]))
        if not hit(0): continue
        s = next((s for k in range(1, 6) for s in (.24 * k, -.24 * k) if not hit(s)), 0)
        if not s: continue
        c['d'] = c.get('d', 0) + s
        if 'path' in c: c['path'] = [[q[0], q[1], q[2] + s, *q[3:]] for q in c['path']]
        if 'to' in c: c['to'] = [c['to'][0], c['to'][1] + s, *c['to'][2:]]
        T[i] = [[r[0], r[1] + s, *r[2:]] for r in T[i]]


def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())


def build(ep_dir, fake=False):
    ep = json.load(open(os.path.join(ep_dir, 'episode.json'))); V = views(); err = []
    words = [w for s in ep['shots'] for w in s['words'].split() if norm(w)]
    if fake or not os.path.exists(os.path.join(ep_dir, 'words.json')):
        W = [dict(start=i / 2.9, end=(i + 1) / 2.9) for i in range(len(words))]
    else:
        W = json.load(open(os.path.join(ep_dir, 'words.json')))
    st, wi = [], 0
    for s in ep['shots']:
        st.append(W[min(wi, len(W) - 1)]['start']); wi += len([t for t in s['words'].split() if norm(t)])
    st.append(W[-1]['end'] + 0.8)
    cast_def = ep.get('film_cast', {}); used = {}; clips = {}; shots = []; groups = {}
    mood0 = ep.get('film_mood', 'day')
    for i, s in enumerate(ep['shots']):
        f = s.get('film'); n = f'shot {i + 1}'
        if not f: err.append(f'{n}: no "film" block'); continue
        stick = ep.get('figures') == 'stick'
        if stick:      # time cues ("@word") become places in the take; people and cameras get one position per film frame
            w0 = sum(len([t for t in q['words'].split() if norm(t)]) for q in ep['shots'][:i]); mine = [t for t in s['words'].split() if norm(t)]; dur = max(.2, st[i + 1] - st[i]); nf = max(1, round((round(st[i + 1], 3) - round(st[i], 3)) * 24)); miss = []
            f = moves.cues({k: v for k, v in f.items() if k not in ('view', 'frame', 'mood')}, [(norm(t), W[min(w0 + j, len(W) - 1)]['start'] - st[i]) for j, t in enumerate(mine)], dur, miss) | {k: f[k] for k in ('view', 'frame', 'mood') if k in f}
            for m in miss: err.append(f'{n}: the cue {m} is not a word of this shot')
            keep_apart(f.get('cast', []), nf, dur)
        v = f.get('view'); fr = f.get('frame', 'medium'); mood = f.get('mood', mood0)
        if v not in V: err.append(f'{n}: unknown view {v} (see kit.py --views)'); continue
        if mood not in MOODS: err.append(f'{n}: mood {mood} (day, rain, night, snow)'); mood = 'day'
        keys = V[v]['keys']; sh = dict(id=i, start=round(st[i], 3), end=round(st[i + 1], 3))
        if fr in ('establish', 'aerial') or not V[v]['eye']:
            if fr not in ('establish', 'aerial'): err.append(f'{n}: {v} is a high view: use frame "establish" or "aerial"')
            hi = keys[0][1][2] - keys[0][2][2] > 12
            sh.update(cam=[[k[0], k[1], k[2]] for k in keys], lens=keys[0][3], zscale=4 if hi else 1, cam_clear=4.0 if hi else 1.6)
            g = f"{place(v)}_{'aerial_' if hi else ''}{mood}"; cx, cy = keys[0][2][0], keys[0][2][1]
            groups.setdefault(g, dict(mood=mood, pts=[], aerial=hi))['pts'].append((cx, cy))
            sh['group'] = g; shots.append(sh); continue
        if fr not in FRAMES: err.append(f'{n}: frame {fr} (insert, close, medium, wide, establish, aerial)'); fr = 'medium'
        F = FRAMES[fr]; (_, p, l, _) = keys[0]
        dx, dy = l[0] - p[0], l[1] - p[1]; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L; rx, ry = dy, -dx   # forward, right
        A = (p[0] + dx * min(8.0, 0.6 * L), p[1] + dy * min(8.0, 0.6 * L))   # the spot the action happens on
        A = SPOT.get(v, A)[:2]; eye = p[2] if v not in SPOT else SPOT[v][2] if len(SPOT[v]) > 2 else None
        ang = {'left': -30, 'right': 30}.get(f.get('angle'), 0); a = math.radians(ang)
        cdx, cdy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a); crx, cry = cdy, -cdx
        h, lh = F['h'], F['lh']
        if f.get('angle') == 'low': h, lh = (0.8, F['lh'] + 0.1) if fr in ('close', 'insert') else (0.9, F['lh'] + 0.25)
        if f.get('angle') == 'high': h, lh = 3.6, 0.8
        D = F['D']; mv = f.get('move', 'push')
        def cam(dist, side=0.0): return [A[0] - cdx * dist + crx * side, A[1] - cdy * dist + cry * side, h]
        c0, c1 = cam(D), cam(D * {'push': 0.9, 'pull': 1.1}.get(mv, 1.0), {'left': -0.25, 'right': 0.25}.get(mv, 0.0) * D)
        look = [A[0], A[1], lh]
        if eye is not None: sh['eye'] = eye
        sh.update(anchor=list(A), cam_rel=True, cam=[[0, c0, look], [1, c1, look]], lens=F['lens'], cam_clear=min(1.6, D * 0.4))
        free = f.get('cam')      # a camera of its own: metres from the spot, [right, forward, up]
        if free and stick:
            F = dict(F, sx=1.0, sd=1.0); cast_ = [q for c in f.get('cast', []) for q in many(c)]; tr = {}
            for c in cast_: tr.setdefault(c.get('as', c.get('who')), moves.track(c, nf, 24, dur))
            if free.get('follow') and free['follow'] not in tr: err.append(f"{n}: the camera follows {free['follow']}, who is not in the shot")
            R_ = moves.camera(free, nf, 24, dur, tr, i + 1); at_ = lambda q: [round(A[0] + dx * q[1] + rx * q[0], 4), round(A[1] + dy * q[1] + ry * q[0], 4), q[2]]
            sh['camf'] = [[at_(r[:3]), at_(r[3:6]), r[6]] for r in R_]; sh.update(cam=[[k / 6, *sh['camf'][round(k / 6 * (nf - 1))][:2]] for k in range(7)], lens=R_[0][6], free=1, cam_clear=0.8, clear=1.6); cdx, cdy, crx, cry = dx, dy, rx, ry
        elif free:
            F = dict(F, sx=1.0, sd=1.0); at_ = lambda q: [A[0] + dx * q[1] + rx * q[0], A[1] + dy * q[1] + ry * q[0], q[2]]
            a0, l0 = free['at'], free['look']; sh.update(cam=[[0, at_(a0), at_(l0)], [1, at_(free.get('to', a0)), at_(free.get('look_to', l0))]], lens=free.get('lens', 28), free=1, cam_clear=0.8, clear=1.6)
            if 'lens_to' in free: sh['lens_to'] = free['lens_to']
            cdx, cdy, crx, cry = dx, dy, rx, ry
        if f.get('crowd', ep.get('film_crowd', True)) is False: sh['nocrowd'] = 1
        for k in ('sky', 'mist', 'hide', 'flat'):
            if k in f: sh[k] = f[k]
        def spot(x, d): return [round(A[0] + crx * x * F['sx'] + cdx * d * F['sd'], 3), round(A[1] + cry * x * F['sx'] + cdy * d * F['sd'], 3)]
        cast = []
        for ci, c in enumerate([q for c in f.get('cast', []) for q in many(c)]):
            who, pose = c.get('who'), c.get('pose', 'stand')
            if who not in cast_def: err.append(f'{n}: {who} is not in film_cast'); continue
            if ep.get('figures') == 'stick':      # stickmen (stick.js): every shot has its own clip, drawn on twos
                tr_ = moves.track(c, nf, 24, dur); rel = [[round(r[0] - tr_[0][0], 3), round(r[1] - tr_[0][1], 3), round(r[2] - tr_[0][2], 3), r[3]] for r in tr_]
                key = json.dumps([who, c.get('act', pose), c.get('talk'), c.get('hold'), c.get('seed', 0), c.get('lag', 0), c.get('face') == 'left', c.get('jump'), rel]); sig = (i, key)
                if sig not in clips: clips[sig] = dict(who=who, id=f's{i}_{len(clips)}', act=c.get('act', pose), talk=c.get('talk'), grip=c.get('hold') or False, left=c.get('face') == 'left', seed=c.get('seed', 0), lag=c.get('lag', 0), jump=c.get('jump'), wet=int(min(r[2] for r in tr_) < -.05), track=rel, dur=round(dur, 3), scale=c.get('px') or (1.5 if fr in ('close', 'insert') else 1.0))
                e = dict(who=who, pose=clips[sig]['id'], clip=1, at=spot(*tr_[0][:2]), up=tr_[0][2], track=[[*spot(r[0], r[1]), r[2], r[3]] for r in tr_])
                if 'as' in c: e['as'] = c['as']
                if '"back": 1' in key: e['back'] = 1
                for k in ('hold', 'h', 'tilt', 'dust', 'noshadow', 'drop', 'throw'):
                    if k in c: e[k] = c[k]
                if len(tr_) > 1 and math.hypot(tr_[-1][0] - tr_[0][0], tr_[-1][1] - tr_[0][1]) > .05: e['to'] = spot(*tr_[-1][:2])
                e['face'] = {'left': [-crx, -cry], 'right': [crx, cry]}.get(c.get('face', 'right')) or c['face']; cast.append(e); continue
            if pose not in POSES: err.append(f'{n}: pose {pose} (one of {", ".join(POSES)})'); continue
            if c.get('hold') and not pose.endswith('_h'): err.append(f'{n}: {who} holds an umbrella: use a *_h pose (give_h, hold_h, walk_h, run_h, cheer_h, talk_h, carry_h)')
            used.setdefault(who, set()).add(pose)
            e = dict(who=who, pose=pose, at=spot(c.get('x', 0), c.get('d', 0)))
            if 'to' in c: e['to'] = spot(*c['to'])
            fc = c.get('face', 'cam')
            if fc == 'left': e['face'] = [-crx, -cry]
            elif fc == 'right': e['face'] = [crx, cry]
            elif fc != 'cam':
                if fc not in cast_def: err.append(f'{n}: {who} faces {fc}, who is not in film_cast')
                else: e['face'] = fc
            if c.get('hold'): e['hold'] = c['hold']
            if 'h' in c: e['h'] = c['h']
            cast.append(e)
        props = []
        for pr in f.get('props', []):
            if pr.get('kind') not in ('fire', 'umbrella_closed', 'umbrella_open'): err.append(f'{n}: prop {pr.get("kind")}'); continue
            q = dict(kind=pr['kind'], at=spot(pr.get('x', 0), pr.get('d', 1)))
            if 'w' in pr: q['w'] = pr['w']
            props.append(q)
        sh.update(cast=cast, props=props)
        if f.get('sets'): sh['sets'] = [dict(q, at=spot(q.get('x', 0), q.get('d', 0)), yaw=round(math.degrees(math.atan2(dy, dx)) - 90 + q.get('rot', 0), 2)) for q in f['sets']]
        if f.get('ropes'): sh['ropes'] = f['ropes']
        if any(p['kind'] == 'fire' for p in props): sh['keep_clear'] = [[*p['at'], p.get('w', 4) * 0.7] for p in props if p['kind'] == 'fire']
        g = f'{place(v)}_{mood}'; groups.setdefault(g, dict(mood=mood, pts=[], aerial=False))['pts'].append(A)
        sh['group'] = g; shots.append(sh)
    G = {}
    for g, d in groups.items():
        xs = [p[0] for p in d['pts']]; ys = [p[1] for p in d['pts']]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        spread = max(math.hypot(x - cx, y - cy) for x, y in d['pts'])
        G[g] = dict(mood=d['mood'], center=[round(cx, 2), round(cy, 2)], radius=round((650 if d['aerial'] else 150) + spread))
        if d['aerial']: G[g].update(fog=[60, 500])      # every frame is filmed, also from high up: every second one made drone shots stutter (Sonny, 2026-12-31)
    spec = dict(fps=24, cast_dir='/tmp/castspr', mark='/tmp/mark_film.png', groups=G, shots=shots)
    if os.path.exists(os.path.join(ep_dir, 'sets.py')): spec['sets_py'] = os.path.relpath(os.path.join(ep_dir, 'sets.py'), ROOT)
    cast = dict(poses=POSES, cast={k: {**v, 'poses': sorted(used.get(k, {'stand'}))} for k, v in cast_def.items()})
    for k, v in cast['cast'].items():
        if v.get('type') not in ('farmer', 'samurai', 'lord', 'monk', 'merchant', 'woman', 'soldier', 'ninja', 'child', 'scribe', 'foreigner'):
            err.append(f'film_cast {k}: type {v.get("type")}')
    if clips: cast['clips'] = list(clips.values())
    return spec, cast, err


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--views' in a:
        for k, v in views().items(): print(('eye  ' if v['eye'] else 'high ') + k)
        sys.exit(0)
    spec, cast, err = build(a[0], '--fake-timing' in a)
    for e in err: print('ERROR:', e)
    if err: sys.exit(1)
    os.makedirs(a[1], exist_ok=True)
    json.dump(spec, open(os.path.join(a[1], 'film_spec.json'), 'w'), indent=1)
    json.dump(cast, open(os.path.join(a[1], 'cast.json'), 'w'), indent=1)
    print(len(spec['shots']), 'shots,', len(spec['groups']), 'groups:', ', '.join(spec['groups']), f"| {spec['shots'][-1]['end']:.1f} s")
