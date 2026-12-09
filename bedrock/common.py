"""Shared paths and pack exporters; nothing here modifies the Java assets."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / 'mod/src/main'
ASSETS = MAIN / 'resources/assets/riftworld'
DATA = MAIN / 'resources/data/riftworld'
JAVA = MAIN / 'java/ru/aiforge/riftworld'
NS = 'riftworld:'
ENGINE = '1.21.0'
VERSION = [0, 1, 0]
BP_UUID = '416ce931-7dd7-4c77-ac12-2b0f3d321ee8'
RP_UUID = '0869c026-6d5a-42cf-8435-f3262d6d501c'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def definition(directory, name, kind, data, version=ENGINE):
    write(directory / (name + '.json'), {'format_version': version, 'minecraft:' + kind: data})


def box(origin, size):
    return {'origin': origin, 'size': size}


def geometry(path, name, bones, texture=(16, 16), bounds=(3, 3, 1)):
    desc = {'identifier': 'geometry.riftworld.' + name, 'texture_width': texture[0],
            'texture_height': texture[1], 'visible_bounds_width': bounds[0],
            'visible_bounds_height': bounds[1], 'visible_bounds_offset': [0, bounds[2], 0]}
    write(path, {'format_version': '1.12.0', 'minecraft:geometry': [{'description': desc, 'bones': bones}]})


def biome_filter(*tags):
    return {'any_of': [{'test': 'has_biome_tag', 'operator': '==', 'value': t} for t in tags]}


def pack_texture(rp, loc):
    path = Path(loc + '.png')
    copy(ASSETS / 'textures' / path, rp / 'textures/riftworld' / path)
    return 'textures/riftworld/' + loc
