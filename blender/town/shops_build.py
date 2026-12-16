"""Rebuild every shop model (open fronts with interiors) into one .blend: python blender/town/shops_build.py OUT.blend
Meshes of each shop are joined by material so the library stays small enough to append into a saved town (shops_swap.py)."""
import sys
import os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.path.insert(0, H)
from inklib import *
import districts, models
names=[k for k in districts.BUILDINGS if k.startswith('shop_')]
root=bpy.data.collections.new('ShopLib'); sc.collection.children.link(root)
for n in names:
    fn, kw = districts.BUILDINGS[n][0], districts.BUILDINGS[n][1]
    with Capture() as cp: fn(**kw)
    objs=[o for o in cp.objs]
    # join the meshes of a shop by material (a few dozen objects instead of hundreds), so the town file stays light
    bymat={}; bpy.context.view_layer.update()
    for o in objs:
        if o.type=='MESH' and o.data.materials and not o.name.startswith('noline'):
            bymat.setdefault(o.data.materials[0].name, []).append(o)
    keep=[o for o in objs if o.type!='MESH' or not o.data.materials or o.name.startswith('noline')]
    for mn, group in bymat.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in group:
            if o.parent: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
            o.select_set(True)
        bpy.context.view_layer.objects.active=group[0]
        if len(group)>1: bpy.ops.object.join()
        group[0].name=f'{n}_{mn}'; keep.append(group[0])
    keep=[o for o in keep if o.name in bpy.data.objects and o.type!='EMPTY']
    col=models.to_collection('lib_'+n, keep); root.children.link(col)
i=0
for o in bpy.data.objects:
    if o.type=='MESH': o.pass_index = (20000 + i % 10000) if o.name.startswith(('noline','petal')) else (1 + i % 19000); i+=1
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1 if '--' in sys.argv else 1])
print('shops',len(names),'objects',len(bpy.data.objects))
