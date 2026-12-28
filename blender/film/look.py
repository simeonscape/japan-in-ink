"""The painted look of the filmed town, set up on an opened town.blend right before rendering (film.py, views.py):

    import look, paint
    look.light(sc, mood)          # once per file, after seasons.*: sun or moon, light passes
    look.passes(sc)               # EXR passes paint.py needs
    paint.paint(exr, jpg, frame, mood=mood, ...)

The town's materials are flat ink colours (emission). Here each of them also gets a plain white diffuse layer, which Cycles
writes into a pass of its own. So paint.py knows for every pixel how much sun falls on it, and paints sun and shade as two
washes, without a single lamp touching the ink colours. This module never imports inklib (that would wipe the open file)."""
import bpy, math
from mathutils import Vector
SUN = {'day': Vector((-0.56, -0.46, 0.60)), 'night': Vector((0.50, -0.42, 0.66)), 'rain': Vector((-0.2, -0.3, 1.0)), 'snow': Vector((-0.62, -0.50, 0.42))}
FLAT = ('crowd_shadow', 't_petal', 't_ripple', 'smoke', 'steam', 'spray', 'flame')       # never take sun or shade
PALE = ('t_lime', 't_palewood', 't_tatami', 't_silk', 't_sak', 't_umeA', 't_shoji', 'petal', 'v2_shoji', 'lampglow', 'lamp_')       # light shines through these: shade takes them only half way
FAR = ('t_mtn', 'v2_fuji', 'v2_far', 'v2_mid', 'v2_side', 't_isle', 'mtfar', 'mtmid')   # painted backdrops

def sun_dir(mood): return SUN.get(mood, SUN['day']).normalized()

def light(sc, mood='day'):
    n = 0
    for m in bpy.data.materials:
        if not m.node_tree or m.get('v2_lit'): continue
        m['v2_lit'] = 1; m.cycles.emission_sampling = 'NONE'; N, L = m.node_tree.nodes, m.node_tree.links
        flat = m.name.startswith(FLAT + FAR) or '_sh' in m.name
        glow = any(nd.label == 'glow' for nd in N); card = any(nd.type == 'TEX_IMAGE' for nd in N) and any(nd.type == 'BSDF_TRANSPARENT' for nd in N)
        for em in [x for x in N if x.type == 'EMISSION']:
            if not em.outputs[0].is_linked: continue
            st = em.inputs['Strength']      # painted colours are for the camera only: they must not light the street
            if not st.is_linked:
                lp = N.new('ShaderNodeLightPath'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = st.default_value
                L.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); L.new(mu.outputs[0], st)
            if flat or glow: continue
            tos = [l.to_socket for l in em.outputs[0].links]; df = N.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0.5, 0.5, 0.5, 1) if m.name.startswith(PALE) else (1, 1, 1, 1); ad = N.new('ShaderNodeAddShader')
            if card: nv = N.new('ShaderNodeCombineXYZ'); [setattr(nv.inputs[i], 'default_value', sun_dir(mood)[i]) for i in range(3)]; L.new(nv.outputs[0], df.inputs['Normal'])   # a drawn person turns to the camera: sun or cast shadow, never the tilt of the card
            L.new(em.outputs[0], ad.inputs[0]); L.new(df.outputs[0], ad.inputs[1])
            for t in tos: L.new(ad.outputs[0], t)
            n += 1
        for r in [x for x in N if x.type == 'MAP_RANGE' and x.inputs['Value'].is_linked]:   # the sun that used to be painted into the colours is turned down
            f = r.inputs['Value'].links[0].from_node
            if f.type == 'VECT_MATH' and f.operation == 'DOT_PRODUCT' and r.inputs['To Min'].default_value > 0.2: r.inputs['To Min'].default_value = 1 - (1 - r.inputs['To Min'].default_value) * 0.35
    for m in bpy.data.materials:   # the materials' own fade to paper hides far hills: turned down, paint.py lays the haze of the hour over them
        for r in (m.node_tree.nodes if m.node_tree and not m.get('v2_far') else ()):
            if r.type == 'MAP_RANGE' and r.inputs['Value'].is_linked and r.inputs['Value'].links[0].from_node.type == 'CAMERA': r.inputs['To Max'].default_value *= 0.35
        m['v2_far'] = 1
    old = bpy.data.objects.get('v2_sun')
    if old: bpy.data.objects.remove(old)
    ld = bpy.data.lights.new('v2_sun', 'SUN'); ld.energy = math.pi; ld.angle = 0.006; lo = bpy.data.objects.new('v2_sun', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = sun_dir(mood).to_track_quat('Z', 'Y').to_euler()
    w = sc.world
    if w: w.cycles_visibility.diffuse = False; w.cycles.sampling_method = 'NONE'; w.light_settings.distance = 1.4
    sc.cycles.use_light_tree = False; sc.cycles.max_bounces = 0
    print('light', mood, 'on', n, 'materials', flush=True)

def passes(sc):
    vl = sc.view_layers[0]; sc.cycles.min_transparent_bounces = 32   # smoke would turn to sand if rays were allowed to give up in it
    for p in ('z', 'normal', 'object_index', 'emit', 'diffuse_direct', 'diffuse_color', 'environment', 'ambient_occlusion'): setattr(vl, 'use_pass_' + p, True)
    ims = sc.render.image_settings; ims.media_type = 'MULTI_LAYER_IMAGE'; ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'

def indoors(sc, spot, z):
    """Is this spot under a roof? (rooms, shops, tents: the paint pass then uses soft room light)"""
    dg = bpy.context.evaluated_depsgraph_get(); hits = 0
    for dx, dy in ((0, 0), (0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7)):
        o = Vector((spot[0] + dx, spot[1] + dy, z + 1.7)); up = Vector((0, 0, 1)); left = 7.0
        for _ in range(6):
            ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, up, distance=left)
            if not ok: break
            nm = ob.name if ob else ''
            if any(k in nm for k in ('crowd', 'cast_', 'brolly', 'petal', 'leaf', 'pine', 'sak', 'noline_tr_')): left -= (loc - o).length + 0.02; o = loc + up * 0.02; continue
            hits += 1; break
    return hits >= 3
