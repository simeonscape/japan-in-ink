"""Fast clean-up for full towns. Imports only bpy, so it is safe in a process that opened a saved town."""
import bpy

def drop(objs):
    """Remove many objects at once. Blender's own ways (objects.remove, batch_remove) search the whole town for users of each
    one, half an hour in all; here they are first taken out of every collection and family, then freed without a search."""
    S = set(objs); meshes = {o.data for o in S if o.type == 'MESH'}
    for c in [bpy.context.scene.collection, *bpy.data.collections]:
        for o in [o for o in c.objects if o in S]: c.objects.unlink(o)
    for o in S: o.parent = None
    len(bpy.context.view_layer.objects)   # lets the view layer forget them
    for o in S: bpy.data.objects.remove(o, do_unlink=False, do_ui_user=False)
    for me in meshes:
        if me.users == 0: bpy.data.meshes.remove(me, do_unlink=False, do_ui_user=False)
