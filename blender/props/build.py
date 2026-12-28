"""Build the prop library into one .blend and render a catalogue.

    python blender/props/build.py --out DIR [--only koban_tray,bucket] [--res 420] [--no-render]

DIR/props_library.blend   every prop in its own collection 'prop: <name>', marked as an asset (tags = category),
                          laid out in rows by category so the whole library can be browsed in the viewport
DIR/thumbs/<name>.jpg     3/4 view of each prop through the ink pass
DIR/catalogue.jpg         contact sheet of all the thumbnails with names, by category

To use a prop in a set or the town: link or append the collection 'prop: <name>' from props_library.blend and instance it
(File > Link, or drag it from the Asset Browser after adding DIR as an asset library). Sizes are real, in metres.
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(k, d=None): return ARGV[ARGV.index(k) + 1] if k in ARGV else d
from inklib import *      # resets Blender to an empty scene
import library as L
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'film'))
import look, paint
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

OUT = opt('--out', 'blender/out/props'); RES = int(opt('--res', 420)); only = [s for s in (opt('--only') or '').split(',') if s]; PART, PARTS = map(int, opt('--part', '0/1').split('/'))     # --part 0/3 renders every third thumbnail (run three at once)
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- build
cols = {}
x_at = {c: 0.0 for c in L.CATS}
for name, (fn, cat, note) in L.PROPS.items():
    if (only and name not in only) or (list(L.PROPS).index(name) % PARTS != PART): continue
    with Capture() as cp: fn()
    col = bpy.data.collections.new('prop: ' + name); sc.collection.children.link(col)
    for o in cp.objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    tops = [o for o in cp.objs if o.parent is None]
    mins = np.array([1e9] * 3); maxs = -mins
    bpy.context.view_layer.update()
    for o in cp.objs:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c); mins = np.minimum(mins, v); maxs = np.maximum(maxs, v)
    col['bbox'] = list(mins) + list(maxs); col['category'] = cat; col['note'] = note
    try:
        col.asset_mark(); col.asset_data.description = note; col.asset_data.tags.new(cat)
    except Exception as e:  # asset API missing in very old builds: the collections still work
        print('asset mark failed', e)
    cols[name] = (col, tops, mins, maxs, cat)
print('props built', len(cols), flush=True)

# ---------------------------------------------------------------- render settings (as inklib.finish)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(opt('--samples', 8)); sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 64; sc.cycles.use_adaptive_sampling = False; sc.cycles.filter_width = 1.2
sc.view_settings.view_transform = 'Standard'; sc.render.use_freestyle = False
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(PAPER), 1)
vl = sc.view_layers[0]; look.passes(sc)
for i, ob in enumerate([o for o in bpy.data.objects if o.type == 'MESH']): ob.pass_index = 20000 + i % 10000 if ob.name.startswith('noline') else 1 + i % 19000
floor = box('prop_floor', (0, 0, -0.051), (400, 400, 0.1), ink('prop_floor', (0.93, 0.885, 0.79), shade=0.0, wash=0.05), cname='Floor'); floor.pass_index = 19050; look.light(sc, 'day'); world.light_settings.distance = 0.25
cd = bpy.data.cameras.new('prop_cam'); cd.lens = 50; cd.clip_start = 0.002; cd.clip_end = 200
cam = bpy.data.objects.new('prop_cam', cd); sc.collection.objects.link(cam); sc.camera = cam

def solo(name):
    for n, (col, *_r) in cols.items():
        vl.layer_collection.children[col.name].exclude = (n != name)

def frame(mins, maxs, view):
    c = (mins + maxs) / 2; r = max(0.02, np.linalg.norm(maxs - mins) / 2)
    if view == 'three_quarter':
        d = Vector((-0.55, -1.0, 0.62)).normalized(); cd.type = 'PERSP'
        dist = r / math.sin(math.atan(18 / cd.lens)) * 1.02
        cam.location = Vector(c) + d * dist
    else:  # flat front view for cut-outs
        cd.type = 'ORTHO'; ext = maxs - mins; cd.ortho_scale = max(ext[0], ext[2]) * 1.08 + 0.004
        cam.location = Vector((c[0], mins[1] - 1.0 - ext[1], c[2])); d = Vector((0, -1, 0))
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()

def shot(name, view, path_jpg, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    ex = path_jpg[:-4] + '.exr'; sc.render.filepath = ex; bpy.ops.render.render(write_still=True)
    paint.paint(ex, path_jpg, 0); os.remove(ex)

if '--no-render' not in ARGV:
    os.makedirs(f'{OUT}/thumbs', exist_ok=True)
    for name, (col, tops, mins, maxs, cat) in cols.items():
        solo(name)
        frame(mins, maxs, 'three_quarter'); shot(name, '3q', f'{OUT}/thumbs/{name}.jpg', RES, RES)
        print('rendered', name, flush=True)
    for n, (col, *_r) in cols.items(): vl.layer_collection.children[col.name].exclude = False

    # catalogue sheet (of every thumbnail there is, so parts rendered side by side end up on one sheet)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18); big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    except OSError: font = big = ImageFont.load_default()
    T = 260; per = 8; rows = []
    for cat in L.CATS:
        names = [n for n, v in L.PROPS.items() if v[1] == cat and os.path.exists(f'{OUT}/thumbs/{n}.jpg')]
        if not names: continue
        rows.append(('h', cat))
        for i in range(0, len(names), per): rows.append(('r', names[i:i + per]))
    H = sum(50 if k == 'h' else T + 30 for k, _ in rows) + 20
    sheet = Image.new('RGB', (per * T + 20, H), (239, 231, 213)); dr = ImageDraw.Draw(sheet); y = 10
    for kind, v in rows:
        if kind == 'h':
            dr.text((14, y + 8), v.upper() + f'  ({sum(1 for x in L.PROPS.values() if x[1] == v)})', fill=(40, 36, 32), font=big); y += 50; continue
        for i, n in enumerate(v):
            t = Image.open(f'{OUT}/thumbs/{n}.jpg').resize((T - 10, T - 10)); sheet.paste(t, (10 + i * T, y))
            dr.text((14 + i * T, y + T - 6), n.replace('_', ' '), fill=(40, 36, 32), font=font)
        y += T + 30
    sheet.save(f'{OUT}/catalogue.jpg', quality=88)

# lay the library out in rows by category for browsing in the viewport, then save
for r, cat in enumerate(L.CATS):
    x = 0.0
    for name, (col, tops, mins, maxs, c) in cols.items():
        if c != cat: continue
        w = maxs[0] - mins[0]
        for o in tops: o.location.x += x - mins[0]; o.location.y += r * 4.0
        col.instance_offset = (x + w / 2, (mins[1] + maxs[1]) / 2 + r * 4.0, 0.0)  # instances stand on the prop's own centre
        x += w + 0.4
bpy.data.objects.remove(floor)
if PARTS == 1 and not only: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{OUT}/props_library.blend'))
print('saved', f'{OUT}/props_library.blend', len(cols), 'props', flush=True)
