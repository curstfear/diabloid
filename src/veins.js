// Жилы: нити между надетыми вещами. Нить забирает у вещи часть силы и отдаёт её другой вещи уже в новом виде
import { AFFIX, SLOTS } from './data.js';

export const VCOUNT = [1, 4, 8, 13, 19, 26]; // на каком уровне появляется очередная нить
export const VEINS = {
  blood: { n: 'Кровь', c: '#e0392c', lv: 1, icon: 'gem:leech', d: 'Тянет здоровье и лечение', st: ['life', 'lifeP', 'regen', 'lifeKill', 'leech'] },
  iron: { n: 'Железо', c: '#c9b48a', lv: 4, icon: 'breastplate', d: 'Тянет броню, уклонение и энергощит', st: ['arm', 'armP', 'eva', 'evaP', 'es', 'esP'] },
  frost: { n: 'Лёд', c: '#7ccaff', lv: 8, icon: 'gem:cold', d: 'Тянет ману и сопротивления', st: ['mana', 'manaP', 'mregen', 'manaKill', 'resF', 'resC', 'resL', 'resA'] },
  flame: { n: 'Пламя', c: '#ff8a3a', lv: 12, icon: 'gem:fire', d: 'Тянет урон, криты и скорость атаки', st: ['dmg', 'physD', 'fireD', 'coldD', 'lightD', 'addFire', 'addCold', 'addLight', 'crit', 'critM', 'aspd', 'pen', 'area'] },
};
// места вещей на рисунке, в процентах. По ним же считаются пересечения
export const VPOS = { helm: [50, 11], amulet: [50, 35], chest: [50, 61], boots: [50, 89], weapon: [15, 30], gloves: [85, 30], ring: [15, 74], ring2: [85, 74] };
const DRAIN = .4, CARRY = .5, AF = Object.fromEntries(AFFIX.map(a => [a[0], a]));
const typ = (k, lv) => { const a = AF[k]; return a ? (a[1] + a[2]) / 2 + a[3] * .85 * lv : 25; }; // обычная величина свойства на этом уровне
const r1 = v => Math.round(v * 10) / 10;
export const vmax = s => VCOUNT.filter(l => s.lv >= l).length;
// чем становится сила в вещи-получателе
const OUT = {
  weapon: (q, t, lv) => t === 'frost' ? { addCold: Math.max(1, Math.round(q * typ('addCold', lv))) } : t === 'flame' ? { addFire: Math.max(1, Math.round(q * typ('addFire', lv))) } : t === 'iron' ? { physD: Math.round(q * 13), stun: Math.round(q * 18) } : { dmg: Math.round(q * 12) },
  helm: q => ({ cdr: r1(q * 6) }), chest: (q, t, lv) => ({ life: Math.round(q * typ('life', lv) * .9) }), gloves: q => ({ crit: Math.round(q * 18) }), boots: q => ({ ms: r1(q * 4) }),
  amulet: q => { const v = Math.round(q * 12); return { fireD: v, coldD: v, lightD: v }; }, ring: q => ({ aspd: r1(q * 5) }), ring2: q => ({ critM: Math.round(q * 11) }),
};
export const VGIVE = { weapon: 'урон', helm: 'перезарядка', chest: 'здоровье', gloves: 'шанс крита', boots: 'скорость бега', amulet: 'урон стихий', ring: 'скорость атаки', ring2: 'сила крита' };
const total = it => { const o = {}; const add = (k, v) => o[k] = (o[k] || 0) + v; for (const [k, v] of Object.entries(it.st)) add(k, v); for (const k of ['arm', 'eva', 'es']) if (it.base[k]) add(k, it.base[k]); if (it.base.im) add(...it.base.im); return o; };
const soft = q => Math.min(3, q <= 1 ? q : 1 + (q - 1) * .6);

// s.veins: [{ a: откуда, b: куда, t: вид }]. Возвращает поправку к характеристикам и разбор по нитям
export function veins(s) {
  const st = {}, list = [], V = s.veins; if (!V?.length) return { st, list }; const lv = s.lv, n = vmax(s), add = (k, v) => { if (v) st[k] = (st[k] || 0) + v; };
  const L = V.slice(0, n).map(v => { const A = s.eq[v.a], B = s.eq[v.b], o = { v, on: !!(A && B), own: 0, u: 0, loss: {}, out: {} }; if (!o.on) return o; const T = total(A); for (const k of VEINS[v.t].st) if (T[k] > 0) { o.own += T[k] / typ(k, lv); const d = k === 'leech' ? r1(T[k] * DRAIN) : Math.round(T[k] * DRAIN); if (d) o.loss[k] = d; } return o; });
  for (let i = 0; i < 9; i++) { const nx = L.map(o => { if (!o.on) return 0; const p = L.find(p => p.on && p.v.b === o.v.a); return o.own + (p ? p.u * CARRY : 0); }); L.forEach((o, j) => o.u = nx[j]); } // сила течёт дальше по цепочке
  for (const o of L) { if (o.on && o.u > .01) { o.out = OUT[o.v.b](soft(o.u), o.v.t, lv); for (const k in o.out) add(k, o.out[k]); for (const k in o.loss) add(k, -o.loss[k]); o.fed = o.u - o.own > .01; } else o.on = false; list.push(o); }
  return { st, list };
}
const crossSeg = (a, b, c, d) => { const o = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };
// причина, по которой нить нельзя протянуть, или null
export function veinWhy(s, a, b, t) {
  if (a === b) return 'Тяните к другой вещи'; if (!s.eq[a]) return `Пусто: ${SLOTS[a].toLowerCase()}`; if (!s.eq[b]) return `Пусто: ${SLOTS[b].toLowerCase()}`; const V = s.veins, A = VPOS[a], B = VPOS[b];
  if (s.lv < VEINS[t].lv) return `«${VEINS[t].n}» откроется на уровне ${VEINS[t].lv}`; const rest = V.filter(v => v.a !== a); // новая нить из той же вещи заменяет прежнюю
  if (rest.some(v => v.a === b && v.b === a)) return 'Между этими вещами нить уже есть'; if (rest.some(v => v.b === b)) return 'В эту вещь уже входит нить'; if (rest.length >= vmax(s)) return 'Свободных нитей нет';
  for (const k in VPOS) if (k !== a && k !== b) { const p = VPOS[k], dx = B[0] - A[0], dy = B[1] - A[1], u = ((p[0] - A[0]) * dx + (p[1] - A[1]) * dy) / (dx * dx + dy * dy); if (u > 0 && u < 1 && Math.hypot(A[0] + dx * u - p[0], A[1] + dy * u - p[1]) < 6) return `На пути ${SLOTS[k].toLowerCase()}`; }
  if (rest.some(v => v.a !== b && v.b !== a && v.b !== b && crossSeg(A, B, VPOS[v.a], VPOS[v.b]))) return 'Нити не могут пересекаться'; return null;
}
export function addVein(s, a, b, t) { if (veinWhy(s, a, b, t)) return false; s.veins = s.veins.filter(v => v.a !== a); s.veins.push({ a, b, t }); return true; }
export function cutVein(s, a) { const n = s.veins.length; s.veins = s.veins.filter(v => v.a !== a); return s.veins.length < n; }
