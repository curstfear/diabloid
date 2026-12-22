// Общее состояние игры
export const G = { mode: 'boot', lvl: null, P: null, foes: [], shots: [], hz: [], loot: [], packs: [], save: null, set: null, zone: null, mods: [], t: 0, slow: 0, stop: 0, ui: null, combat: 0, foe: null, town: false, away: null, npcs: [] };
export const has = id => G.mods.includes(id);
// волна сложности: здоровье и урон монстров от глубины
export const mlvl = d => d <= 30 ? d : 30 + (d - 30) * 1.4;
export const old = d => 1 + (mlvl(d) - 1) / 2.1; // насколько зона глубока для свойств редких врагов и удачи
export const mLife = l => 34 * Math.pow(1.15, l - 1) + 8 * l;
export const mDmg = l => 7 * Math.pow(1.103, l - 1) + 1.6 * l;
