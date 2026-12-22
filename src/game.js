// Правила игры: зоны, отряды, опыт, добыча, смерть, сохранение
import { G, mlvl, has, old } from './state.js';
import { gfx } from './gfx.js';
import { Level } from './level.js';
import { makeChar, weapon, Animator } from './assets.js';
import { Player, derive } from './player.js';
import { Foe, summon } from './enemies.js';
import { NZ, PER, zoneFor, packFor, NPC, QUESTS, Q, qs, hasNpc, mark, migrate, rewardText } from './campaign.js';
import { updateShots, updateZones, updateLoot, dropOne, dropSup, dropInk, inkName, put, ilvl, smash, luck } from './combat.js';
import { fx, C, G as GR } from './fx.js';
import { sfx, mood } from './audio.js';
import { CLASSES, SUPPORTS, ORBS, ZMODS, UNIQUES, xpFor, genItem, canWear, salvage, RARITY, SKILLS, SOCKET_LV } from './data.js';
import { initBuild, levelUp } from './build.js';
import { INKS } from './stroke.js';
import { rnd, irnd, pick, chance, dist, wpick, shuffle, clamp, angDiff } from './util.js';

// Каждый герой лежит под своим ключом: испорченная запись не заденет остальных
const OLD = 'diabloid.v1', HK = 'diabloid.hero.', LS = localStorage; export const MAXH = 12;
const NAMES = ['Радомир', 'Ворон', 'Мстислав', 'Велимир', 'Ярополк', 'Горислав', 'Святобор', 'Остромир', 'Драгомир', 'Всеслав', 'Богумил', 'Черномор', 'Ратибор', 'Тихомир', 'Лютобор', 'Златан', 'Яромир', 'Казимир', 'Мирон', 'Гордей', 'Добрыня', 'Стоян', 'Борислав', 'Любомир'];
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7), hkeys = () => { const a = []; for (let i = 0; i < LS.length; i++) { const k = LS.key(i); if (k.startsWith(HK)) a.push(k); } return a; };
const read = k => { try { const s = JSON.parse(LS.getItem(k)); return s && s.cls ? s : null; } catch { return null; } }, freeName = () => { const u = new Set(hkeys().map(k => read(k)?.name)); const a = NAMES.filter(n => !u.has(n)); return pick(a.length ? a : NAMES); };
function adopt() { const s = read(OLD); if (!s) return; s.id = uid(); s.name = freeName(); s.at = Date.now(); const t = JSON.stringify(s); LS.setItem(HK + s.id, t); if (LS.getItem(HK + s.id) === t) LS.removeItem(OLD); } // единственный герой старой версии
export function heroes() { try { adopt(); return hkeys().map(k => { try { const s = read(k); if (!s) return null; s.id = k.slice(HK.length); s.name ||= freeName(); return initBuild(s); } catch { return null; } }).filter(Boolean).sort((a, b) => (b.at || 0) - (a.at || 0)); } catch { return []; } }
export function dropHero(id) { if (G.save?.id === id) G.save = null; try { LS.removeItem(HK + id); } catch { } }
let full = false; export const store = () => { const s = G.save; if (!s) return; s.id ||= uid(); s.name ||= freeName(); s.at = Date.now(); try { LS.setItem(HK + s.id, JSON.stringify(s)); full = false; } catch { if (!full) { full = true; G.ui?.toast('Телефон не даёт сохранить игру. Проверьте свободное место', '#ff8a6a'); } } };
export function newSave(cls) { const s = { v: 1, id: uid(), name: freeName(), at: Date.now(), cls, lv: 1, xp: 0, pts: 0, tree: [CLASSES[cls].sector * 17], eq: {}, bag: [], orbs: { spark: 1, chaos: 0, crown: 0, tear: 0 }, sup: {}, sock: {}, depth: 1, best: 1, prog: 1, bk: 0, q: {}, mods: [], zq: 0, kills: 0, deaths: 0, time: 0, seen: {} }; s.eq.weapon = genItem(1, cls, 0, 'weapon'); s.eq.weapon.st = {}; return initBuild(s); }

