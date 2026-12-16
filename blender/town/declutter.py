"""Give the town's crowd personal space: walkers steer round each other, nobody walks through anybody, no crowd is packed
tighter than a real street.

The crowd is made of flat cut-outs that turn to the camera. Two of them closer than their own width cut into each other,
and a walker that passes through someone else pops in front of and behind them. This pass works on the ground plan
(2D): every person is a disc sized from their drawing, and

1. thins the crowd where it is denser than `--cap` people within 3 m (and, with `--density`, everywhere),
2. drops standing people who overlap someone standing,
3. walks every walker through the whole timeline with a simple steering model (look ahead, side-step, slow a little,
   drift back to their line), round standing people, other walkers and processions,
4. checks every frame and takes out anyone still touching someone else, so the result has no overlaps at all.

Walkers keep their direction (and so their facing), they only bend their path and their pace. Processions, the festival
and people walking over the arched bridge keep their scripted paths; the others give way to them.

For a Short: put the Short's own cast and props in collections whose names start with 'Short' (or pass --avoid NAME):
everything in them is an obstacle, so the townspeople clear room round the heroes and the set dressing. --keep-clear
x,y,r empties a circle (for a scene that will be added later).

    python blender/town/declutter.py town.blend [--out town_clean.blend] [--cap 7] [--density 1.0]
                                     [--avoid Short_cast] [--keep-clear x,y,r;x,y,r]

It also runs at the end of every town build (town.py), so a freshly built town is already clean. It imports only bpy,
numpy and scipy: safe to run on a saved .blend (inklib would wipe it).
"""
import bpy, sys, math, random, re
from mathutils import Vector, Matrix
import numpy as np
from scipy.spatial import cKDTree

FPS = 24
SPEED = 1.36
SCRIPTED = ('yakko_spear', 'banner_bearer', 'box_bearer', 'kago', 'mikoshi', 'festival_man', 'char')
KEEP = ('mikoshi', 'kago', 'horse', 'char')   # never removed: the crowd makes way for these  # move in formation
SKY = ('crow',)
SHADOW_RE = re.compile(r'_sh(\.\d+)?$')   # a sprite's ground shadow (copies get .001, .002)
POSE_RE = re.compile(r'^crowd_(.+)_(walk|run|stand|talk|bow|kneel|plant|sit|carry|cheer|shock|point|work)(\d*)$')


