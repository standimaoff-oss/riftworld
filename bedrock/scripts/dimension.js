// Elisar as a real separate dimension.
//
// Bedrock has no data-driven dimensions (verified against the 1.26.70.3 vanilla
// samples), therefore the End - a genuine dimension with its own sky, no
// weather and no day cycle - is used as the carrier. This module builds a White
// City in a remote corner of it and runs the portal, the return seal and fog.
import { ItemStack, system, world } from '@minecraft/server';
import { CITY_KEY, ELISAR, FOG_ID, FOG_TAG, RETURN_DIM_KEY, RETURN_KEY } from './const.js';
import { actionBarKey, chance, distance, msg, safe } from './util.js';

const ARRIVAL = { x: ELISAR.x + 0.5, y: ELISAR.y + 1, z: ELISAR.z + 26.5 };
const SITE_RADIUS = 240;
const TICKING_AREA = 'rw_elisar';
// dx / dz are offsets of each structure's north-west corner from the plaza
// centre. Footprints stay inside the 100 x 100 plaza (half = 50).
const BUILDINGS = [
  ['city_temple_great', -17, -16],
  ['city_guildhall', 12, -38],
  ['city_tavern', 26, -38],
  ['city_forge', -40, 0],
  ['city_shop', -40, 14],
  ['city_bakery', -40, 27],
  ['city_house_a', 30, 4],
  ['city_house_b', 30, 16],
  ['city_house_c', 30, 28],
  ['city_house_d', -30, 30],
  ['city_house_e', -18, 30],
  ['city_manor', 4, 29],
];
const LANTERNS = [
  [-36, -36], [0, -36], [36, -36], [-36, 0], [36, 0], [-36, 36], [0, 36], [36, 36],
  [-12, 0], [12, 0], [0, 8], [0, 22], [-24, 22], [24, 22],
];

export function endDimension() {
  for (const id of ['the_end', 'minecraft:the_end']) {
    try {
      const dimension = world.getDimension(id);
      if (dimension) return dimension;
    } catch { /* try the next spelling */ }
  }
  return undefined;
}

export function inElisar(player) {
  return player.dimension.id === 'minecraft:the_end'
    && distance(player.location, { x: ELISAR.x, y: ELISAR.y, z: ELISAR.z }) < SITE_RADIUS;
}

function command(dimension, text) {
  try {
    dimension.runCommand(text);
    return true;
  } catch {
    return false;
  }
}

function fillCommand(dimension, x1, y1, z1, x2, y2, z2, block) {
  return command(dimension, `fill ${x1} ${y1} ${z1} ${x2} ${y2} ${z2} ${block}`);
}

// Slow, command-free fallback for worlds where commands are unavailable.
function fillBlocks(dimension, x1, y1, z1, x2, y2, z2, block) {
  let x = x1, y = y1, z = z1;
  const handle = system.runInterval(() => {
    let placed = 0;
    while (placed < 400) {
      try { dimension.getBlock({ x, y, z })?.setType(block); } catch { /* unloaded */ }
      placed++;
      z++;
      if (z > z2) {
        z = z1;
        x++;
        if (x > x2) {
          x = x1;
          y++;
          if (y > y2) {
            system.clearRun(handle);
            return;
          }
        }
      }
    }
  }, 1);
}

function platformLayer(dimension, half, y, block) {
  const x1 = ELISAR.x - half, x2 = ELISAR.x + half - 1;
  const z1 = ELISAR.z - half, z2 = ELISAR.z + half - 1;
  if (!fillCommand(dimension, x1, y, z1, x2, y, z2, block)) {
    fillBlocks(dimension, x1, y, z1, x2, y, z2, block);
  }
}

function rim(dimension, half, y, block) {
  const x1 = ELISAR.x - half, x2 = ELISAR.x + half - 1;
  const z1 = ELISAR.z - half, z2 = ELISAR.z + half - 1;
  for (const [ax, ay, az, bx, by, bz] of [
    [x1, y, z1, x2, y, z1], [x1, y, z2, x2, y, z2],
    [x1, y, z1, x1, y, z2], [x2, y, z1, x2, y, z2],
  ]) {
    if (!fillCommand(dimension, ax, ay, az, bx, by, bz, block)) {
      fillBlocks(dimension, ax, ay, az, bx, by, bz, block);
    }
  }
}

