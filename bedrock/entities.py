"""Client rigs, native Bedrock goals, loot and trade tables."""
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw

from common import ASSETS, JAVA, NS, ROOT, biome_filter, box, definition, geometry, pack_texture, read, write

FISH = ('silver', 'gold', 'striped', 'jelly', 'ray', 'angler', 'eel', 'surgeon', 'turtle', 'gloom', 'sting')
FOLK = ('elisar_villager', 'elisar_guard', 'elisar_archer')
EXCLUDE = {'scythe_item', 'ice_hail_boulder', 'ice_pillar', 'crystal_shard', 'crystal_shield'}
FLIERS = {'sky_dart_fish', 'paper_dragon', 'bone_raven', 'faceted_owl', 'ash_moth', 'sizo_leafwing', 'crystal_minion'}
AQUATIC = {'sea_fish', 'el_gran_maja', 'liopleurodon', 'coral_hermit_crab', 'reef_seahorse', 'ghost_squid', 'silver_sea_serpent'}
MAJORS = {'morgrath', 'el_gran_maja', 'rift_obelisk_boss', 'liopleurodon'}
HOSTILE = {'morgrath', 'ember_guard', 'rift_obelisk_boss', 'crystal_minion', 'hollowwatcher', 'ash_moth',
           'phantom_wolf', 'bone_raven', 'liopleurodon', 'silver_sea_serpent'}
LOOT = {'morgrath': ('morgrath_scythe', 1), 'ember_guard': ('guard_sickle', .25), 'rift_obelisk_boss': ('astral_prism', 1),
        'crystal_minion': ('riftcrystal', .5), 'hollowwatcher': ('hollowwatcher_ember', .75),
        'liopleurodon': ('liopleurodon_tooth', 1), 'el_gran_maja': ('sea_scale', 1),
        'porcelain_crane': ('porcelain_feather', .8), 'basalt_beetle': ('basalt_scute', .8),
        'ash_moth': ('ash_wing_dust', .75), 'phantom_wolf': ('phantom_fang', .85),
        'bone_raven': ('bone_pinion', .85), 'ghost_squid': ('abyssal_ink_sac', .85), 'silver_sea_serpent': ('sea_scale', .9)}


def java_stats():
    registry = (JAVA / 'registry/ModEntities.java').read_text()
    out = {}
    for name, cls, category, w, h in re.findall(
            r'TYPES\.register\("(\w+)".*?\b(\w+)::new,\s*MobCategory\.(\w+)\)\s*\.sized\((\d+(?:\.\d+)?)F,\s*(\d+(?:\.\d+)?)F\)', registry, re.S):
        file = next((JAVA / 'entity').rglob(cls + '.java'), None)
        text = file.read_text() if file else ''
        stats = [re.search(r'Attributes\.' + s + r',\s*(\d+(?:\.\d+)?)', text)
                 for s in ('MAX_HEALTH', 'MOVEMENT_SPEED', 'ATTACK_DAMAGE')]
        out[name] = [float(w), float(h), *(float(m[1]) if m else fallback for m, fallback in zip(stats, (12, .22, 4)))]
    return out


def sin(amp, speed, phase=0):
    return f'{amp:g} * math.sin(q.life_time * {math.degrees(3.6 * speed):.3f} + {math.degrees(phase):.3f})'


