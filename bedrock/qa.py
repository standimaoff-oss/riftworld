"""Static QA pass over the built packs. Run after gen.py."""
import json
import re
import sys
from pathlib import Path

import nbtlib

ROOT = Path(__file__).resolve().parents[1]
BP, RP = ROOT / 'build/riftworld_BP', ROOT / 'build/riftworld_RP'
problems = []
info = {}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check_geometry():
    bad = 0
    for path in (RP / 'models/entity').glob('*.geo.json'):
        data = read(path)
        for geo in data['minecraft:geometry']:
            names = {bone['name'] for bone in geo['bones']}
            for bone in geo['bones']:
                parent = bone.get('parent')
                if parent and parent not in names:
                    problems.append('%s: bone %s has missing parent %s' % (path.name, bone['name'], parent))
                    bad += 1
            anim_path = RP / 'animations' / (path.name.replace('.geo.json', '.animation.json'))
            if anim_path.is_file():
                animations = read(anim_path)['animations']
                for animation in animations.values():
                    for bone in animation.get('bones', {}):
                        if bone not in names:
                            problems.append('%s: animation bone %s missing in geometry' % (anim_path.name, bone))
                            bad += 1
    info['geometry_problems'] = bad


def check_entities():
    count = 0
    for path in (RP / 'entity').glob('*.json'):
        desc = read(path)['minecraft:client_entity']['description']
        identifier = desc['identifier']
        if identifier != 'riftworld:' + path.stem:
            problems.append('entity %s identifier %s mismatch' % (path.stem, identifier))
        geo = desc['geometry']['default']
        if geo.startswith('geometry.riftworld.'):
            geo_path = RP / 'models/entity' / (geo.rsplit('.', 1)[1] + '.geo.json')
            if not geo_path.is_file():
                problems.append('entity %s missing geometry %s' % (path.stem, geo))
                continue
            found = read(geo_path)['minecraft:geometry'][0]['description']['identifier']
            if found != geo:
                problems.append('entity %s geometry id %s != %s' % (path.stem, found, geo))
        for key, animation in desc.get('animations', {}).items():
            file = RP / 'animations' / (path.stem + '.animation.json')
            if not file.is_file() or animation not in read(file)['animations']:
                problems.append('entity %s missing animation %s' % (path.stem, animation))
        count += 1
    info['client_entities'] = count


def check_behaviour_entities():
    for path in (BP / 'entities').glob('*.json'):
        entity = read(path)['minecraft:entity']
        groups = set(entity.get('component_groups', {}))
        for group, body in entity.get('component_groups', {}).items():
            for name in body:
                if name in ('minecraft:behavior.controlled_by_player',):
                    continue
        for event, body in entity.get('events', {}).items():
            for kind in ('add', 'remove'):
                for group in body.get(kind, {}).get('component_groups', []):
                    if group not in groups:
                        problems.append('entity %s event %s references missing group %s' % (path.stem, event, group))
            for choice in body.get('randomize', []):
                for group in choice.get('add', {}).get('component_groups', []):
                    if group not in groups:
                        problems.append('entity %s randomize references missing group %s' % (path.stem, group))


def check_items():
    entities = {p.stem for p in (BP / 'entities').glob('*.json')}
    for path in (BP / 'items').glob('*.json'):
        components = read(path)['minecraft:item'].get('components', {})
        placer = components.get('minecraft:entity_placer')
        if placer and placer['entity'].split(':')[-1] not in entities:
            problems.append('item %s places unknown entity %s' % (path.stem, placer['entity']))
        for key in components:
            if not key.startswith('minecraft:') and not key.startswith('tag:') and ':' in key:
                problems.append('item %s has suspicious component %s' % (path.stem, key))


