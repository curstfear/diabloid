// Правила игры: зоны, отряды, опыт, добыча, смерть, сохранение
import { G, mlvl, has } from './state.js';
import { gfx } from './gfx.js';
import { Level, BIOMES } from './level.js';
import { Player, derive } from './player.js';
import { Foe, packFor, summon } from './enemies.js';
import { updateShots, updateZones, updateLoot, dropOne, dropSup, dropInk, inkName, put, ilvl, smash, luck } from './combat.js';
import { fx, C, G as GR } from './fx.js';
import { sfx, mood } from './audio.js';
import { CLASSES, SUPPORTS, ORBS, zoneFor, ZMODS, xpFor, genItem, salvage, RARITY, SKILLS, SOCKET_LV } from './data.js';
import { initBuild, levelUp } from './build.js';
import { INKS } from './stroke.js';
import { rnd, irnd, pick, chance, dist, wpick, shuffle, clamp } from './util.js';

// Каждый герой лежит под своим ключом: испорченная запись не заденет остальных
const OLD = 'diabloid.v1', HK = 'diabloid.hero.', LS = localStorage; export const MAXH = 12;
const NAMES = ['Радомир', 'Ворон', 'Мстислав', 'Велимир', 'Ярополк', 'Горислав', 'Святобор', 'Остромир', 'Драгомир', 'Всеслав', 'Богумил', 'Черномор', 'Ратибор', 'Тихомир', 'Лютобор', 'Златан', 'Яромир', 'Казимир', 'Мирон', 'Гордей', 'Добрыня', 'Стоян', 'Борислав', 'Любомир'];
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7), hkeys = () => { const a = []; for (let i = 0; i < LS.length; i++) { const k = LS.key(i); if (k.startsWith(HK)) a.push(k); } return a; };
const read = k => { try { const s = JSON.parse(LS.getItem(k)); return s && s.cls ? s : null; } catch { return null; } }, freeName = () => { const u = new Set(hkeys().map(k => read(k)?.name)); const a = NAMES.filter(n => !u.has(n)); return pick(a.length ? a : NAMES); };
function adopt() { const s = read(OLD); if (!s) return; s.id = uid(); s.name = freeName(); s.at = Date.now(); const t = JSON.stringify(s); LS.setItem(HK + s.id, t); if (LS.getItem(HK + s.id) === t) LS.removeItem(OLD); } // единственный герой старой версии
export function heroes() { try { adopt(); return hkeys().map(k => { try { const s = read(k); if (!s) return null; s.id = k.slice(HK.length); s.name ||= freeName(); return initBuild(s); } catch { return null; } }).filter(Boolean).sort((a, b) => (b.at || 0) - (a.at || 0)); } catch { return []; } }
export function dropHero(id) { if (G.save?.id === id) G.save = null; try { LS.removeItem(HK + id); } catch { } }
let full = false; export const store = () => { const s = G.save; if (!s) return; s.id ||= uid(); s.name ||= freeName(); s.at = Date.now(); try { LS.setItem(HK + s.id, JSON.stringify(s)); full = false; } catch { if (!full) { full = true; G.ui?.toast('Телефон не даёт сохранить игру. Проверьте свободное место', '#ff8a6a'); } } };
export function newSave(cls) { const s = { v: 1, id: uid(), name: freeName(), at: Date.now(), cls, lv: 1, xp: 0, pts: 0, tree: [CLASSES[cls].sector * 17], eq: {}, bag: [], orbs: { spark: 1, chaos: 0, crown: 0, tear: 0 }, sup: {}, sock: {}, depth: 1, best: 1, mods: [], zq: 0, kills: 0, deaths: 0, time: 0, seen: {} }; s.eq.weapon = genItem(1, cls, 0, 'weapon'); s.eq.weapon.st = {}; return initBuild(s); }

export function clearZone() { for (const f of G.foes) f.release(); G.foes.length = 0; G.shots.length = 0; G.hz.length = 0; G.loot.length = 0; G.packs.length = 0; fx.clear(); for (const p of G.props || []) gfx.scene.remove(p); G.props = []; G.lvl?.dispose(); G.lvl = null; G.boss = null; G.foe = null; G.portal = null; G.altar = null; }