def source_geo(name):
    j = read(ASSETS / 'geo' / (name + '.json'))
    # Most custom rigs go through Java ModelPart (Y-down). These four rigs are
    # authored Y-up; the Java renderers explicitly invert ModelPart again, or
    # use a Y-up preview rig in place of their GLB.
    up = name in ('el_gran_maja', 'liopleurodon', 'rift_obelisk_boss', 'crystal_minion', 'crystal_shard')
    # Keep source cube dimensions for box UVs. Scale the model in a root
    # animation, not the cubes, so the original texture layout survives.
    scale = {'el_gran_maja': .15, 'rift_obelisk_boss': 1.95}.get(name, j['render_scale'])
    lift = 0 if up else (4 if name in FISH else 0)
    if name == 'liopleurodon':
        lift = 16
    center = 1675 if name == 'el_gran_maja' else 0
    root = {'name': 'port_root', 'pivot': [0, 0, 0]}
    bones = [root]
    anim = {'port_root': {'scale': scale}}
    for src in j['bones']:
        x,y,z = src['pivot']
        bone = {'name': src['name'], 'parent': src.get('parent', 'port_root'),
                'pivot': [x, (y if up else -y) + lift, z - center]}
        sign = [1,1,1] if up else [-1,1,-1]
        rot = [v * s for v,s in zip(src.get('rotation', (0,0,0)), sign)]
        if any(rot):
            bone['rotation'] = rot
        cubes = []
        for cu in src.get('cubes', []):
            a,b,c = cu['origin']
            u,v,w = cu['size']
            cube = {**cu, 'origin': [a, (b if up else -b-v) + lift, c-center]}
            cubes.append(cube)
        if cubes:
            bone['cubes'] = cubes
        bones.append(bone)
        if move := src.get('anim'):
            axis = 'xyz'.index(move.get('axis', 'y'))
            values = [0,0,0]
            values[axis] = sin(move['amp'] * sign[axis], move['speed'], move.get('phase', 0))
            anim[bone['name']] = {'rotation': values}
    if name == 'el_gran_maja':
        # A client-side curve, not a terrain collision or island-eating system.
        anim['port_root']['rotation'] = [sin(2.0, .10), 0, sin(1.2, .15)]
        anim['jaw']['rotation'][0] = '8 - 21 * math.pow(math.max(0, math.sin(q.life_time * 15)), 16)'
        for i in range(1,7):
            anim[f'tail_{i}']['rotation'][0] = '0.9 * math.pow(math.max(0, math.sin(q.life_time * 8)), 12)'
    if name == 'liopleurodon':
        for i, n in enumerate(('body_mid','body_rear','tail_1','tail_2')):
            anim[n] = {'rotation': [0,sin(2+i*2, .9, -.53*i),0]}
    if name == 'rift_obelisk_boss':
        anim['body'] = {'position': [0, sin(1, .45), 0]}
        for i,n in enumerate(('ring_inner','ring_mid','ring_outer','orbit_shards')):
            anim[n] = {'rotation': [0, f'q.life_time * {22 * (-1 if i % 2 else 1)}', 0]}
    # The geometry needs visible bounds large enough even when the anchor is offscreen.
    extent = max(max(abs(c['origin'][i]), abs(c['origin'][i]+c['size'][i]))
                 for b in bones for c in b.get('cubes', []) for i in (0,2))
    bounds = (round(extent*scale/8+5, 2), 22 if name == 'el_gran_maja' else (12 if name in MAJORS else 5), 1)
    return bones, (j['texture_width'], j['texture_height']), bounds, anim, j.get('translucent', False)


def folk_geo(name):
    text = (JAVA / 'client/model/ElisarFolkModels.java').read_text()
    classes = dict(zip(FOLK, ('Villager','Guard','Archer')))
    text = text.split(f'class {classes[name]} extends', 1)[1].split('return LayerDefinition.create', 1)[0]
    pivots = {'root': (0,0,0)}
    b = [{'name': 'root', 'pivot': [0,0,0]}]
    for parent, bone, body, pose in re.findall(r'(\b\w+)\.addOrReplaceChild\("(\w+)", CubeListBuilder\.create\(\)(.*?), PartPose\.offset(?:AndRotation)?\((.*?)\)\);', text, re.S):
        parent = parent.removeprefix('p_')
        vals = [float(v.strip().removesuffix('F')) for v in pose.split(',')]
        px,py,pz = tuple(a+c for a,c in zip(pivots[parent], vals))
        pivots[bone] = (px,py,pz)
        n = {'name': bone, 'parent': parent, 'pivot': [px, 24-py, pz]}
        if len(vals) == 6:
            n['rotation'] = [round(math.degrees(v) * s, 4) for v,s in zip(vals[3:], (-1,1,-1))]
        cubes = []
        for u,v,data,inflate in re.findall(r'\.texOffs\((\d+), (\d+)\)\.addBox\((.*?), new CubeDeformation\((.*?)F\)\)', body):
            x,y,z,a,h,d = [float(f.strip().removesuffix('F')) for f in data.split(',')]
            cubes.append({**box([px+x, 24-py-y-h, pz+z], [a,h,d]), 'uv': [int(u),int(v)], 'inflate': float(inflate)})
        if cubes:
            n['cubes'] = cubes
        b.append(n)
    stand = "q.property('riftworld:daily') == 'idle' || q.ground_speed > 0.03 || q.is_trading"
    asleep = "q.property('riftworld:daily') == 'sleep' && q.is_sleeping"
    seated = "q.property('riftworld:daily') == 'market' && q.ground_speed <= 0.03 && !q.is_trading"
    pray = "q.property('riftworld:daily') == 'pray' && q.ground_speed <= 0.03 && !q.is_trading"
    an = {'head': {'rotation': ['q.target_x_rotation', 'q.target_y_rotation', 0]}}
    if name == 'elisar_villager':
        an['head']['rotation'][0] = f'{pray} ? 25 : q.target_x_rotation'
        an['root'] = {'position': [0, f'{seated} ? -7 : 0', 0], 'rotation': [f'{asleep} ? 90 : 0', 0, 0]}
    for side, sign in (('left',1),('right',-1)):
        motion = f'{sign * 32} * math.cos(q.modified_distance_moved * 40) * math.clamp(q.modified_move_speed, 0, 1)'
        an[side+'_leg'] = {'rotation': [f'{stand} ? {motion} : ({seated} ? 82 : 0)' if name == 'elisar_villager' else motion,0,0]}
        if name != 'elisar_villager':
            an[side+'_arm'] = {'rotation': [f'-({motion}) * 0.65',0,0]}
    return b, (128,128), (3,4,1), an


