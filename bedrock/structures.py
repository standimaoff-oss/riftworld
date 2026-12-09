"""Java gzip-NBT structures -> Bedrock little-endian .mcstructure.

Java block ids and block-state names are not the Bedrock ones. Every palette
entry is mapped explicitly; anything unknown is replaced with air and counted
in the report instead of silently producing an unloadable structure.
"""
import math
import re
from collections import Counter

import nbtlib
from nbtlib.tag import Byte, Compound, Int, List, String

from common import DATA, NS, write

BLOCK_VERSION = 17825808
CARD, HALF, AXIS = 'minecraft:cardinal_direction', 'minecraft:vertical_half', 'minecraft:pillar_axis'
# Bedrock stairs use weirdo_direction 0=east 1=west 2=south 3=north.
FACING_STAIR = {'east': 0, 'west': 1, 'south': 2, 'north': 3}
WALL_BITS = {'south': 1, 'west': 2, 'north': 4, 'east': 8}
BARREL_FACE = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}
# Bedrock wall connection states take these values on recent versions. Older
# version ids accepted the same words, so they are safe across 1.21.x.
WALL_CONNECT = {'none': 'none', 'low': 'short', 'tall': 'tall'}


def stair_states(p, prefix=''):
    face = str(p.get('facing', 'north'))
    upper = str(p.get('half', 'bottom')) == 'top'
    return {'weirdo_direction': FACING_STAIR[face], 'upside_down_bit': upper}


def wall_states(p):
    out = {'wall_post_bit': bool(p.get('up', False))}
    for side in ('north', 'south', 'east', 'west'):
        out['wall_connection_type_' + side] = WALL_CONNECT['tall' if p.get(side) == 'low' else ('short' if p.get(side) == 'tall' else 'none')]
    # Java booleans: true = connected to a wall; a thin connection is short.
    return out


VANILLA = {
    'minecraft:air': None,
    'minecraft:cave_air': None,
    'minecraft:water': ('minecraft:water', lambda p: {'liquid_depth': 0}),
    'minecraft:chest': ('minecraft:chest', lambda p: {CARD: str(p.get('facing', 'north'))}),
    'minecraft:barrel': ('minecraft:barrel', lambda p: {'facing_direction': BARREL_FACE.get(str(p.get('facing', 'north')), 2)}),
    'minecraft:campfire': ('minecraft:campfire', lambda p: {CARD: str(p.get('facing', 'north')),
                                                            'extinguished': str(p.get('lit', 'true')) == 'false'}),
    'minecraft:lantern': ('minecraft:lantern', lambda p: {'hanging': bool(p.get('hanging', False))}),
    'minecraft:lectern': ('minecraft:lectern', lambda p: {CARD: str(p.get('facing', 'north'))}),
    # chain was renamed to iron_chain in 1.26.10; handled per build in vanilla_map.
    'minecraft:vine': ('minecraft:vine', lambda p: {'vine_direction_bits': sum(v for k, v in WALL_BITS.items() if p.get(k) == 'true')}),
    'minecraft:oak_leaves': ('minecraft:oak_leaves', lambda p: {'persistent_bit': str(p.get('persistent', 'false')) == 'true', 'update_bit': False}),
    'minecraft:light_blue_stained_glass': ('minecraft:light_blue_stained_glass', None),
    'minecraft:sea_lantern': ('minecraft:sea_lantern', None),
    'minecraft:shroomlight': ('minecraft:shroomlight', None),
    'minecraft:moss_carpet': ('minecraft:moss_carpet', None),
    'minecraft:tuff': ('minecraft:tuff', None),
    'minecraft:dirt': ('minecraft:dirt', None),
    'minecraft:blackstone': ('minecraft:blackstone', None),
    'minecraft:polished_blackstone': ('minecraft:polished_blackstone', None),
    'minecraft:polished_blackstone_bricks': ('minecraft:polished_blackstone_bricks', None),
    'minecraft:chiseled_polished_blackstone': ('minecraft:chiseled_polished_blackstone', None),
    'minecraft:polished_basalt': ('minecraft:polished_basalt', lambda p: {AXIS: str(p.get('axis', 'y'))}),
    'minecraft:smooth_basalt': ('minecraft:smooth_basalt', None),
    'minecraft:deepslate': ('minecraft:deepslate', lambda p: {AXIS: str(p.get('axis', 'y'))}),
    'minecraft:cobbled_deepslate': ('minecraft:cobbled_deepslate', None),
    'minecraft:polished_deepslate': ('minecraft:polished_deepslate', None),
    'minecraft:deepslate_bricks': ('minecraft:deepslate_bricks', None),
    'minecraft:deepslate_tiles': ('minecraft:deepslate_tiles', None),
    'minecraft:chiseled_deepslate': ('minecraft:chiseled_deepslate', None),
    'minecraft:mossy_stone_bricks': ('minecraft:mossy_stone_bricks', None),
    'minecraft:dark_oak_planks': ('minecraft:dark_oak_planks', None),
    'minecraft:spruce_planks': ('minecraft:spruce_planks', None),
    'minecraft:stripped_dark_oak_log': ('minecraft:stripped_dark_oak_log', lambda p: {AXIS: str(p.get('axis', 'y'))}),
    'minecraft:weathered_cut_copper': ('minecraft:weathered_cut_copper', None),
    'minecraft:oxidized_cut_copper': ('minecraft:oxidized_cut_copper', None),
}


PROFILE = 'modern'
CHAIN = {'modern': 'minecraft:iron_chain', 'legacy': 'minecraft:chain'}


def set_profile(profile):
    global PROFILE
    PROFILE = profile