def _fcurves(ob):
    ad = ob.animation_data; act = ad.action if ad else None
    if not act: return []
    try:
        return list(act.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []


def _half_width(coll, cache={}):
    if coll.name in cache: return cache[coll.name]
    hw = 0.3
    for o in coll.objects:
        if o.type == 'MESH' and not SHADOW_RE.search(o.name):
            xs = [v.co.x for v in o.data.vertices]; hw = (max(xs) - min(xs)) / 2
    cache[coll.name] = hw
    return hw


def gather(scene):
    """Every person or animal of the crowd: object, kind, pose, radius, key frames (frames, xyz)."""
    out = []
    chars = bpy.data.collections.get('Chars'); chars = {o.name for o in chars.all_objects} if chars else set()
    for ob in scene.objects:
        ic = ob.instance_collection
        if ob.name in chars and ob.type == 'MESH' and not SHADOW_RE.search(ob.name):
            # the town's big hand-placed people (inklib sprites): they keep their paths, the crowd gives way to them
            xs = [v.co.x for v in ob.data.vertices]; kind, pose = 'char', 'stand'
            r = min(0.6, max(0.27, 0.5 * (max(xs) - min(xs)) / 2 * ob.scale[0]))
        elif ob.type != 'EMPTY' or ic is None or not ob.name.startswith('crowd') or not ic.name.startswith('crowd_'): continue
        else:
            m = POSE_RE.match(ic.name)
            kind, pose = (m.group(1), m.group(2)) if m else (ic.name[6:], 'stand')
            if kind in SKY: continue
            s = ob.scale[0]; hw = _half_width(ic) * s
            r = min(1.2, max(0.26 if kind.startswith('dog') else 0.30, 0.8 * hw))   # about the drawing's half width: closer, two cut-outs cut into each other
        fcs = {fc.array_index: fc for fc in _fcurves(ob) if fc.data_path == 'location'}
        if fcs and 0 in fcs:
            n = len(fcs[0].keyframe_points); co = np.zeros(n * 2); fcs[0].keyframe_points.foreach_get('co', co)
            fr = co[0::2].copy(); xyz = np.zeros((n, 3))
            for a in range(3):
                if a in fcs and len(fcs[a].keyframe_points) == n:
                    fcs[a].keyframe_points.foreach_get('co', co); xyz[:, a] = co[1::2]
                else:
                    xyz[:, a] = ob.location[a]
        else:
            fr = np.array([1.0]); xyz = np.array([ob.location[:]])
        if ob.parent is not None:   # set sprites hang under their set's root: keys are local, the plan is world
            M = np.array(ob.parent.matrix_world @ ob.matrix_parent_inverse)
            xyz = xyz @ M[:3, :3].T + M[:3, 3]
        out.append(dict(ob=ob, kind=kind, pose=pose, r=r, fr=fr, xyz=xyz, moving=len(fr) > 1 and np.ptp(xyz[:, :2], axis=0).max() > 0.05))
    return out


def track(a, frames):
    """Positions (len(frames), 3) of one agent from its key frames (linear, held at the ends)."""
    if len(a['fr']) == 1: return np.repeat(a['xyz'], len(frames), axis=0)
    return np.stack([np.interp(frames, a['fr'], a['xyz'][:, k]) for k in range(3)], 1)


def obstacles(names):
    """Discs (x, y, r) for every object in the Short's collections: the cast, props, set dressing."""
    pts = []
    for c in bpy.data.collections:
        if not (c.name.startswith('Short') or c.name in names): continue
        for o in c.all_objects:
            if o.type in ('CAMERA', 'LIGHT') or o.parent is not None and o.parent.name in c.all_objects: continue
            w = o.matrix_world
            if o.type == 'MESH': corners = [w @ Vector(b) for b in o.bound_box]
            elif o.instance_type == 'COLLECTION' and o.instance_collection:  # a linked prop or set piece
                ic = o.instance_collection; off = Matrix.Translation(-Vector(ic.instance_offset))
                corners = [w @ off @ q.matrix_world @ Vector(b) for q in ic.all_objects if q.type == 'MESH' for b in q.bound_box] or [w.translation]
            else: corners = [w.translation]
            xs = [v.x for v in corners]; ys = [v.y for v in corners]
            r = max(0.35, 0.5 * max(max(xs) - min(xs), max(ys) - min(ys)))
            pts.append(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(r, 6.0)))
    return pts


PROP_COLLS = ('Dressing', 'Street props')   # the town's own street furniture: people step round it, nobody stands in it


def _world(o):
    """World matrix from the parent chain (library objects outside the scene are never evaluated, so matrix_world is stale)."""
    m = o.matrix_basis.copy()
    while o.parent is not None:
        m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m; o = o.parent
    return m


def prop_discs(names=PROP_COLLS, cache={}):
    """(x, y, z, r) for every hard prop instance in the named collections: a disc round its ground footprint."""
    out = []
    for cn in names:
        c = bpy.data.collections.get(cn)
        if c is None: continue
        for o in c.all_objects:
            ic = o.instance_collection
            if o.instance_type != 'COLLECTION' or ic is None or ic.get('soft'): continue
            if ic.name not in cache:
                off = Vector(ic.instance_offset); xs, ys = [], []
                for q in ic.all_objects:
                    if q.type != 'MESH': continue
                    w = _world(q)
                    for b in q.bound_box:
                        v = w @ Vector(b) - off; xs.append(v.x); ys.append(v.y)
                cache[ic.name] = None if not xs else ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2,
                                                      0.5 * max(max(xs) - min(xs), max(ys) - min(ys)))
            loc = cache[ic.name]
            if loc is None: continue
            w = o.matrix_world; c0 = w @ Vector((loc[0], loc[1], 0.0))
            out.append((c0.x, c0.y, w.translation.z, min(3.0, max(0.2, loc[2] * o.scale[0]))))
    return np.array(out).reshape(-1, 4)


