"""Remap Java block models to Bedrock material instances and bounded cuboids."""
from collections import Counter
import re

from common import ASSETS, DATA, ENGINE, NS, box, definition, geometry, pack_texture, read, write

FACES = ('north', 'south', 'east', 'west', 'up', 'down')
CARDINAL = 'minecraft:cardinal_direction'
HALF = 'minecraft:vertical_half'
AXIS = NS + 'axis'
PLACE_DIR = {'minecraft:placement_direction': {'enabled_states': [CARDINAL]}}
PLACE_HALF = {'minecraft:placement_position': {'enabled_states': [HALF]}}
HIDDEN = {'part', 'elisar_water', 'elisar_water_flowing'}
EXTRA = {'rift_return': 'riftworld:block/crystal_block_bright'}
GLOWS = {'lab_lamp': 15, 'emergency_lamp': 10, 'cave_glow': 9, 'crystal_cluster': 9,
         'crystal_block_bright': 11, 'carved_basalt_runes': 8, 'portal_helm': 9,
         'portal_lever': 6, 'rift_return': 12, 'elisar_lantern': 14, 'arena_core': 10}


def material_id(loc):
    return 'rw_' + loc.replace('/', '_')


def model_name(value):
    if isinstance(value, list):
        value = value[0]
    return value['model'].split(':')[-1].removeprefix('block/')


def model_file(name):
    return ASSETS / 'models/block' / (name + '.json')


def find_models(name, state):
    if 'variants' in state:
        variants = state['variants']
        default = next((variants[k] for k in ('', 'axis=y', 'facing=north,half=bottom,shape=straight', 'type=bottom',
                                              'facing=north', 'lit=false') if k in variants), next(iter(variants.values())))
        models = [model_name(default)]
    else:
        models = [model_name(part['apply']) for part in state.get('multipart', [])]
        models.sort(key=lambda m: not m.endswith(('_post', '_side')))
    if model_file(name).exists():
        models.insert(0, name)
    return list(dict.fromkeys(models))


def parent_models(model):
    while model:
        yield model
        parent = model.get('parent', '')
        if not parent.startswith(NS) or not model_file(parent.split('/')[-1]).exists():
            break
        model = read(model_file(parent.split('/')[-1]))


def resolve_texture(value, textures, fallback):
    seen = set()
    while value and value.startswith('#') and value not in seen:
        seen.add(value)
        value = textures.get(value[1:])
    if value and value.startswith(NS) and (ASSETS / 'textures' / (value[len(NS):] + '.png')).is_file():
        return value[len(NS):]
    return fallback


def texture_faces(name, textures):
    f = next((t for t in ('block/' + name, 'block/' + re.sub(r'_(slab|stairs|wall|button|fence|fence_gate|pressure_plate)$', '', name),
                          'block/ashlar') if (ASSETS / 'textures' / (t + '.png')).is_file()))
    default = next((loc for key in ('all', 'side', 'texture', 'wall', 'cross', 'end', 'bottom', 'particle', *textures)
                    if (loc := resolve_texture(textures.get(key), textures, None))), f)
    return {face: resolve_texture(textures.get(face, textures.get({'up': 'top', 'down': 'bottom'}.get(face, 'side'),
                                               textures.get('end') if face in ('up', 'down') else None)), textures, default)
            for face in FACES}


def cube(x, y, z, w, h, d, faces=None, rotation=None):
    result = box([x, y, z], [w, h, d])
    # UVs are normalized to a virtual 16px texture, used with material instances.
    result['uv'] = {face: {'uv': [0, 0], 'uv_size': [16, 16], 'material_instance': slot}
                    for face, slot in (faces or {f: f for f in FACES}).items()}
    if rotation:
        result['pivot'], result['rotation'] = rotation
    return result


def java_element(el, textures, faces):
    x, y, z = el['from']
    xx, yy, zz = el['to']
    out = box([x - 8, y, z - 8], [xx - x, yy - y, zz - z])
    default_uv = {'north': [16-xx, 16-yy, 16-x, 16-y], 'south': [x, 16-yy, xx, 16-y],
                  'west': [z, 16-yy, zz, 16-y], 'east': [16-zz, 16-yy, 16-z, 16-y],
                  'up': [x, z, xx, zz], 'down': [x, 16-zz, xx, 16-z]}
    out['uv'] = {}
    for f, d in el.get('faces', {}).items():
        loc = resolve_texture(d['texture'], textures, faces[f])
        faces[material_id(loc)] = loc
        u, v, uu, vv = d.get('uv', default_uv[f])
        out['uv'][f] = {'uv': [u, v], 'uv_size': [uu - u, vv - v], 'material_instance': material_id(loc)}
    if 'rotation' in el:
        r = el['rotation']
        a, b, c = r['origin']
        out['pivot'] = [a - 8, b, c - 8]
        out['rotation'] = [r['angle'] if r['axis'] == axis else 0 for axis in 'xyz']
    return out