function wipe() { for (const f of G.foes) f.release(); for (const n of G.npcs) gfx.scene.remove(n.obj); G.npcs = []; G.foes.length = 0; G.shots.length = 0; G.hz.length = 0; G.loot = []; G.packs = []; fx.clear(); for (const p of G.props || []) gfx.scene.remove(p); G.props = []; G.lvl?.dispose(); G.lvl = null; G.boss = G.foe = G.portal = G.altar = G.act = null; G.town = false; }
export function dropAway() { const a = G.away; G.away = null; if (a) { gfx.scene.add(a.lvl.group); a.lvl.dispose(); } }
// ---------- тайник: общий для всех героев, лежит отдельно от них ----------
const SK = 'diabloid.stash'; export const STASH = 60;
export function stashList() { try { const s = JSON.parse(LS.getItem(SK)); return Array.isArray(s?.it) ? s.it : []; } catch { return []; } }
const stashSave = l => { try { const t = JSON.stringify({ v: 1, it: l }); LS.setItem(SK, t); return LS.getItem(SK) === t; } catch { return false; } };
export function stashPut(id) { const s = G.save, l = stashList(), i = s.bag.findIndex(x => x.id === id); if (i < 0) return 'Вещи нет в сумке'; if (l.length >= STASH) return 'Тайник полон'; const it = s.bag[i]; it.nu = 0; if (!stashSave([...l, it])) return 'Нет места на телефоне'; s.bag.splice(i, 1); store(); return true; }
export function stashTake(id) { const s = G.save, l = stashList(), i = l.findIndex(x => x.id === id); if (i < 0) return 'Вещи нет в тайнике'; if (s.bag.length >= BAG) return 'Сумка полна'; const it = l[i]; s.bag.push(it); store(); l.splice(i, 1); stashSave(l); return true; }
export function clearZone() { dropAway(); wipe(); }
const night = () => { if (has('dark')) { gfx.hemi.intensity *= .35; gfx.sun.intensity *= .3; } };
function hero(x, z) { G.P?.dispose(); const P = G.P = new Player(G.save); P.x = x; P.z = z; G.mode = 'play'; gfx.desat = 0; G.slow = 0; G.lvl.refresh(x, z, true); gfx.camTarget.set(x, 0, z); fx.ground(GR.portal, { x, z, r: 1.6, c: 0x7fe0c0, dur: 2.2, fade: 1 }); sfx('portal'); }

