"""Render bookmark views from a saved town.blend (much faster than rebuilding the town):

    python blender/town/render_views.py town.blend OUTDIR town/main_avenue,town/plaza_south [--res 540] [--aerial]
        [--frame 36] [--sky bokashi|dawn|snow|night|none] [--mist 0.35] [--snow] [--season summer|autumn] [--night] [--rain] [--clip 1-72] [--birds 2]

Each view renders the EXR passes with the bookmark camera, then the ink pass (lines, washes, paper, print sky).
The people turn to the object 'cam', so 'cam' is moved onto the bookmark camera first.
"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
blend, out, views = argv[0], argv[1], [v for v in argv[2].split(',') if v]
res = int(opt('--res', 540)); aerial = '--aerial' in argv; snow = '--snow' in argv; sky = opt('--sky', 'snow' if snow else 'night' if '--night' in argv else 'rain' if '--rain' in argv else 'bokashi'); sky = None if sky == 'none' else sky
mist = float(opt('--mist', 0.0 if aerial else 0.3)); snow = '--snow' in argv
birds = int(opt('--birds', 2 if sky in ('bokashi', 'dawn') else 0))  # skeins of geese in the open sky
bpy.ops.wm.open_mainfile(filepath=blend)
import ink_post
sc = bpy.context.scene
import seasons
if snow: seasons.snow(1.0)
if opt('--season'): seasons.season(opt('--season'))
night = '--night' in argv
if '--rain' in argv: seasons.rain()
if night: seasons.night(1.0)
if aerial:  # aerials see kilometres: push the distance fog back
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for nd in m.node_tree.nodes:
            if nd.type == 'MAP_RANGE' and nd.inputs['Value'].is_linked and nd.inputs['Value'].links[0].from_node.type == 'CAMERA':
                nd.inputs['From Min'].default_value += 250; nd.inputs['From Max'].default_value += 2600
    sc.render.resolution_x, sc.render.resolution_y = res * 16 // 9, res
else:
    sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9
sc.cycles.samples = int(opt('--samples', 6)); sc.render.use_freestyle = False; sc.cycles.transparent_max_bounces = 48
vl = sc.view_layers[0]; vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'
os.makedirs(out, exist_ok=True)
for spec in (opt('--look') or '').split(';'):  # ad-hoc views: name=x,y,z,tx,ty,tz,lens (absolute heights)
    if not spec: continue
    from mathutils import Vector
    name, nums = spec.split('='); x, y, z, tx, ty, tz, lens = map(float, nums.split(','))
    cd = bpy.data.cameras.new('BM ' + name); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24 * 16 / 9 * 0.62; cd.lens = lens; cd.clip_end = 8000
    co = bpy.data.objects.new('BM ' + name, cd); sc.collection.objects.link(co); co.location = (x, y, z)
    co.rotation_euler = (Vector((tx, ty, tz)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
    views.append(name)
for v in views:
    cam = bpy.data.objects['BM ' + v]
    if aerial: cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36
    sc.camera = cam
    if 'cam' in bpy.data.objects: bpy.data.objects['cam'].animation_data_clear()
    clip = opt('--clip')  # e.g. 1-72: an animated clip (people walk, boats drift, the camera moves), then an mp4
    frames = range(int(clip.split('-')[0]), int(clip.split('-')[1]) + 1) if clip else [int(opt('--frame', 1 if aerial else 36))]
    for f in frames:
        sc.frame_set(f)
        if 'cam' in bpy.data.objects: bpy.data.objects['cam'].matrix_world = cam.matrix_world.copy()
        bpy.context.view_layer.update()
        base = f'{out}/{v.split("/")[-1]}' + (f'/{f:04d}' if clip else '')
        os.makedirs(os.path.dirname(base), exist_ok=True)
        ex = base + '.exr'; sc.render.filepath = ex; bpy.ops.render.render(write_still=True)
        ink_post.ink(ex, base + '.jpg', f, zscale=14.0 if aerial else 1.0, sky=sky, mist=mist, snow=0.8 if snow else 0.0, birds=birds, rain=1.0 if '--rain' in argv else 0.0)
        if '--keep-exr' not in argv: os.remove(ex)
    if clip:
        import subprocess
        d = f'{out}/{v.split("/")[-1]}'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(sc.render.fps), '-start_number', str(frames[0]), '-i', f'{d}/%04d.jpg',
                                                         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', d + '.mp4'], check=False)
    print('done', v, flush=True)
