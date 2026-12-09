// Riftworld Bedrock port - shared constants.
export const NS = 'riftworld:';
export const VERSION = '0.1.0';
// Bedrock has no data-driven dimensions (checked against the 1.26.70.3 vanilla
// samples). The End is a real, separate dimension, so Riftworld dedicates a
// remote corner of it to Elisar: a built White City, its own fog, no overworld
// weather and a return seal. See BEDROCK.md.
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
