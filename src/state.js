// Общее состояние игры
export const G = { mode: 'boot', lvl: null, P: null, foes: [], shots: [], hz: [], loot: [], packs: [], save: null, set: null, zone: null, mods: [], t: 0, slow: 0, stop: 0, ui: null, combat: 0, foe: null };
export const has = id => G.mods.includes(id);
// волна сложности: здоровье и урон монстров от глубины
export const mlvl = d => 1 + (d - 1) * 2.1;
export const mLife = l => 24 * Math.pow(1.148, l - 1) + 5 * l;
export const mDmg = l => 7 * Math.pow(1.105, l - 1) + 1.5 * l;