def proxy_geo(rp, name):
    """Compact shape rigs for Java renderers that have no compatible cuboid source."""
    typ = {'morgrath': 'ember', 'ember_guard': 'ember', 'paper_dragon': 'dragon', 'blossom_stag': 'stag',
           'sky_dart_fish': 'dart', 'spatial_rift': 'rift'}[name]
    palettes = {'ember': ['#302620','#624335','#932e22','#d55f25','#ffbb55','#e0d4b1'],
                'dragon': ['#d5c6ae','#f7f1e4','#e5d9c5','#a43435','#9e763d','#312a2a'],
                'stag': ['#e8e6eb','#fffbf4','#c4badc','#ab8b67','#ca92c5','#4c4557'],
                'dart': ['#e3f2f0','#f9ffef','#69a99a','#b6d6eb','#bc9b5e','#304047'],
                'rift': ['#e6eafa','#ffffff','#e0b6fd','#addaf0','#8290de','#7064b5']}
    colors = palettes[typ]
    tex = Image.new('RGB', (48,8)); draw = ImageDraw.Draw(tex)
    for i, c in enumerate(colors):
        draw.rectangle((i*8,0,i*8+7,7), fill=c)
    path = rp/'textures/riftworld/entity'/f'{name}_bedrock.png'
    path.parent.mkdir(parents=True, exist_ok=True); tex.save(path)
    bones, anim = [], {}
    def add(n, pivot, pieces, parent=None):
        b = {'name': n, 'pivot': pivot, 'cubes': []}
        if parent:
            b['parent'] = parent
        for origin,size,color,*rot in pieces:
            c = {**box(origin,size), 'uv': {f: {'uv': [color*8+1,1], 'uv_size': [6,6]} for f in ('north','south','east','west','up','down')}}
            if rot:
                c.update({'pivot': pivot, 'rotation': rot[0]})
            b['cubes'].append(c)
        bones.append(b)
    if typ == 'dragon':
        add('head',[0,8,-36],[([-10,1,-56],[20,17,31],1),([-7,2,-73],[14,8,27],2),([-12,10,-58],[4,6,5],5),
                             ([8,10,-58],[4,6,5],5),([-12,16,-46],[4,21,7],4,[34,0,-22]),
                             ([8,16,-46],[4,21,7],4,[34,0,22]),([-9,0,-75],[2,2,31],3,[0,32,0]),([7,0,-75],[2,2,31],3,[0,-32,0])])
        add('jaw',[0,4,-46],[([-8,-4,-69],[16,5,30],0)],'head'); anim['jaw'] = {'rotation':[sin(5,.7),0,0]}
        for i in range(23):
            z = -27+i*15; r = round(12-8*(i/22)**1.7,2); n = 'coil_'+str(i)
            add(n,[0,7,z],[([-r,7-r,z],[2*r,2*r,17],1,[0,0,45]),([-r/2,7+r,z+2],[r,6,8],2,[22,0,0])],
                'head' if i == 0 else 'coil_'+str(i-1))
            anim[n] = {'rotation':[sin(2.6,.68,-i*.37),sin(3.2,.61,-i*.42),0]}
        for z,i in ((30,4),(163,12)):
            for direction in (-1,1):
                x = min(direction*10,direction*33); n = f'foot_{i}_{direction+1}'
                add(n,[direction*11,8,z],[([x,-3,z],[23,6,8],0,[0,30*direction,25*direction])],f'coil_{i}')
                anim[n] = {'rotation':[sin(8,1.6),0,0]}
    elif typ == 'stag':
        add('body',[0,0,0],[([-6,13,-9],[12,11,21],1)])
        add('head',[0,20,-8],[([-3,19,-15],[6,10,7],0,[-20,0,0]),([-4,27,-18],[8,7,7],1),([-3,27,-22],[6,5,5],2),
                            ([-4,31,-19],[2,2,3],5),([2,31,-19],[2,2,3],5)],'body')
        for x in (-4,4):
            add('antler_'+str(x+4),[x,33,-12],[([x-1,33,-12],[2,12,2],3,[20,0,x*6]),([x-1,41,-13],[3,4,4],4),
                                             ([x-1,36,-15],[2,6,6],3,[-30,0,x*5])],'head')
            for z in (-7,7):
                n=f'leg_{x+4}_{z+7}'
                add(n,[x,15,z],[([x-1.5,0,z-1.5],[3,16,3],0),([x-1.5,0,z-2],[3,2,4],5)],'body')
                anim[n]={'rotation':[f'{31 if x*z > 0 else -31} * math.cos(q.modified_distance_moved * 57) * q.modified_move_speed',0,0]}
    elif typ == 'dart':
        add('body',[0,4,0],[([-2,2,-4],[4,5,9],0),([-1,3,-7],[2,2,4],4),([-1,4,3],[2,2,6],2)])
        for z in (-2,2):
            for x in (-1,1):
                n=f'wing_{x+1}_{z+2}'
                add(n,[x,6,z],[([min(x,x*8),6,z],[7,1,3],3,[0,18*x,0])],'body')
                anim[n]={'rotation':[0,0,sin(x*36,10)]}
    elif typ == 'rift':
        add('body',[0,16,0],[([-2,0,-1],[4,54,2],1,[0,0,-8]),([-3,9,-1],[6,42,2],2,[0,0,18]),
                            ([-1,13,-1],[2,27,2],3,[0,0,38]),([-1,26,-1],[2,31,2],4,[0,0,-28])])
        anim['body']={'rotation':[0,'q.life_time * 26',0]}
    else:
        s = 1.35 if name == 'morgrath' else .9
        def pieces(items):
            return [([r*s for r in a],[r*s for r in d],c,*rot) for a,d,c,*rot in items]
        add('body',[0,0,0],pieces([([-8,12,-5],[16,15,10],0),([-6,16,-6],[12,8,2],1),([-3,19,-7],[6,4,1],3),
                                 ([-9,11,4],[18,18,2],2)]))
        add('head',[0,29*s,0],pieces([([-5,26,-6],[10,10,11],1),([-5,32,-7],[10,2,1],4),([-9,34,-3],[3,10,4],5,[12,0,-25]),
                                       ([6,34,-3],[3,10,4],5,[12,0,25])]),'body')
        anim['head']={'rotation':['q.target_x_rotation','q.target_y_rotation',0]}
        for x in (-1,1):
            add('leg_'+str(x+1),[x*4*s,14*s,0],pieces([([x*4-2.5,0,-3],[5,14,6],0),([x*4-3,0,-6],[6,4,9],1)]),'body')
            weapon = [([8,2,-7],[2,25,2],1),([8,25,-11],[2,4,19],2),([8,25,-12],[2,2,20],4)] if x == 1 else []
            add('arm_'+str(x+1),[x*10*s,24*s,0],pieces([([x*10-3,9,-4],[6,17,7],0),([x*10-4,22,-5],[8,6,9],2),*weapon]),'body')
            for n,sign in (('leg',1),('arm',-1)):
                anim[n+'_'+str(x+1)]={'rotation':[f'{x*sign*28} * math.cos(q.modified_distance_moved * 50) * q.modified_move_speed',0,0]}
    return bones, (48,8), (29 if typ=='dragon' else 6, 8, 2), anim, str(path.relative_to(rp).with_suffix(''))