function supplies(dimension) {
  let chest;
  try {
    chest = dimension.getBlock({ x: ELISAR.x + 8, y: ELISAR.y + 1, z: ELISAR.z + 26 })
      ?.getComponent('minecraft:inventory')?.container;
  } catch { chest = undefined; }
  if (!chest) return;
  for (const [identifier, count] of [
    ['riftworld:elisar_ducat', 32], ['riftworld:aurite_ingot', 8], ['riftworld:rift_atlas', 1],
    ['minecraft:bread', 12], ['riftworld:resonance_stone', 2], ['minecraft:golden_apple', 2],
  ]) {
    try { chest.addItem(new ItemStack(identifier, count)); } catch { /* missing item */ }
  }
}

function spawnCitizens(dimension) {
  const citizens = [
    ['elisar_villager', 2, 4], ['elisar_villager', -3, 8], ['elisar_villager', 6, 2],
    ['elisar_guard', -7, 10], ['elisar_guard', 9, 12], ['elisar_archer', 0, 14],
    ['porcelain_crane', -9, -4], ['faceted_owl', 8, 16],
  ];
  for (const [type, dx, dz] of citizens) {
    try {
      dimension.spawnEntity('riftworld:' + type, { x: ELISAR.x + dx, y: ELISAR.y + 2, z: ELISAR.z + dz });
    } catch { /* no room, e.g. inside a building */ }
  }
}

export function buildCity(dimension, done) {
  // Arrival pad first: the player may already be descending above the site.
  platformLayer(dimension, 6, ELISAR.y, 'riftworld:temple_floor');
  // A tapered root makes the plate read as a floating island, not a slab.
  platformLayer(dimension, 44, ELISAR.y - 4, 'riftworld:gilded_ivory_marble');
  platformLayer(dimension, 33, ELISAR.y - 6, 'riftworld:gilded_ivory_marble');
  platformLayer(dimension, 22, ELISAR.y - 8, 'riftworld:elisar_bricks');
  platformLayer(dimension, 11, ELISAR.y - 10, 'riftworld:elisar_bricks');
  platformLayer(dimension, 48, ELISAR.y - 2, 'riftworld:gilded_ivory_marble');
  platformLayer(dimension, 45, ELISAR.y - 1, 'riftworld:ivory_marble');
  platformLayer(dimension, 40, ELISAR.y, 'riftworld:temple_floor');
  rim(dimension, 40, ELISAR.y + 1, 'riftworld:elisar_bricks');
  let index = 0;
  const pending = BUILDINGS.map(([name, dx, dz]) => () => {
    try {
      world.structureManager.place('riftworld:' + name, dimension,
        { x: ELISAR.x + dx, y: ELISAR.y + 1, z: ELISAR.z + dz }, { includeEntities: false });
    } catch (error) {
      console.warn('[riftworld:city] ' + name + ': ' + error);
    }
  });
  pending.push(() => {
    try {
      dimension.getBlock({ x: ELISAR.x, y: ELISAR.y + 1, z: ELISAR.z + 33 })?.setType('riftworld:rift_return');
      dimension.getBlock({ x: ELISAR.x + 8, y: ELISAR.y + 1, z: ELISAR.z + 26 })?.setType('minecraft:chest');
    } catch { /* ignore */ }
    supplies(dimension);
    spawnCitizens(dimension);
    world.setDynamicProperty(CITY_KEY, true);
    command(dimension, 'tickingarea remove ' + TICKING_AREA);
  });
  for (const [dx, dz] of LANTERNS) {
    pending.push(() => {
      try {
        dimension.getBlock({ x: ELISAR.x + dx, y: ELISAR.y + 1, z: ELISAR.z + dz })?.setType('riftworld:ivory_marble');
        dimension.getBlock({ x: ELISAR.x + dx, y: ELISAR.y + 2, z: ELISAR.z + dz })?.setType('riftworld:ivory_marble');
        dimension.getBlock({ x: ELISAR.x + dx, y: ELISAR.y + 3, z: ELISAR.z + dz })?.setType('riftworld:elisar_lantern');
      } catch { /* ignore */ }
    });
  }
  const handle = system.runInterval(() => {
    if (index >= pending.length) {
      system.clearRun(handle);
      if (done) done();
      return;
    }
    try { pending[index++](); } catch (error) { console.warn('[riftworld:city] ' + error); }
  }, 3);
}