export function enterZone() {
  const s = G.save, z = G.zone = zoneFor(s.depth); clearZone(); G.mods = s.mods || []; for (let k = 0; k < 14; k++) { G.lvl = new Level(z.b, { boss: !!z.boss, size: z.sz }); placeQuests(G.lvl); if (G.lvl.okAll && G.lvl.walkable()) break; if (k < 13) G.lvl.dispose(); } night(); mood.biome = G.lvl.b.mus || z.b; mood.amb = null; mood.boss = false;
  G.P?.dispose(); G.P = null; populate(); hero(G.lvl.start.wx, G.lvl.start.wz); for (const q of QUESTS) if (q.z === s.depth && !qs(s, q.id)) { s.q[q.id] = { s: 1 }; if (s.seen.town) later(2.6, () => G.ui.toast('Новое задание: ' + q.n, '#f3d65b')); } store();
}
const later = (t, f) => { const s = G.save, L = G.lvl; setTimeout(() => G.save === s && G.lvl === L && f(), t * 1000); };
// ---------- лагерь ----------
export function enterTown() {
  const s = G.save; wipe(); G.mods = []; G.town = true; G.zone = { n: 'Лагерь', b: 'town', d: 0 }; G.lvl = new Level('town', { town: true, won: Math.min(6, Math.floor((s.bk || 0) / PER)) }); mood.biome = 'title'; mood.amb = 'grave'; mood.boss = false; const c = G.lvl.start;
  for (const [id, n] of Object.entries(NPC)) if (hasNpc(s, id)) { const o = makeChar(n.m, { tint: n.tint, rim: 0x3a3428 }); if (n.w) o.userData.hr.add(weapon(n.w, {})); const an = new Animator(o, false); an.play('Idle'); o.position.set(c.wx + n.x, 0, c.wz + n.z); const h = Math.atan2(-n.x, -n.z); o.rotation.y = h; gfx.scene.add(o); G.npcs.push({ id, n: n.n, x: c.wx + n.x, z: c.wz + n.z, r: .5, obj: o, an, h, mark: '' }); G.lvl.addSolid(c.wx + n.x, c.wz + n.z, .55); }
  const g = (kind, n, x, z, r, col) => { G.lvl.spots.push({ kind, n, x: c.wx + x, z: c.wz + z, rr: r }); if (col) fx.ground(GR.portal, { x: c.wx + x, z: c.wz + z, r: 2.1, c: col, dur: Infinity }); }; g('way', 'Выбрать дорогу', 1.5, -8.6, 2.9, 0x7fd8ff); g('stash', 'Открыть тайник', 5.6, 4.4, 3.3); if (G.away) { g('back', 'Вернуться в зону', -2, 9.4, 2.4, 0x4fe0b8); G.lvl.light(c.wx - 2, 2.4, c.wz + 9.4, 0x4fe0b8, 1.2); }
  s.seen.town = s.seen.start = 1; marks(); hero(c.wx + (G.away ? -2 : -2.4), c.wz + (G.away ? 6 : 1.4)); store();
}
export function marks() { for (const n of G.npcs) n.mark = mark(G.save, n.id); }
// Зона остаётся на месте, пока герой в лагере: живые враги снова засыпают стаями
export function suspend() {
  if (G.town || !G.lvl) return; const L = G.lvl, by = new Map(), s = G.save; if (G.altar) { G.altar.sp.used = false; G.altar = null; }
  for (const f of G.foes) if (!f.dead && !f.sum && !f.altar) { if (f.boss) { G.packs.push({ boss: f.type, x: L.exit.wx, z: L.exit.wz - 5, r: L.exit, list: [] }); continue; } const k = f.pk || f, p = by.get(k) || { x: f.x, z: f.z, r: null, list: [], guard: k.guard, elite: k.elite }; p.list.push({ t: f.type, x: f.x, z: f.z, rar: f.rar }); by.set(k, p); }
  for (const p of by.values()) { p.list.sort((a, b) => b.rar - a.rar); if (p.elite && p.list[0].rar < 2) p.elite = null; G.packs.push(p); } dropAway(); G.away = { lvl: L, packs: G.packs, loot: G.loot, portal: G.portal, zone: G.zone, mods: G.mods, depth: s.depth }; gfx.scene.remove(L.group); G.lvl = null; G.packs = []; G.loot = [];
}
export function resume() {
  const a = G.away; if (!a) return enterZone(); G.away = null; wipe(); G.save.depth = a.depth; G.mods = a.mods; G.zone = a.zone; const L = G.lvl = a.lvl; gfx.scene.add(L.group); L.applyMood(); night(); G.packs = a.packs; G.loot = a.loot; mood.biome = L.b.mus || a.zone.b; mood.amb = null; mood.boss = false; runes(); if (a.portal) showPortal(a.portal); L.fs = -1; hero(L.start.wx, L.start.wz); store();
}
function runes() { for (const sp of G.lvl.spots) if (!sp.used) { const q = sp.kind === 'quest'; sp.g = fx.ground(GR.rune, { x: sp.x, z: sp.z, r: sp.kind === 'altar' ? 3.4 : q ? 3 : 2.4, c: sp.kind === 'altar' ? 0xd02818 : q ? 0xf0c050 : 0x6fd8c0, dur: Infinity, a: .6 }); } }
const rollRar = d => chance(has('rares') ? .13 : .065) ? 2 : chance(.2 + old(d) * .004) ? 1 : 0;
function mkPack(r, n, table, o = {}) { const L = G.lvl, list = [], c = L.randomIn(r, 1.2); const small = Object.keys(table)[0], main = wpick(table), second = wpick(table); const rar = o.rar ?? rollRar(G.save.depth); for (let i = 0; i < n; i++) { let p; for (let k = 0; k < 8; k++) { p = { x: c.x + rnd(-3.6, 3.6), z: c.z + rnd(-3.6, 3.6) }; if (L.canGo(p.x, p.z) && !L.hitSolid(p.x, p.z, .8)) break; p = c; } let t = i % 3 === 2 ? second : main; const heavy = /brute|knight|warrior|mage|assassin|hag|guard|wraith|horror/.test(t); if (heavy && i > Math.max(1, n * .4)) t = small; list.push({ t, ...p, rar: rar === 2 ? (i === 0 ? 2 : 0) : rar === 1 ? (i < 3 ? 1 : 0) : 0 }); } if (rar === 2 && /crawler|bomber/.test(list[0].t)) list[0].t = small; if (o.elite) { list[0].t = o.elite[0]; list[0].rar = 2; } G.packs.push({ x: c.x, z: c.z, r, list, ...o }); }
const farRooms = L => L.rooms.filter(r => r.kind === 'fight').sort((a, b) => dist({ x: b.wx, z: b.wz }, { x: L.start.wx, z: L.start.wz }) - dist({ x: a.wx, z: a.wz }, { x: L.start.wx, z: L.start.wz }));
// предметы заданий: в дальних боевых комнатах. Ставим до проверки проходов, чтобы они не перегородили путь
function placeQuests(L) {
  const s = G.save, far = farRooms(L); let any = false; for (const q of QUESTS) { if (q.z !== s.depth || qs(s, q.id) >= 2 || q.t === 'boss' || q.t === 'hunt') continue; any = true;
    const need = (q.c || 1) - (s.q[q.id]?.c || 0); for (let i = 0; i < need; i++) { const r = far[i * Math.max(1, Math.floor(far.length / need)) % far.length]; let p = null; for (let k = 0; k < 30 && !p; k++) { const a = L.randomIn(r, 2.4); if (L.spots.every(o => dist(o, a) > 7) && r.free(a.x, a.z, 1.8)) p = a; } L.questSpot(p || L.randomIn(r, 1.8), q.t, { q }); } }
  if (any) L.buildSubs();
}
function populate() {
  const L = G.lvl, s = G.save, d = s.depth, tb = packFor(d), mul = has('packs') ? 1.5 : 1, quest = QUESTS.filter(q => q.z === d && qs(s, q.id) < 2);
  const far = farRooms(L);
  for (const q of quest) { if (q.t === 'hunt') { const r = far[Math.min(1, far.length - 1)]; mkPack(r, 6, tb, { rar: 2, elite: q.foe[0] === 'mirror' ? ['mir_' + s.cls, q.foe[1], q.id] : [...q.foe, q.id] }); L.qroom = { q, x: r.wx, z: r.wz }; } }
  if (G.zone.boss) { G.packs.push({ boss: G.zone.boss, x: L.exit.wx, z: L.exit.wz - 5, r: L.exit, list: [] }); }
  else for (const r of L.rooms) { if (r.kind === 'fight') { const n = (r.w * r.h > 28 ? 2 : 1) + (chance(.35) ? 1 : 0); for (let i = 0; i < n; i++) mkPack(r, Math.round((irnd(4, 6) + Math.min(3, old(d) * .3)) * mul), tb); } if (r.kind === 'exit') { mkPack(r, Math.round(6 * mul), tb, { rar: 2, guard: true }); } if (r.kind === 'treasure') mkPack(r, Math.round(5 * mul), tb, { rar: 1 }); if (r.kind === 'shrine') mkPack(r, 3, tb, { rar: 0 }); }
  runes(); if (d === 1 && !s.seen.start) G.packs.forEach(p => { if (dist(p, L.start) < 30) p.list = p.list.slice(0, 4).map(l => ({ ...l, t: l.t === 'archer' ? 'minion' : l.t })); });
}
const CAP = () => gfx.tier ? 28 : 19; const alive = () => { let n = 0; for (const f of G.foes) if (!f.dead) n++; return n; };
function wakePacks() { const P = G.P; for (let i = G.packs.length - 1; i >= 0; i--) { const p = G.packs[i], d = Math.hypot(p.x - P.x, p.z - P.z); if (p.boss) { if (d < 13) { G.packs.splice(i, 1); const b = new Foe(p.boss, p.x, p.z); G.foes.push(b); G.boss = G.foe = b; } continue; } if (d > 13.5 || (d > 7 && !G.lvl.los(P.x, P.z, p.x, p.z, false))) continue; if (alive() + p.list.length > CAP() + 4) continue; G.packs.splice(i, 1); if (d > 5 && (p.guard || chance(.6))) sfx('wake', 1, p.x, p.z); if (p.guard) G.guard = 1; p.list.forEach((l, k) => fx.later(k * .07, () => { const el = p.elite && k === 0, f = new Foe(l.t, l.x, l.z, l.rar, el ? { name: p.elite[1], q: p.elite[2] } : {}); f.pk = p; if (el) { f.max = f.hp *= 1.5; f.obj.scale.setScalar(f.sc *= 1.12); } if (p.guard && l.rar === 2) { f.guardian = true; f.name += ', хранитель'; } if (p.altar) f.altar = p.altar; G.foes.push(f); })); } }

