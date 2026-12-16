"""Example: dress one town view for a Short. Props come from the prop library, the cast from the town's own sprite library,
then the crowd clears room round them (declutter with the 'Short_set' collection as an obstacle).

    python blender/town/short_scene.py town.blend props_library.blend out.blend [town/main_avenue,...]

The scene here: on the main avenue a sake merchant shows a samurai the barrels he is delivering, with rice bales, an
open money chest and a water seller's buckets set down beside them. Change SCENE for another Short: (prop or cast, x, y,
turn in degrees). Render it with render_views.py out.blend OUTDIR town/main_avenue.
"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
town, props, out = argv[0], argv[1], argv[2]

SCENE = [  # props: name in the prop library; cast: 'cast:<kind>:<pose>' from the town's crowd sprites, facing +x or -x
    ('sake_barrel', 1.9, 104.6, 0), ('sake_barrel', 2.5, 105.4, 30), ('sake_barrel', 1.7, 105.6, 70),
    ('rice_bales', -2.3, 106.0, 90), ('money_chest_open', 0.35, 103.6, 10), ('shoulder_buckets', -1.6, 109.0, 80),
    ('cast:merchant:talk', 1.05, 103.4, -1), ('cast:samurai:stand', -0.35, 103.3, 1),
]

bpy.ops.wm.open_mainfile(filepath=town)
sc = bpy.context.scene
col = bpy.data.collections.new('Short_set'); sc.collection.children.link(col)
need = sorted({n for n, *_ in SCENE if not n.startswith('cast:')})
with bpy.data.libraries.load(props, link=False) as (src, dst):
    dst.collections = ['prop: ' + n for n in need]
cam = bpy.data.objects.get('cam')
for n, x, y, r in SCENE:
    z = 0.02
    if n.startswith('cast:'):
        _, kind, pose = n.split(':'); lib = bpy.data.collections.get(f'crowd_{kind}_{pose}')
        e = bpy.data.objects.new(f'hero_{kind}', None); e.instance_type = 'COLLECTION'; e.instance_collection = lib
        e.location = (x, y, z); e.scale = (1.66,) * 3; e['face'] = (float(r), 0.0, 0.0)
        if cam:
            k = e.constraints.new('LOCKED_TRACK'); k.target = cam; k.track_axis = 'TRACK_NEGATIVE_Y'; k.lock_axis = 'LOCK_Z'
    else:
        e = bpy.data.objects.new(f'short_{n}', None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections['prop: ' + n]
        e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(r))
    col.objects.link(e)
for o in bpy.data.objects:  # ink lines need an object index on the new meshes
    if o.type == 'MESH' and o.pass_index == 0: o.pass_index = 1 + hash(o.name) % 19000
import declutter
views = [v for v in (argv[3].split(',') if len(argv) > 3 else ['town/main_avenue'])]
eyes = []
for v in views:  # every camera of the Short keeps a clear view of the set
    co = bpy.data.objects.get('BM ' + v)
    if co: eyes.append(tuple(co.location[:2]))
declutter.resolve(sc, avoid=['Short_set'], sight_from=eyes)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
print('saved', out)