def check_structures():
    total = 0
    for path in (BP / 'structures').rglob('*.mcstructure'):
        n = nbtlib.load(path, byteorder='little')
        size = [int(v) for v in n['size']]
        palette = n['structure']['palette']['default']['block_palette']
        layers = n['structure']['block_indices']
        if len(layers) != 2:
            problems.append('structure %s has %d layers' % (path.stem, len(layers)))
        for index, layer in enumerate(layers):
            if len(layer) != size[0] * size[1] * size[2]:
                problems.append('structure %s layer %d length %d != %d' % (path.stem, index, len(layer), size[0] * size[1] * size[2]))
            if max(layer) >= len(palette):
                problems.append('structure %s layer %d palette overflow' % (path.stem, index))
        if '/' in str(path.relative_to(BP / 'structures/riftworld')):
            problems.append('nested structure path ' + str(path))
        if len(palette) > 400:
            problems.append('structure %s has %d palette entries' % (path.stem, len(palette)))
        total += 1
    info['structures'] = total


def check_texts():
    keys = set()
    for locale in ('ru_RU', 'en_US'):
        path = RP / 'texts' / (locale + '.lang')
        for line in path.read_text(encoding='utf-8').splitlines():
            if '=' in line and not line.startswith('#'):
                keys.add(line.split('=', 1)[0])
    for path in (BP / 'items').glob('*.json'):
        name = read(path)['minecraft:item']['components'].get('minecraft:display_name', {}).get('value')
        if name and name not in keys:
            problems.append('missing lang key ' + name)
    for path in (RP / 'texts').glob('*.lang'):
        lines = path.read_text(encoding='utf-8').splitlines()
        duplicates = {line.split('=', 1)[0] for line in lines if line.count('=') >= 1}
        if len(duplicates) != len([line for line in lines if '=' in line]):
            problems.append('duplicate lang keys in ' + path.name)
    used = set()
    for path in (BP / 'scripts').glob('*.js'):
        used.update(re.findall(r"'rw\.(?:msg|journal|phase|welcome|title)[a-z_.]*'", path.read_text()))
    for key in used:
        plain = key.strip("'")
        if plain.endswith('.'):
            continue
        if plain not in keys:
            problems.append('script message key missing from lang: ' + plain)
    info['lang_keys'] = len(keys)


def check_fog():
    definitions = {read(p)['minecraft:fog_settings']['description']['identifier']
                   for p in (RP / 'fogs').glob('*.json')}
    for path in (BP / 'scripts').glob('*.js'):
        for fog_id in set(re.findall(r"fog_world|riftworld:elisar", path.read_text())):
            pass
    for identifier in ('riftworld:elisar',):
        if identifier not in definitions:
            problems.append('missing fog definition ' + identifier)
    info['fogs'] = len(definitions)


def check_sky():
    """The Elisar sky lives in the custom client biome, or on the End for the legacy build."""
    client = RP / 'biomes/elisar.client_biome.json'
    if not client.is_file():
        ends = RP / 'biomes/the_end.client_biome.json'
        if not ends.is_file():
            info['elisar_sky'] = 'disabled'
            return
        client = ends
    desc = read(client)['minecraft:client_biome']
    components = desc['components']
    fog_id = components['minecraft:fog_appearance']['fog_identifier']
    atmosphere_id = components['minecraft:atmosphere_identifier']['atmosphere_identifier']
    fogs = {read(p)['minecraft:fog_settings']['description']['identifier'] for p in (RP / 'fogs').glob('*.json')}
    atmospheres = {read(p)['minecraft:atmosphere_settings']['description']['identifier']
                   for p in (RP / 'atmospherics').glob('*.json')}
    if fog_id not in fogs:
        problems.append('Elisar sky references missing fog ' + fog_id)
    if atmosphere_id not in atmospheres:
        problems.append('Elisar sky references missing atmosphere ' + atmosphere_id)
    loop = components.get('minecraft:ambient_sounds', {}).get('loop')
    if loop:
        definitions = read(RP / 'sounds/sound_definitions.json')['sound_definitions']
        if loop not in definitions:
            problems.append('Elisar sky references missing ambient sound ' + loop)
        else:
            for sound in definitions[loop]['sounds']:
                if not (RP / (sound['name'] + '.ogg')).is_file():
                    problems.append('missing ambient file ' + sound['name'])
    info['elisar_sky'] = desc['description']['identifier']


