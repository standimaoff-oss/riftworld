"""The 32-block Elisar galleon that Java builds voxel-by-voxel in WorldStructures.

Two Bedrock structures are shipped: the intact wreck and the broken-in-half
wreck (Java v0.58 sunk variant 1). Sails, keel, cabin, lanterns, barrels and the
captain's chests follow the Java material palette. Rotations are not baked in.
"""
import math

from structures import write_mcstructure

NX, NY, NZ = 34, 17, 15
DECK = 4
MASTS = (12, 24)


class Grid:
    def __init__(self):
        self.cells = {}
        self.palette = [('minecraft:air', {})]
        self.index = {('minecraft:air', ()): 0}

    def put(self, x, y, z, name, **states):
        if not (0 <= x < NX and 0 <= y < NY and 0 <= z < NZ):
            return
        key = (name, tuple(sorted(states.items())))
        if key not in self.index:
            self.index[key] = len(self.palette)
            self.palette.append((name, states))
        self.cells[(x, y, z)] = self.index[key]

    def data(self):
        layer0 = [-1] * (NX * NY * NZ)
        layer1 = [-1] * (NX * NY * NZ)
        for (x, y, z), i in self.cells.items():
            layer0[(y * NZ + z) * NX + x] = i
        return layer0, layer1


PROFILE = 'modern'
CHAIN = {'modern': 'minecraft:iron_chain', 'legacy': 'minecraft:chain'}


def set_profile(profile):
    global PROFILE
    PROFILE = profile


def half_width(x, broken=False):
    norm = (x - 16.2) / 16.2
    if broken and 15 <= x <= 18:
        return 0.0
    if norm >= 0:
        return max(1.1, 4.7 * math.pow(max(0.0, 1.0 - norm * norm * .92), .62) + .55)
    return max(1.3, 4.7 * (1.0 - .24 * norm * norm))


def build(variant):
    g = Grid()
    broken = variant == 1
    chests = []
    for x in range(NX):
        hw = half_width(x, broken)
        if hw <= 0:
            if x in (16, 17):
                g.put(x, DECK - 1, 7, 'minecraft:barrel', facing_direction=1)
                g.put(x, DECK, 5, 'riftworld:dark_planks')
                g.put(x, DECK, 9, 'riftworld:dark_planks')
                g.put(x, DECK - 2, 6, 'riftworld:ambra_planks')
            continue
        cabin = 3 if x <= 8 else (1 if x >= 27 else 0)
        deck = DECK + (1 if x >= 27 else 0)
        top = deck + cabin
        for z in range(NZ):
            dz = z - 7
            if abs(dz) > hw:
                continue
            keel = int(round((abs(dz) / max(.8, hw)) ** 2 * 2.2))
            for y in range(NY):
                shell = abs(dz) >= hw - .9 or y <= keel or x <= 1 or x >= NX - 2
                stripes = (x % 6 == 0) or (y == keel + 1)
                hull = 'riftworld:ambra_planks' if stripes else 'riftworld:dark_planks'
                if y < keel or (y <= keel + 1 and abs(dz) <= 1):
                    g.put(x, y, z, 'riftworld:dark_beam')
                elif shell and y <= top:
                    g.put(x, y, z, hull)
                elif y == deck or (cabin and y == top):
                    g.put(x, y, z, 'riftworld:sizo_planks')
                elif y < top:
                    g.put(x, y, z, 'minecraft:water' if broken else 'minecraft:air')
            # railing, with the gaps the Java version leaves for boarding
            if (x + 1) % 4:
                g.put(x, top + 1, int(round(7 - hw)), 'riftworld:dark_fence')
                g.put(x, top + 1, int(round(7 + hw)), 'riftworld:dark_fence')
        if cabin:
            for y in range(DECK + 2, top + 1):
                g.put(x, y, 3, 'riftworld:elisar_window')
                g.put(x, y, 11, 'riftworld:elisar_window')
    # bowsprit
    for i in range(5):
        g.put(31 + i, DECK + 1, 7, 'riftworld:dark_beam')
    # masts, yards, sails
    for mast in MASTS:
        for y in range(DECK + 1, NY):
            g.put(mast, y, 7, 'riftworld:dark_beam')
        yard = DECK + 8
        for z in range(2, 13):
            g.put(mast, yard, z, 'minecraft:spruce_planks')
        for y in range(DECK + 4, yard):
            for z in range(3, 12):
                if (y + z + mast) % 9 == 0:
                    continue
                g.put(mast, y, z, 'riftworld:elisar_plaster' if y in (DECK + 4, yard - 1) else 'minecraft:white_wool')
        for z in (2, 12):
            g.put(mast, DECK + 5, z, CHAIN[PROFILE], pillar_axis='y')
    # deck furniture and light
    g.put(3, DECK + 1, 7, 'riftworld:elisar_lantern')
    g.put(29, DECK + 2, 7, 'riftworld:elisar_lantern')
    for x, z in ((5, 5), (5, 9), (7, 4), (26, 5)):
        g.put(x, DECK + 1, z, 'minecraft:barrel', facing_direction=1)
    for x, z in ((6, 7), (25, 9)):
        g.put(x, DECK + 1, z, 'minecraft:chest', cardinal_direction='north')
        chests.append([x, DECK + 1, z])
    for x in range(2, 30, 5):
        g.put(x, DECK + 1, 7, 'riftworld:castle_carpet')
    if broken:
        # splintered ribs and torn sail cloth
        for x in (14, 19):
            for z in (3, 4, 9, 11):
                g.put(x, DECK, z, 'riftworld:dark_planks')
        for x in range(20, 26):
            g.put(x, DECK + 3, 4, 'minecraft:white_wool')
    else:
        for x in range(9, 27):
            g.put(x, DECK + 2, 7, 'riftworld:dark_fence')
    # kelp and coral on the seabed around the wreck
    for x in range(2, NX - 2, 3):
        for z in (1, 13):
            g.put(x, 0, z, 'riftworld:elisar_ivy')
    layer0, layer1 = g.data()
    return layer0, layer1, g.palette, chests


def build_ships(bp):
    meta = {}
    for variant, name in ((0, 'galleon_sunken'), (1, 'galleon_sunken_broken')):
        layer0, layer1, palette, chests = build(variant)
        write_mcstructure(bp/'structures/riftworld'/(name + '.mcstructure'), NX, NY, NZ, palette, layer0, layer1)
        meta[name] = {'size': [NX, NY, NZ], 'chests': chests}
    return {'offset': [16, DECK, 7], 'intact': meta['galleon_sunken'], 'broken': meta['galleon_sunken_broken']}
