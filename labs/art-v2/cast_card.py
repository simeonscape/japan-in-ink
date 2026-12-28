"""The shot's own character: a card that plays <pose>_0001..0024.png (canvas 2:3, feet 40/1500 above the lower edge), always turned to
the camera, walking in a straight line between two spots. Used for both looks, so only the drawing differs."""
import bpy, os
from mathutils import Vector
def add(sc, folder, pose, at, to, height, mirror, f0, f1):
    img = bpy.data.images.load(os.path.join(folder, f'{pose}_0001.png')); img.source = 'SEQUENCE'
    H = height * 1500 / 1090; W = H / 1.5; z = H * 40 / 1500
    me = bpy.data.meshes.new('cast'); me.from_pydata([(-W / 2, 0, -z), (W / 2, 0, -z), (W / 2, 0, H - z), (-W / 2, 0, H - z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new().data
    for i, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = (1 - u if mirror else u, v)
    m = bpy.data.materials.new('cast'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out, tx, em, tr, mx = (N.new('ShaderNode' + k) for k in ('OutputMaterial', 'TexImage', 'Emission', 'BsdfTransparent', 'MixShader'))
    tx.image = img; tx.interpolation = 'Cubic'; iu = tx.image_user; iu.frame_duration = 24; iu.use_cyclic = True; iu.use_auto_refresh = True; iu.frame_start = 1
    L.new(tx.outputs['Color'], em.inputs['Color']); L.new(tx.outputs['Alpha'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    me.materials.append(m); ob = bpy.data.objects.new('cast', me); sc.collection.objects.link(ob); ob.pass_index = 32000
    g = lambda p: -0.015
    for f, p in ((f0, at), (f1, to)): ob.location = (p[0], p[1], g(p)); ob.keyframe_insert('location', frame=f)
    act = ob.animation_data.action
    for fc in (act.fcurves if hasattr(act, 'fcurves') else [c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves]):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    con = ob.constraints.new('LOCKED_TRACK'); con.target = bpy.data.objects['cam']; con.track_axis = 'TRACK_NEGATIVE_Y'; con.lock_axis = 'LOCK_Z'; return ob