def entity_texture(rp, model):
    if (ASSETS / 'textures' / 'entity' / (model + '.png')).is_file():
        return pack_texture(rp, 'entity/' + model)
    return pack_texture(rp, 'entity/porcelain_crane')


def render_entity(rp, name, model):
    bb = ROOT / 'blockbench/riftworld_fauna/bedrock'
    blend = False
    if (bb / (model + '.geo.json')).exists():
        g = read(bb / (model + '.geo.json'))['minecraft:geometry'][0]
        g['description']['identifier'] = 'geometry.riftworld.' + name
        write(rp/'models/entity'/f'{name}.geo.json', {'format_version':'1.12.0','minecraft:geometry':[g]})
        source = read(bb / (model + '.animation.json'))['animations']
        selected = {key: source[key] for key in source if key in ('idle', 'walk', 'swim', 'fly', 'flight')}
        active = {}
        for key in selected:
            active[key] = '1.0' if key == 'idle' else ('q.modified_move_speed > 0.02' if key not in ('fly','flight') else '!q.is_on_ground')
        blend = model in ('ghost_squid', 'ash_moth')
        texture = entity_texture(rp, model)
    else:
        if model in FOLK:
            bones, dims, bounds, animation = folk_geo(model)
            texture = entity_texture(rp, model)
        elif (ASSETS/'geo'/(model+'.json')).exists():
            bones, dims, bounds, animation, blend = source_geo(model)
            texture = entity_texture(rp, model)
            if model == 'el_gran_maja':
                path = rp / (texture + '.png')
                with Image.open(path) as im:
                    smaller = im.resize((2048,2048), Image.Resampling.LANCZOS)
                smaller.save(path, optimize=True)
        else:
            bones,dims,bounds,animation,texture = proxy_geo(rp,model)
        selected, active = {'life': {'loop':True, 'bones':animation}}, {'life':'1.0'}
        geometry(rp/'models/entity'/f'{name}.geo.json',name,bones,dims,bounds)
    anim_names = {k: 'animation.riftworld.' + name + '.' + k for k in selected}
    write(rp/'animations'/f'{name}.animation.json', {'format_version':'1.8.0','animations': {anim_names[k]:v for k,v in selected.items()}})
    d = {'identifier': NS+name, 'materials':{'default':'entity_alphablend' if blend else 'entity_alphatest'},
         'textures': {'default':texture}, 'geometry': {'default':'geometry.riftworld.'+name},
         'render_controllers':['controller.render.default'], 'animations':anim_names,
         'scripts':{'animate':[{k:cond} for k,cond in active.items()]}, 'enable_attachables':True}
    definition(rp/'entity',name,'client_entity',{'description':d},'1.10.0')


