"""Trim the saved town to the avenue and swap house models by name.   prep.py IN.blend OUT.blend [--trim x,y,R] [--swap lib.blend]"""
import bpy, sys, time
from mathutils import Vector
A = sys.argv[1:]; opt = lambda k: A[A.index(k) + 1] if k in A else None
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=A[0])
if opt('--trim'):   # same idea as blender/film/film.py trim(): drop what is far from the shot, keep every model that is instanced
    x, y, R = map(float, opt('--trim').split(',')); c0 = Vector((x, y)); FAR = ('mt_', 'terrain', 'sea', 'river', 'isle')
    lib = {o.name for c in bpy.data.collections if c.name.startswith(('lib_', 'crowd_', 'dress_', 'prop_')) for o in c.objects}; TR = {o.name for o in bpy.data.collections['Trees'].objects}   # (users_collection is slow on big scenes)
    kill = []
    for o in bpy.data.objects:
        if o.type in ('CAMERA', 'LIGHT'): continue
        r = o
        while r.parent: r = r.parent
        if r.name in lib or r.name.startswith(FAR): continue
        p = r.matrix_world.translation
        if r.name in TR and 200 < p.y < 2600 and abs(p.x) < 0.28 * (p.y - 60) + 20: continue   # the wooded hill behind the castle
        size = max(r.dimensions) if r.type == 'MESH' else 0
        if (r.matrix_world.translation.xy - c0).length - size / 2 > R: kill.append(o)
    bpy.data.batch_remove(kill); print('trimmed', len(kill))
    used = {o.instance_collection for o in bpy.data.objects if o.instance_type == 'COLLECTION' and o.instance_collection}
    dead = [c for c in bpy.data.collections if c not in used and c.name.startswith(('lib_', 'crowd_', 'dress_'))]
    bpy.data.batch_remove([o for c in dead for o in c.objects]); bpy.data.batch_remove(dead)
if opt('--swap'):
    with bpy.data.libraries.load(opt('--swap'), link=False) as (src, dst): names = [n for n in src.collections if n.startswith('lib_') and n in bpy.data.collections]; olds = {n: bpy.data.collections[n] for n in names}; dst.collections = list(names)
    new = dict(zip(names, dst.collections)); n = 0; back = {v: k for k, v in olds.items()}
    for o in bpy.data.objects:
        if o.instance_type == 'COLLECTION' and o.instance_collection in back: o.instance_collection = new[back[o.instance_collection]]; n += 1
    bpy.data.batch_remove([o for c in olds.values() for o in c.objects]); bpy.data.batch_remove(list(olds.values()))
    for k, c in new.items(): c.name = k; c.use_fake_user = True
    print('swapped', n, 'houses,', len(names), 'models')
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); print('saved', len(bpy.data.objects), 'objects', round(time.time() - t0), 's')
