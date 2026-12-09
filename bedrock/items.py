"""Convert Java items, recipes, chest loot and the aurite/ducat progression."""
import json
from itertools import product
import re

from common import ASSETS, DATA, JAVA, NS, copy, definition, pack_texture, read, write

ARMOR = {'helmet': ('head', 3, 2, 165), 'chestplate': ('chest', 8, 6, 240),
         'leggings': ('legs', 6, 5, 225), 'boots': ('feet', 3, 2, 195)}
TOOLS = {'sword': (6, 7, None), 'axe': (5, 6, 'wood'), 'shovel': (3, 4, 'dirt'),
         'pickaxe': (4, 5, 'stone'), 'hoe': (1, 1, 'plant')}
VANILLA_TAGS = {'minecraft:planks': ['minecraft:' + w + '_planks' for w in
                 ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped')],
                'minecraft:stone_crafting_materials': ['minecraft:' + x for x in ('cobblestone', 'blackstone', 'cobbled_deepslate')],
                'minecraft:fishes': ['minecraft:cod', 'minecraft:salmon', 'minecraft:tropical_fish', 'minecraft:pufferfish'],
                'minecraft:wool': ['minecraft:' + x + '_wool' for x in ('white', 'orange', 'magenta', 'light_blue', 'yellow',
                       'lime','pink','gray','light_gray','cyan','purple','blue','brown','green','red','black')]}
ALIASES = {'minecraft:quartz_block': 'minecraft:quartz_block', 'minecraft:golden_horse_armor': 'minecraft:golden_horse_armor',
           'minecraft:glow_ink_sac': 'minecraft:glow_ink_sac', 'minecraft:dried_kelp_block': 'minecraft:dried_kelp_block',
           'minecraft:melon_slice': 'minecraft:melon_slice', 'minecraft:slime_ball': 'minecraft:slime_ball'}
# Bedrock renamed vanilla ids over time; each build targets its own window.
# chain -> iron_chain (1.26.10+), map -> empty_map (Bedrock never had "map").
PROFILE_RENAMES = {
    'modern': {'minecraft:chain': 'minecraft:iron_chain', 'minecraft:map': 'minecraft:empty_map'},
    'legacy': {'minecraft:map': 'minecraft:empty_map'},
}
PROFILE = 'modern'


def set_profile(profile):
    global PROFILE
    PROFILE = profile
HAND_ITEMS = {'rift_atlas', 'resonance_stone', 'dragon_whistle', 'astral_prism', 'crystal_barrage',
              'crystal_aegis', 'elisar_shield', 'elisar_guard_shield', 'castle_compass'}
EXTRA = {'rift_atlas': 'item/resonance_stone', 'rift_bow_ammo': 'item/porcelain_feather'}


def item_texture(name):
    p = ASSETS / 'models/item' / (name + '.json')
    tex = read(p).get('textures', {}) if p.exists() else {}
    return next((path for path in (EXTRA.get(name), 'item/' + name, tex.get('layer0','').removeprefix(NS),
                                  tex.get('particle', '').removeprefix(NS),
                                  'item/riftcrystal' if 'crystal' in name else 'item/aurite_sword',)
                 if path and (ASSETS / 'textures' / (path + '.png')).is_file()))


LAYER_VAR = {'helmet': 'helmet', 'chestplate': 'chest', 'leggings': 'leg', 'boots': 'boot'}


def armor_attachment(rp, name, tier, part):
    layer = 2 if part == 'leggings' else 1
    texture = pack_texture(rp, f'models/armor/{tier}_layer_{layer}')
    slot = ARMOR[part][0]
    for player in (False, True):
        a = {'identifier': NS + name + ('.player' if player else ''),
             'materials': {'default': 'armor', 'enchanted': 'armor_enchanted'},
             'textures': {'default': texture, 'enchanted': 'textures/misc/enchanted_actor_glint'},
             'geometry': {'default': 'geometry.' + ('player' if player else 'humanoid') + '.armor.' + part},
             'scripts': {'parent_setup': f'variable.{LAYER_VAR[part]}_layer_visible = 0.0;'},
             'render_controllers': ['controller.render.armor']}
        if player:
            a['item'] = {NS + name: "query.owner_identifier == 'minecraft:player'"}
            a['scripts']['animate'] = ['offset']
            a['animations'] = {'offset': 'animation.armor.' + part + '.offset'}
        definition(rp / 'attachables', name + ('.player' if player else ''), 'attachable', {'description': a}, '1.10.0')
    return slot


def bow_attachment(rp, texture):
    textures = {'default': texture, 'enchanted': 'textures/misc/enchanted_item_glint'}
    geo = {'default': 'geometry.bow_standby'}
    for i in range(3):
        key = f'bow_pulling_{i}'
        textures[key] = pack_texture(rp, f'item/elisar_{key}')
        geo[key] = f'geometry.{key}'
    definition(rp / 'attachables', 'elisar_bow', 'attachable', {'description': {
        'identifier': NS + 'elisar_bow', 'materials': {'default': 'entity_alphatest', 'enchanted': 'entity_alphatest_glint'},
        'textures': textures, 'geometry': geo, 'animations': {'wield': 'animation.bow.wield', 'wield_first_person_pull': 'animation.bow.wield_first_person_pull'},
        'scripts': {'pre_animation': ['variable.charge_amount = math.clamp((query.main_hand_item_max_duration - (query.main_hand_item_use_duration - query.frame_alpha + 1.0)) / 10.0, 0.0, 1.0f);'],
                    'animate': ['wield', {'wield_first_person_pull': 'query.main_hand_item_use_duration > 0 && c.is_first_person'}]},
        'render_controllers': ['controller.render.bow']}}, '1.10.0')


def build_items(bp, rp, blocks, eggs):
    lang = read(ASSETS / 'lang/en_us.json')
    registry = (JAVA / 'registry/ModItems.java').read_text()
    names = set(re.findall(r'ITEMS\.register\("([a-z0-9_]+)"', registry))
    names |= {k.split('.')[-1] for k in lang if k.startswith('item.riftworld.') and k.count('.') == 2}
    names |= set(eggs) | set(EXTRA)
    names -= set(blocks) | {'elisar_water_bucket', 'reef_seahorse_bucket', 'rift_bow_ammo'}
    names = {n for n in names if not n.endswith('_spawn_egg') or n in eggs}
    atlas = {}
    for name in sorted(names):
        texture = pack_texture(rp, item_texture(name))
        key = 'rw_' + name
        atlas[key] = {'textures': texture}
        desc = {'identifier': NS + name, 'menu_category': {'category': 'items'}}
        c = {'minecraft:icon': {'textures': {'default': key}}, 'minecraft:max_stack_size': 64,
             'minecraft:display_name': {'value': ('item.spawn_egg.entity.riftworld:' + eggs[name] + '.name') if name in eggs else ('item.riftworld:' + name)}}
        if name in eggs:
            c['minecraft:entity_placer'] = {'entity': NS + eggs[name]}
        if name in HAND_ITEMS:
            # Script-driven artifacts: activated by tapping a block, never eaten.
            c['minecraft:max_stack_size'] = 16 if name == 'resonance_stone' else 1
            c['minecraft:glint'] = True
        tier, _, part = name.rpartition('_')
        if tier in ('aurite', 'riftcrystal', 'leather') and part in ARMOR:
            slot, diamond, iron, durability = ARMOR[part]
            armor_attachment(rp, name, tier, part)
            c.update({'minecraft:wearable': {'slot': 'slot.armor.' + slot, 'protection': diamond if tier == 'riftcrystal' else (iron if tier == 'aurite' else (3 if part == 'chestplate' else 1))},
                      'minecraft:enchantable': {'slot': 'armor_' + ('torso' if slot == 'chest' else slot), 'value': 12},
                      'minecraft:durability': {'max_durability': round(durability * {'aurite': 1.4, 'riftcrystal': 3.0, 'leather': .5}[tier])},
                      'minecraft:max_stack_size': 1})
            desc['menu_category']['category'] = 'equipment'
        if (tier == 'aurite' or tier == 'riftcrystal') and part in TOOLS or name in ('morgrath_scythe', 'guard_sickle', 'elisar_guard_sword', 'crystal_katar'):
            dmg1, dmg2, material = TOOLS.get(part, (5, 7, None))
            damage = {'morgrath_scythe': 10, 'crystal_katar': 7}.get(name, dmg2 if tier == 'riftcrystal' else dmg1)
            c.update({'minecraft:damage': damage, 'minecraft:hand_equipped': True,
                      'minecraft:durability': {'max_durability': 950 if tier == 'riftcrystal' else 420},
                      'minecraft:max_stack_size': 1,
                      'minecraft:enchantable': {'slot': part if part in ('sword', 'axe', 'hoe', 'shovel', 'pickaxe') else 'sword', 'value': 12}})
            if material:
                native_tag = 'minecraft:is_' + material
                custom_tag = NS + 'tool_' + material
                c['minecraft:digger'] = {'use_efficiency': True, 'destroy_speeds': [{'block': {
                    'tags': f"q.any_tag('{native_tag}', '{custom_tag}')"}, 'speed': 8 if tier == 'riftcrystal' else 6}]}
            desc['menu_category']['category'] = 'equipment'
        if name == 'elisar_bow':
            c.update({'minecraft:shooter': {'max_draw_duration': 1, 'scale_power_by_draw_duration': True,
                      'charge_on_draw': False, 'ammunition': [{'item': 'minecraft:arrow', 'use_offhand': True,
                                                               'search_inventory': True, 'use_in_creative': True}]},
                      'minecraft:use_modifiers': {'use_duration': 2, 'movement_modifier': .35},
                      'minecraft:use_animation': 'bow', 'minecraft:enchantable': {'slot': 'bow', 'value': 10},
                      'minecraft:durability': {'max_durability': 540}, 'minecraft:max_stack_size': 1})
            bow_attachment(rp, texture)
        definition(bp / 'items', name, 'item', {'description': desc, 'components': c})
    write(rp / 'textures/item_texture.json', {'resource_pack_name': 'riftworld', 'texture_name': 'atlas.items', 'texture_data': atlas})
    return names


def clean_item(s, available):
    item = ALIASES.get(s, s)
    item = PROFILE_RENAMES[PROFILE].get(item, item)
    if not item.startswith(NS) or item in available:
        return item
    return None


def descriptors(value, tags, available):
    if isinstance(value, list):
        return list(dict.fromkeys(i for v in value for i in descriptors(v, tags, available)))
    if isinstance(value, str):
        value = {'item': value}
    ids = [value['item']] if 'item' in value else tags.get(value.get('tag'), [])
    return list(dict.fromkeys(t for item in ids if (t := clean_item(item, available))))


def recipe_variants(name, src, tags, available):
    typ = src['type'].split(':')[-1]
    result = src['result']
    count = src.get('count', 1) if isinstance(result, str) else result.get('count', 1)
    output = clean_item(result if isinstance(result, str) else result['item'], available)
    if not output:
        return
    if typ == 'crafting_shaped':
        inputs = list(src['key'].values())
    elif typ == 'crafting_shapeless':
        inputs = src['ingredients']
    else:
        inputs = [src['ingredient']]
    # Shared tag choices remain shared (e.g. one wood species per recipe).
    unique = list(dict.fromkeys(json.dumps(i, sort_keys=True) for i in inputs))
    # Bedrock recipe ingredients are single items, not Java item tags. Expand a
    # tag into at most two concrete species so the recipe book stays readable.
    alternatives = [descriptors(json.loads(i), tags, available)[:2] for i in unique]
    for idx, options in enumerate(product(*alternatives)):
        rid = name if idx == 0 else name + '_alt' + str(idx)
        selection = [options[unique.index(json.dumps(i, sort_keys=True))] for i in inputs]
        items = [{'item': x} for x in selection]
        res = {'item': output, 'count': count}
        base = {'description': {'identifier': NS + rid}}
        if typ in ('smelting', 'blasting'):
            yield rid, 'recipe_furnace', {**base, 'tags': ['furnace' if typ == 'smelting' else 'blast_furnace'],
                                         'input': selection[0], 'output': output}
        elif typ == 'crafting_shaped':
            yield rid, 'recipe_shaped', {**base, 'tags': ['crafting_table'], 'pattern': src['pattern'],
                                         'key': dict(zip(src['key'], items)), 'result': res,
                                         'unlock': [items[0]]}
        else:
            tag = 'stonecutter' if typ == 'stonecutting' else 'crafting_table'
            yield rid, 'recipe_shapeless', {**base, 'tags': [tag], 'ingredients': items, 'result': res, 'unlock': [items[0]]}


def build_recipes(bp, available):
    tags = {**VANILLA_TAGS, **{NS + p.stem: read(p)['values'] for p in (DATA / 'tags/items').glob('*.json')}}
    db = {p.stem: read(p) for p in sorted((DATA / 'recipes').glob('*.json'))}
    for name, pattern, key in (
        ('rift_atlas', [' P ', 'PCP', ' P '], {'P': 'minecraft:paper', 'C': 'minecraft:amethyst_shard'}),
        ('portal_helm', ['IRI', 'RCR', 'III'], {'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone', 'C': NS + 'riftcrystal'}),
        ('portal_lever', ['C', 'L'], {'C': NS + 'riftcrystal', 'L': 'minecraft:lever'}),
        ('castle_compass', [' D ', 'DCD', ' D '], {'D': NS + 'elisar_ducat', 'C': 'minecraft:compass'}),
    ):
        db[name] = {'type': 'minecraft:crafting_shaped', 'pattern': pattern, 'key': {k: {'item': i} for k,i in key.items()},
                    'result': {'item': NS + name.removesuffix('_from_crystal'), 'count': 4 if name.endswith('_from_crystal') else 1}}
    imported, skipped, seen = 0, [], set()
    for name, src in db.items():
        accepted = False
        for rid, kind, data in recipe_variants(name, src, tags, available):
            accepted = True
            truth = repr((kind, {k:v for k,v in data.items() if k not in ('description','unlock')}))
            if truth in seen:
                continue
            seen.add(truth)
            definition(bp / 'recipes', rid, kind, data)
            imported += 1
        if not accepted:
            skipped.append(name)
    return imported, skipped


def build_loot(bp, available):
    for p in sorted((DATA / 'loot_tables/chests').glob('*.json')):
        pools = []
        for pool in read(p)['pools']:
            entries = []
            for e in pool['entries']:
                if e['type'] != 'minecraft:item' or not (name := clean_item(e['name'], available)):
                    continue
                functions = [{**f, 'function': 'set_count'} for f in e.get('functions', []) if f['function'] == 'minecraft:set_count']
                entries.append({'type': 'item', 'name': name, 'weight': e.get('weight', 1), **({'functions': functions} if functions else {})})
            if entries:
                pools.append({'rolls': pool['rolls'], 'entries': entries})
        write(bp / 'loot_tables/chests' / p.name, {'pools': pools})
