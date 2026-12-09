// Riftworld Bedrock port - shared constants.
export const NS = 'riftworld:';
export const VERSION = '0.1.0';
// Since Minecraft 1.26.50 Bedrock supports data-driven custom dimensions
// (behavior_packs/<pack>/dimensions/*.json, format_version 1.26.50). The modern
// Riftworld build ships riftworld:elisar as a real void dimension with its own
// height, biome and client biome; older engines (1.21 - 1.26.4x) fall back to a
// remote corner of the End. See BEDROCK.md.
export const CUSTOM_DIMENSION = 'riftworld:elisar';
export const CUSTOM_ELISAR = { x: 0, y: 96, z: 0 };
export const ELISAR = { x: 4000, y: 96, z: 4000 };
export const RETURN_KEY = 'rw:return';
export const RETURN_DIM_KEY = 'rw:return_dim';
export const CITY_KEY = 'rw:elisar_city';
export const FOG_ID = 'riftworld:elisar';
export const FOG_TAG = 'rw:fog';
export const WRECK_KEY = 'rw:wreck';
export const MAJA_KEY = 'rw:maja_day';
export const MARKET_KEY = 'rw:market_day';
export const FISH_VARIANTS = [
  'silver_fish', 'gold_fish', 'striped_fish', 'jelly_fish', 'ray_fish', 'angler_fish',
  'eel_fish', 'surgeon_fish', 'turtle', 'gloom_fish', 'sting_fish'
];
