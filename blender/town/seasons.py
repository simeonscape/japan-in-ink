"""Season switches for a built (or saved) town. Snow: every upward-facing surface (roofs, ground, the tops of pine pads
and walls) turns white, as in Hiroshige's snow prints; water and people stay as they are. Works on any scene that uses the
ink materials (emission + distance fog), so it can be applied to a saved town.blend before rendering:

    import seasons; seasons.snow(1.0)
"""
import bpy
def srgb(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)  # (not imported from inklib: importing it resets the open file)

SKIP = ('noline_crowd', 'crowd_shadow', 'water', 'pond', 'river', 'sea', 'moat', 'ripple', 'sky', 'mtn', 'ridge', 'redmat', 'sail', 'seam')

def snow(amount=1.0, white=(0.915, 0.93, 0.955)):
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree or any(k in m.name.lower() for k in SKIP): continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        if any(nd.label == 'snow' for nd in N): continue
        fog = next((nd for nd in N if nd.type == 'MIX' and nd.inputs['Factor'].is_linked and nd.inputs['Factor'].links[0].from_node.type == 'MAP_RANGE'
                    and nd.inputs['Factor'].links[0].from_node.inputs['Value'].is_linked and nd.inputs['Factor'].links[0].from_node.inputs['Value'].links[0].from_node.type == 'CAMERA'), None)
        if fog is None or not fog.inputs['A'].is_linked: continue
        src = fog.inputs['A'].links[0].from_socket
        geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3
        tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], nz.inputs['Vector'])
        add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.25; L.new(nz.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.40; mr.inputs['From Max'].default_value = 0.66; mr.inputs['To Max'].default_value = amount
        mr.interpolation_type = 'SMOOTHSTEP'; L.new(add.outputs[0], mr.inputs['Value'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.label = 'snow'; L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs['A'])
        mx.inputs['B'].default_value = (*srgb(white), 1); L.new(mx.outputs['Result'], fog.inputs['A']); n += 1
    # fewer people out in the snow, and most of them under umbrellas, straw hats or straw rain capes
    import random
    r = random.Random(5); WARM = {'walk': ['woman_umbrella', 'man_umbrella', 'samurai_janome', 'samurai_kasa', 'farmer_mino', 'traveller', 'pilgrim', 'woman_umbrella'],
                                  'stand': ['woman_umbrella', 'man_umbrella', 'farmer_mino', 'traveller', 'woman_umbrella']}
    cols = {c.name: c for c in bpy.data.collections if c.name.startswith('crowd_')}; nh = 0
    for ob in bpy.data.objects:
        ic = ob.instance_collection if ob.instance_type == 'COLLECTION' else None
        if ic is None or not ic.name.startswith('crowd_') or ic.name[6:].startswith(('crow_', 'dog', 'horse', 'kago', 'boatman', 'yakko', 'banner', 'box_bearer', 'mikoshi', 'festival', 'rice_planter')): continue
        if r.random() < 0.4: ob.hide_render = True; nh += 1; continue
        pose = 'walk' if '_walk' in ic.name else 'stand' if ic.name.endswith('_stand') else None
        if pose and r.random() < 0.7:
            for _ in range(4):
                k = r.choice(WARM[pose]); name = f'crowd_{k}_{pose}' + (ic.name[-1] if pose == 'walk' else '')
                if name in cols: ob.instance_collection = cols[name]; break
    print('snow: people kept indoors', nh, flush=True)
    w = bpy.context.scene.world
    if w and w.node_tree: w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb((0.86, 0.86, 0.85)), 1)
    print('snow on', n, 'materials', flush=True)

def rain():
    """A sudden shower: fewer people out, most of the rest under umbrellas, straw hats or straw rain capes (the rain lines are drawn by ink_post)."""
    import random
    r = random.Random(6); WET = {'walk': ['woman_umbrella', 'man_umbrella', 'samurai_janome', 'samurai_kasa', 'farmer_mino', 'man_umbrella', 'woman_umbrella'],
                                 'stand': ['woman_umbrella', 'man_umbrella', 'farmer_mino', 'woman_umbrella']}
    cols = {c.name: c for c in bpy.data.collections if c.name.startswith('crowd_')}; nh = ns = 0
    for ob in bpy.data.objects:
        ic = ob.instance_collection if ob.instance_type == 'COLLECTION' else None
        if ic is None or not ic.name.startswith('crowd_') or ic.name[6:].startswith(('crow_', 'dog', 'horse', 'kago', 'boatman', 'yakko', 'banner', 'box_bearer', 'mikoshi', 'festival', 'rice_planter')): continue
        if r.random() < 0.3: ob.hide_render = True; nh += 1; continue
        pose = 'walk' if '_walk' in ic.name else 'stand' if ic.name.endswith('_stand') else None
        if pose and r.random() < 0.8:
            for _ in range(4):
                k = r.choice(WET[pose]); name = f'crowd_{k}_{pose}' + (ic.name[-1] if pose == 'walk' else '')
                if name in cols: ob.instance_collection = cols[name]; ns += 1; break
    print('rain: indoors', nh, 'under umbrellas or capes', ns, flush=True)

def _rgb(m):
    return next((nd for nd in m.node_tree.nodes if nd.type == 'RGB'), None) if m.use_nodes and m.node_tree else None

SEASON_COLOURS = {  # material name prefix -> colour, per season (spring is how the town is built)
    'summer': {'t_sakA': (0.42, 0.56, 0.40), 't_sakB': (0.52, 0.64, 0.46), 't_umeA': (0.55, 0.66, 0.48), 't_mapA': (0.46, 0.60, 0.40), 't_mapB': (0.56, 0.68, 0.46)},
    'autumn': {'t_sakA': (0.80, 0.50, 0.30), 't_sakB': (0.86, 0.64, 0.36), 't_keyA': (0.76, 0.52, 0.26), 't_keyB': (0.86, 0.68, 0.34), 't_umeA': (0.70, 0.56, 0.36),
               't_mapA': (0.80, 0.22, 0.16), 't_mapB': (0.90, 0.42, 0.20), 't_grass': (0.74, 0.68, 0.48), 't_paddy': (0.82, 0.72, 0.44)},
}

def season(name):
    """'summer' or 'autumn' recolour the leaves (cherry, zelkova, maple, plum, paddies); 'winter' = snow(); 'spring' = as built."""
    if name == 'winter': return snow(1.0)
    cols = SEASON_COLOURS.get(name, {}); n = 0
    for m in bpy.data.materials:
        for pre, c in cols.items():
            if m.name.startswith(pre):
                nd = _rgb(m)
                if nd: nd.outputs[0].default_value = (*srgb(c), 1); n += 1
    print('season', name, n, 'materials', flush=True)

def night(amount=1.0):
    """Evening: every wash sinks into a deep blue dusk, paper lanterns and lit shop fronts glow warm."""
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree: continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        fog = next((nd for nd in N if nd.type == 'MIX' and nd.inputs['Factor'].is_linked and nd.inputs['Factor'].links[0].from_node.type == 'MAP_RANGE'
                    and nd.inputs['Factor'].links[0].from_node.inputs['Value'].is_linked and nd.inputs['Factor'].links[0].from_node.inputs['Value'].links[0].from_node.type == 'CAMERA'), None)
        if any(nd.label == 'night' for nd in N): continue
        if fog is None or not fog.inputs['A'].is_linked:  # mountains and other plain emission: darken the emission itself
            em = next((nd for nd in N if nd.type == 'EMISSION' and nd.inputs['Color'].is_linked), None)
            if em is None or m.name.startswith(('noline_crowd', 'crowd_shadow')): continue
            src = em.inputs['Color'].links[0].from_socket; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.label = 'night'
            mx.inputs['Factor'].default_value = amount; L.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (*srgb((0.32, 0.35, 0.50)), 1); L.new(mx.outputs['Result'], em.inputs['Color']); n += 1
            continue
        glow = any(k in m.name.lower() for k in ('lamp', 'lantern', 'shoji', 'paperlamp', 'noren'))
        src = fog.inputs['A'].links[0].from_socket
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.label = 'night'; mx.inputs['Factor'].default_value = amount
        tint = (1.25, 0.95, 0.62) if glow else (0.34, 0.38, 0.55)
        L.new(src, mx.inputs['A']); mx.inputs['B'].default_value = (*srgb(tint), 1); L.new(mx.outputs['Result'], fog.inputs['A'])
        fog.inputs['B'].default_value = (*srgb((0.30, 0.33, 0.45)), 1); n += 1
    w = bpy.context.scene.world
    if w and w.node_tree: w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb((0.20, 0.22, 0.32)), 1)
    print('night on', n, 'materials', flush=True)
