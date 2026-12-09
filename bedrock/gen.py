"""Build two installable, mobile-friendly Riftworld .mcaddon files.

* modern: Bedrock 1.26.50+, real data-driven dimension riftworld:elisar.
* legacy: Bedrock 1.21 - 1.26.4x, Elisar carried by the End.
"""
import argparse
import json
import shutil
import subprocess
import sys
import uuid
import zipfile
from pathlib import Path

from blocks import build_blocks
from common import ASSETS, DATA, ENGINE, NS, ROOT, VERSION, BP_UUID, RP_UUID, copy, read, write
from entities import build_entities
import items as items_module
import ships as ships_module
import structures as structures_module
from items import build_items, build_loot, build_recipes
from ships import build_ships
from structures import build_structures

BUILD = ROOT / 'build'
DIST = ROOT / 'dist'
SCRIPTS = Path(__file__).parent / 'scripts'
MODULE_SCRIPT_UUID = '9f2c4bd0-5c31-4c33-9a2f-3a4d8f0e71b3'
MODULE_RES_UUID = '1d6e2b48-8f57-4f0b-b0a3-7c1e5a9d2f64'
SOUNDS = {'market_bell': 'elisar_market_bell', 'coin': 'elisar_coin', 'hammer': 'elisar_hammer', 'smelting': 'elisar_smelting'}
MESSAGES = {
    'rw.welcome.title': ('§bРифтворлд §7— порт на Bedrock', '§bRiftworld §7— Bedrock port'),
    'rw.welcome.body': ('§7Возьми §fАтлас Рифта§7 и коснись им блока: он покажет распорядок Элисара. Резонансный камень открывает разлом.',
                        '§7Hold the §fRift Atlas§7 and tap a block: it shows the Elisar schedule. The Resonance Stone opens a rift.'),
    'rw.journal.title': ('§e✦ Летопись Рифтворлда', '§e✦ Riftworld chronicle'),
    'rw.journal.schedule': ('§7Час §f%1§7. Элисар сейчас: §f%2§7.', '§7Hour §f%1§7. Elisar is in the §f%2§7 phase.'),
    'rw.journal.place': ('§7Ты стоишь на §f%1 %2 %3§7.', '§7You stand at §f%1 %2 %3§7.'),
    'rw.journal.tip': ('§7Резонансный камень открывает разлом; Атлас помнит дорогу.', '§7The Resonance Stone opens a rift; the Atlas remembers the way.'),
    'rw.phase.pray': ('молитва', 'prayer'),
    'rw.phase.market': ('рынок', 'market'),
    'rw.phase.idle': ('тихий час', 'quiet hour'),
    'rw.phase.sleep': ('сон', 'sleep'),
    'rw.title.elisar': ('§fЭЛИСАР§7\n§fБелый Город Святилища', '§fELISAR§7\n§fThe White City'),
    'rw.msg.awaken': ('§7Разлом пробуждается…', '§7The rift is awakening…'),
    'rw.msg.enter': ('§fВойди в белый разлом.', '§fStep into the white rift.'),
    'rw.msg.arrived': ('§7Ты прибыл в Элисар.', '§7You have arrived in Elisar.'),
    'rw.msg.no_anchor': ('§7Нет якоря возврата: вернись через разлом.', '§7No return anchor: go back through the rift.'),
    'rw.msg.returned': ('§7Разлом вернул тебя домой.', '§7The rift carried you home.'),
    'rw.msg.portal_hint': ('§7Нажми §fРезонансным камнем§7 по блоку, чтобы открыть разлом.', '§7Use the §fResonance Stone§7 on a block to open a rift.'),
    'rw.msg.seal_broken': ('§cПечать возврата разрушена.', '§cThe return seal is broken.'),
    'rw.msg.market': ('§eКолокол рынка: Элисар торгует.', '§eMarket bell: Elisar is trading.'),
    'rw.msg.compass_ready': ('§7Компас настроен на Белый Город.', '§7The compass is tuned to the White City.'),
    'rw.msg.travelling': ('§7Разлом несёт тебя в Элисар…', '§7The rift carries you to Elisar…'),
    'rw.msg.no_dimension': ('§cНе удалось открыть измерение Элисара.', '§cCould not open the Elisar dimension.'),
    'rw.msg.compass_anchoring': ('§7Компас ищет Белый Город…', '§7The compass is seeking the White City…'),
    'rw.msg.no_target': ('§7Нет цели.', '§7No target.'),
    'rw.msg.dragon_called': ('§7Бумажный дракон откликнулся.', '§7The paper dragon answered.'),
    'rw.msg.dragon_tamed': ('§7Бумажный дракон принял тебя.', '§7The paper dragon accepted you.'),
    'rw.msg.sea_egg_water': ('§7Икринку нужно опустить в воду.', '§7The egg must be placed in water.'),
    'rw.msg.sea_egg_spawned': ('§7Из икринки вылупился морской житель.', '§7A sea creature hatched from the egg.'),
    'rw.msg.wreck': ('§7На дне неподалёку лежит затонувший галеон.', '§7A sunken galleon rests on the seabed nearby.'),
    'riftworld.trade.farmer': ('Фермер', 'Farmer'),
    'riftworld.trade.baker': ('Пекарь', 'Baker'),
    'riftworld.trade.fisherman': ('Рыбак', 'Fisherman'),
    'riftworld.trade.blacksmith': ('Кузнец', 'Blacksmith'),
    'riftworld.trade.hunter': ('Охотник', 'Hunter'),
    'riftworld.trade.merchant': ('Торговец', 'Merchant'),
    'riftworld.trade.innkeeper': ('Трактирщик', 'Innkeeper'),
    'riftworld.trade.guard': ('Стражник', 'Guard'),
}


