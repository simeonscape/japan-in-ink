"""Backdrops for the ink engine's town look ("art": "town" in episode.json): one still per scene, rendered from the saved town.

    python blender/town/plates.py town.blend art/town plates.json [--res 2106] [--only rain_street,shop]

plates.json is a list of {"name", "stage": [x, y], "toward": [x, y], "lens": 30, "mood": "day"|"rain"|"night", "clear": 2.5}.
"stage" is the spot on the ground where the engine will stand its painted people; the camera is placed at eye height
(1.6 m), level, so far back along "toward" that a 1.6 m person on the stage is as tall in the plate as the engine draws its
people, with the stage at the engine's ground line (72% down the plate). Townspeople, sprites, street props and dressing
between the camera and the stage (plus `clear` metres behind it) are hidden, so the painted cast is never cut by them.

One mood per run of Blender is applied to the whole town (rain swaps the crowd to umbrellas, night darkens every
material), so the script renders the plates of each mood in a separate Blender process.
"""
import sys, os, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
blend, out, spec = argv[0], argv[1], json.load(open(argv[2]))
only = [s for s in (opt('--only') or '').split(',') if s]
spec = [p for p in spec if not only or p['name'] in only]
mood = opt('--mood')
ENGINE_PH, PERSON_PX, EYE, GROUND_AT = 2496, 540.0, 1.6, 0.72   # engine/ink/stage.js: plate height, person height, ground line
SENSOR_H = 24 * 16 / 9 * 0.62

if mood is None:   # parent: one Blender run per mood
    for m in sorted({p.get('mood', 'day') for p in spec}):
        names = ','.join(p['name'] for p in spec if p.get('mood', 'day') == m)
        subprocess.run([sys.executable, __file__, blend, out, argv[2], '--mood', m, '--only', names] + (['--res', opt('--res')] if opt('--res') else []), check=True)
    sys.exit(0)

import re, bpy
from mathutils import Vector
import numpy as np
bpy.ops.wm.open_mainfile(filepath=blend)
import ink_post, seasons
sc = bpy.context.scene
if mood == 'rain': seasons.rain()
if mood == 'night': seasons.night(1.0)
res = int(opt('--res', 2106)); sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9
sc.cycles.samples = int(opt('--samples', 8)); sc.render.use_freestyle = False; sc.cycles.transparent_max_bounces = 48
vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'
os.makedirs(out, exist_ok=True)
sc.frame_set(int(opt('--frame', 36))); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()

def ground(x, y):
    """The first surface straight down at x, y: right for open streets, squares and decks. Under eaves or roofs give heights
    in plates.json instead (a third number on a spot, "cam_z" / "look_z" for a view)."""
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 300.0)), Vector((0, 0, -1)))
    return loc.z if hit else 0.0

movable = []   # every person, sprite, street prop, tree and bit of dressing: candidates to hide in front of a plate's stage
for c in ('Crowds', 'Chars', 'Dressing', 'Street props', 'Trees', 'Cherry park'):
    col = bpy.data.collections.get(c)
    if col: movable += [o for o in col.all_objects if not o.hide_render]
chars = bpy.data.collections.get('Chars'); chars = set(chars.all_objects) if chars else set()
for o in bpy.data.objects:   # crowd members may sit in sub-collections: any instanced crowd sprite counts
    if o.instance_type == 'COLLECTION' and o.instance_collection and o.instance_collection.name.startswith('crowd_') and not o.hide_render: movable.append(o)
TREE = re.compile(r'^(pine|maple|sakura|leaf|ume|bamboo|keyaki|sugi|willow)')   # trees planted by other passes (river banks, parks)
movable += [o for o in bpy.data.objects if TREE.match(o.name) and o.type in ('EMPTY', 'MESH') and not o.hide_render]
movable = list({o.name: o for o in movable}.values())
P = np.array([o.matrix_world.translation[:2] for o in movable])

def spot_info(cam, spots):
    """Where each named spot lands in the plate: foot (u, v from the top, 0-1), the height of a 1.6 m person as a share of
    the plate height, and the depth along the view, for the engine to stand and scale its painted people there."""
    from bpy_extras.object_utils import world_to_camera_view
    out = {}; fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    for k, sp in spots.items():
        x, y = sp[:2]; z = sp[2] if len(sp) > 2 else ground(x, y)   # a third number gives the ground height (bridge decks)
        f = world_to_camera_view(sc, cam, Vector((x, y, z))); h = world_to_camera_view(sc, cam, Vector((x, y, z + EYE)))
        out[k] = {'u': round(f.x, 4), 'v': round(1 - f.y, 4), 'h': round(h.y - f.y, 4), 'depth': round((Vector((x, y, z + 0.8)) - cam.location).dot(fwd), 2)}
    return out