def obj_bounds(model):
    """A mobile proxy for a Forge mesh: quantized bounds from the original OBJ."""
    path = ASSETS / model['model'].split(':')[-1]
    verts = [tuple(float(s) for s in line.split()[1:4]) for line in path.read_text().splitlines() if line.startswith('v ')]
    return tuple((min(v[i] for v in verts), max(v[i] for v in verts)) for i in range(3))


def prop_shape(name, bounds):
    # Java block entities may carry props several blocks tall. Keep block collision
    # within one cell and approximate the silhouette with recognisable pieces.
    ((x, xx), (y, yy), (z, zz)) = bounds
    w = min(16, max(4, round((xx - x) * 16)))
    d = min(16, max(4, round((zz - z) * 16)))
    h = min(16, max(3, round((yy - y) * 16)))
    w0, d0 = -w / 2, -d / 2
    if any(k in name for k in ('table', 'bench', 'counter', 'chair', 'stall')):
        seat = max(3, h // 2) if 'chair' in name else h - 2
        cubes = [cube(w0, seat, d0, w, min(2, h-seat), d)]
        cubes += [cube(a, 0, b, 2, seat, 2) for a in (w0, -w0 - 2) for b in (d0, -d0 - 2)]
        if 'chair' in name:
            cubes.append(cube(w0, seat + 2, -d0 - 2, w, h - seat - 2, 2))
        return cubes
    if any(k in name for k in ('lantern', 'chandelier', 'candle')):
        return [cube(-w/4, 0, -d/4, w/2, h, d/2), cube(w0, h*.25, d0, w, h*.5, d)]
    if any(k in name for k in ('shelf', 'rack', 'cupboard')):
        return [cube(w0, i*h/3, d0, w, 1, d) for i in range(3)] + [cube(a, 0, d0, 1, h, d) for a in (w0, -w0-1)]
    if any(k in name for k in ('painting', 'sign', 'door', 'vent')):
        return [cube(w0, 0, 5, w, h, 2)]
    if h > 5:
        return [cube(w0, 0, d0, w, h-2, d), cube(w0+1, h-2, d0+1, w-2, 2, d-2)]
    return [cube(w0, 0, d0, w, h, d)]


def build_blocks(bp, rp):
    stats = Counter()
    states = {p.stem: read(p) for p in sorted((ASSETS / 'blockstates').glob('*.json')) if p.stem not in HIDDEN}
    states.update({name: {'variants': {'': {'model': NS + 'block/' + name}}} for name in EXTRA})
    atlas, catalog = {}, {}
    for name, state in states.items():
        models = [m for n in find_models(name, state) if model_file(n).exists() for m in parent_models(read(model_file(n)))]
        model = models[0] if models else {}
        textures = {k: v for m in reversed(models) for k, v in m.get('textures', {}).items()}
        if name in EXTRA:
            textures['all'] = EXTRA[name]
        faces = texture_faces(name, textures)
        parent = model.get('parent', '').split('/')[-1]
        orient = model.get('loader') == 'forge:obj' or any('facing=' in k for k in state.get('variants', {}))
        render = next((m['render_type'].split(':')[-1] for m in models if 'render_type' in m), 'opaque')
        method = {'translucent': 'blend', 'cutout': 'alpha_test', 'cutout_mipped': 'alpha_test'}.get(render, 'opaque')
        cubes, traits, custom, perms = [], {}, {}, []
        coll = selection = None
        variants = state.get('variants', {})
        is_slab = name.endswith('_slab') or parent == 'slab'
        is_stairs = name.endswith('_stairs') or parent == 'stairs'
        is_door = name.endswith('_door') and name not in ('lab_door', 'elisar_door')
        if is_slab or is_stairs:
            traits.update(PLACE_HALF)
            cubes = [cube(-8, 0, -8, 16, 8, 16)]
            coll = box([-8, 0, -8], [16, 8, 16])
            selection = box([-8, 0, -8], [16, 16 if is_stairs else 8, 16])
            if is_stairs:
                cubes.append(cube(-8, 8, 0, 16, 8, 8))
                orient = True
            if is_slab:
                custom[NS + 'double'] = [False, True]
                stats['slabs'] += 1
        elif is_door or 'trapdoor' in name or name == 'elisar_door' or name == 'lab_door':
            # Native vanilla door behavior is not inherited by custom blocks.
            # Atlas opens these single-cell panels; facing and state persist.
            orient = True
            trap = 'trapdoor' in name
            thin = 3
            cubes = [cube(-8, 0, -8, 16, thin if trap else 16, 16 if trap else thin)]
            coll = selection = box(cubes[0]['origin'], cubes[0]['size'])
            custom[NS + 'open'] = [False, True]
        elif name.endswith(('_fence', '_wall', '_fence_gate')) or name in ('lab_railing', 'castle_bars'):
            cubes = [cube(-2, 0, -2, 4, 16, 4), cube(-8, 5, -1.5, 16, 3, 3), cube(-8, 11, -1.5, 16, 3, 3)]
            coll = selection = box([-8, 0, -2], [16, 16, 4])
            orient = True
        elif name.endswith(('_button', '_pressure_plate')) or parent == 'carpet':
            button = name.endswith('_button')
            cubes = [cube(-3, 0, -2, 6, 2, 4)] if button else [cube(-8, 0, -8, 16, 1, 16)]
            coll = False if button else box([-8, 0, -8], [16, 1, 16])
            selection = box(cubes[0]['origin'], cubes[0]['size'])
        elif parent in ('cross', 'tinted_cross', 'crop') or 'cross' in textures:
            cross_faces = {'north': 'north', 'south': 'south'}
            cubes = [cube(-5.6, 0, 0, 11.2, 16, 0, cross_faces, ([0, 8, 0], [0, a, 0])) for a in (-45, 45)]
            coll, selection, method = False, box([-6, 0, -6], [12, 16, 12]), 'alpha_test'
        elif elements := next((m['elements'] for m in models if m.get('elements')), None):
            cubes = [java_element(el, textures, faces) for el in elements]
            stats['element_models'] += 1
        elif obj := next((m for m in models if m.get('loader') == 'forge:obj'), None):
            cubes = prop_shape(name, obj_bounds(obj))
            stats['mesh_proxies'] += 1
        elif not model.get('parent') or parent not in ('cube_all', 'cube_bottom_top', 'cube_column', 'cube', 'cube_top',
                                                        'leaves', 'orientable', 'orientable_with_bottom'):
            if name in EXTRA or name in ('portal_helm', 'portal_lever', 'capsule_terminal'):
                cubes = [cube(-6, 0, -6, 12, 3, 12), cube(-3, 3, -3, 6, 7, 6), cube(-5, 10, -5, 10, 3, 10)]
            elif 'carpet' in name or name in ('debris', 'dead_moss', 'dirt_pile'):
                cubes = [cube(-8, 0, -8, 16, 1, 16)]
        if name.endswith('_sapling') or name.endswith('_vine') or name in ('elisar_ivy', 'dead_vines'):
            coll, method = False, 'alpha_test'
            if not cubes:
                cubes = [cube(-8, 0, 7, 16, 16, 0, {'north': 'north', 'south': 'south'})]
        if name in GLOWS and name in ('rift_return', 'portal_helm', 'portal_lever'):
            faces['up'] = faces['north'] = 'block/crystal_block_bright'
        description = {'identifier': NS + name}
        if name != 'rift_return':
            description['menu_category'] = {'category': 'construction'}
        materials = {f: {'texture': material_id(loc), 'render_method': method} for f, loc in faces.items()}
        for loc in set(faces.values()):
            key = material_id(loc)
            if key not in atlas:
                atlas[key] = {'textures': pack_texture(rp, loc)}
        if cubes:
            geo_id = 'geometry.riftworld.' + name
            geometry(rp / 'models/blocks' / (name + '.geo.json'), name,
                     [{'name': 'block', 'pivot': [0, 0, 0], 'cubes': cubes}])
        else:
            geo_id = 'minecraft:geometry.full_block'
            stats['full_blocks'] += 1
        materials['*'] = materials['north']
        wood = any(k in name for k in ('planks', '_wood', '_log', 'bookshelf', 'timber'))
        soft = bool(re.search(r'(foliage|grass|leaves|soil|sand|flower|moss|silt|turf|sapling|wheat|fern|vine)', name))
        c = {'minecraft:display_name': 'tile.riftworld:' + name + '.name', 'minecraft:geometry': geo_id, 'minecraft:material_instances': materials,
             'minecraft:destructible_by_mining': {'seconds_to_destroy': .5 if soft else (1.5 if wood else 2)},
             'minecraft:destructible_by_explosion': {'explosion_resistance': 2 if wood or soft else 6},
             'minecraft:loot': 'loot_tables/blocks/' + name + '.json',
             'minecraft:light_dampening': 0 if cubes or method != 'opaque' else 15}
        c['tag:' + NS + 'tool_' + ('wood' if wood else ('dirt' if soft else 'stone'))] = {}
        if name in GLOWS:
            c['minecraft:light_emission'] = GLOWS[name]
        if coll is None and cubes:
            mins = [max(m, min(cu['origin'][i] for cu in cubes)) for i, m in enumerate([-8, 0, -8])]
            maxs = [min(m, max(cu['origin'][i] + cu['size'][i] for cu in cubes)) for i, m in enumerate([8, 16, 8])]
            if all(a < b for a, b in zip(mins, maxs)):
                coll = box(mins, [b-a for a, b in zip(mins, maxs)])
        if coll is not None:
            c['minecraft:collision_box'] = coll
        if selection is not None or isinstance(coll, dict):
            c['minecraft:selection_box'] = selection or coll
        if name == 'rift_return':
            c['minecraft:destructible_by_mining'] = False
            c['minecraft:destructible_by_explosion'] = False
        # One rotation permutation per complete state so no overrides fight.
        facing = {'north': 0, 'east': 90, 'south': 180, 'west': -90} if orient else {None: 0}
        if orient:
            traits.update(PLACE_DIR)
        for direction, angle in facing.items():
            for upper in ([False, True] if is_slab or is_stairs else [False]):
                for opened in ([False, True] if NS + 'open' in custom else [False]):
                    cond, pc = [], {}
                    if direction:
                        cond.append(f"q.block_state('{CARDINAL}') == '{direction}'")
                    if is_slab or is_stairs:
                        cond.append(f"q.block_state('{HALF}') == '{'top' if upper else 'bottom'}'")
                    if NS + 'open' in custom:
                        cond.append(f"q.block_state('{NS}open') == {str(opened).lower()}")
                    rot = [180 if upper and is_stairs else (90 if opened and 'trapdoor' in name else 0),
                           (angle + (90 if opened and 'trapdoor' not in name else 0) + (180 if upper and is_stairs else 0)) % 360, 0]
                    rot[1] = (rot[1] + 180) % 360 - 180
                    if any(rot) or (is_slab and upper):
                        pc['minecraft:transformation'] = {'rotation': rot, 'translation': [0, .5 if is_slab and upper else 0, 0]}
                    if cond and pc:
                        perms.append({'condition': ' && '.join(cond), 'components': pc})
        if is_slab:
            perms.append({'condition': f"q.block_state('{NS}double')", 'components': {
                'minecraft:geometry': 'minecraft:geometry.full_block', 'minecraft:transformation': {'translation': [0,0,0]},
                'minecraft:collision_box': box([-8,0,-8], [16,16,16]), 'minecraft:selection_box': box([-8,0,-8], [16,16,16])}})
        if 'axis=y' in variants:
            custom[AXIS] = ['y', 'x', 'z']
            for a, rot in {'x': [0,0,90], 'z': [90,0,0]}.items():
                perms.append({'condition': f"q.block_state('{AXIS}') == '{a}'", 'components': {'minecraft:transformation': {'rotation': rot}}})
        if traits:
            description['traits'] = traits
        if custom:
            description['states'] = custom
        definition(bp / 'blocks', name, 'block', {'description': description, 'components': c, 'permutations': perms})
        catalog[name] = {'traits': traits, 'states': custom, 'default': faces['north']}
        write(bp / 'loot_tables/blocks' / (name + '.json'), {'pools': [] if name == 'rift_return' else [
            {'rolls': 1, 'entries': [{'type': 'item', 'name': NS + name}]}]})
    write(rp / 'textures/terrain_texture.json', {'resource_pack_name': 'riftworld', 'texture_name': 'atlas.terrain',
                                               'padding': 8, 'num_mip_levels': 4, 'texture_data': atlas})
    write(rp / 'blocks.json', {'format_version': [1,1,0], **{NS + n: {'sound': 'wood' if any(k in n for k in ('planks','wood','log')) else
          ('glass' if 'glass' in n or 'window' in n else 'stone')} for n in catalog}})
    return catalog, dict(stats)
