"""Rebuild every shop model (open fronts with interiors) into one .blend: python blender/town/shops_build.py OUT.blend
town.py builds the same shops itself; this and shops_swap.py only save time when testing shops in a town that is already saved. Meshes of each shop are joined by material so the library stays small enough to append into a saved town (shops_swap.py)."""
import sys
import os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.path.insert(0, H)
from inklib import *
import districts, models
names=[k for k in districts.BUILDINGS if k.startswith('shop_')]
root=bpy.data.collections.new('ShopLib'); sc.collection.children.link(root)
for n in names:
    fn, kw = districts.BUILDINGS[n][0], districts.BUILDINGS[n][1]
    with Capture() as cp: fn(**kw)
    col=models.to_collection('lib_'+n, districts.light(n, cp.objs)); root.children.link(col)
models.sweep(); i=0
for o in bpy.data.objects:
    if o.type=='MESH': o.pass_index = (20000 + i % 10000) if o.name.startswith(('noline','petal')) else (1 + i % 19000); i+=1
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1 if '--' in sys.argv else 1])
print('shops',len(names),'objects',len(bpy.data.objects))
