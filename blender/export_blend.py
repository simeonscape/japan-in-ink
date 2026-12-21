# Build one set (empty set + demo cast + one camera per named angle) and save it as a .blend for opening in Blender.
# usage: python blender/export_blend.py <set> <out_dir>   (then blender/merge_blend.py <out_dir> joins all sets into one file)
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'sets'))
S, OUTD = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], '--frames', '72']
import inklib
inklib.SPR = os.path.join(OUTD, 'sprites')
if hasattr(inklib, 'PLATES'): inklib.PLATES = os.path.join(OUTD, 'plates')
mod = importlib.import_module(S)
import bpy
from mathutils import Vector
from inklib import sc, srgb, PAPER, NF, FPS

mod.build()
if getattr(mod, 'cast', None): mod.cast(list(mod.SHOTS)[0])
# remove the single animated camera of the kit and make one camera per angle, switched by timeline markers
old = bpy.data.objects.get('cam')
cams = bpy.data.collections.new('Cameras'); sc.collection.children.link(cams)
shots = list(mod.SHOTS.items())
for i, (name, keys) in enumerate(shots):
    cd = bpy.data.cameras.new('CAM_' + name); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = old.data.sensor_height; cd.clip_end = 2000
    co = bpy.data.objects.new('CAM_' + name, cd); cams.objects.link(co)
    f0 = 1 + i * NF
    for k in keys:
        t, loc, tgt = k[:3]; f = f0 + round(t * (NF - 1))
        co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_euler', frame=f)
        cd.lens = k[3] if len(k) > 3 else 26; cd.keyframe_insert('lens', frame=f)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = co
    if i == 0: sc.camera = co
bpy.data.objects.remove(old)
sc.frame_start, sc.frame_end = 1, NF * len(shots)
sc.name = S
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new(S + '_paper'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb(PAPER), 1)
# Freestyle ink lines for F12 renders inside Blender (the repo's fast ink pass is used for the real clips)
sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'RELATIVE'
vl = sc.view_layers[0]; fs = vl.freestyle_settings; fs.crease_angle = 2.6
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('ink')
ls.select_by_collection = True; ls.collection = bpy.data.collections.get('Chars'); ls.collection_negation = 'EXCLUSIVE'
if ls.collection is None: ls.select_by_collection = False
st = ls.linestyle or bpy.data.linestyles.new('ink'); ls.linestyle = st; st.color = (0.12, 0.11, 0.10); st.thickness = 1.6
os.makedirs(os.path.join(OUTD, 'parts'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTD, 'parts', S + '.blend'))
print('SAVED', S, len(bpy.data.objects), 'objects')