def goal(c, n, priority, **params):
    c['minecraft:behavior.'+n] = {'priority': priority, **params}


def filter_family(*families):
    return {'any_of': [{'test':'is_family', 'subject':'other', 'value':f} for f in families]}


def professions(bp, groups, events):
    trade = {'farmer': ('wheat', 16, 'bread', 4), 'baker': ('wheat', 20, 'pumpkin_pie', 2),
             'fisherman': ('cod', 12, 'cooked_salmon', 4), 'blacksmith': ('raw_iron', 8, NS+'aurite_ingot', 1),
             'hunter': ('rabbit_hide', 8, 'arrow', 12), 'merchant': ('leather', 10, NS+'bridge_rope', 4),
             'innkeeper': ('apple', 12, 'cooked_beef', 4), 'guard': ('coal', 16, NS+'elisar_guard_sword', 1)}
    def entry(item, qty):
        return {'item': item if ':' in item else 'minecraft:'+item, 'quantity':qty, 'price_multiplier':0}
    def offer(a, aq, b, bq, uses):
        return {'wants':[entry(a,aq)],'gives':[entry(b,bq)],'trader_exp':1, 'max_uses':uses, 'reward_exp':True}
    def schedule_test(op, value):
        return {'test':'hourly_clock_time','operator':op,'value':value}
    schedule = [('pray',0,2000,['altar_stone','sacred_poles','chapel_altar']),('market',2000,11000,['market_stall','shop_counter','bar_counter']),
                ('idle',11000,13000,[]),('sleep',13000,23000,[]),('idle',23000,24000,[])]
    daily = sorted({s for s,*_ in schedule})
    groups['schedule']={'minecraft:scheduler':{'min_delay_secs':0,'max_delay_secs':4,'scheduled_events':[
        {'filters':{'all_of':[schedule_test('>=',a),schedule_test('<',b)]},'event':NS+s} for s,a,b,_ in schedule]}}
    for state,_,_,blocks in schedule:
        data = {}
        if blocks:
            goal(data,'move_to_block',5,tick_interval=60,search_range=12,search_height=4,goal_radius=1.4,
                 target_blocks=[NS+b for b in blocks],stay_duration=25,start_chance=.25)
        if state == 'sleep':
            goal(data,'sleep',3,speed_multiplier=.65,search_radius=12)
        groups[state] = data
        events[NS+state]={'remove':{'component_groups':[g for g in daily if g!=state]}, 'add':{'component_groups':[state]},
                          'set_property':{NS+'daily':state}}
    choices=[]
    for role,(w,wq,g,gq) in trade.items():
        filename=f'trading/elisarian/{role}.json'
        coin=NS+'elisar_ducat'
        offers=[offer(w,wq,coin,1,12),offer(coin,5 if role in ('blacksmith','guard') else 2,g,gq,8)]
        write(bp/filename,{'format_version':'1.18.10','tiers':[{'total_exp_required':0,'groups':[{'num_to_select':2,'trades':offers}]}]})
        groups[role]={'minecraft:economy_trade_table':{'display_name':'riftworld.trade.'+role,'table':filename,
                                                       'new_screen':True,'persist_trades':True}}
        choices.append({'weight':1,'add':{'component_groups':[role,'schedule']}})
        events[NS+'profession_'+role]={'add':{'component_groups':[role,'schedule']}}
    events['minecraft:entity_spawned']={'randomize':choices}


