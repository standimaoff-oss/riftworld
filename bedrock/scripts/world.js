import { system, world, ItemStack } from '@minecraft/server';
import { GALLEON } from './sites.js';
import { MARKET_KEY, WRECK_KEY } from './const.js';
import { actionBarKey, chance, distance, msg, pick, safe, safeCommand } from './util.js';

const LOOT = [
  ['riftworld:elisar_ducat', 18], ['riftworld:aurite_ingot', 4], ['riftworld:sea_scale', 3],
  ['riftworld:abyssal_ink_sac', 2], ['riftworld:liopleurodon_tooth', 1], ['riftworld:porcelain_feather', 3],
  ['minecraft:emerald', 6], ['minecraft:gold_ingot', 5], ['minecraft:iron_ingot', 8],
  ['minecraft:nautilus_shell', 2], ['minecraft:name_tag', 1], ['minecraft:lantern', 2]
];

function waterColumn(dimension, x, z) {
  for (let y = 62; y >= 40; y--) {
    let block;
    try { block = dimension.getBlock({ x, y, z }); } catch { return undefined; }
    if (!block) return undefined;
    if (block.typeId === 'minecraft:water') continue;
    if (block.typeId === 'minecraft:air') return undefined;
    // First solid block under the column: the deck sits here, the hull above.
    return y;
  }
  return undefined;
}

function findWreckSite(dimension, origin) {
  for (let radius = 96; radius <= 256; radius += 16) {
    for (let angle = 0; angle < 360; angle += 24) {
      const radians = (angle * Math.PI) / 180;
      const x = Math.round(origin.x + Math.cos(radians) * radius);
      const z = Math.round(origin.z + Math.sin(radians) * radius);
      const floor = waterColumn(dimension, x, z);
      if (floor !== undefined && floor < 58 && floor > 34) return { x, z, floor };
    }
  }
  return undefined;
}

function fillChests(dimension, origin, variant, chests) {
  for (const [x, y, z] of chests) {
    let block;
    try { block = dimension.getBlock({ x: origin.x + x, y: origin.y + y, z: origin.z + z }); } catch { continue; }
    if (!block || block.typeId !== 'minecraft:chest') continue;
    let container;
    try { container = block.getComponent('minecraft:inventory')?.container; } catch { continue; }
    if (!container || container.emptySlotsCount < 20) continue;
    const rolls = 4 + Math.floor(Math.random() * 4);
    for (let i = 0; i < rolls; i++) {
      const [identifier, max] = pick(LOOT);
      const count = 1 + Math.floor(Math.random() * Math.min(max, 6));
      try { container.addItem(new ItemStack(identifier, count)); } catch { /* item missing */ }
    }
    if (variant === 1) {
      try { container.addItem(new ItemStack('riftworld:riftcrystal', 2)); } catch { /* ignore */ }
    }
  }
}

function placeWreck() {
  if (world.getDynamicProperty(WRECK_KEY) === true) return;
  const overworld = world.getDimension('overworld');
  let spawn;
  try {
    spawn = world.getDefaultSpawnLocation();
  } catch {
    spawn = { x: 0, y: 64, z: 0 };
  }
  const site = findWreckSite(overworld, spawn);
  if (!site) {
    world.setDynamicProperty(WRECK_KEY, true);
    return;
  }
  safeCommand(overworld, `tickingarea add circle ${site.x} 62 ${site.z} 2 rw_wreck`);
  system.runTimeout(() => {
    const variant = Galleon_variant();
    const variantName = variant === 1 ? 'galleon_sunken_broken' : 'galleon_sunken';
    const origin = { x: site.x - GALLEON.offset[0], y: site.floor - GALLEON.offset[1], z: site.z - GALLEON.offset[2] };
    try {
      const placed = world.structureManager.place('riftworld:' + variantName, overworld, origin);
      if (placed) {
        world.setDynamicProperty(WRECK_KEY, true);
        system.runTimeout(() => {
          fillChests(overworld, origin, variant, variant === 1 ? GALLEON.broken.chests : GALLEON.intact.chests);
          try {
            overworld.spawnEntity('riftworld:liopleurodon', { x: site.x + 6, y: site.floor + 4, z: site.z - 8 });
          } catch { /* no room */ }
        }, 40);
        for (const player of world.getAllPlayers()) {
          if (distance(player.location, { x: site.x, y: site.floor, z: site.z }) < 160) {
            actionBarKey(player, 'rw.msg.wreck');
            try { player.playSound('riftworld.elisar_smelting', { volume: 0.4, pitch: 0.6 }); } catch { /* ignore */ }
          }
        }
      }
    } catch (error) {
      console.warn('[riftworld:wreck] ' + error);
    }
  }, 80);
}

function Galleon_variant() {
  return Math.random() < 0.5 ? 0 : 1;
}

function majaAmbience() {
  for (const player of world.getAllPlayers()) {
    if (player.dimension.id !== 'minecraft:overworld') continue;
    let majas = [];
    try {
      majas = player.dimension.getEntities({ location: player.location, maxDistance: 80, type: 'riftworld:el_gran_maja' });
    } catch { continue; }
    if (majas.length === 0) continue;
    try {
      if (chance(0.35)) {
        player.dimension.playSound('mob.warden.ambient', player.location, { volume: 0.65, pitch: 0.42 });
      }
      if (chance(0.12)) {
        const base = majas[0].location;
        for (let i = 0; i < 6; i++) {
          player.dimension.spawnParticle('minecraft:water_splash_particle_manual', {
            x: base.x + (Math.random() - 0.5) * 10, y: base.y + 2, z: base.z + (Math.random() - 0.5) * 10
          });
        }
      }
    } catch { /* ignore */ }
  }
}

function marketBell() {
  const time = world.getTimeOfDay();
  const day = Math.floor(world.getAbsoluteTime() / 24000);
  if (time < 2000 || time > 2190) return;
  if (world.getDynamicProperty(MARKET_KEY) === day) return;
  world.setDynamicProperty(MARKET_KEY, day);
  for (const player of world.getAllPlayers()) {
    let inTown = false;
    try {
      inTown = player.dimension.getEntities({ location: player.location, maxDistance: 32, type: 'riftworld:elisar_villager' }).length > 0;
    } catch { inTown = false; }
    if (!inTown) continue;
    try { player.playSound('riftworld.market_bell', { volume: 0.9, pitch: 1 }); } catch { /* ignore */ }
    actionBarKey(player, 'rw.msg.market');
  }
}

export function registerWorld() {
  system.runTimeout(safe('wreck', placeWreck), 60);
  system.runInterval(safe('maja', majaAmbience), 200);
  system.runInterval(safe('market', marketBell), 100);
  world.afterEvents.playerSpawn.subscribe(safe('welcome', (event) => {
    if (!event.initialSpawn) return;
    const player = event.player;
    player.sendMessage({ translate: 'rw.welcome.title' });
    player.sendMessage({ translate: 'rw.welcome.body' });
  }));
}