def resolve(scene=None, cap=7, density=1.0, avoid=(), keep_clear=(), nf=None, seed=5, log=print, sight_from=(), props=PROP_COLLS):
    """sight_from: camera ground positions (x, y) that must see the Short's set: the lines of sight to it are cleared too."""
    scene = scene or bpy.context.scene; rnd = random.Random(seed)
    bpy.context.view_layer.update()   # objects just added have no world matrix until the scene is evaluated
    nf = nf or scene.frame_end; frames = np.arange(1, nf + 1, dtype=float)
    A = gather(scene); n0 = len(A); gone = set()
    log(f'declutter: {n0} people, {sum(a["moving"] for a in A)} walking')
    obs = obstacles(set(avoid)) + [tuple(k) for k in keep_clear]
    for (cx, cy_) in sight_from:  # nobody stands between the camera and the heroes
        for (ox, oy, orr) in list(obs):
            L = math.hypot(ox - cx, oy - cy_)
            for t in np.arange(1.5 / max(L, 1.5), 1.0, 0.6 / max(L, 0.6)):
                obs.append((cx + (ox - cx) * t, cy_ + (oy - cy_) * t, 0.35 + orr * t))

    # 1. thin: global density, clear circles, Short obstacles, then any spot packed tighter than `cap` within 3 m
    P0 = np.array([a['xyz'][0] for a in A]); R = np.array([a['r'] for a in A])
    protected = np.array([a['kind'] in KEEP for a in A])
    for i in range(n0):
        if density < 1.0 and not protected[i] and rnd.random() > density: gone.add(i)
    if obs:
        tr = track  # whole walk path must stay clear of obstacles
        for i, a in enumerate(A):
            if i in gone: continue
            pts = tr(a, frames[::6])[:, :2] if a['moving'] else a['xyz'][:1, :2]
            for (ox, oy, orr) in obs:
                if np.min(np.hypot(pts[:, 0] - ox, pts[:, 1] - oy)) < orr + a['r'] + 0.3: gone.add(i); break
    tree = cKDTree(P0[:, :2]); order = list(range(n0)); rnd.shuffle(order)
    for i in order:
        if i in gone or protected[i]: continue
        nb = [j for j in tree.query_ball_point(P0[i, :2], 3.0) if j not in gone and abs(P0[j, 2] - P0[i, 2]) < 1.5]
        if len(nb) > cap + 1: gone.add(i)
    thinned = len(gone)

    # 2. standing people on top of standing people
    still = [i for i in range(n0) if not A[i]['moving'] and i not in gone]
    st = cKDTree(P0[still, :2])
    for p, q in sorted(st.query_pairs(2.5)):
        i, j = still[p], still[q]
        if i in gone or j in gone or abs(P0[i, 2] - P0[j, 2]) > 1.0 or (protected[i] and protected[j]): continue
        if np.hypot(*(P0[i, :2] - P0[j, :2])) < 1.0 * (R[i] + R[j]): gone.add(j if not protected[j] else i)
    PD = prop_discs(props); inprop = 0
    if len(PD):
        ptree = cKDTree(PD[:, :2]); pmax = PD[:, 3].max()
        for i in still:
            if i in gone or protected[i]: continue
            for j in ptree.query_ball_point(P0[i, :2], R[i] + pmax):
                if abs(PD[j, 2] - P0[i, 2]) < 1.2 and np.hypot(*(PD[j, :2] - P0[i, :2])) < R[i] + PD[j, 3]: gone.add(i); inprop += 1; break
    overl = len(gone) - thinned

    # 3. steer the walkers through the timeline
    live = [i for i in range(n0) if i not in gone]
    mov = [i for i in live if A[i]['moving'] and A[i]['kind'] not in SCRIPTED and len(A[i]['fr']) == 2]
    fixed_paths = {i: track(A[i], frames) for i in live if A[i]['moving'] and i not in set(mov)}
    m = len(mov); dt = 1.0 / FPS
    x0 = np.array([A[i]['xyz'][0, :2] for i in mov]); z = np.array([A[i]['xyz'][0, 2] for i in mov])
    v0 = np.array([(A[i]['xyz'][1, :2] - A[i]['xyz'][0, :2]) / max(1e-6, (A[i]['fr'][1] - A[i]['fr'][0]) * dt) for i in mov])
    spd = np.linalg.norm(v0, axis=1); u = v0 / spd[:, None]; nrm = np.stack([-u[:, 1], u[:, 0]], 1)
    rm = R[mov]; x = x0.copy(); v = v0.copy(); hist = np.zeros((nf, m, 2))
    stillP = np.array([P0[i, :2] for i in live if not A[i]['moving']]); stillR = np.array([R[i] for i in live if not A[i]['moving']])
    stillZ = np.array([P0[i, 2] for i in live if not A[i]['moving']])
    if len(PD):   # props stand still like standing people
        stillP = np.concatenate([stillP.reshape(-1, 2), PD[:, :2]]); stillR = np.concatenate([stillR, PD[:, 3]]); stillZ = np.concatenate([stillZ, PD[:, 2]])
    st_tree = cKDTree(stillP) if len(stillP) else None
    fx_ids = list(fixed_paths); fxR = np.array([R[i] for i in fx_ids])
    for f in range(nf):
        hist[f] = x
        if f == nf - 1: break
        # neighbours: other walkers, standing people, scripted movers, all as (pos, vel, radius)
        pos = [x]; vel = [v]; rad = [rm]; zz = [z]
        if fx_ids:
            fxP = np.array([fixed_paths[i][f, :2] for i in fx_ids]); fxN = np.array([fixed_paths[i][min(f + 1, nf - 1), :2] for i in fx_ids])
            pos.append(fxP); vel.append((fxN - fxP) / dt); rad.append(fxR); zz.append(np.array([fixed_paths[i][f, 2] for i in fx_ids]))
        if len(stillP): pos.append(stillP); vel.append(np.zeros_like(stillP)); rad.append(stillR); zz.append(stillZ)
        Pa = np.concatenate(pos); Va = np.concatenate(vel); Ra = np.concatenate(rad); Za = np.concatenate(zz)
        tr_all = cKDTree(Pa); pairs = tr_all.query_ball_point(x, 3.5)
        I = np.concatenate([np.full(len(p), k) for k, p in enumerate(pairs)]).astype(int); J = np.concatenate([np.array(p, int) for p in pairs]).astype(int)
        keep = (J != I) & (np.abs(Za[J] - z[I]) < 1.0); I, J = I[keep], J[keep]
        acc = np.zeros_like(x)
        if len(I):
            p = Pa[J] - x[I]; vr = v[I] - Va[J]; vv = (vr ** 2).sum(1) + 1e-9
            t = np.clip((p * vr).sum(1) / vv, 0, 2.5)                     # time of closest approach
            c = x[I] + v[I] * t[:, None] - (Pa[J] + Va[J] * t[:, None])  # me minus them, then
            d = np.linalg.norm(c, axis=1) + 1e-6; need = Ra[J] + rm[I] + 0.25
            hit = d < need
            w = np.where(hit, (need - d) / (t + 0.35), 0.0)
            dirn = c / d[:, None]
            # head-on: the miss vector is ~0, step to the right (Japanese keep left, so pass right shoulder to right shoulder)
            tiny = d < 0.05; dirn[tiny] = -nrm[I][tiny]
            np.add.at(acc, I, dirn * w[:, None] * 2.2)
            dist = np.linalg.norm(p, axis=1) + 1e-6; push = np.clip(Ra[J] + rm[I] + 0.08 - dist, 0, None)   # touching now: shove apart
            np.add.at(acc, I, -p / dist[:, None] * push[:, None] * 30.0)
        off = ((x - x0 - u * ((x - x0) * u).sum(1, keepdims=True)) * nrm).sum(1)                       # sideways from the line
        acc += -nrm * off[:, None] * 0.9 + (v0 - v) * 1.6                                                # back to the line and the pace
        v = v + acc * dt
        along = (v * u).sum(1); side = (v * nrm).sum(1)
        along = np.clip(along, 0.62 * spd, 1.12 * spd); side = np.clip(side, -0.45 * spd, 0.45 * spd)   # never stop, never turn round
        side = np.where(np.abs(off) > 1.0, np.where(np.sign(side) == np.sign(off), 0.0, side), side)     # stay within 1 m of the line
        v = u * along[:, None] + nrm * side[:, None]
        x = x + v * dt

    # 4. check every frame; whoever still touches someone goes (walkers before standing people)
    full = {}
    for k, i in enumerate(mov): full[i] = np.concatenate([hist[:, k], np.repeat(z[k], nf)[:, None]], 1)
    full.update(fixed_paths)
    for i in live:
        if i not in full: full[i] = np.repeat(P0[i][None], nf, 0)
    ids = list(full); Tr = np.stack([full[i] for i in ids], 1)   # (nf, n, 3)
    Rid = R[ids]; prot = protected[ids]; dead = np.zeros(len(ids), bool); late = 0
    for f in range(0, nf, 2):
        P = Tr[f]; tq = cKDTree(P[:, :2])
        for p, q in tq.query_pairs(2.6):
            if dead[p] or dead[q] or abs(P[p, 2] - P[q, 2]) > 1.0: continue
            if np.hypot(*(P[p, :2] - P[q, :2])) < 1.0 * (Rid[p] + Rid[q]):
                mp, mq = ids[p] in full and A[ids[p]]['moving'], A[ids[q]]['moving']
                kill = q if (prot[p] or (mq and not mp)) else p if (prot[q] or mp) else q
                if prot[kill]: continue
                dead[kill] = True; late += 1
    if len(PD):   # a walker that could not get round a prop goes too
        for k, i in enumerate(ids):
            if dead[k] or prot[k] or not A[i]['moving']: continue
            P = Tr[::2, k]; d = ptree.query(P[:, :2], k=4, distance_upper_bound=Rid[k] + pmax)
            for dd, jj in zip(d[0].ravel(), d[1].ravel()):
                if np.isfinite(dd) and dd < Rid[k] + PD[jj, 3] - 0.05: dead[k] = True; late += 1; break
    for k in np.nonzero(dead)[0]: gone.add(ids[k])

    # write back: removed people go, steered walkers get a key every 6 frames
    sid = {i: k for k, i in enumerate(mov)}; bent = 0
    for i in mov:
        if i in gone: continue
        k = sid[i]; path = hist[:, k]; straight = x0[k] + v0[k] * (np.arange(nf) * dt)[:, None]
        if np.abs(path - straight).max() < 0.02: continue
        bent += 1; fr = list(range(0, nf, 6)) + ([nf - 1] if (nf - 1) % 6 else [])
        fcs = {fc.array_index: fc for fc in _fcurves(A[i]['ob']) if fc.data_path == 'location'}
        for ax in (0, 1):
            kp = fcs[ax].keyframe_points; kp.clear(); kp.add(len(fr))
            co = np.ravel([(f + 1.0, path[f, ax]) for f in fr]); kp.foreach_set('co', co)
            for p in kp: p.interpolation = 'LINEAR'
            fcs[ax].update()
    for i in sorted(gone, reverse=True):
        ob = A[i]['ob']
        for ch in list(ob.children): bpy.data.objects.remove(ch, do_unlink=True)   # its ground shadow
        bpy.data.objects.remove(ob, do_unlink=True)
    log(f'declutter: {len(PD)} props, people standing in props {inprop}, thinned {thinned}, overlapping standers {overl}, still touching after steering {late}, '
        f'paths bent {bent}; {n0 - len(gone)} people left')
    return dict(before=n0, after=n0 - len(gone), thinned=thinned, overlap=overl, late=late, bent=bent)