def pretty(name):
    return ' '.join(part.capitalize() for part in name.split('_'))


def clean(path):
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)


PROFILES = {
    'modern': {
        'suffix': '',
        'min_engine': [1, 26, 50],
        'title': '§bRiftworld §7— Элисар / Bedrock port',
        'header': 'Настоящее измерение riftworld:elisar (Bedrock 1.26.50+)',
    },
    'legacy': {
        'suffix': '-legacy',
        'min_engine': [1, 21, 0],
        'title': '§bRiftworld §7— Элисар (Legacy) / Bedrock port',
        'header': 'Элисар в измерении Края (Bedrock 1.21 – 1.26.4x)',
    },
}


def manifest(bp, rp, profile):
    spec = PROFILES[profile]
    write(bp / 'manifest.json', {
        'format_version': 2,
        'header': {
            'name': spec['title'],
            'description': 'Порт мода Riftworld 0.58.0: Элисар, флора и фауна, фракталы, затонувший галеон, '
                           'ритуал разлома. ' + spec['header'] + ' / Riftworld 0.58.0 for Bedrock.',
            'uuid': BP_UUID, 'version': VERSION, 'min_engine_version': spec['min_engine']},
        'modules': [
            {'type': 'data', 'uuid': str(uuid.uuid5(uuid.NAMESPACE_URL, 'riftworld/bp/data')), 'version': VERSION},
            {'type': 'script', 'language': 'javascript', 'uuid': MODULE_SCRIPT_UUID,
             'entry': 'scripts/main.js', 'version': VERSION},
        ],
        'dependencies': [{'module_name': '@minecraft/server', 'version': '1.11.0'}],
        'metadata': {'authors': ['Riftworld Bedrock port'], 'product_type': 'addon'},
    })
    write(rp / 'manifest.json', {
        'format_version': 2,
        'header': {
            'name': '§bRiftworld §7— ресурсы / resources',
            'description': 'Текстуры, модели, анимации и звуки порта Riftworld для Bedrock.',
            'uuid': RP_UUID, 'version': VERSION, 'min_engine_version': spec['min_engine']},
        'modules': [{'type': 'resources', 'uuid': MODULE_RES_UUID, 'version': VERSION}],
        'dependencies': [{'uuid': BP_UUID, 'version': VERSION}],
        'metadata': {'authors': ['Riftworld Bedrock port'], 'product_type': 'addon'},
    })


