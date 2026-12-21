import bpy, os, re, sys
P = sys.argv[1] if len(sys.argv) > 1 else 'blender/out/project'
ORDER = [('castle', 'Castle'), ('shrine', 'Shrine'), ('village', 'Village'), ('street', 'Street'), ('room', 'Room'), ('harbour', 'Harbour'),
         ('temple', 'Temple'), ('camp', 'War camp'), ('bamboo', 'Bamboo tea house'), ('pass', 'Mountain pass')]
bpy.ops.wm.read_factory_settings(use_empty=True)
first = bpy.context.scene
for i, (part, title) in enumerate(ORDER):
    with bpy.data.libraries.load(os.path.join(P, 'parts', part + '.blend'), link=False) as (src, dst):
        dst.scenes = [n for n in src.scenes]
    sc = dst.scenes[0]; sc.name = f'{i + 1:02d} {title}'
    # group loose models by name prefix so each building/prop sits in its own collection
    root = bpy.data.collections.new(f'{title} models'); sc.collection.children.link(root)
    groups = {}
    for ob in list(sc.objects):
        if ob.type == 'CAMERA' or any(c.name.startswith(('Chars', 'Cameras')) for c in ob.users_collection): continue
        if ob.parent is not None and ob.parent.name in [o.name for o in sc.objects if o.type != 'EMPTY']: pass
        key = re.match(r'[A-Za-z]+', ob.name.replace('noline_', ''))
        key = key.group(0).lower() if key else 'misc'
        if key not in groups:
            groups[key] = bpy.data.collections.new(f'{title}: {key}'); root.children.link(groups[key])
        olds = list(ob.users_collection); groups[key].objects.link(ob)
        for c in olds: c.objects.unlink(ob)
    for c in list(sc.collection.children):
        if c.name.startswith('World') and not c.objects and not c.children: bpy.data.collections.remove(c)
    print(sc.name, len(groups), 'groups')
bpy.data.scenes.remove(first)
bpy.context.window_manager.windows[0].scene = bpy.data.scenes[0] if bpy.context.window_manager.windows else None
for scr in bpy.data.screens:
    for a in scr.areas:
        for s in a.spaces:
            if s.type == 'VIEW_3D': s.shading.type = 'MATERIAL'; s.clip_end = 2000
out = os.path.join(P, 'japan_in_ink_sets.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
miss = [im.filepath for im in bpy.data.images if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath))]
print('images', len(bpy.data.images), 'missing', miss[:5], 'example', [im.filepath for im in bpy.data.images][:3])
print('scenes', [s.name for s in bpy.data.scenes])