def count_contacts(scene=None, nf=None, step=4):
    """Pairs of people closer than 0.85 x their radii at any sampled frame (for checks)."""
    scene = scene or bpy.context.scene; nf = nf or scene.frame_end; frames = np.arange(1, nf + 1, step, dtype=float)
    A = gather(scene); Tr = np.stack([track(a, frames) for a in A], 1); R = np.array([a['r'] for a in A]); hits = set()
    for f in range(len(frames)):
        P = Tr[f]; tq = cKDTree(P[:, :2])
        for p, q in tq.query_pairs(2.5):
            if abs(P[p, 2] - P[q, 2]) < 1.0 and np.hypot(*(P[p, :2] - P[q, :2])) < 1.0 * (R[p] + R[q]): hits.add((p, q))
    return len(hits), len(A)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default
    src = argv[0]; bpy.ops.wm.open_mainfile(filepath=src)
    if '--count' in argv:
        print('contacts before', count_contacts()); sys.exit(0)
    kc = [tuple(map(float, s.split(','))) for s in opt('--keep-clear', '').split(';') if s]
    print('contacts before', count_contacts())
    resolve(cap=int(opt('--cap', 7)), density=float(opt('--density', 1.0)), avoid=[s for s in opt('--avoid', '').split(',') if s], keep_clear=kc)
    print('contacts after', count_contacts())
    out = opt('--out', src)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
    print('saved', out)