export function enterZone() {
  const s = G.save, z = G.zone = zoneFor(s.depth); G.mods = s.mods || []; clearZone(); for (let k = 0; k < 14; k++) { G.lvl = new Level(z.b, { boss: !!z.boss, size: Math.min(8, 6 + (s.depth > 2 ? 1 : 0)) }); if (G.lvl.okAll) break; if (k < 13) G.lvl.dispose(); } if (has('dark')) { gfx.hemi.intensity *= .35; gfx.sun.intensity *= .3; }
  mood.biome = z.b; mood.boss = false; const P = G.P; if (P) P.dispose(); G.P = new Player(s); const st = G.lvl.start; G.P.x = st.wx; G.P.z = st.wz; G.mode = 'play'; gfx.desat = 0; G.slow = 0; populate(); G.lvl.refresh(G.P.x, G.P.z, true); gfx.camTarget.set(G.P.x, 0, G.P.z); fx.ground(GR.portal, { x: st.wx, z: st.wz, r: 1.6, c: 0x7fe0c0, dur: 2.2, fade: 1 }); sfx('portal'); store();
}
const rollRar = d => chance(has('rares') ? .13 : .065) ? 2 : chance(.2 + d * .004) ? 1 : 0;
function mkPack(r, n, table, o = {}) { const L = G.lvl, list = [], c = L.randomIn(r, 1.2); const main = wpick(table), second = wpick(table); const rar = o.rar ?? rollRar(G.save.depth); for (let i = 0; i < n; i++) { let p; for (let k = 0; k < 8; k++) { p = { x: c.x + rnd(-3.6, 3.6), z: c.z + rnd(-3.6, 3.6) }; if (L.canGo(p.x, p.z) && !L.hitSolid(p.x, p.z, .8)) break; p = c; } let t = i % 3 === 2 ? second : main; const heavy = /brute|knight|warrior|mage|assassin/.test(t); if (heavy && i > Math.max(1, n * .4)) t = 'minion'; list.push({ t, ...p, rar: rar === 2 ? (i === 0 ? 2 : 0) : rar === 1 ? (i < 3 ? 1 : 0) : 0 }); } if (rar === 2 && /crawler|bomber/.test(list[0].t)) list[0].t = pick(['minion', 'warrior', 'archer']); G.packs.push({ x: c.x, z: c.z, r, list, ...o }); }
function populate() {
  const L = G.lvl, s = G.save, d = s.depth, tb = packFor(L.biome, d), mul = has('packs') ? 1.5 : 1;
  if (G.zone.boss) { G.packs.push({ boss: G.zone.boss, x: L.exit.wx, z: L.exit.wz - 5, r: L.exit, list: [] }); }
  else for (const r of L.rooms) { if (r.kind === 'fight') { const n = (r.w * r.h > 28 ? 2 : 1) + (chance(.35) ? 1 : 0); for (let i = 0; i < n; i++) mkPack(r, Math.round((irnd(4, 6) + Math.min(3, d * .3)) * mul), tb); } if (r.kind === 'exit') { mkPack(r, Math.round(6 * mul), tb, { rar: 2, guard: true }); } if (r.kind === 'treasure') mkPack(r, Math.round(5 * mul), tb, { rar: 1 }); if (r.kind === 'shrine') mkPack(r, 3, tb, { rar: 0 }); }
  G.guards = 0;
  for (const sp of L.spots) sp.g = fx.ground(GR.rune, { x: sp.x, z: sp.z, r: sp.kind === 'altar' ? 3.4 : 2.4, c: sp.kind === 'altar' ? 0xd02818 : 0x6fd8c0, dur: Infinity, a: .6 });
  if (d === 1 && !s.seen.start) G.packs.forEach(p => { if (dist(p, L.start) < 30) p.list = p.list.slice(0, 4).map(l => ({ ...l, t: l.t === 'archer' ? 'minion' : l.t })); });
}
const CAP = () => gfx.tier ? 28 : 19; const alive = () => { let n = 0; for (const f of G.foes) if (!f.dead) n++; return n; };
function wakePacks() { const P = G.P; for (let i = G.packs.length - 1; i >= 0; i--) { const p = G.packs[i], d = Math.hypot(p.x - P.x, p.z - P.z); if (p.boss) { if (d < 13) { G.packs.splice(i, 1); const b = new Foe(p.boss, p.x, p.z); G.foes.push(b); G.boss = G.foe = b; } continue; } if (d > 13.5 || (d > 7 && !G.lvl.los(P.x, P.z, p.x, p.z, false))) continue; if (alive() + p.list.length > CAP() + 4) continue; G.packs.splice(i, 1); if (d > 5 && (p.guard || chance(.6))) sfx('wake', 1, p.x, p.z); if (p.guard) G.guard = 1; p.list.forEach((l, k) => fx.later(k * .07, () => { const f = new Foe(l.t, l.x, l.z, l.rar); if (p.guard && l.rar === 2) { f.guardian = true; f.name += ', хранитель'; } if (p.altar) f.altar = p.altar; G.foes.push(f); })); } }