def sounds(rp):
    entries = {}
    ambient = ASSETS_PORT / 'elisar_ambient.ogg'
    if ambient.is_file():
        copy(ambient, rp / 'sounds/riftworld/elisar_ambient.ogg')
        entries['riftworld.elisar_ambient'] = {'category': 'ambient',
                                               'sounds': [{'name': 'sounds/riftworld/elisar_ambient', 'volume': 0.65,
                                                           'stream': True, 'load_on_low_memory': False}]}
    for key, source in SOUNDS.items():
        src = ASSETS / 'sounds' / (source + '.ogg')
        if not src.is_file():
            continue
        copy(src, rp / 'sounds/riftworld' / (key + '.ogg'))
        entries['riftworld.' + key] = {'category': 'neutral',
                                       'sounds': [{'name': 'sounds/riftworld/' + key, 'volume': 0.9, 'stream': False}]}
    write(rp / 'texts/languages.json', ['en_US', 'ru_RU'])
    write(rp / 'sounds/sound_definitions.json', {'format_version': '1.14.0', 'sound_definitions': entries})


ASSETS_PORT = Path(__file__).parent / 'assets'


def sky(rp, profile):
    """Elisar sky, fog, atmosphere and ambience.

    Modern builds give the custom dimension its own client biome, so the vanilla
    End stays untouched. The legacy build has no custom dimension, so it
    overrides the End client biome instead (the only place Elisar can live on
    engines without data-driven dimensions).
    """
    biome_id = 'riftworld:elisar' if profile == 'modern' else 'minecraft:the_end'
    write(rp / 'atmospherics/elisar_atmospherics.json', {
        'format_version': '1.21.40',
        'minecraft:atmosphere_settings': {
            'description': {'identifier': 'riftworld:elisar_atmospherics'},
            'sky_zenith_color': {'0.0': [240, 230, 212], '1.0': [240, 230, 212]},
            'sky_horizon_color': {'0.0': [255, 249, 238], '1.0': [255, 249, 238]},
            'horizon_blend_stops': {'min': 0.0, 'start': 1.0, 'mie_start': 0.5, 'max': 0.25},
            'rayleigh_strength': {'0.0': 20.0, '1.0': 20.0},
            'sun_mie_strength': {'0.0': 12.0, '1.0': 12.0},
            'moon_mie_strength': {'0.0': 4.0, '1.0': 4.0},
            'sun_glare_shape': {'0.0': 0.6, '1.0': 0.6},
        },
    })
    write(rp / ('biomes/%s.client_biome.json' % biome_id.split(':')[1]), {
        'format_version': '1.21.40',
        'minecraft:client_biome': {
            'description': {'identifier': biome_id},
            'components': {
                'minecraft:sky_color': {'sky_color': '#f4ecdf'},
                'minecraft:fog_appearance': {'fog_identifier': 'riftworld:elisar'},
                'minecraft:atmosphere_identifier': {'atmosphere_identifier': 'riftworld:elisar_atmospherics'},
                'minecraft:lighting_identifier': {'lighting_identifier': 'minecraft:default_lighting'},
                'minecraft:water_appearance': {'surface_color': '#cfe3e6'},
                'minecraft:ambient_sounds': {'loop': 'riftworld.elisar_ambient'},
                'minecraft:biome_music': {'music_definition': ''},
            },
        },
    })