def check_dimension():
    """Validate the data-driven dimension exactly as the 1.26.50 format requires."""
    folder = BP / 'dimensions'
    path = folder / 'elisar.json'
    if not path.is_file():
        if folder.exists():
            problems.append('legacy build must not ship dimensions/')
        info['dimension'] = 'end-carrier'
        if (RP / 'biomes/elisar.client_biome.json').is_file():
            problems.append('legacy build must not ship the custom client biome')
        return
    dimension = read(path).get('minecraft:dimension', {})
    identifier = dimension.get('description', {}).get('identifier')
    if identifier != 'riftworld:elisar':
        problems.append('dimension identifier %r != riftworld:elisar' % (identifier,))
    components = dimension.get('components', {})
    if components.get('minecraft:generation', {}).get('generator_type') != 'void':
        problems.append('custom dimension generation must be void')
    height = components.get('minecraft:dimension_height', {})
    min_y, height_range = height.get('min_y'), height.get('height_range')
    if not isinstance(min_y, int) or min_y % 16 or min_y < -512:
        problems.append('dimension min_y %r is invalid' % (min_y,))
    if not isinstance(height_range, int) or height_range % 16 or not 16 <= height_range <= 1024:
        problems.append('dimension height_range %r is invalid' % (height_range,))
    if isinstance(min_y, int) and isinstance(height_range, int) and min_y + height_range > 512:
        problems.append('dimension min_y + height_range > 512')
    biome_id = components.get('minecraft:default_biome', {}).get('biome')
    if biome_id != 'riftworld:elisar':
        problems.append('dimension default biome %r != riftworld:elisar' % (biome_id,))
    biome = BP / 'biomes/elisar.biome.json'
    if not biome.is_file():
        problems.append('missing server biome biomes/elisar.biome.json')
    elif read(biome)['minecraft:biome']['description']['identifier'] != biome_id:
        problems.append('server biome identifier does not match the dimension default biome')
    client = RP / 'biomes/elisar.client_biome.json'
    if not client.is_file():
        problems.append('missing Elisar client biome')
    elif read(client)['minecraft:client_biome']['description']['identifier'] != 'riftworld:elisar':
        problems.append('Elisar client biome identifier mismatch')
    if (RP / 'biomes/the_end.client_biome.json').is_file():
        problems.append('modern build must not override the vanilla End client biome')
    info['dimension'] = 'custom'


def check_sounds():
    definitions = read(RP / 'sounds/sound_definitions.json')['sound_definitions']
    for key, body in definitions.items():
        for sound in body['sounds']:
            if not (RP / (sound['name'] + '.ogg')).is_file():
                problems.append('missing sound file ' + sound['name'])
    info['sounds'] = len(definitions)


def run(profile):
    global BP, RP
    suffix = '' if profile == 'modern' else '_legacy'
    BP = ROOT / ('build/riftworld_BP' + suffix)
    RP = ROOT / ('build/riftworld_RP' + suffix)
    if not BP.is_dir() or not RP.is_dir():
        return None
    problems.clear()
    info.clear()
    check_geometry()
    check_entities()
    check_behaviour_entities()
    check_items()
    check_structures()
    check_texts()
    check_sounds()
    check_fog()
    check_sky()
    check_dimension()
    return {'ok': not problems, 'info': dict(info), 'problems': list(problems)}


def main():
    results, failed = {}, False
    for profile in ('modern', 'legacy'):
        result = run(profile)
        if result is None:
            continue
        results[profile] = result
        if not result['ok']:
            failed = True
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if failed:
        for profile, result in results.items():
            if result['ok']:
                continue
            print('PROBLEMS (%s) %d' % (profile, len(result['problems'])))
            for item in result['problems'][:40]:
                print(' -', item)
        return 1
    print('QA OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