def mob_components(name, stats, bp, fish):
    w,h,hp,speed,damage = stats
    water, fly, hostile = fish or name in AQUATIC, name in FLIERS, name in HOSTILE
    groups, events, props = {},{},{}
    if name == 'el_gran_maja':
        w,h = 3.5,3.0
    c = {'minecraft:type_family':{'family':[name,'riftworld_mob','mob']+(['monster'] if hostile else [])},
         'minecraft:collision_box':{'width':w,'height':h},'minecraft:health':{'value':hp,'max':hp},
         'minecraft:movement':{'value':max(.08,min(speed,.34))},'minecraft:nameable':{},
         'minecraft:physics':{'has_gravity':not (water or fly)},'minecraft:pushable':{'is_pushable':name not in MAJORS,'is_pushable_by_piston':False},
         'minecraft:experience_reward':{'on_death':'q.last_hit_by_player ? '+str(20 if name in MAJORS else 3)+' : 0'}}
    if water:
        c.update({'minecraft:breathable':{'total_supply':15,'suffocate_time':0,'breathes_water':True,'breathes_air':False},
                  'minecraft:underwater_movement':{'value':max(.10,min(speed,.3))},'minecraft:movement.sway':{},
                  'minecraft:navigation.generic':{'can_walk':False,'can_swim':True,'can_sink':False,'can_breach':False}})
        goal(c,'random_swim',7,speed_multiplier=.65 if name=='el_gran_maja' else 1, xz_dist=15 if name in MAJORS else 7, y_dist=3, interval=28)
    elif fly:
        c.update({'minecraft:can_fly':{},'minecraft:movement.fly':{},'minecraft:flying_speed':{'value':max(.07,min(speed,.23))},
                  'minecraft:navigation.fly':{'can_path_from_air':True,'can_walk':False,'can_path_over_water':True}})
        goal(c,'random_fly',8,xz_dist=14,y_dist=5, y_offset=0, speed_multiplier=.8)
    else:
        c.update({'minecraft:movement.basic':{},'minecraft:navigation.walk':{'can_path_over_water':False,'can_open_doors':False,'avoid_water':True},
                  'minecraft:jump.static':{}})
        goal(c,'random_stroll',8,speed_multiplier=.72)
        goal(c,'look_at_player',6,look_distance=7,probability=.08)
        goal(c,'random_look_around',10)
    if name in MAJORS and name != 'el_gran_maja':
        c['minecraft:boss']={'name':'entity.'+NS+name+'.name','hud_range':36,'should_darken_sky':False}
    if name in ('morgrath','ember_guard','hollowwatcher','crystal_minion','rift_obelisk_boss','basalt_beetle'):
        c['minecraft:fire_immune']={}
    if hostile or name in ('elisar_guard','elisar_archer'):
        army = name in FOLK
        c['minecraft:attack']={'damage':damage}
        f = filter_family('monster') if army else filter_family('player')
        if water:
            f = {'all_of':[f,{'test':'in_water','subject':'other','value':True}]}
        goal(c,'nearest_attackable_target',2,within_radius=18,reselect_targets=True,
             entity_types=[{'filters':f,'max_dist':18,'must_see':True}])
        if name == 'elisar_archer':
            c['minecraft:shooter']={'def':'minecraft:arrow'}
            goal(c,'ranged_attack',3,attack_radius=16,attack_interval_min=1.3,attack_interval_max=2.5)
        else:
            goal(c,'melee_attack',3,speed_multiplier=1.28,track_target=True,reach_multiplier=1.4 if name in MAJORS else 1.05)
    if name in FOLK:
        c['minecraft:persistent']={}
    else:
        c['minecraft:despawn']={'despawn_from_distance':{'min_distance':36,'max_distance':72}}
    if name == 'elisar_villager':
        props[NS+'daily']={'type':'enum','values':['idle','market','pray','sleep'],'default':'idle','client_sync':True}
        goal(c,'panic',1,speed_multiplier=1.1)
        goal(c,'trade_with_player',2)
        goal(c,'trade_interest',4,within_radius=5,interest_time=14)
        c['minecraft:dweller']={'dwelling_type':'village','dweller_role':'inhabitant','update_interval_base':60,
                                'update_interval_variant':40,'can_find_poi':True,'can_migrate':True}
        professions(bp,groups,events)
    if name == 'elisar_guard':
        # Java pairs guards on patrol. Bedrock goals have no squad link, so the
        # guard patrols and defends the settlement (iron-golem village goals).
        goal(c,'move_through_village',6,speed_multiplier=.6,only_at_night=False,radius=26)
        goal(c,'defend_village_target',4,must_reach=True,attack_chance=.85)
    if name == 'rift_obelisk_boss':
        c['minecraft:pushable']={'is_pushable':False,'is_pushable_by_piston':False}
        c['minecraft:movement']={'value':0}
        c.pop('minecraft:behavior.random_stroll', None)
    if name == 'spatial_rift':
        c={'minecraft:collision_box':{'width':.4,'height':2},'minecraft:physics':{'has_gravity':False,'has_collision':False},
           'minecraft:type_family':{'family':['rift_visual']}}
    if name == 'paper_dragon':
        papers=[NS+x+'_paper' for x in ('gilded','emerald','diamond','amethyst','crimson','lapis')]
        c['minecraft:tameable']={'probability':.33,'tame_items':papers,'tame_event':{'event':NS+'tamed','target':'self'}}
        groups['tamed']={'minecraft:is_tamed':{},'minecraft:persistent':{},'minecraft:interact':{'interactions':[{
            'interact_text':'action.interact.saddle','use_item':True,
            'on_interact':{'filters':{'all_of':[{'test':'is_owner','subject':'other','value':True},
                                               {'test':'has_equipment','domain':'hand','subject':'other','value':NS+'dragon_saddle'}]},
                           'event':NS+'saddle','target':'self'}}]}}
        groups['saddled']={'minecraft:rideable':{'seat_count':1,'family_types':['player'],'interact_text':'action.interact.ride.horse',
                                               'seats':[{'position':[0,2.8,.6]}]},'minecraft:is_saddled':{},
                           'minecraft:input_air_control':{'max_turn':40},
                           'minecraft:behavior.controlled_by_player':{'priority':0,'mount_speed_multiplier':1.2}}
        events[NS+'tamed']={'add':{'component_groups':['tamed']},'remove':{'component_groups':['wild']}}
        groups['wild']={'minecraft:despawn':c.pop('minecraft:despawn')}
        events['minecraft:entity_spawned']={'add':{'component_groups':['wild']}}
        events[NS+'saddle']={'add':{'component_groups':['saddled']},'remove':{'component_groups':['saddle_offer']}}
        # Isolate the saddle offer so it cannot consume a second saddle.
        groups['saddle_offer']={'minecraft:interact':groups['tamed'].pop('minecraft:interact')}
        events[NS+'tamed']['add']['component_groups'].append('saddle_offer')
    if fish or name in LOOT:
        item,chance = LOOT.get(name,('minecraft:cod',.7))
        lootpath=f'loot_tables/entities/{name}.json'
        c['minecraft:loot']={'table':lootpath}
        write(bp/lootpath,{'pools':[{'rolls':1,'entries':[{'type':'item','name':item if ':' in item else NS+item}],
                                    'conditions':[{'condition':'random_chance','chance':chance}]}]})
    desc={'identifier':NS+name,'is_spawnable':False,'is_summonable':True,
          'spawn_category':'water_ambient' if water else ('monster' if hostile else 'creature')}
    if props:
        desc['properties']=props
    return {'description':desc,'components':c,'component_groups':groups,'events':events}