// ---------- события ----------
G.onKill = f => {
  const s = G.save, P = G.P, ml = mlvl(s.depth); s.kills++; const k = f.boss ? 1 : [1, 2, 6][f.rar]; const xb = (3 + 1.1 * Math.pow(ml, 1.5)) * f.t.xp * k * (f.sum ? .2 : 1) * clamp(1 - (s.lv - ml - 2) * .13, .1, 1) * (1 + P.S.g('xp') / 100); addXp(xb); P.hp = Math.min(P.S.life, P.hp + P.S.g('lifeKill')); P.mp = Math.min(P.S.mana, P.mp + P.S.g('manaKill') + 1); P.gainFlask(f.boss ? 3 : f.rar === 2 ? 1 : f.rar === 1 ? .3 : .11);
  if (f.boss) { G.stop = .12; G.slowT = 1.3; mood.boss = false; G.boss = null; for (const o of G.foes) if (!o.dead && o !== f) { o.hp = 0; o.die(0, 0); } G.shots.length = 0; const first = s.depth > (s.bk || 0); if (first) { s.bk = s.depth; s.pts++; s.sp++; s.orbs.tear++; G.ui.feed('Слеза забвения', '#bfe6ff', 'heart-drop'); } put(f.x, f.z, { kind: 'item', it: genItem(ilvl() + 1, null, chance(first ? .4 : .15) ? 3 : 2) }); if (first) { dropSup(f.x, f.z); dropInk(f.x, f.z); put(f.x, f.z, { kind: 'orb', orb: 'crown', n: 1 }); } put(f.x, f.z, { kind: 'orb', orb: 'chaos', n: 1 }); G.ui.banner('Победа', f.name + ' повержен.' + (first ? ' +1 очко умений и талантов' : ''), 3.4); setTimeout(() => sfx('level'), 1900); openPortal(); for (const q of QUESTS) if (q.t === 'boss' && q.z === s.depth) questDone(q); if (s.depth === NZ && !s.done) { s.done = 1; later(5, () => G.ui.ending()); } }
  else { if (chance([.02, .07, 1][f.rar] * (f.sum ? .15 : 1))) dropOne(f.x, f.z, [1.5, 2.2, 4][f.rar], f.rar === 2); if (f.rar === 2) { if (chance(.03)) { s.orbs.tear++; G.ui.feed('Слеза забвения', '#bfe6ff', 'heart-drop'); } if (chance(.09)) dropSup(f.x, f.z); if (chance(.03)) dropInk(f.x, f.z); G.stop = .06; } if (f.guardian) { G.ui.toast('Хранитель пал. Проход открыт', '#7fe0c0'); openPortal(); } if (f.elite) questDone(Q[f.elite]); }
  if (f.altar && --f.altar.left <= 0) altarNext(f.altar); if (G.foe === f) G.foe = null;
};
function openPortal() { const s = G.save; if (G.portal) return; if (s.depth >= s.prog) { s.prog = Math.min(NZ + 1, s.depth + 1); } s.best = Math.max(s.best, s.depth + 1); const e = G.lvl.exit; fx.later(.8, () => { const p = { x: e.wx, z: e.wz }; G.lvl.resolve(p, 2); showPortal(p); fx.light(p.x, 3, p.z, 0x4fe0b8, 160, 1.2); G.lvl.lights.push({ x: p.x, y: 2.4, z: p.z, color: new gfx.heroLight.color.constructor(0x4fe0b8), int: 1.6, ph: 0 }); fx.ring(p.x, p.z, 6, 0x4fe0b8, .8, 2); sfx('portal', 1, p.x, p.z); }); store(); }
function showPortal(p) { G.portal = p; fx.ground(GR.portal, { ...p, r: 2.5, c: 0x4fe0b8, dur: Infinity }); fx.ground(GR.rune, { ...p, r: 3.3, c: 0x4fe0b8, dur: Infinity, a: .7 }); }
// ---------- задания ----------
function questDone(q) { const s = G.save, k = s.q[q.id] ||= { s: 1 }; if (k.s >= 2) return; k.s = 2; if (G.lvl.qroom?.q === q) G.lvl.qroom = null; later(q.t === 'boss' ? 3.6 : .6, () => { G.ui.toast(`Задание выполнено: ${q.n}`, '#f3d65b'); sfx('level', .6); }); G.ui.dirty = true; store(); }
export function claim(q, pickN) { // награда выдаётся один раз; вещь на выбор уже лежит в записи задания
  const s = G.save, k = s.q[q.id], w = q.rw; if (k?.s !== 2) return false; const it = w.pick ? k.it?.[pickN] : null; if (w.pick && !it) return false; if (it && it.st && s.bag.length >= BAG) { G.ui.toast('Сумка полна. Разберите лишнее', '#ff8a6a'); return false; }
  k.s = 3; delete k.it; if (it) { if (it.st) { it.nu = 1; s.bag.push(it); G.ui.badge('bag'); } else { const r = s.sup[it.sup] || 0; if (r >= 5) s.orbs.crown++; else s.sup[it.sup] = r + 1; G.ui.badge('skills'); } } s.sp += w.sp || 0; s.pts += w.pt || 0; s.ap += w.ap || 0; s.orbs.tear += w.tear || 0; for (const o in w.orb || {}) s.orbs[o] += w.orb[o]; sfx('level'); marks(); store(); return true;
}
export function choices(q) { // три варианта запоминаются, поэтому перебирать их перезаходом нельзя
  const s = G.save, k = s.q[q.id]; if (!q.rw.pick) return null; if (k.it) return k.it; const il = Math.max(1, Math.round(mlvl(q.z))) + 1, t = q.rw.pick;
  if (t === 'gem') { const l = shuffle(Object.keys(SUPPORTS)), un = l.filter(x => !s.sup[x]); k.it = [...un, ...l.filter(x => s.sup[x])].slice(0, 3).map(sup => ({ sup })); }
  else if (t === 'weapon') k.it = [0, 1, 2].map(() => genItem(il, s.cls, 2, 'weapon')); else if (t === 'unique') { const seen = new Set(); k.it = []; while (k.it.length < 3) { const it = genItem(il, s.cls, 3, pick(UNIQUES).slot); if (!seen.has(it.name)) { seen.add(it.name); k.it.push(it); } } }
  else k.it = shuffle(['weapon', 'helm', 'chest', 'gloves', 'boots', 'amulet', 'ring']).slice(0, 3).map(sl => genItem(il, s.cls, 2, sl)); store(); return k.it;
}
function questTouch(sp) {
  const s = G.save, q = sp.q, k = s.q[q.id] ||= { s: 1 }; sp.used = true; sp.g?.kill(1); fx.light(sp.x, 3, sp.z, 0xffd080, 140, 1); fx.ring(sp.x, sp.z, 5, 0xf0c050, .7, 2);
  if (q.t === 'purge') { k.c = (k.c || 0) + 1; const fl = G.lvl.breaks; sfx('boom', .8, sp.x, sp.z); fx.smoke(sp.x, .8, sp.z, 12, 0x2a2622, 2, 1.4, 4); G.ui.toast(`${q.n}: ${k.c} из ${q.c}`, '#f3d65b'); const tb = packFor(s.depth), n = 4 + (k.c > 1 ? 2 : 0); for (let i = 0; i < n; i++) fx.later(.5 + i * .12, () => { const a = i / n * 6.283, p = { x: sp.x + Math.cos(a) * 4.4, z: sp.z + Math.sin(a) * 4.4 }; G.lvl.resolve(p, .6); G.foes.push(new Foe(wpick(tb), p.x, p.z, i === 0 ? 1 : 0, { awake: true })); }); if (k.c >= q.c) questDone(q); }
  else if (q.t === 'rescue') { sfx('chest', 1, sp.x, sp.z); const n = NPC[q.npc], o = makeChar(n.m, { tint: n.tint, rim: 0x4a3a28 }), an = new Animator(o, false), P = G.P, a = Math.atan2(P.x - sp.x, P.z - sp.z), v = { id: q.npc, n: n.n, x: sp.x + Math.sin(a + .8) * 2.3, z: sp.z + Math.cos(a + .8) * 2.3, r: .5, obj: o, an, h: a, mark: '' }; G.lvl.resolve(v, .5); o.position.set(v.x, 0, v.z); gfx.scene.add(o); an.play('Cheer', { once: true, dur: 1.6, force: true }); G.npcs.push(v); G.ui.banner(n.n, q.npc === 'smith' ? 'Наконец-то. Ещё час, и я бы начал их ковать. Встретимся в лагере.' : 'Не шуми. Ладно, спасибо. Дойду сама, увидимся в лагере.', 4.2); fx.later(3.6, () => { fx.ground(GR.portal, { x: v.x, z: v.z, r: 1.5, c: 0x7fd8ff, dur: 1.4, fade: .6 }); sfx('portal', .7, v.x, v.z); }); fx.later(4.4, () => { gfx.scene.remove(o); const i = G.npcs.indexOf(v); if (i >= 0) G.npcs.splice(i, 1); }); questDone(q); }
  else { sfx('drop3'); G.ui.banner(q.it, 'Отнесите находку в лагерь', 3); questDone(q); } store();
}
export function addXp(n) { const s = G.save; s.xp += n; let up = 0; while (s.xp >= xpFor(s.lv)) { s.xp -= xpFor(s.lv); s.lv++; levelUp(s); up++; } if (up) { const P = G.P; P.stats(); P.hp = P.S.life; P.mp = P.S.mana; P.es = P.S.es; fx.ring(P.x, P.z, 7, C.gold, .8, 2.4); fx.burst(P.x, .4, P.z, 40, { c: C.gold, sp: 6, s: .22, l: 1.1, up: 3, g: -4, i: 2.4 }); fx.light(P.x, 3, P.z, C.gold, 170, 1); sfx('level'); const nw = SKILLS[s.cls].filter(k => k.lv > 1 && k.lv <= s.lv && k.lv > s.lv - up).pop(); const sk = SOCKET_LV.indexOf(s.lv); G.ui.banner(`Уровень ${s.lv}`, nw ? `Можно изучить: ${nw.name}` : sk > 0 ? 'Открыто новое гнездо поддержки' : 'Очки: умение, талант и 3 характеристики', 2.6); for (const f of G.foes) if (!f.dead && !f.boss && dist(f, P) < 6) { f.kv.x += (f.x - P.x) * 2; f.kv.z += (f.z - P.z) * 2; } G.ui.dirty = true; store(); } }
G.onBoss = (b, line) => { mood.boss = true; sfx('bell'); G.ui.banner(b.name, line, 3); };
G.onAmbush = (x, z) => { G.ui.toast('Засада!', '#ff8a6a'); for (let i = 0; i < 4; i++) summon(x + rnd(-2, 2), z + rnd(-2, 2), 'crawler'); };
G.onDeath = () => { G.mode = 'dead'; G.save.deaths++; { const s = G.save; s.fail = s.failD === s.depth ? (s.fail || 0) + 1 : 1; s.failD = s.depth; } const l = Math.round(G.save.xp * .1); G.save.xp -= l; G.slowT = 1.2; mood.boss = false; store(); setTimeout(() => G.ui.death(l), 1500); };
G.vib = ms => { if (G.set.vib) try { navigator.vibrate?.(ms); } catch { } };
export const BAG = 40;
export function autoSlot(it) { if (it.slot !== 'ring') return it.slot; const e = G.save.eq; if (!e.ring) return 'ring'; if (!e.ring2) return 'ring2'; const a = delta(it, 'ring'), b = delta(it, 'ring2'); return a.dps + a.ehp >= b.dps + b.ehp ? 'ring' : 'ring2'; }
export function delta(it, slot) { const s = G.save; if (!canWear(it, s.cls)) return { dps: -100, ehp: 0, no: true }; const a = derive(s), b = derive({ ...s, eq: { ...s.eq, [slot]: it } }); return { dps: (b.power / a.power - 1) * 100, ehp: (b.tough / a.tough - 1) * 100 }; }
export function equip(it, slot = autoSlot(it)) { const s = G.save; if (!canWear(it, s.cls)) return; const old = s.eq[slot]; const i = s.bag.indexOf(it); if (i >= 0) s.bag.splice(i, 1); s.eq[slot] = it; if (old) s.bag.push(old); G.P.stats(); if (slot === 'weapon') G.P.setWeapon(); sfx('equip'); G.ui.dirty = true; store(); return old; }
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
function altarNext(a) { a.wave++; if (a.wave > 3) { G.altar = null; a.sp.g.kill(1); G.ui.toast('Алтарь насытился', '#f3d65b'); fx.light(a.x, 3, a.z, C.gold, 160, 1); dropOne(a.x, a.z, 4, true); if (chance(.5)) dropSup(a.x, a.z); put(a.x, a.z, { kind: 'orb', orb: 'chaos', n: 1 }); sfx('level'); return; } G.ui.toast(`Волна ${a.wave} из 3`, '#ff6a55'); sfx('roar', .9, a.x, a.z); const n = 4 + a.wave * 2, tb = packFor(G.save.depth); a.left = n; for (let i = 0; i < n; i++) fx.later(.5 + i * .12, () => { const q = i / n * 6.283, p = { x: a.x + Math.cos(q) * 4.6, z: a.z + Math.sin(q) * 4.6 }; G.lvl.resolve(p, .6); const f = new Foe(wpick(tb), p.x, p.z, a.wave === 3 && i === 0 ? 2 : chance(.2) ? 1 : 0, { awake: true }); f.altar = a; G.foes.push(f); }); }
export function interact() { const a = G.act; if (!a) return; if (a.kind === 'portal') { sfx('portal'); G.save.seen.town && !G.zone.boss ? G.ui.paths(G.save.depth + 1) : G.ui.go('town'); } else if (a.kind === 'npc') { sfx('ui'); G.ui.talk(a.npc); } else if (a.kind === 'stash') { sfx('chest', .6); G.ui.stash(); } else if (a.kind === 'way') { sfx('ui'); G.ui.way(); } else if (a.kind === 'back') G.ui.go('back'); else if (a.kind === 'quest') questTouch(a.sp); else if (a.kind === 'altar') { a.sp.used = true; G.altar = { x: a.sp.x, z: a.sp.z, wave: 0, left: 0, sp: a.sp }; altarNext(G.altar); } else if (a.kind === 'shrine') { a.sp.used = true; a.sp.g.kill(1); const b = pick(SHR); G.P.buff(b[0], b[1], b[2], 40, b[3]); G.ui.toast(`${b[1]}. ${b[4]}`, '#7fe0c0'); fx.ring(a.sp.x, a.sp.z, 5, 0x6fd8c0, .7, 2); fx.light(a.sp.x, 3, a.sp.z, 0x6fd8c0, 130, .8); sfx('level', .7); } G.act = null; }
export function pathOptions() { const m = shuffle([...ZMODS]); const o = [{ mods: [], q: 0 }, { mods: [m[0]], q: m[0].q }, { mods: [m[1], m[2]], q: Math.round((m[1].q + m[2].q) * 1.25) }]; return o; }
export function descend(o, d) { const s = G.save; dropAway(); s.depth = d; s.best = Math.max(s.best, s.depth); s.mods = o.mods.map(m => m.id); s.zq = o.q; s.seen.start = 1; }

