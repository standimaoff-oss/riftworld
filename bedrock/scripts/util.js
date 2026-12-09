import { system, world } from '@minecraft/server';
import { NS } from './const.js';

export function safe(label, fn) {
  return (...args) => {
    try {
      return fn(...args);
    } catch (error) {
      console.warn('[riftworld:' + label + '] ' + error);
      return undefined;
    }
  };
}

export function msg(player, text) {
  try { player.sendMessage(text); } catch { /* player left */ }
}

export function bar(player, text) {
  try { player.onScreenDisplay.setActionBar(text); } catch { /* player left */ }
}

export function chance(probability) {
  return Math.random() < probability;
}

export function pick(list) {
  return list[Math.floor(Math.random() * list.length)];
}

export function once(player, key, ticks) {
  const now = system.currentTick;
  let last = -100000;
  try { last = Number(player.getDynamicProperty(key) ?? -100000); } catch { /* first use */ }
  if (now - last < ticks) return false;
  try { player.setDynamicProperty(key, now); } catch { /* ignore */ }
  return true;
}

export function distance(a, b) {
  const dx = a.x - b.x, dy = a.y - b.y, dz = a.z - b.z;
  return Math.sqrt(dx * dx + dy * dy + dz * dz);
}

export function idOf(stack) {
  try { return stack?.typeId ?? ''; } catch { return ''; }
}

export function shortId(identifier) {
  return identifier.startsWith(NS) ? identifier.slice(NS.length) : identifier;
}

export function dimensionOf(entity) {
  try { return entity.dimension; } catch { return world.getDimension('overworld'); }
}

export function actionBarKey(player, key, withArgs) {
  bar(player, { translate: key, with: withArgs ?? [] });
}

export function safeCommand(dimension, command) {
  try { dimension.runCommand(command); return true; } catch { return false; }
}

export function nearestMonster(dimension, location, radius) {
  try {
    return dimension.getEntities({ location, maxDistance: radius, families: ['monster'] })
      .filter((e) => e.isValid());
  } catch { return []; }
}