for p in spec:
    lens = p.get('lens', 30.0); fpx = (ENGINE_PH / 2) * lens / (SENSOR_H / 2)
    cd = bpy.data.cameras.new('plate ' + p['name']); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = SENSOR_H; cd.lens = lens; cd.clip_end = 8000; cd.clip_start = 0.1
    cam = bpy.data.objects.new('plate ' + p['name'], cd); sc.collection.objects.link(cam)
    if 'cam' in p:   # a free view: camera and target in metres, heights above the ground under each; people stand on named spots
        cx, cy, ch = p['cam']; tx, ty, th = p['look']; d = 0.0
        cam.location = (cx, cy, p['cam_z'] + ch if 'cam_z' in p else ground(cx, cy) + ch); look = Vector((tx, ty, p['look_z'] + th if 'look_z' in p else ground(tx, ty) + th))
        eye = np.array([cx, cy]); hide = []
        for k, xy in p.get('spots', {}).items():   # clear the spot itself and the line of sight to it
            sp = np.array(xy[:2], float); v = sp - eye; L = np.linalg.norm(v); v = v / max(L, 1e-6); rel = P - eye; al = rel @ v; sd = np.abs(rel @ np.array([-v[1], v[0]]))
            near = np.linalg.norm(P - sp, axis=1) < p.get('clear', 1.4)
            hide += [movable[i] for i in np.nonzero(near | ((al > 0) & (al < L) & (sd < 0.7)))[0]]
        for x, y, r in p.get('keep_clear', []): hide += [movable[i] for i in np.nonzero(np.linalg.norm(P - np.array([x, y]), axis=1) < r)[0]]
    else:
        d = fpx * EYE / PERSON_PX   # metres from camera to the stage: a 1.6 m person there is PERSON_PX tall
        st = np.array(p['stage'], float); u = np.array(p['toward'], float) - st; u /= np.linalg.norm(u); n = np.array([-u[1], u[0]])
        eye = st - u * d; zg = ground(*st); ze = zg + EYE
        # hide everything standing in the wedge from the camera to just behind the stage (sprites, props, dressing)
        rel = P - eye; along = rel @ u; side = np.abs(rel @ n); half = (along + 1.0) * (SENSOR_H / 2 * 9 / 16 * 1.3) / lens + 1.2
        hide = [movable[i] for i in np.nonzero((along > -1.5) & (along < d + p.get('clear', 2.5)) & (side < half))[0]]
        # level camera: the horizon is the middle of the plate and feet d metres away sit EYE * fpx / d = PERSON_PX below it,
        # 0.5 + 540 / 2496 = 72% down: the engine's ground line
        cam.location = (eye[0], eye[1], ze)
        look = Vector((st[0] + u[0] * 50, st[1] + u[1] * 50, ze))
    hide += [o for o in chars if not o.hide_render]   # the sets' hand-placed people would stand where the cast goes
    hide = list({o.name: o for o in hide}.values())
    for o in hide: o.hide_render = True
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    if 'cam' in bpy.data.objects:
        bpy.data.objects['cam'].animation_data_clear(); bpy.data.objects['cam'].matrix_world = cam.matrix_world.copy()
    bpy.context.view_layer.update()
    ex = os.path.join(out, p['name'] + '.exr'); sc.render.filepath = ex; bpy.ops.render.render(write_still=True)
    sky = {'rain': 'rain', 'night': 'night'}.get(mood, p.get('sky', 'bokashi'))
    jpg = os.path.join(out, p['name'] + '.jpg')
    ink_post.ink(ex, jpg, sc.frame_current, sky=sky, mist=p.get('mist', 0.25), birds=p.get('birds', 0), rain=1.0 if mood == 'rain' else 0.0)
    if p.get('spots'):   # spots for the engine, and the parts of the town nearer than the cast as a foreground layer drawn over them
        info = spot_info(cam, p['spots']); json.dump({'spots': info, 'lens': lens}, open(os.path.join(out, p['name'] + '.json'), 'w'), indent=1)
        from PIL import Image, ImageFilter
        z = ink_post.load(ex)[1]; z = z[..., 0] if z.ndim == 3 else z
        near = min(v['depth'] for v in info.values()) - p.get('fg_gap', 0.8)
        m = Image.fromarray(((z < near) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
        im = Image.open(jpg).convert('RGBA'); im.putalpha(m.resize(im.size)); fgp = os.path.join(out, p['name'] + '_fg.png')
        if np.asarray(m).max() > 0: im.save(fgp)
        elif os.path.exists(fgp): os.remove(fgp)
    os.remove(ex)
    for o in hide: o.hide_render = False
    print('plate', p['name'], 'camera', [round(v, 1) for v in cam.location], 'stage', round(d, 1), 'm away, hid', len(hide), flush=True)
