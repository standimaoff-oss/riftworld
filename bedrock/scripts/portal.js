import { system, world } from '@minecraft/server';
import { RETURN_DIM_KEY, RETURN_KEY } from './const.js';
import { popFog, travelToElisar } from './dimension.js';
import { actionBarKey, msg, safe } from './util.js';

export function beginRitual(player, center) {
  const dimension = player.dimension;
  const location = { x: center.x + 0.5, y: center.y + 0.5, z: center.z + 0.5 };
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
  try {
    rift.remove();
  } catch { /* already gone */ }
  // The End carries Elisar: a real separate dimension with a built White City.
  travelToElisar(player);
}

export function returnHome(player) {
  let stored;
  let dimensionId = 'minecraft:overworld';
  try {
    stored = player.getDynamicProperty(RETURN_KEY);
    dimensionId = String(player.getDynamicProperty(RETURN_DIM_KEY) ?? 'minecraft:overworld');
  } catch { stored = undefined; }
  if (!stored || typeof stored !== 'object') {
    actionBarKey(player, 'rw.msg.no_anchor');
    return;
  }
  let target;
  try { target = world.getDimension(dimensionId); } catch { target = player.dimension; }
  try {
    popFog(player);
    player.teleport({ x: stored.x, y: stored.y + 0.2, z: stored.z }, { dimension: target ?? player.dimension });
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
