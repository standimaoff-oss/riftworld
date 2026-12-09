import { world, system } from '@minecraft/server';
import { VERSION } from './const.js';
import { registerDimension } from './dimension.js';
import { registerItems } from './items.js';
import { registerPortal } from './portal.js';
import { registerWorld } from './world.js';

console.log('[Riftworld] Bedrock port ' + VERSION + ' loaded');
registerItems();
registerDimension();
registerPortal();
registerWorld();

system.afterEvents.scriptEventReceive.subscribe((event) => {
  if (event.id !== 'riftworld:journal') return;
  try {
    event.sourceEntity?.sendMessage({ translate: 'rw.journal.tip' });
  } catch { /* console source */ }
});
