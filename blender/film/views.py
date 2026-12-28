"""Look at any place of a saved town in the finished film look, without filming a Short:

    python blender/film/views.py town.blend OUTDIR street/crossroads,room/,town/ [--mood day|rain|night|snow] [--res 360] [--samples 4]
                                 [--cols 6] [--frame 36] [--cam name=x,y,z,tx,ty,tz,lens;...] [--keep]
A name ending in / takes every bookmark of that set; "all" takes all of them. Writes OUTDIR/<view>.jpg and OUTDIR/sheet.jpg.
The town is cut into areas (one small .blend per neighbourhood, kept in <town>.areas/), so a second look at a place is quick."""
import sys, os, json, time, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'town')]
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
import kit
BM = json.load(open(os.path.join(os.path.dirname(HERE), 'town', 'bookmarks.json'))); out = A[1]; mood = opt('--mood', 'day'); res = int(opt('--res', 360)); os.makedirs(out, exist_ok=True)
names = []
for q in A[2].split(','): names += [k for k in BM if q == 'all' or k == q or (q.endswith('/') and k.startswith(q))]
views = [(k, *BM[k][0][1:]) for k in names]
for q in filter(None, (opt('--cam') or '').split(';')): n, v = q.split('='); v = list(map(float, v.split(','))); views.append((n, v[:3], v[3:6], v[6]))
def high(v): return bool(kit.HIGH.search(v[0])) or v[1][2] - v[2][2] > 6
def big(v): return 'aerial' in v[0] and v[0].startswith('town')
def area(v):   # one cell of 160 m round the spot in front of the camera; the big aerials share the whole town
    if big(v): return 'whole'
    d = math.dist(v[1][:2], v[2][:2]) or 1; k = min(1, 25 / d); return '_'.join(str(round((a + (b - a) * k) / 160)) for a, b in zip(v[1][:2], v[2][:2]))
AREAS = os.path.join(os.path.dirname(os.path.abspath(A[0])), os.path.basename(A[0]) + '.areas'); os.makedirs(AREAS, exist_ok=True)
if '--area' not in A:   # parent: one process per area, a few at a time, then the sheet
    todo = list(dict.fromkeys(area(v) for v in views)); run = {}; par = int(opt('--par', 3))
    while todo or run:
        while todo and len(run) < par:
            a = todo.pop(0); run[a] = subprocess.Popen([sys.executable, os.path.abspath(__file__)] + A + ['--area', a], stdout=open(f'{out}/{a}.log', 'w'), stderr=subprocess.STDOUT); time.sleep(2)
        for a, p in list(run.items()):
            if p.poll() is not None: del run[a]; print(a, 'done' if p.returncode == 0 else 'FAILED, see ' + f'{out}/{a}.log', flush=True)
        time.sleep(0.5)
    from PIL import Image, ImageDraw
    done = [(v[0], f"{out}/{v[0].replace('/', '_')}.jpg") for v in views]; done = [d for d in done if os.path.exists(d[1])]; n = int(opt('--cols', 6)); W = int(opt('--thumb', res)); H = W * 16 // 9; sh = Image.new('RGB', (n * W, -(-len(done) // n) * H))
    for i, (k, f) in enumerate(done): im = Image.open(f).resize((W, H), Image.LANCZOS); ImageDraw.Draw(im).text((5, 4), k, fill=(200, 20, 20)); sh.paste(im, (i % n * W, i // n * H))
    sh.save(os.path.join(out, 'sheet.jpg'), quality=88); sys.exit(0)

import bpy, numpy as np
from mathutils import Vector
import look, paint, seasons
AREA = opt('--area'); views = [v for v in views if area(v) == AREA]
def cut(cx, cy, R):
    """Drop everything farther than R that no instance needs (big things such as terrain and mountains stay)."""
    keep = set()
    def walk(c):
        for o in c.objects: keep.add(o.name)
        for ch in c.children: walk(ch)
    for c in {o.instance_collection for o in bpy.data.objects if o.instance_type == 'COLLECTION' and o.instance_collection}: walk(c)
    kill = []
    for o in bpy.data.objects:
        if o.name in keep or o.type in ('CAMERA', 'LIGHT'): continue
        r = o
        while r.parent: r = r.parent
        if r.name not in keep and (r.matrix_world.translation.xy - Vector((cx, cy))).length - (max(r.dimensions) / 2 if r.type == 'MESH' else 0) > R: kill.append(o)
    bpy.data.batch_remove(kill); bpy.data.orphans_purge(do_recursive=True); print('cut', len(kill), 'left', len(bpy.data.objects), flush=True)
fa = f'{AREAS}/{AREA}.blend'; fresh = os.path.exists(fa) and os.path.getmtime(fa) > os.path.getmtime(A[0])
if not fresh and AREA != 'whole':
    import fcntl
    with open(f'{AREAS}/lock', 'w') as lk:   # the whole town is heavy: open it in one process at a time
        fcntl.flock(lk, fcntl.LOCK_EX); bpy.ops.wm.open_mainfile(filepath=A[0]); x, y = AREA.rsplit('_', 1); cut(float(x) * 160, float(y) * 160, 420 if not any(map(high, views)) else 650); bpy.ops.wm.save_as_mainfile(filepath=fa, copy=False)
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=fa if AREA != 'whole' else A[0]); sc = bpy.context.scene
if '--patch' in A: exec(open(opt('--patch')).read())     # try-outs on the open town
if mood in ('rain', 'night', 'snow'): getattr(seasons, mood)()
look.light(sc, mood); look.passes(sc)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(opt('--samples', 4)); sc.cycles.transparent_max_bounces = 32; sc.render.use_freestyle = False
sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9
cd = bpy.data.cameras.new('film'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24 * 16 / 9 * 0.62; cd.clip_start = 0.1; cd.clip_end = 9000; CAM = bpy.data.objects.new('film', cd); sc.collection.objects.link(CAM); sc.camera = CAM
town = bpy.data.objects.get('cam')
if town: town.animation_data_clear()
fr = int(opt('--frame', 36)); sc.frame_set(fr)
print('ready', len(bpy.data.objects), round(time.time() - t0), flush=True); pushed = 0
for name, p, l, lens in sorted(views, key=high):
    hi = high((name, p, l)); t1 = time.time()
    if hi and not pushed:
        pushed = 1
        for m in bpy.data.materials:
            for nd in (m.node_tree.nodes if m.node_tree else []):
                if nd.type == 'MAP_RANGE' and nd.inputs['Value'].is_linked and nd.inputs['Value'].links[0].from_node.type == 'CAMERA': nd.inputs['From Min'].default_value += 60; nd.inputs['From Max'].default_value += 500
    p, l = Vector(p), Vector(l)
    CAM.location = p; cd.lens = lens; CAM.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    if town: town.matrix_world = CAM.matrix_world.copy(); bpy.context.view_layer.update()
    f = os.path.join(out, name.replace('/', '_')); sc.render.filepath = f + '.exr'; bpy.ops.render.render(write_still=True); t2 = time.time()
    ind = look.indoors(sc, p.lerp(l, min(1, 3 / (l - p).length)), p.z - 1.5) if not hi or 'overhead' in name else False
    paint.paint(f + '.exr', f + '.jpg', fr, mood=mood, zscale=4 if hi else 1, mist=0.2, indoor=ind)
    if '--keep' not in A: os.remove(f + '.exr')
    print(name, 'indoor' if ind else '', round(t2 - t1, 1), round(time.time() - t2, 1), flush=True)