SPAWN = {
    'porcelain_crane': ('plains','river'), 'amethyst_fox': ('forest','taiga'), 'basalt_beetle': ('mesa',),
    'ash_moth': ('mesa','nether'), 'azure_frog': ('swamp',), 'blossom_snail': ('forest','jungle'),
    'phantom_wolf': ('taiga','roofed'), 'sizo_leafwing': ('forest',), 'faceted_owl': ('taiga',),
    'crystal_gecko': ('mountain','mesa'), 'bone_raven': ('mesa','mountain'), 'blossom_stag': ('forest','plains'),
    'sky_dart_fish': ('river','forest'), 'paper_dragon': ('mountain','extreme_hills'),
    'liopleurodon': ('deep','ocean'), 'el_gran_maja': ('deep','ocean'), 'silver_sea_serpent': ('ocean',),
    'ghost_squid': ('ocean',), 'coral_hermit_crab': ('warm_ocean','ocean'), 'reef_seahorse': ('warm_ocean','ocean'),
}


def spawn_rule(bp,name, fish):
    water = fish or name in AQUATIC
    major = name in MAJORS
    hostile = name in HOSTILE and not water
    tags = SPAWN.get(name, ('ocean',))
    rare = major or name == 'paper_dragon'
    water_tags = {'all_of':[{'test':'has_biome_tag','value':'ocean'}, {'test':'has_biome_tag','value':'deep'}]} if major else biome_filter(*tags)
    if name in ('coral_hermit_crab', 'reef_seahorse'):
        water_tags = {'all_of':[{'test':'has_biome_tag','value':t} for t in ('ocean','warm')]}
    c = {'minecraft:weight':{'default':1 if rare else (4 if fish else 6)},
         'minecraft:density_limit':{'surface':1 if rare else (3 if water else 2),'underground':1 if water else 0},
         'minecraft:spawns_on_surface':{},'minecraft:biome_filter':water_tags if water else biome_filter(*tags)}
    if water:
        c['minecraft:spawns_underwater']={}
        c['minecraft:height_filter']={'min':-45 if major else (0 if name=='ghost_squid' else 37),
                                     'max':29 if major or name=='ghost_squid' else 62}
    elif hostile and name != 'ash_moth':
        c['minecraft:brightness_filter']={'min':0,'max':7,'adjust_for_weather':True}
        c['minecraft:difficulty_filter']={'min':'easy','max':'hard'}
    if fish and name in ('silver_fish','gold_fish','striped_fish','surgeon_fish'):
        c['minecraft:herd']={'min_size':2,'max_size':3}
    definition(bp/'spawn_rules',name,'spawn_rules',{'description':{'identifier':NS+name,
        'population_control':'water_animal' if water else ('monster' if hostile else 'animal')},'conditions':[c]},'1.8.0')


def build_entities(bp,rp):
    stats = java_stats()
    entities={n:n for n in stats if n not in EXCLUDE}
    entities['sea_fish']='silver'
    for f in FISH:
        entities[f if f=='turtle' else f+'_fish']=f
    eggs = {}
    for name,model in sorted(entities.items()):
        fish = model in FISH
        definition(bp/'entities',name,'entity',mob_components(name,stats.get('sea_fish' if fish else name) or [1,2,20,.2,4],bp,fish))
        render_entity(rp,name,model)
        if name in SPAWN or fish and name!='sea_fish':
            spawn_rule(bp,name,fish)
        if name not in ('spatial_rift','sea_fish'):
            eggs[name+'_spawn_egg']=name
    return entities,eggs