export function pushFog(player) {
  try {
    if (player.hasTag(FOG_TAG)) return;
    player.runCommand('fog @s push ' + FOG_ID + ' rw_elisar');
    player.addTag(FOG_TAG);
  } catch { /* fog is cosmetic */ }
}

export function popFog(player) {
  try {
    if (!player.hasTag(FOG_TAG)) return;
    player.runCommand('fog @s remove rw_elisar');
    player.removeTag(FOG_TAG);
  } catch { /* ignore */ }
}

export function travelToElisar(player) {
  const dimension = endDimension();
  if (!dimension) {
    actionBarKey(player, 'rw.msg.no_dimension');
    return false;
  }
  try {
    player.setDynamicProperty(RETURN_KEY, player.location);
    player.setDynamicProperty(RETURN_DIM_KEY, player.dimension.id);
  } catch { /* properties unavailable */ }
  try {
    player.teleport({ x: ARRIVAL.x, y: ELISAR.y + 16, z: ARRIVAL.z }, { dimension, checkForBlocks: false });
    player.addEffect('slow_falling', 600);
  } catch (error) {
    msg(player, '§cRiftworld: ' + error);
    return false;
  }
  actionBarKey(player, 'rw.msg.travelling');
  // Load the whole site while it is being built, then release the chunks again.
  command(dimension, `tickingarea add circle ${ELISAR.x} ${ELISAR.y} ${ELISAR.z} 3 ${TICKING_AREA}`);
  const finish = () => {
    try {
      player.teleport(ARRIVAL, { dimension, checkForBlocks: false });
      player.addEffect('slow_falling', 1);
      pushFog(player);
      player.onScreenDisplay.setTitle({ translate: 'rw.title.elisar' });
      try { player.playSound('riftworld.market_bell', { volume: 0.6, pitch: 1.3 }); } catch { /* ignore */ }
      actionBarKey(player, 'rw.msg.arrived');
    } catch { /* player left */ }
  };
  system.runTimeout(() => {
    if (world.getDynamicProperty(CITY_KEY) === true) {
      finish();
    } else {
      buildCity(dimension, finish);
    }
  }, 60);
  // Safety net: if the city could not be built, the player is sent home instead
  // of dropping into the void.
  system.runTimeout(() => {
    if (world.getDynamicProperty(CITY_KEY) === true) return;
    try {
      if (player.dimension.id !== 'minecraft:the_end') return;
      popFog(player);
      const stored = player.getDynamicProperty(RETURN_KEY);
      if (stored && typeof stored === 'object') player.teleport(stored);
      msg(player, '§eRiftworld: the White City could not be anchored; returning home.');
    } catch { /* ignore */ }
  }, 600);
  return true;
}

function fogTick() {
  for (const player of world.getAllPlayers()) {
    if (inElisar(player)) pushFog(player);
    else popFog(player);
  }
}

export function registerDimension() {
  system.runInterval(safe('fog', fogTick), 40);
  // The End spawns endermen on any dark surface. The White City is lit and
  // warded: any that appear inside the city are quietly removed.
  system.runInterval(safe('ward', () => {
    const dimension = endDimension();
    if (!dimension || world.getDynamicProperty(CITY_KEY) !== true) return;
    let intruders = [];
    try {
      intruders = dimension.getEntities({
        location: { x: ELISAR.x, y: ELISAR.y, z: ELISAR.z }, maxDistance: 130, type: 'minecraft:enderman',
      });
    } catch { return; }
    for (const enderman of intruders) {
      try {
        dimension.spawnParticle('minecraft:endrod', enderman.location);
        enderman.remove();
      } catch { /* already gone */ }
    }
  }), 100);
  system.runInterval(safe('city-ambience', () => {
    for (const player of world.getAllPlayers()) {
      if (!inElisar(player)) continue;
      try {
        if (chance(0.25)) player.dimension.playSound('riftworld.market_bell', player.location, { volume: 0.35, pitch: 1.45 });
        if (chance(0.15)) player.dimension.spawnParticle('minecraft:endrod', {
          x: player.location.x + (Math.random() - 0.5) * 8,
          y: player.location.y + 2,
          z: player.location.z + (Math.random() - 0.5) * 8,
        });
      } catch { /* ignore */ }
    }
  }), 300);
}