def vanilla_map(name, p):
    if name == 'minecraft:chain':
        return CHAIN[PROFILE], {AXIS: str(p.get('axis', 'y'))}
    if name in VANILLA:
        entry = VANILLA[name]
        if entry is None:
            return 'minecraft:air', {}
        return entry[0], (entry[1](p) if entry[1] else {})
    short = name.split(':')[-1]
    if short.endswith('_stairs'):
        base = name if not short.startswith(('oak', 'spruce', 'dark_oak', 'birch')) else 'minecraft:' + short
        return base, stair_states(p)
    if short.endswith('_slab'):
        if p.get('type') == 'double':
            return 'minecraft:' + short[:-5], {}
        return name, {'minecraft:vertical_half': 'top' if p.get('half') == 'top' or p.get('type') == 'top' else 'bottom'}
    if short.endswith('_wall'):
        return name, wall_states(p)
    return None


def map_block(catalog, name, p):
    p = {k: str(v) for k, v in (p or {}).items()}
    if name.startswith('riftworld:'):
        short = name.split(':')[1]
        if short not in catalog:
            return None
        states = catalog[short]['states']
        out = {}
        if CARD in states and 'facing' in p:
            out[CARD] = p['facing']
        if HALF in states and 'half' in p:
            out[HALF] = p['half']
        if AXIS in states and 'axis' in p:
            out[AXIS] = p['axis']
        if NS + 'open' in states and 'open' in p:
            out[NS + 'open'] = p['open'] == 'true'
        if NS + 'double' in states and p.get('type') == 'double':
            out[NS + 'double'] = True
        return NS + short, out
    mapped = vanilla_map(name, p)
    if mapped is None:
        return None
    return mapped


def write_mcstructure(path, sx, sy, sz, palette, layer0, layer1):
    def tag(value):
        if isinstance(value, bool):
            return Byte(value)
        if isinstance(value, int):
            return Int(value)
        return String(str(value))

    entries = List[Compound]([Compound({'name': String(n),
                                       'states': Compound({k: tag(v) for k, v in states.items()}),
                                       'version': Int(BLOCK_VERSION)})
                              for n, states in palette])
    root = Compound({
        'format_version': Int(1),
        'size': List[Int]([Int(sx), Int(sy), Int(sz)]),
        'structure': Compound({
            'block_indices': List[List[Int]]([List[Int](layer0), List[Int](layer1)]),
            'palette': Compound({'default': Compound({
                'block_palette': entries, 'block_position_data': Compound({})})}),
        }),
    })
    f = nbtlib.File(root, gzipped=False, byteorder='little')
    path.parent.mkdir(parents=True, exist_ok=True)
    f.save(str(path), gzipped=False)


def convert(path, catalog, max_bytes=None):
    n = nbtlib.load(path)
    sx, sy, sz = (int(v) for v in n['size'])
    records = n['blocks']
    java_palette = n['palette']
    # Crop empty borders; a full ocean island otherwise ships millions of air cells.
    xs, ys, zs = [], [], []
    for b in records:
        pos = [int(v) for v in b['pos']]
        if java_palette[int(b['state'])]['Name'] != 'minecraft:air':
            xs.append(pos[0]); ys.append(pos[1]); zs.append(pos[2])
    if not xs:
        return None, {'reason': 'empty'}
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    nx, ny, nz = x1-x0+1, y1-y0+1, z1-z0+1
    cells = nx*ny*nz
    if max_bytes and cells*8 > max_bytes:
        return None, {'reason': 'too-large', 'cells': cells, 'size': [sx, sy, sz], 'cropped': [nx, ny, nz]}
    palette, index = [('minecraft:air', {})], {}
    layer0 = [-1]*(cells)
    layer1 = [-1]*(cells)
    unmapped, used = Counter(), Counter()
    for b in records:
        px, py, pz = (int(v) for v in b['pos'])
        if not (x0 <= px <= x1 and y0 <= py <= y1 and z0 <= pz <= z1):
            continue
        jp = java_palette[int(b['state'])]
        jname = str(jp['Name'])
        props = jp.get('Properties') or {}
        mapped = map_block(catalog, jname, props)
        if mapped is None:
            unmapped[jname] += 1
            continue
        bname, states = mapped
        used[bname] += 1
        key = (bname, tuple(sorted(states.items())))
        if key not in index:
            index[key] = len(palette)
            palette.append((bname, states))
        i = ((py-y0)*nz + (pz-z0))*nx + (px-x0)
        layer0[i] = index[key]
        if jname == 'minecraft:water':
            layer1[i] = 0
    data = {'size': [nx, ny, nz], 'source_size': [sx, sy, sz], 'cells': cells,
            'bytes': cells*8, 'blocks': sum(used.values()), 'unmapped': unmapped}
    return (nx, ny, nz, palette, layer0, layer1), data


def build_structures(bp, catalog, budget=8_000_000):
    root = DATA / 'structures'
    report, skipped = {}, {}
    for src in sorted(root.rglob('*.nbt')):
        # Bedrock structure ids are flat: city/temple -> city_temple.
        name = src.relative_to(root).with_suffix('').as_posix().replace('/', '_')
        result, data = convert(src, catalog, max_bytes=budget)
        data['source'] = str(src.relative_to(DATA))
        if result is None:
            skipped[name] = data
            continue
        nx, ny, nz, palette, layer0, layer1 = result
        write_mcstructure(bp/'structures/riftworld'/(name + '.mcstructure'), nx, ny, nz, palette, layer0, layer1)
        data['palette'] = len(palette)
        report[name] = data
    return report, skipped