export function tick(dt, I) {
  const P = G.P, L = G.lvl; G.t += dt; G.save.time += dt; if (G.mode === 'play') { if (I.atk) P.use(0, I.atkAim); const c = I.cast; if (c) { c.t -= dt; if (P.use(c.i, c.aim) || c.t <= 0) I.cast = null; } }
  if (!P.dead) P.update(dt, G.mode === 'play' ? I : { x: 0, z: 0 }); else P.an.update(dt);
  L.updateFlow(P.x, P.z); if (G.mode === 'play') wakePacks(); for (const n of G.npcs) { const near = dist(n, P) < 6; n.obj.rotation.y += angDiff(n.obj.rotation.y, near ? Math.atan2(P.x - n.x, P.z - n.z) : n.h) * Math.min(1, dt * 5); n.an.update(dt); } for (let i = G.foes.length - 1; i >= 0; i--) { const f = G.foes[i]; if (!f.update(dt)) { f.release(); G.foes.splice(i, 1); } }
  updateShots(dt); updateZones(dt); updateLoot(dt); L.refresh(P.x, P.z); L.updateLights(dt, P.x, P.z); L.mist.position.x = P.x; L.mist.position.z = P.z; fx.update(dt);
  let a = null; if (G.mode === 'play') { if (G.portal && Math.hypot(P.x - G.portal.x, P.z - G.portal.z) < 3) a = { kind: 'portal', n: G.zone.boss || !G.save.seen.town ? 'Вернуться в лагерь' : 'Войти в проход' }; else for (const s of L.spots) if (!s.used && !G.altar && Math.hypot(P.x - s.x, P.z - s.z) < (s.rr || 3.4)) a = { kind: s.kind, sp: s, n: s.n || (s.q ? { purge: s.q.id === 'a3' ? 'Опрокинуть' : 'Погасить', rescue: 'Открыть клетку', find: 'Забрать' }[s.t] : s.kind === 'altar' ? 'Пролить кровь' : 'Прикоснуться') }; if (G.town) for (const n of G.npcs) if (dist(n, P) < 2.7) a = { kind: 'npc', npc: n.id, n: 'Поговорить: ' + n.n }; } G.act = a;
  let near = 0; for (const f of G.foes) if (!f.dead && dist(f, P) < 14) near += f.rar + 1; G.combat += ((near ? Math.min(1, .3 + near * .07) : 0) - G.combat) * Math.min(1, dt * .8); mood.heat = G.combat;
  const pt = MOTE[L.biome] || MOTE.grave; if (chance(dt * pt[4])) fx.p({ x: P.x + rnd(-11, 11), y: pt[1] < 0 ? rnd(3, 7) : rnd(.3, 4), z: P.z + rnd(-11, 11), vx: rnd(-.4, .4), vy: rnd(pt[1], pt[2]), vz: rnd(-.4, .4), c: pt[0], s: pt[3], l: rnd(2, 4), dr: .1, a: .8 });
}
// что летает в воздухе: цвет, скорость вверх от и до, размер, частота
const MOTE = { grave: [0x8fb0c8, -.1, .3, .08, 5], crypt: [0xd8b880, -.1, .3, .08, 3], abyss: [0xff6a20, .6, 1.6, .13, 4], marsh: [0xa8e060, -.05, .5, .11, 6], snow: [0xe4f0ff, -1.7, -.8, .11, 22], frost: [0xcfe6ff, -.7, -.2, .09, 7], void: [0xb070ff, .3, 1.2, .12, 5], town: [0xffb060, .1, .7, .08, 3] };