def dimension_files(bp, rp):
    """Data-driven dimension + its server biome (Minecraft 1.26.50+)."""
    write(bp / 'dimensions/elisar.json', {
        'format_version': '1.26.50',
        'minecraft:dimension': {
            'description': {'identifier': 'riftworld:elisar'},
            'components': {
                # Custom dimensions are void-only: the White City is placed by
                # scripts/structures, the biome supplies climate and visuals.
                'minecraft:generation': {'generator_type': 'void'},
                'minecraft:dimension_height': {'min_y': -64, 'height_range': 384},
                'minecraft:default_biome': {'biome': 'riftworld:elisar'},
            },
        },
    })
    write(bp / 'biomes/elisar.biome.json', {
        'format_version': '1.21.110',
        'minecraft:biome': {
            'description': {'identifier': 'riftworld:elisar'},
            'components': {
                'minecraft:climate': {'temperature': 0.8, 'downfall': 0.1, 'snow_accumulation': [0.0, 0.0]},
                'minecraft:tags': {'tags': ['riftworld_elisar']},
            },
        },
    })


def fog(rp):
    write(rp / 'fogs/elisar_fog.json', {
        'format_version': '1.16.100',
        'minecraft:fog_settings': {
            'description': {'identifier': 'riftworld:elisar'},
            'distance': {
                'air': {'fog_start': 28.0, 'fog_end': 165.0, 'fog_color': '#f4ecdf', 'render_distance_type': 'fixed'},
                'water': {'fog_start': 0.0, 'fog_end': 28.0, 'fog_color': '#cfe3e6', 'render_distance_type': 'fixed'},
                'weather': {'fog_start': 28.0, 'fog_end': 120.0, 'fog_color': '#efe3cd', 'render_distance_type': 'fixed'},
            },
        },
    })


def texts(bp, rp, blocks, items, entities, eggs):
    ru = read(ASSETS / 'lang/ru_ru.json')
    en = read(ASSETS / 'lang/en_us.json')
    lines = {'ru_RU': [], 'en_US': []}
    for locale, source in (('ru_RU', ru), ('en_US', en)):
        out = lines[locale]
        out.append('pack.name=Riftworld')
        for name in sorted(blocks):
            value = source.get('block.riftworld.' + name) or pretty(name)
            out.append('tile.riftworld:%s.name=%s' % (name, value))
        for name in sorted(items):
            value = source.get('item.riftworld.' + name) or pretty(name)
            out.append('item.riftworld:%s=%s' % (name, value))
        for name in sorted(entities):
            value = source.get('entity.riftworld.' + name) or pretty(name)
            out.append('entity.riftworld:%s.name=%s' % (name, value))
            out.append('item.spawn_egg.entity.riftworld:%s.name=%s' % (
                name, ('Яйцо призыва: %s' % value) if locale == 'ru_RU' else ('Spawn %s' % value)))
        for key, (ru_text, en_text) in MESSAGES.items():
            out.append('%s=%s' % (key, ru_text if locale == 'ru_RU' else en_text))
        (rp / 'texts').mkdir(parents=True, exist_ok=True)
        (rp / 'texts' / (locale + '.lang')).write_text('\n'.join(out) + '\n', encoding='utf-8')
    # The Java books/cutscenes are not part of the Bedrock UI, keep the rest for reference.
    for locale, source in (('ru_RU', ru), ('en_US', en)):
        extra = ['%s=%s' % (k, v) for k, v in sorted(source.items())
                 if not k.startswith(('block.', 'item.', 'entity.', 'fluid_type.'))]
        (rp / 'texts' / (locale + '.lang')).write_text('\n'.join(lines[locale] + extra) + '\n', encoding='utf-8')


def sites(scripts_dir, galleon):
    body = 'export const GALLEON = ' + json.dumps(galleon, separators=(',', ':')) + ';\n'
    (scripts_dir / 'sites.js').write_text(body, encoding='utf-8')


def copy_scripts(bp):
    target = bp / 'scripts'
    target.mkdir(parents=True, exist_ok=True)
    sites(target, GALLEON)
    for source in SCRIPTS.glob('*.js'):
        copy(source, target / source.name)