// ---------- события ----------
G.onKill = f => {
  const s = G.save, P = G.P, ml = mlvl(s.depth); s.kills++; const k = f.boss ? 1 : [1, 2, 6][f.rar]; const xb = (5 + 1.2 * Math.pow(ml, 1.55)) * f.t.xp * k * (f.sum ? .3 : 1) * (1 + P.S.g('xp') / 100); addXp(xb); P.hp = Math.min(P.S.life, P.hp + P.S.g('lifeKill')); P.mp = Math.min(P.S.mana, P.mp + P.S.g('manaKill') + 1); P.gainFlask(f.boss ? 3 : f.rar === 2 ? 1 : f.rar === 1 ? .3 : .11);
  if (f.boss) { G.stop = .12; G.slowT = 1.3; mood.boss = false; G.boss = null; for (const o of G.foes) if (!o.dead && o !== f) { o.hp = 0; o.die(0, 0); } G.shots.length = 0; const first = s.depth > (s.bk || 0); if (first) { s.bk = s.depth; s.pts++; s.sp++; s.orbs.tear++; G.ui.feed('Слеза забвения', '#bfe6ff', 'heart-drop'); } for (let i = 0; i < 2; i++) dropOne(f.x, f.z, 5, true); put(f.x, f.z, { kind: 'item', it: genItem(ilvl() + 1, s.cls, chance(.4) ? 3 : 2) }); dropSup(f.x, f.z); dropInk(f.x, f.z); put(f.x, f.z, { kind: 'orb', orb: 'crown', n: 1 }); put(f.x, f.z, { kind: 'orb', orb: 'chaos', n: 2 }); G.ui.banner('Победа', f.name + ' повержен.' + (first ? ' +1 очко умений и талантов' : ''), 3.4); setTimeout(() => sfx('level'), 1900); openPortal(); }
  else { if (chance([.055, .2, 1][f.rar] * (f.sum ? .25 : 1))) dropOne(f.x, f.z, [1.5, 2.2, 4][f.rar], f.rar === 2); if (f.rar === 2) { if (chance(.05)) { s.orbs.tear++; G.ui.feed('Слеза забвения', '#bfe6ff', 'heart-drop'); } if (chance(.25)) dropOne(f.x, f.z, 2); if (chance(.16)) dropSup(f.x, f.z); if (chance(.05)) dropInk(f.x, f.z); G.stop = .06; } if (f.guardian) { G.ui.toast('Хранитель пал. Проход открыт', '#7fe0c0'); openPortal(); } }
  if (f.altar && --f.altar.left <= 0) altarNext(f.altar); if (G.foe === f) G.foe = null;
};
function openPortal() { if (G.portal) return; const e = G.lvl.exit; fx.later(.8, () => { const p = { x: e.wx, z: e.wz }; G.lvl.resolve(p, 2); G.portal = p; fx.ground(GR.portal, { ...p, r: 2.5, c: 0x4fe0b8, dur: Infinity }); fx.ground(GR.rune, { ...p, r: 3.3, c: 0x4fe0b8, dur: Infinity, a: .7 }); fx.light(p.x, 3, p.z, 0x4fe0b8, 160, 1.2); G.lvl.lights.push({ x: p.x, y: 2.4, z: p.z, color: new gfx.heroLight.color.constructor(0x4fe0b8), int: 1.6, ph: 0 }); fx.ring(p.x, p.z, 6, 0x4fe0b8, .8, 2); sfx('portal', 1, p.x, p.z); }); }
export function addXp(n) { const s = G.save; s.xp += n; let up = 0; while (s.xp >= xpFor(s.lv)) { s.xp -= xpFor(s.lv); s.lv++; levelUp(s); up++; } if (up) { const P = G.P; P.stats(); P.hp = P.S.life; P.mp = P.S.mana; P.es = P.S.es; fx.ring(P.x, P.z, 7, C.gold, .8, 2.4); fx.burst(P.x, .4, P.z, 40, { c: C.gold, sp: 6, s: .22, l: 1.1, up: 3, g: -4, i: 2.4 }); fx.light(P.x, 3, P.z, C.gold, 170, 1); sfx('level'); const nw = SKILLS[s.cls].filter(k => k.lv > 1 && k.lv <= s.lv && k.lv > s.lv - up).pop(); const sk = SOCKET_LV.indexOf(s.lv); G.ui.banner(`Уровень ${s.lv}`, nw ? `Можно изучить: ${nw.name}` : sk > 0 ? 'Открыто новое гнездо поддержки' : 'Очки: умение, талант и 3 характеристики', 2.6); for (const f of G.foes) if (!f.dead && !f.boss && dist(f, P) < 6) { f.kv.x += (f.x - P.x) * 2; f.kv.z += (f.z - P.z) * 2; } G.ui.dirty = true; store(); } }
G.onBoss = (b, line) => { mood.boss = true; sfx('bell'); G.ui.banner(b.name, line, 3); };
G.onAmbush = (x, z) => { G.ui.toast('Засада!', '#ff8a6a'); for (let i = 0; i < 4; i++) summon(x + rnd(-2, 2), z + rnd(-2, 2), 'crawler'); };
G.onDeath = () => { G.mode = 'dead'; G.save.deaths++; { const s = G.save; s.fail = s.failD === s.depth ? (s.fail || 0) + 1 : 1; s.failD = s.depth; } const l = Math.round(G.save.xp * .15); G.save.xp -= l; G.slowT = 1.2; mood.boss = false; store(); setTimeout(() => G.ui.death(l), 1500); };
G.vib = ms => { if (G.set.vib) try { navigator.vibrate?.(ms); } catch { } };
export const BAG = 40;
export function autoSlot(it) { if (it.slot !== 'ring') return it.slot; const e = G.save.eq; if (!e.ring) return 'ring'; if (!e.ring2) return 'ring2'; const a = delta(it, 'ring'), b = delta(it, 'ring2'); return a.dps + a.ehp >= b.dps + b.ehp ? 'ring' : 'ring2'; }
export function delta(it, slot) { const s = G.save, a = derive(s), b = derive({ ...s, eq: { ...s.eq, [slot]: it } }); return { dps: (b.power / a.power - 1) * 100, ehp: (b.tough / a.tough - 1) * 100 }; }
export function equip(it, slot = autoSlot(it)) { const s = G.save, old = s.eq[slot]; const i = s.bag.indexOf(it); if (i >= 0) s.bag.splice(i, 1); s.eq[slot] = it; if (old) s.bag.push(old); G.P.stats(); if (slot === 'weapon') G.P.setWeapon(); sfx('equip'); G.ui.dirty = true; store(); return old; }
export function scrap(it) { const [o, n] = salvage(it); G.save.orbs[o] += n; const i = G.save.bag.indexOf(it); if (i >= 0) G.save.bag.splice(i, 1); store(); return [o, n]; }
G.take = l => {
  const s = G.save; if (l.kind === 'orb') { s.orbs[l.orb] += l.n; G.ui.feed(ORBS[l.orb].s + (l.n > 1 ? ` ×${l.n}` : ''), ORBS[l.orb].c, ORBS[l.orb].icon); sfx('orb'); store(); return true; }
  if (l.kind === 'sup') { const r = s.sup[l.sup] || 0, S = SUPPORTS[l.sup]; if (r >= 5) { s.orbs.crown++; G.ui.feed('Венец (камень уже предельный)', ORBS.crown.c, 'crystal-growth'); } else { s.sup[l.sup] = r + 1; G.ui.feed(`Камень «${S.n}»` + (r ? `, ранг ${r + 1}` : ''), '#7fe0c0', S.icon); if (!r) { G.ui.badge('skills'); if (!s.seen.sup) { s.seen.sup = 1; G.ui.toast('Камень поддержки! Вставьте его в умение', '#7fe0c0'); } } } sfx('orb'); store(); return true; }
  if (l.kind === 'ink') { s.inks[l.ink] = 1; G.ui.feed(inkName(l.ink), INKS[l.ink].c, 'quill-ink'); G.ui.badge('skills'); if (!s.seen.ink) { s.seen.ink = 1; setTimeout(() => G.save === s && G.ui.toast('Чернила для росчерка. Откройте «Умения»', '#7fe0c0'), 3200); } sfx('orb'); store(); return true; }
  const it = l.it;
  if (it.r <= G.set.salv - 1 && (it.slot === 'ring' ? s.eq.ring && s.eq.ring2 : s.eq[it.slot])) { const [o, n] = salvage(it); if (n) { s.orbs[o] += n; G.ui.feed(`Разобрано: +${n} ${ORBS[o].s}`, '#a89f8c', ORBS[o].icon); } sfx('pick'); return true; }
  if (s.bag.length >= BAG) { G.ui.toast('Сумка полна. Разберите лишнее', '#ff8a6a'); return false; } s.bag.push(it); it.nu = 1; const d = delta(it, autoSlot(it)); const up = d.dps + d.ehp > 4; G.ui.feed(it.name, RARITY[it.r].c, it.icon, up); if (up) { G.ui.badge('bag'); if (!s.seen.bag) { s.seen.bag = 1; G.ui.toast('Находка лучше надетой. Откройте сумку, чтобы надеть'); } } sfx('pick'); G.ui.dirty = true; store(); return true;
};
// ---------- алтари и святилища ----------
const SHR = [['rage', 'Святилище ярости', { dmg: 40, crit: 40 }, 'fire-gem', 'Урон и криты выше на 40 с'], ['wind', 'Святилище ветра', { ms: 25, aspd: 25, cdr: 30 }, 'wingfoot', 'Скорость выше на 40 с'], ['stone', 'Святилище камня', { regen: 6, resA: 15 }, 'stone-block', 'Урон по вам ниже на 40 с']];
function altarNext(a) { a.wave++; if (a.wave > 3) { G.altar = null; a.sp.g.kill(1); G.ui.toast('Алтарь насытился', '#f3d65b'); fx.light(a.x, 3, a.z, C.gold, 160, 1); for (let i = 0; i < 2; i++) dropOne(a.x, a.z, 4, true); dropSup(a.x, a.z); put(a.x, a.z, { kind: 'orb', orb: 'chaos', n: 1 }); sfx('level'); return; } G.ui.toast(`Волна ${a.wave} из 3`, '#ff6a55'); sfx('roar', .9, a.x, a.z); const n = 4 + a.wave * 2, tb = packFor(G.lvl.biome, G.save.depth); a.left = n; for (let i = 0; i < n; i++) fx.later(.5 + i * .12, () => { const q = i / n * 6.283, p = { x: a.x + Math.cos(q) * 4.6, z: a.z + Math.sin(q) * 4.6 }; G.lvl.resolve(p, .6); const f = new Foe(wpick(tb), p.x, p.z, a.wave === 3 && i === 0 ? 2 : chance(.2) ? 1 : 0, { awake: true }); f.altar = a; G.foes.push(f); }); }
export function interact() { const a = G.act; if (!a) return; if (a.kind === 'portal') { sfx('portal'); G.ui.paths(); } else if (a.kind === 'altar') { a.sp.used = true; G.altar = { x: a.sp.x, z: a.sp.z, wave: 0, left: 0, sp: a.sp }; altarNext(G.altar); } else if (a.kind === 'shrine') { a.sp.used = true; a.sp.g.kill(1); const b = pick(SHR); G.P.buff(b[0], b[1], b[2], 40, b[3]); G.ui.toast(`${b[1]}. ${b[4]}`, '#7fe0c0'); fx.ring(a.sp.x, a.sp.z, 5, 0x6fd8c0, .7, 2); fx.light(a.sp.x, 3, a.sp.z, 0x6fd8c0, 130, .8); sfx('level', .7); } G.act = null; }
export function pathOptions() { const m = shuffle([...ZMODS]); const o = [{ mods: [], q: 0 }, { mods: [m[0]], q: m[0].q }, { mods: [m[1], m[2]], q: Math.round((m[1].q + m[2].q) * 1.25) }]; return o; }
export function descend(o) { const s = G.save; s.depth++; s.best = Math.max(s.best, s.depth); s.mods = o.mods.map(m => m.id); s.zq = o.q; s.seen.start = 1; }

