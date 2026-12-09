import { system, world, ItemStack } from '@minecraft/server';
import { FISH_VARIANTS, HUB, HUB_KEY } from './const.js';
import { actionBarKey, chance, distance, idOf, msg, once, pick, safe, shortId } from './util.js';
import { beginRitual, ensureHub, returnHome } from './portal.js';

function monsters(player, radius, forward) {
  let list = [];
  try {
    list = player.dimension.getEntities({ location: player.location, maxDistance: radius, families: ['monster'] });
  } catch { return []; }
  if (!forward) return list;
  const view = player.getViewDirection();
  return list.filter((entity) => {
    const dx = entity.location.x - player.location.x;
    const dy = entity.location.y - player.location.y;
    const dz = entity.location.z - player.location.z;
    const length = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    return (dx * view.x + dy * view.y + dz * view.z) / length > 0.15;
  });
}

function sweep(player, radius, damage, cause) {
  let hits = 0;
  for (const target of monsters(player, radius, true).slice(0, 8)) {
    try {
      target.applyDamage(damage, { cause: cause ?? 'entityAttack' });
      hits++;
    } catch { /* target gone */ }
  }
  if (hits === 0) actionBarKey(player, 'rw.msg.no_target');
  return hits;
}

function rayTarget(player, range) {
  const view = player.getViewDirection();
  const eye = player.getHeadLocation();
  let best;
  let bestDistance = range;
  for (const target of monsters(player, range, false)) {
    const dx = target.location.x - eye.x;
    const dy = target.location.y + 0.8 - eye.y;
    const dz = target.location.z - eye.z;
    const along = dx * view.x + dy * view.y + dz * view.z;
    if (along <= 0 || along > bestDistance) continue;
    const px = dx - view.x * along, py = dy - view.y * along, pz = dz - view.z * along;
    if (Math.sqrt(px * px + py * py + pz * pz) > 2.2) continue;
    best = target;
    bestDistance = along;
  }
  return best;
}

