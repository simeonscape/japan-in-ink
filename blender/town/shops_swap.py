"""Swap the shops of a saved town for a rebuilt shop library: python blender/town/shops_swap.py town.blend shops.blend OUT.blend"""
import sys; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
import bpy, os, time
t=time.time()
bpy.ops.wm.open_mainfile(filepath=A[0]); print('open',round(time.time()-t),flush=True)
old={c.name for c in bpy.data.collections if c.name.startswith('lib_shop_')}
for nm in old: bpy.data.collections[nm].name = 'OLD_'+nm
with bpy.data.libraries.load(A[1], link=False) as (src,dst):
    dst.collections=[n for n in src.collections if n.startswith('lib_shop_')]
print('append',round(time.time()-t),[c.name for c in dst.collections][:3],flush=True)
new={c.name: c for c in dst.collections}
n=0
for o in bpy.data.objects:
    ic=o.instance_collection
    if ic is not None and o.instance_type=='COLLECTION' and ic.name.startswith('OLD_lib_shop_'):
        o.instance_collection=new[ic.name[4:]]; n+=1
lib=bpy.data.collections.get('Library'); print('Library', lib, [c.name for c in bpy.data.collections if 'ibrar' in c.name][:5])
par=[p for p in bpy.data.collections if any(ch.name.startswith('OLD_lib_shop_') for ch in p.children)]
print('parents of old', [p.name for p in par][:3], flush=True)
for p in par:
    for c in new.values(): p.children.link(c)
    for ch in list(p.children):
        if ch.name.startswith('OLD_'): p.children.unlink(ch)
print('retargeted',n,round(time.time()-t),flush=True)
os.makedirs(os.path.dirname(os.path.abspath(A[2])), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=A[2]); print('saved',round(time.time()-t),flush=True)