export function tick(dt, I) {
  const P = G.P, L = G.lvl; G.t += dt; G.save.time += dt; if (G.mode === 'play') { if (I.atk) P.use(0, I.atkAim); const c = I.cast; if (c) { c.t -= dt; if (P.use(c.i, c.aim) || c.t <= 0) I.cast = null; } }
  if (!P.dead) P.update(dt, G.mode === 'play' ? I : { x: 0, z: 0 }); else P.an.update(dt);
  L.updateFlow(P.x, P.z); if (G.mode === 'play') wakePacks(); for (let i = G.foes.length - 1; i >= 0; i--) { const f = G.foes[i]; if (!f.update(dt)) { f.release(); G.foes.splice(i, 1); } }
  updateShots(dt); updateZones(dt); updateLoot(dt); L.refresh(P.x, P.z); L.updateLights(dt, P.x, P.z); L.mist.position.x = P.x; L.mist.position.z = P.z; fx.update(dt);
  let a = null; if (G.mode === 'play') { if (G.portal && Math.hypot(P.x - G.portal.x, P.z - G.portal.z) < 3) a = { kind: 'portal', n: 'Войти в проход' }; else for (const s of L.spots) if (!s.used && !G.altar && Math.hypot(P.x - s.x, P.z - s.z) < 3.4) a = { kind: s.kind, sp: s, n: s.kind === 'altar' ? 'Пролить кровь' : 'Прикоснуться' }; } if ((a?.kind) !== (G.act?.kind)) G.act = a; else if (a) G.act = a;
  let near = 0; for (const f of G.foes) if (!f.dead && dist(f, P) < 14) near += f.rar + 1; G.combat += ((near ? Math.min(1, .3 + near * .07) : 0) - G.combat) * Math.min(1, dt * .8); mood.heat = G.combat;
  if (L.b.out ? chance(dt * 5) : chance(dt * 3)) fx.p({ x: P.x + rnd(-11, 11), y: rnd(.3, 4), z: P.z + rnd(-11, 11), vx: rnd(-.4, .4), vy: L.biome === 'abyss' ? rnd(.6, 1.6) : rnd(-.1, .3), vz: rnd(-.4, .4), c: L.biome === 'abyss' ? 0xff6a20 : L.biome === 'grave' ? 0x8fb0c8 : 0xd8b880, s: L.biome === 'abyss' ? .13 : .08, l: rnd(2, 4), dr: .1, a: .8 });
}