def icons(bp, rp):
    from PIL import Image, ImageDraw
    icon = Image.new('RGB', (256, 256), '#101a2c')
    draw = ImageDraw.Draw(icon)
    for y in range(256):
        shade = int(24 + 70 * (y / 255))
        draw.line((0, y, 256, y), fill=(shade // 2, shade, shade + 40))
    crystal = ASSETS / 'textures/item/riftcrystal.png'
    if crystal.is_file():
        with Image.open(crystal) as im:
            im = im.convert('RGBA').resize((192, 192), Image.Resampling.NEAREST)
        icon.paste(im, (32, 28), im)
    icon.save(bp / 'pack_icon.png')
    shutil.copyfile(bp / 'pack_icon.png', rp / 'pack_icon.png')


def validate(bp, rp, profile, blocks, items, entities, eggs, structures, skipped):
    errors, warnings = [], []
    json_files = list(bp.rglob('*.json')) + list(rp.rglob('*.json'))
    for path in json_files:
        try:
            read(path)
        except Exception as error:
            errors.append('invalid JSON %s: %s' % (path.relative_to(bp.parent), error))
    ids = {NS + n for n in blocks} | {NS + n for n in items} | {NS + n for n in entities} | {NS + n for n in eggs}
    for path in (bp / 'recipes').glob('*.json'):
        data = read(path)
        key = next(k for k in data if k.startswith('minecraft:'))
        body = data[key]
        refs = []
        if 'key' in body:
            refs = [v['item'] for v in body['key'].values()]
        elif 'ingredients' in body:
            refs = [v['item'] for v in body['ingredients']]
        elif 'input' in body:
            refs = [body['input']]
        result = body.get('result') or body.get('output')
        refs.append(result if isinstance(result, str) else (result or {}).get('item'))
        for ref in refs:
            if ref and ref.startswith(NS) and ref not in ids:
                errors.append('recipe %s references missing %s' % (path.stem, ref))
    for path in rp.rglob('*.json'):
        if path.name in ('manifest.json',):
            continue
    terrain = read(rp / 'textures/terrain_texture.json')['texture_data']
    for key, entry in terrain.items():
        if not (rp / (entry['textures'] + '.png')).is_file():
            errors.append('terrain texture missing: ' + entry['textures'])
    for key, entry in read(rp / 'textures/item_texture.json')['texture_data'].items():
        if not (rp / (entry['textures'] + '.png')).is_file():
            errors.append('item texture missing: ' + entry['textures'])
    for path in (rp / 'entity').glob('*.json'):
        data = read(path)['minecraft:client_entity']['description']
        geo = data['geometry']['default']
        if geo.startswith('geometry.riftworld.'):
            if not (rp / 'models/entity' / (geo.rsplit('.', 1)[1] + '.geo.json')).is_file():
                errors.append('missing entity geometry ' + geo + ' (' + path.stem + ')')
        for texture in data['textures'].values():
            if not (rp / (texture + '.png')).is_file():
                errors.append('missing entity texture ' + texture + ' (' + path.stem + ')')
        for animation in data.get('animations', {}).values():
            name = animation.rsplit('.', 1)[-1]
            if not (rp / 'animations' / (path.stem + '.animation.json')).is_file():
                errors.append('missing animation file for ' + path.stem)
                break
    for path in (rp / 'attachables').glob('*.json'):
        data = read(path)['minecraft:attachable']['description']
        for texture in data['textures'].values():
            if texture.startswith('textures/riftworld') and not (rp / (texture + '.png')).is_file():
                errors.append('missing attachable texture ' + texture + ' (' + path.stem + ')')
    for path in (bp / 'loot_tables').rglob('*.json'):
        for pool in read(path).get('pools', []):
            for entry in pool.get('entries', []):
                name = entry.get('name', '')
                if name.startswith(NS) and name not in ids:
                    errors.append('loot %s references missing %s' % (path.relative_to(bp), name))
    import re
    known_entities = {NS + n for n in entities}
    for path in bp.glob('scripts/*.js'):
        text = path.read_text()
        for identifier in set(re.findall(r"new ItemStack\('(riftworld:[a-z0-9_]+)'", text)):
            if identifier not in ids:
                errors.append('script %s uses missing item %s' % (path.name, identifier))
        for identifier in set(re.findall(r"spawnEntity\('(riftworld:[a-z0-9_]+)'", text)):
            if identifier not in known_entities:
                errors.append('script %s spawns unknown entity %s' % (path.name, identifier))
        for identifier in set(re.findall(r"structureManager\.place\('(riftworld:[a-z0-9_]+)'", text)):
            short = identifier[len(NS):]
            if short not in structures and short not in ('galleon_sunken', 'galleon_sunken_broken'):
                errors.append('script %s places unknown structure %s' % (path.name, identifier))
    for path in (bp / 'entities').glob('*.json'):
        data = read(path)['minecraft:entity']
        for group, body in data.get('component_groups', {}).items():
            for component in body:
                if component.startswith('minecraft:behavior.'):
                    pass
    for path in (bp / 'spawn_rules').glob('*.json'):
        name = read(path)['minecraft:spawn_rules']['description']['identifier']
        if name not in ids:
            errors.append('spawn rule without entity ' + name)
    for path in (bp / 'structures/riftworld').glob('*.mcstructure'):
        import nbtlib
        n = nbtlib.load(path, byteorder='little')
        for entry in n['structure']['palette']['default']['block_palette']:
            name = str(entry['name'])
            if name.startswith(NS) and name[len(NS):] not in blocks:
                errors.append('structure %s uses unknown custom block %s' % (path.stem, name))
    for name in skipped:
        warnings.append('structure skipped (too large / empty): ' + name)
    for path in bp.glob('scripts/*.js'):
        result = subprocess.run(['node', '--check', str(path)], capture_output=True, text=True)
        if result.returncode != 0:
            errors.append('script syntax %s: %s' % (path.name, result.stderr.strip()[:200]))
    report = {
        'errors': errors, 'warnings': warnings,
        'counts': {'blocks': len(blocks), 'items': len(items), 'entities': len(entities), 'eggs': len(eggs),
                   'recipes': len(list((bp / 'recipes').glob('*.json'))),
                   'structures': len(structures), 'sounds': len(list((rp / 'sounds/riftworld').glob('*.ogg')))},
        'structures': {'built': structures, 'skipped': skipped},
        'size_bytes': sum(p.stat().st_size for p in list(bp.rglob('*')) + list(rp.rglob('*')) if p.is_file()),
    }
    # Dimension-specific invariants, checked against the published format.
    if profile == 'modern':
        dim_path = bp / 'dimensions/elisar.json'
        if not dim_path.is_file():
            errors.append('modern build is missing dimensions/elisar.json')
        else:
            dimension = read(dim_path).get('minecraft:dimension', {})
            identifier = dimension.get('description', {}).get('identifier')
            if identifier != 'riftworld:elisar':
                errors.append('dimension identifier is %r, expected riftworld:elisar' % identifier)
            components = dimension.get('components', {})
            if components.get('minecraft:generation', {}).get('generator_type') != 'void':
                errors.append('dimension generation must be void')
            height = components.get('minecraft:dimension_height', {})
            min_y, height_range = height.get('min_y'), height.get('height_range')
            if not isinstance(min_y, int) or min_y % 16 or min_y < -512:
                errors.append('dimension min_y %r must be a multiple of 16 and >= -512' % (min_y,))
            if not isinstance(height_range, int) or height_range % 16 or not 16 <= height_range <= 1024:
                errors.append('dimension height_range %r must be a multiple of 16 in 16..1024' % (height_range,))
            if isinstance(min_y, int) and isinstance(height_range, int) and min_y + height_range > 512:
                errors.append('dimension min_y + height_range exceeds 512')
            biome = components.get('minecraft:default_biome', {}).get('biome')
            biome_path = bp / 'biomes/elisar.biome.json'
            if biome != 'riftworld:elisar':
                errors.append('dimension default biome is %r, expected riftworld:elisar' % biome)
            if not biome_path.is_file():
                errors.append('modern build is missing biomes/elisar.biome.json')
            client = rp / 'biomes/elisar.client_biome.json'
            if not client.is_file():
                errors.append('modern build is missing the Elisar client biome')
            elif read(client)['minecraft:client_biome']['description']['identifier'] != 'riftworld:elisar':
                errors.append('Elisar client biome has the wrong identifier')
            if (rp / 'biomes/the_end.client_biome.json').is_file():
                warnings.append('modern build should not override the vanilla End client biome')
        report['dimension'] = 'custom'
    else:
        if (bp / 'dimensions').exists():
            errors.append('legacy build must not ship dimensions/ (engine < 1.26.50 cannot load it)')
        report['dimension'] = 'end-carrier'
    report['profile'] = profile
    report_path = BUILD / ('reports/validation%s.json' % ('' if profile == 'modern' else '-legacy'))
    write(report_path, report)
    return report


def package(bp, rp, profile):
    DIST.mkdir(parents=True, exist_ok=True)
    target = DIST / ('Riftworld-%s%s.mcaddon' % ('.'.join(map(str, VERSION)), PROFILES[profile]['suffix']))
    if target.exists():
        target.unlink()
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for folder, prefix in ((bp, 'riftworld_BP'), (rp, 'riftworld_RP')):
            for path in sorted(folder.rglob('*')):
                if path.is_file():
                    archive.write(path, prefix + '/' + str(path.relative_to(folder)))
    return target


def build(profile, args):
    suffix = '' if profile == 'modern' else '_legacy'
    bp, rp = BUILD / ('riftworld_BP' + suffix), BUILD / ('riftworld_RP' + suffix)
    bp.mkdir(parents=True); rp.mkdir(parents=True)
    manifest(bp, rp, profile)
    items_module.set_profile(profile)
    structures_module.set_profile(profile)
    ships_module.set_profile(profile)
    catalog, block_stats = build_blocks(bp, rp)
    entities, eggs = build_entities(bp, rp)
    items = build_items(bp, rp, catalog, eggs)
    recipes, skipped_recipes = build_recipes(bp, {NS + n for n in set(catalog) | set(items) | set(eggs)})
    build_loot(bp, {NS + n for n in set(items) | set(catalog)})
    structures, skipped = build_structures(bp, catalog, budget=64_000_000 if args.big_structures else 6_400_000)
    global GALLEON
    GALLEON = build_ships(bp)
    copy_scripts(bp)
    sounds(rp)
    fog(rp)
    if profile == 'modern':
        dimension_files(bp, rp)
        sky(rp, profile)
    elif not args.no_end_sky:
        sky(rp, profile)
    texts(bp, rp, catalog, items, entities, eggs)
    icons(bp, rp)
    report = validate(bp, rp, profile, catalog, items, entities, eggs, structures, skipped)
    report['blocks'] = block_stats
    report['recipes_skipped'] = skipped_recipes
    if report['errors']:
        print('VALIDATION FAILED (%s)' % profile)
        for error in report['errors'][:40]:
            print(' -', error)
        return None
    return package(bp, rp, profile), report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--big-structures', action='store_true', help='include every Java structure (large pack)')
    parser.add_argument('--no-end-sky', action='store_true',
                        help='legacy build: keep the vanilla End sky (skip the client biome override)')
    parser.add_argument('--only', choices=['both', 'modern', 'legacy'], default='both',
                        help='which build(s) to produce (default: both)')
    args = parser.parse_args()
    clean(BUILD)
    profiles = ['modern', 'legacy'] if args.only == 'both' else [args.only]
    results = {}
    for profile in profiles:
        built = build(profile, args)
        if built is None:
            return 1
        target, report = built
        results[profile] = {'mcaddon': str(target), 'bytes': target.stat().st_size,
                            'counts': report['counts'], 'dimension': report['dimension'],
                            'warnings': report['warnings']}
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