const handlers = {
  rift_atlas(player) {
    const time = Math.floor(world.getTimeOfDay());
    const phase = time < 2000 ? 'pray' : time < 11000 ? 'market' : time < 13000 ? 'idle' : time < 23000 ? 'sleep' : 'pray';
    const location = player.location;
    player.sendMessage({ translate: 'rw.journal.title' });
    player.sendMessage({ translate: 'rw.journal.schedule', with: [String(time), { translate: 'rw.phase.' + phase }] });
    player.sendMessage({ translate: 'rw.journal.place', with: [String(Math.floor(location.x)), String(Math.floor(location.y)), String(Math.floor(location.z))] });
    player.sendMessage({ translate: 'rw.journal.tip' });
  },
  castle_compass(player) {
    if (!once(player, 'rw:cd_compass', 200)) return;
    if (world.getDynamicProperty(HUB_KEY) !== true) {
      ensureHub(player.dimension, () => actionBarKey(player, 'rw.msg.compass_ready'));
      actionBarKey(player, 'rw.msg.compass_anchoring');
      return;
    }
    try {
      player.teleport({ x: HUB.x + 0.5, y: HUB.y + 1, z: HUB.z + 4.5 });
      player.playSound('riftworld.market_bell', { volume: 0.5, pitch: 1.1 });
    } catch { /* dimension unavailable */ }
  },
  dragon_whistle(player) {
    if (!once(player, 'rw:cd_whistle', 100)) return;
    let dragons = [];
    try {
      dragons = player.dimension.getEntities({ location: player.location, maxDistance: 64, type: 'riftworld:paper_dragon' });
    } catch { /* ignore */ }
    const owned = dragons.find((dragon) => {
      try { return dragon.getTags().includes('rw:owner:' + player.id); } catch { return false; }
    });
    if (owned) {
      try {
        owned.teleport({ x: player.location.x + 2, y: player.location.y + 1, z: player.location.z + 2 });
        owned.playAnimation?.('animation.riftworld.paper_dragon.life');
        actionBarKey(player, 'rw.msg.dragon_called');
      } catch { /* dragon refused */ }
      return;
    }
    try {
      const view = player.getViewDirection();
      const dragon = player.dimension.spawnEntity('riftworld:paper_dragon', {
        x: player.location.x + view.x * 3, y: player.location.y + 2, z: player.location.z + view.z * 3
      });
      dragon.addTag('rw:owner:' + player.id);
      dragon.triggerEvent('riftworld:tamed');
      actionBarKey(player, 'rw.msg.dragon_tamed');
    } catch (error) {
      msg(player, '§cRiftworld: ' + error);
    }
  },
  resonance_stone(player, item, block) {
    // Java: the stone starts the awakening ritual on the block it is used on.
    beginRitual(player, { x: block.x, y: block.y + 1, z: block.z });
  },
  crystal_aegis(player) {
    if (!once(player, 'rw:cd_aegis', 400)) return;
    try {
      player.addEffect('resistance', 200, { amplifier: 2 });
      player.addEffect('absorption', 240, { amplifier: 1 });
      player.dimension.spawnParticle('minecraft:endrod', player.location);
      player.playSound('beacon.activate', { volume: 0.6 });
    } catch { /* effects unavailable */ }
  },
  crystal_barrage(player) {
    if (!once(player, 'rw:cd_barrage', 120)) return;
    let targeted = rayTarget(player, 20);
    let fired = 0;
    const handle = system.runInterval(() => {
      targeted = targeted ?? rayTarget(player, 20);
      if (!targeted || !targeted.isValid() || fired >= 5) {
        system.clearRun(handle);
        return;
      }
      try {
        targeted.applyDamage(6, { cause: 'entityAttack' });
        player.dimension.spawnParticle('minecraft:endrod', targeted.location);
        player.playSound('random.orb', { volume: 0.4, pitch: 1.4 });
      } catch {
        system.clearRun(handle);
      }
      fired++;
    }, 8);
  },
  astral_prism(player) {
    if (!once(player, 'rw:cd_prism', 200)) return;
    const target = rayTarget(player, 26);
    if (!target) {
      actionBarKey(player, 'rw.msg.no_target');
      return;
    }
    try {
      target.applyDamage(14, { cause: 'entityAttack' });
      target.addEffect('glowing', 80);
      player.playSound('beacon.power', { volume: 0.7, pitch: 1.2 });
      player.dimension.spawnParticle('minecraft:endrod', target.location);
    } catch { /* target gone */ }
  },
  morgrath_scythe(player) {
    if (!once(player, 'rw:cd_scythe', 40)) return;
    sweep(player, 5, 13);
    try { player.playSound('riftworld.elisar_hammer', { volume: 0.7, pitch: 0.7 }); } catch { /* ignore */ }
  },
  crystal_katar(player) {
    sweep(player, 3.4, 7);
  },
  sea_egg(player) {
    const view = player.getViewDirection();
    const spot = { x: player.location.x + view.x * 2, y: player.location.y, z: player.location.z + view.z * 2 };
    let block;
    try { block = player.dimension.getBlock(spot); } catch { block = undefined; }
    if (!block || block.typeId !== 'minecraft:water') {
      actionBarKey(player, 'rw.msg.sea_egg_water');
      return;
    }
    try {
      const entity = player.dimension.spawnEntity('riftworld:' + pick(FISH_VARIANTS), spot);
      entity.addTag('rw:bred');
      actionBarKey(player, 'rw.msg.sea_egg_spawned');
    } catch (error) {
      msg(player, '§cRiftworld: ' + error);
    }
  }
};

const BLOCK_ACTIONS = {
  'riftworld:rift_return': (player) => returnHome(player)
};

export function registerItems() {
  world.afterEvents.itemUseOn.subscribe(safe('item-use', (event) => {
    const player = event.source;
    const name = shortId(idOf(event.itemStack));
    if (!name) return;
    if (name === 'portal_helm' || name === 'portal_lever') {
      // Decorative frame pieces: the ritual is started with the stone itself.
      actionBarKey(player, 'rw.msg.portal_hint');
      return;
    }
    const handler = handlers[name];
    if (handler) handler(player, event.itemStack, event.block);
  }));

  world.afterEvents.playerBreakBlock.subscribe(safe('return-seal', (event) => {
    if (event.brokenBlockPermutation?.type.id === 'riftworld:rift_return') {
      actionBarKey(event.player, 'rw.msg.seal_broken');
    }
  }));
}
