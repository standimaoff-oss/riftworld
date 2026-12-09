import { system, world, ItemStack } from '@minecraft/server';
import { HUB, HUB_KEY, RETURN_KEY } from './const.js';
import { actionBarKey, chance, distance, msg, safe, safeCommand } from './util.js';

const PILLARS = [[-6, -6], [6, -6], [-6, 6], [6, 6]];

function setBlock(dimension, x, y, z, identifier) {
  try {
    const block = dimension.getBlock({ x, y, z });
    if (block) block.setType(identifier);
  } catch {
    // Unloaded chunk: the ticking area below is what loads it.
  }
}

// The White City terrace. It is deliberately tiny: a platform, a crown of
// pillars, a lantern ring, a chest with travel supplies and the return seal.
function buildHub(dimension) {
  for (let x = -7; x <= 7; x++) {
    for (let z = -7; z <= 7; z++) {
      const edge = Math.abs(x) === 7 || Math.abs(z) === 7;
      const ring = Math.max(Math.abs(x), Math.abs(z));
      if (edge) {
        setBlock(dimension, HUB.x + x, HUB.y, HUB.z + z, 'riftworld:gilded_ivory_marble');
        if (ring === 7) setBlock(dimension, HUB.x + x, HUB.y + 1, HUB.z + z, 'riftworld:ivory_marble_bricks');
      } else {
        const checker = (Math.abs(x) + Math.abs(z)) % 2 === 0;
        setBlock(dimension, HUB.x + x, HUB.y, HUB.z + z, checker ? 'riftworld:ivory_marble_tiles' : 'riftworld:temple_floor');
      }
      for (let y = HUB.y - 3; y < HUB.y; y++) {
        setBlock(dimension, HUB.x + x, y, HUB.z + z, 'riftworld:ivory_marble');
      }
    }
  }
  for (const [x, z] of PILLARS) {
    for (let y = 1; y <= 4; y++) setBlock(dimension, HUB.x + x, HUB.y + y, HUB.z + z, 'riftworld:temple_pillar');
    setBlock(dimension, HUB.x + x, HUB.y + 5, HUB.z + z, 'riftworld:elisar_lantern');
  }
  setBlock(dimension, HUB.x, HUB.y + 1, HUB.z - 5, 'riftworld:rift_return');
  setBlock(dimension, HUB.x + 3, HUB.y + 1, HUB.z + 3, 'minecraft:chest');
  try {
    const chest = dimension.getBlock({ x: HUB.x + 3, y: HUB.y + 1, z: HUB.z + 3 })
      ?.getComponent('minecraft:inventory')?.container;
    const supplies = [
      ['riftworld:elisar_ducat', 24], ['riftworld:aurite_ingot', 6], ['riftworld:rift_atlas', 1],
      ['minecraft:bread', 8], ['minecraft:golden_apple', 2], ['riftworld:resonance_stone', 2]
    ];
    if (chest) {
      for (const [identifier, count] of supplies) {
        try { chest.addItem(new ItemStack(identifier, count)); } catch { /* item missing */ }
      }
    }
  } catch { /* chest unavailable */ }
}

export function ensureHub(dimension, done) {
  if (world.getDynamicProperty(HUB_KEY) === true) {
    if (done) done();
    return;
  }
  safeCommand(dimension, `tickingarea add circle ${HUB.x} ${HUB.y} ${HUB.z} 2 rw_hub`);
  system.runTimeout(() => {
    try {
      buildHub(dimension);
      world.setDynamicProperty(HUB_KEY, true);
      if (done) done();
    } catch (error) {
      console.warn('[riftworld:hub] ' + error);
    }
  }, 60);
}

export function beginRitual(player, center) {
  const dimension = player.dimension;
  const location = { x: center.x + 0.5, y: center.y + 0.5, z: center.z + 0.5 };
  if (world.getDynamicProperty(HUB_KEY) !== true) ensureHub(dimension);
  try {
    dimension.playSound('respawn_anchor.charge', location, { volume: 1.15, pitch: 0.72 });
    dimension.playSound('beacon.activate', location, { volume: 1, pitch: 1.12 });
  } catch { /* sounds are best-effort */ }
  actionBarKey(player, 'rw.msg.awaken');
  let step = 0;
  const handle = system.runInterval(() => {
    step++;
    try {
      dimension.spawnParticle('minecraft:portal', { x: location.x, y: location.y + step * 0.25, z: location.z });
      if (step === 2) dimension.spawnParticle('minecraft:endrod', location);
    } catch { /* particles are cosmetic */ }
    if (step >= 4) {
      system.clearRun(handle);
      try { dimension.spawnEntity('riftworld:spatial_rift', location); } catch (error) { console.warn('[riftworld:rift] ' + error); }
      try { dimension.playSound('random.explode', location, { volume: 0.45, pitch: 1.45 }); } catch { /* ignore */ }
      actionBarKey(player, 'rw.msg.enter');
      // Rifts are cleaned up if nobody walks through them.
      system.runTimeout(() => {
        try {
          for (const rift of dimension.getEntities({ location, maxDistance: 6, type: 'riftworld:spatial_rift' })) rift.remove();
        } catch { /* chunk unloaded */ }
      }, 1200);
    }
  }, 20);
}

export function enterRift(player, rift) {
  const destination = HUB;
  try {
    player.setDynamicProperty(RETURN_KEY, player.location);
  } catch { /* property unavailable */ }
  ensureHub(player.dimension, () => {
    try {
      rift.remove();
    } catch { /* already gone */ }
    try {
      player.teleport({ x: destination.x + 0.5, y: destination.y + 1, z: destination.z + 4.5 });
      player.playSound('riftworld.market_bell', { volume: 0.6, pitch: 1.3 });
      player.onScreenDisplay.setTitle({ translate: 'rw.title.elisar' });
      actionBarKey(player, 'rw.msg.arrived');
    } catch (error) {
      msg(player, '§cRiftworld: ' + error);
    }
  });
}

export function returnHome(player) {
  let stored;
  try { stored = player.getDynamicProperty(RETURN_KEY); } catch { stored = undefined; }
  if (!stored || typeof stored !== 'object') {
    actionBarKey(player, 'rw.msg.no_anchor');
    return;
  }
  try {
    player.teleport({ x: stored.x, y: stored.y + 0.2, z: stored.z });
    player.playSound('riftworld.market_bell', { volume: 0.5, pitch: 0.8 });
    actionBarKey(player, 'rw.msg.returned');
  } catch (error) {
    msg(player, '§cRiftworld: ' + error);
  }
}

function riftTick() {
  for (const player of world.getAllPlayers()) {
    let rifts = [];
    try {
      rifts = player.dimension.getEntities({ location: player.location, maxDistance: 2.6, type: 'riftworld:spatial_rift' });
    } catch { continue; }
    if (rifts.length > 0) {
      enterRift(player, rifts[0]);
      continue;
    }
    // Walking onto the return seal takes you home, exactly like stepping back
    // through the rift in the Java edition.
    try {
      const under = player.dimension.getBlock({ x: Math.floor(player.location.x), y: Math.floor(player.location.y) - 1, z: Math.floor(player.location.z) });
      if (under && under.typeId === 'riftworld:rift_return') returnHome(player);
    } catch { /* unloaded */ }
  }
}

export function registerPortal() {
  system.runInterval(safe('portal-tick', riftTick), 10);
}
