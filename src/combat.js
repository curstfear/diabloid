// Урон, снаряды, горящие зоны, бочки, добыча
import { G, has, mlvl, old } from './state.js';
import { gfx } from './gfx.js';
import { fx, C, G as GR } from './fx.js';
import { sfx } from './audio.js';
import { rnd, irnd, pick, chance, clamp, dist, angDiff, TAU, wpick, fmt, shuffle } from './util.js';
import { genItem, SUPPORTS, RARITY, ORBS, salvage, SKILLS } from './data.js';
import { INKS } from './stroke.js';

const TC = { phys: '#efe3cb', fire: '#ff9a4a', cold: '#9adcff', light: '#c3caff', chaos: '#a6ff7a' };
const EK = { phys: 'physD', fire: 'fireD', cold: 'coldD', light: 'lightD', chaos: 'physD' };
const HS = { fire: 'hitfire', cold: 'hitcold', light: 'hitlight' };
const ec = e => C[e] || C.phys;

// залп: второй и следующие снаряды одного выстрела бьют ту же цель слабее, иначе веер в упор убивает боссов мгновенно
export function volley(a, f) { const m = a.vh ||= new Map(), l = m.get(f); if (l !== undefined && G.t - l < .3) return .35; m.set(f, G.t); return 1; }
export function hurtFoe(f, o) {
  if (f.dead || f.immune) return 0; const P = G.P, S = P.S, m = o.m; let el = o.el || m?.el || o.sk?.el || 'phys', d, crit = false;
  if (o.flat !== undefined) d = o.flat; else {
    const inc = 1 + (S.g('dmg') + S.g(EK[el])) / 100, pct = (o.pct ?? o.sk?.pct ?? 1) * (o.k ?? 1); d = rnd(S.wmin, S.wmax) * pct * (m?.more ?? 1) * inc; for (const [k, e] of [['addFire', 'fire'], ['addCold', 'cold'], ['addLight', 'light']]) if (S[k]) d += S[k] * Math.min(1.4, pct) * (1 + (S.g('dmg') + S.g(EK[e])) / 100);
    if (!o.dot && chance(S.critC + (m?.crit || 0))) { crit = true; d *= S.critX + (m?.critX || 0); } if (S.sp.has('rage')) d *= 1 + .6 * (1 - P.hp / S.life); }
  const rs = f.res[el] || 0; if (rs) d *= 1 - (rs > 0 ? Math.max(0, rs - (m?.pen || 0) - S.g('pen') / 100) : rs - (m?.pen || 0) * .5); if (f.curT > G.t) d *= 1 + f.curK; if (S.sp.has('hunter') && f.rar >= 2) d *= 1.35; if (S.sp.has('triad') && el !== 'phys') { if (f.triT > G.t && f.triE !== el) d *= 1.25; f.triT = G.t + 4; f.triE = el; }
  if (m?.curse) { f.curK = Math.max(f.curT > G.t ? f.curK : 0, m.curse); f.curT = G.t + (m.curseT || 4); }
  if (f.shock > 0) d *= 1.22; if (f.stun > 0 && f.boss) d *= 1.35; if (f.guard) d *= .55; const hpK = f.hp / f.max; if (m?.cull && hpK < .5) d *= 1 + m.cull; if (S.sp.has('cull') && !f.boss && hpK < .15) d = Math.max(d, f.hp + 1);
  d = Math.max(1, d); f.hp -= d; f.hitT = 2.5; f.obj.userData.u.uFlash.value = crit ? 1.3 : .75; if (f.rar >= 2) G.foe = f; if (f.sleep) f.wake?.();
  const lee = (S.g('leech') + (m?.leech || 0)) / 100; if (lee) P.hp = Math.min(S.life, P.hp + Math.min(d, f.max) * lee * .5);
  const ex = o.x ?? P.x, ez = o.z ?? P.z; let dx = f.x - ex, dz = f.z - ez; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
  if (!o.dot) {
    const y = 1.15 * f.sc; if (!o.lite || chance(.5)) fx.hitSpark(f.x - dx * .3, y, f.z - dz * .3, ec(el), dx, dz, crit); f.bleed(dx, dz, crit ? 7 : o.lite ? 2 : 4); fx.text(f.x, 2.2 * f.sc, f.z, fmt(d) + (crit ? '!' : ''), crit ? '#ffd84a' : TC[el], crit ? 25 : o.lite ? 15 : 18, { crit }); sfx(crit ? 'crit' : 'hit', o.lite ? .55 : 1, f.x, f.z); if (HS[el]) sfx(HS[el], o.lite ? .5 : .9, f.x, f.z);
    if (crit) { gfx.shake = Math.max(gfx.shake, .28); G.stop = Math.max(G.stop, .035); }
    if (m?.manaHit) P.mp = Math.min(S.mana, P.mp + m.manaHit); if (crit) { const q = (m?.trig || 0) + (S.sp.has('fate') ? .15 : 0); if (q) for (let i = 1; i < 5; i++) if (i !== m?.slot || S.sp.has('fate')) P.cds[i] -= q; }
    if (o.knock) { const k = o.knock / f.mass; f.kv.x += dx * k; f.kv.z += dz * k; }
    const reso = S.sp.has('resonance') && chance(.3) ? pick(['fire', 'cold', 'light']) : null, ail = (m?.ail || 1) * (1 + S.g('ail') / 100), str = d / f.max; const ap = e => { if (e === 'fire' && chance(.28 * ail)) { f.burn = 3; f.burnD = Math.max(f.burnD || 0, d * .22 * (1 + S.g('ail') / 100)); } if (e === 'cold') { f.chill = 2.2; if (chance(clamp((o.freeze || 0) + (m?.freeze || 0) + str * .8 + .04) * (m?.ail === 2 ? 1.6 : 1))) f.freeze(1.5); } if (e === 'light' && chance(.35 * ail)) f.shock = 3.5; }; ap(el); if (reso) ap(reso);
    if (el === 'light' && m?.chain && !o.ch && chance(m.chain)) { const t = nearFoe(f.x, f.z, 6, f); if (t) { fx.bolt({ x: f.x, y, z: f.z }, { x: t.x, y: t.sc, z: t.z }, C.light); hurtFoe(t, { ...o, k: (o.k ?? 1) * .6, ch: true, x: f.x, z: f.z }); } }
    if (crit && S.sp.has('storm') && !o.ch) { const t = nearFoe(f.x, f.z, 7, f); if (t) { fx.bolt({ x: t.x + rnd(-1, 1), y: 9, z: t.z }, { x: t.x, y: .2, z: t.z }, C.light, { w: .7 }); hurtFoe(t, { flat: d * .5, el: 'light', ch: true }); } }
    f.poiseHit((str * 2.2 + .05) * (o.stun ?? 1) * (m?.stunM || 1) * (1 + S.g('stun') / 100) * (el === 'phys' ? 1.25 : 1));
  } else { f.dotAcc = (f.dotAcc || 0) + d; if ((f.dotT = (f.dotT || 0) + 1) % 3 === 0) { fx.text(f.x, 2 * f.sc, f.z, fmt(f.dotAcc), TC[el], 14); f.dotAcc = 0; } }
  if (f.hp <= 0) { f.die(dx, dz, crit); if (m?.resetK && m.slot) P.cds[m.slot] = 0; if (m?.corpse) boomCorpse(f, m.corpse); if (S.sp.has('reaper') && chance(.35)) boomCorpse(f, .22); if (S.sp.has('frenzy')) { P.fren = Math.min(6, P.fren + 1); P.frenT = 4; P.stats(); } }
  return d;
}
function boomCorpse(f, k) { const x = f.x, z = f.z; fx.later(.12, () => { fx.explode(x, z, 2.8, 0x9be05a); sfx('boom', .6, x, z); for (const q of [...G.foes]) if (!q.dead && Math.hypot(q.x - x, q.z - z) < 2.8 + q.r) hurtFoe(q, { flat: f.max * k * (q.boss ? .3 : 1), el: 'chaos', x, z }); }); }
export function nearFoe(x, z, r, not) { let b = null, bd = r; for (const f of G.foes) if (!f.dead && f !== not) { const d = Math.hypot(f.x - x, f.z - z); if (d < bd) { bd = d; b = f; } } return b; }

// ---------- снаряды ----------
export function shot(o) { const s = { t: 0, r: .4, life: 2, pierce: 0, y: 1.2, hit: new Set(), tr: [], ...o }; s.vx = Math.sin(s.dir) * s.sp; s.vz = Math.cos(s.dir) * s.sp; if (G.shots.length > 90) G.shots.shift(); G.shots.push(s); return s; }
export function updateShots(dt) {
  const L = G.lvl, P = G.P; for (let i = G.shots.length - 1; i >= 0; i--) { const s = G.shots[i]; if (!s) continue; s.t += dt; let end = s.t > s.life;
    if (s.home) { let t = s.home === 1 || s.home.dead || s.hit.has(s.home) ? (s.own ? nearFoeNot(s.x, s.z, 6, s.hit) : null) : s.home; if (!s.own) t = P.hp > 0 ? P : null; if (t) { const d = angDiff(s.dir, Math.atan2(t.x - s.x, t.z - s.z)); if (Math.abs(d) < 1.8) { s.dir += clamp(d, -1, 1) * (s.hs ?? 9) * dt; s.vx = Math.sin(s.dir) * s.sp; s.vz = Math.cos(s.dir) * s.sp; } } }
    s.x += s.vx * dt; s.z += s.vz * dt; if (s.acc) { s.sp += s.acc * dt; s.vx = Math.sin(s.dir) * s.sp; s.vz = Math.cos(s.dir) * s.sp; }
    if (!L.floorAt(s.x, s.z)) { end = true; s.wall = true; } else { const h = L.hitSolid(s.x, s.z, s.kind === 'wave' ? -.6 : -.15); if (h) { if (s.own && breakIn(s.x, s.z, .5)) { if (s.pierce-- <= 0) end = true; } else if (h.r > .75) end = true; } }
    if (s.own) { for (const f of G.foes) if (!f.dead && !s.hit.has(f) && Math.hypot(f.x - s.x, f.z - s.z) < s.r + f.r) { s.hit.add(f); if (s.boom) { end = true; break; } hurtFoe(f, { sk: s.a.sk, m: s.a.m, k: s.k * volley(s.a, f), x: s.x - s.vx * .1, z: s.z - s.vz * .1, knock: s.kind === 'wave' ? 3 : 2, lite: s.kind === 'wave' }); if (s.pierce-- <= 0) { end = true; break; } } }
    else if (P.hp > 0 && P.inv <= 0 && !P.leap && Math.hypot(P.x - s.x, P.z - s.z) < s.r + P.r) { P.hurt(s.dmg, s.el, s.src); fx.hitSpark(s.x, s.y, s.z, s.c); end = true; }
    drawShot(s, dt); if (end) { const at = G.shots.indexOf(s); if (at >= 0) G.shots.splice(at, 1); if (s.boom) s.boom(s.x, s.z); else if (s.t < s.life) fx.burst(s.x - s.vx * dt, s.y, s.z - s.vz * dt, 6, { c: s.c, sp: 4, s: .22, l: .3 }); } }
}
const nearFoeNot = (x, z, r, set) => { let b = null, bd = r; for (const f of G.foes) if (!f.dead && !set.has(f)) { const d = Math.hypot(f.x - x, f.z - z); if (d < bd) { bd = d; b = f; } } return b; };
export function drawShot(s, dt) {
  const { x, y, z, c } = s, dx = Math.sin(s.dir), dz = Math.cos(s.dir);
  if (s.kind === 'arrow') { fx.ribbon([{ x: x - dx * Math.min(2.6, s.t * s.sp), y, z: z - dz * Math.min(2.6, s.t * s.sp) }, { x: x - dx, y, z: z - dz }, { x, y, z }], .2, c, .9, 2); fx.dot(x, y, z, .5, c, .9); }
  else if (s.kind === 'wave') { const P = []; for (let i = 0; i <= 10; i++) { const a = s.dir + (i / 10 - .5) * 2.2; P.push({ x: x - dx * .9 + Math.sin(a) * 1.1, y, z: z - dz * .9 + Math.cos(a) * 1.1 }); } fx.strip(P, .55, c, 1 - s.t / s.life * .7, 1.7); }
  else if (s.kind === 'fireball') { fx.dot(x, y, z, 1.7, c, .6); fx.dot(x, y, z, .7, 0xfff0c8, .9); fx.dot(x, y, z, 1.2, c, 1, 5.25, 1.6, G.t * 9); for (let i = 0; i < 2; i++) fx.p({ x: x + rnd(-.15, .15), y: y + rnd(-.15, .15), z: z + rnd(-.15, .15), vx: -dx * 2 + rnd(-1, 1), vy: rnd(0, 1.5), vz: -dz * 2 + rnd(-1, 1), c, s: rnd(.55, .9), s1: .9, l: .42, ty: 5, ad: 0, i: 1.4, rs: 3 }); }
  else if (s.kind === 'spark') { s.tr.push({ x: x + rnd(-.16, .16), y: y + rnd(-.16, .16), z: z + rnd(-.16, .16) }); if (s.tr.length > 9) s.tr.shift(); fx.ribbon(s.tr, .3, c, .9, 2.2); fx.dot(x, y, z, 1.05, c, .9); fx.dot(x, y, z, .5, 0xffffff, 1, 3, 1.6, s.t * 14); }
  else if (s.kind === 'orb') { fx.dot(x, y, z, 1.15 * (s.big || 1), c, .95); fx.dot(x, y, z, .5 * (s.big || 1), 0xffffff, .9); if (chance(.6)) fx.p({ x, y, z, vx: rnd(-.7, .7), vy: rnd(-.3, .7), vz: rnd(-.7, .7), c, s: .4 * (s.big || 1), l: .45 }); }
  else if (s.kind === 'bone') { fx.ribbon([{ x: x - dx * 1.8, y, z: z - dz * 1.8 }, { x: x - dx * .8, y, z: z - dz * .8 }, { x, y, z }], .3, c, .9, 1.5); fx.dot(x, y, z, .65, c, .9); }
}

// ---------- зоны на земле ----------
export function zone(o) { const z = { t: 1, tick: .4, tk: 0, ...o }; z.g = fx.ground(o.ty, { x: o.x, z: o.z, r: o.r * 1.1, c: o.c, dur: o.t, fade: .5, a: .95 }); if (G.hz.length > 36) G.hz.shift(); G.hz.push(z); return z; }
export function updateZones(dt) { for (let i = G.hz.length - 1; i >= 0; i--) { const z = G.hz[i]; if (!z) continue; z.t -= dt; z.tk -= dt; if (z.t <= 0) { G.hz.splice(i, 1); continue; } if (z.el === 'fire' && chance(dt * 7 * z.r)) { const a = rnd(TAU), d = Math.sqrt(rnd()) * z.r; fx.p({ x: z.x + Math.cos(a) * d, y: .15, z: z.z + Math.sin(a) * d, vy: rnd(1.4, 2.6), c: z.c, s: rnd(.7, 1.2), s1: 1, l: rnd(.5, .9), ty: 5, ad: 0, i: 1.3, rs: 1 }); } if (z.tk > 0) continue; z.tk = z.tick; if (z.own) { for (const f of G.foes) if (!f.dead && Math.hypot(f.x - z.x, f.z - z.z) < z.r + f.r * .5) hurtFoe(f, { el: z.el, pct: z.pct, m: z.a?.m, dot: true }); } else if (Math.hypot(G.P.x - z.x, G.P.z - z.z) < z.r + .1) G.P.hurt(z.dmg, z.el, null, { dot: true }); } }

// ---------- бочки, сундуки ----------
export function breakIn(x, z, r) { let n = 0; for (const b of G.lvl.breaks) if (b.on && Math.hypot(b.x - x, b.z - z) < r + b.r) { smash(b); n++; } return n; }
export function smash(b) {
  b.on = false; G.lvl.dirty = true; if (b.solid) { G.lvl.removeSolid(b.solid); } sfx(b.chest ? 'chest' : 'wood', 1, b.x, b.z); fx.burst(b.x, .8, b.z, b.chest ? 26 : 14, { c: b.chest ? 0x7a5a34 : 0x5c4630, ad: 0, i: 1.1, ty: 2, sp: 7, s: .34, g: -18, l: .9, rs: 9 }); fx.smoke(b.x, .5, b.z, 4, 0x3a332c, 1.2, .8, 2);
  if (b.chest) { fx.light(b.x, 2.5, b.z, 0xffc860, 120, .8); fx.burst(b.x, 1, b.z, 30, { c: C.gold, sp: 6, s: .16, l: 1, g: -8, up: 2, i: 2.4 }); fx.ring(b.x, b.z, 3, C.gold, .5); dropOne(b.x, b.z, b.gold ? 3.6 : 1.6, b.gold); if (b.gold && chance(.5)) dropSup(b.x, b.z); }
  else { if (chance(.012)) dropOne(b.x, b.z, 1); if (chance(.1)) G.P.gainFlask(.5); if (chance(.03)) G.onAmbush?.(b.x, b.z); }
}
// ---------- добыча ----------
export const ilvl = () => Math.max(1, Math.round(mlvl(G.save.depth)));
export function luck() { return 1 + (G.P.S.g('rarity') + (G.save.zq || 0)) / 100 + old(G.save.depth) * .02; }
export function dropOne(x, z, q = 1, sure) {
  const l = luck() * q; const roll = Math.random(); const pu = .006 * l, pr = .075 * l, pm = .36 * Math.min(1.6, l); const r = roll < pu ? 3 : roll < pu + pr ? 2 : roll < pu + pr + pm ? 1 : 0; const t = wpick({ item: 10, orb: 2.6 * Math.sqrt(q), sup: .5 * q });
  if (t === 'orb') put(x, z, { kind: 'orb', orb: wpick({ spark: 6, chaos: 3 + q, crown: .8 * q }), n: 1 }); else if (t === 'sup') dropSup(x, z); else put(x, z, { kind: 'item', it: genItem(ilvl(), null, sure && r === 0 ? 1 : r) });
}
export function dropSup(x, z) { const all = Object.keys(SUPPORTS), un = all.filter(s => !G.save.sup[s]), up = all.filter(s => (G.save.sup[s] || 0) < 5); const id = un.length && chance(.75) ? pick(un) : pick(up.length ? up : all); put(x, z, { kind: 'sup', sup: id }); }
export const inkName = k => k === 'abyss' ? INKS[k].n : INKS[k].n + ' чернила';
export function dropInk(x, z) { const s = G.save, n = Object.keys(INKS).filter(k => !s.inks[k] && !G.loot.some(l => l.ink === k)); if (n.length) put(x, z, { kind: 'ink', ink: pick(n) }); }
export function put(x, z, o) { const a = rnd(TAU), d = rnd(.7, 2.1), p = { x: x + Math.cos(a) * d, z: z + Math.sin(a) * d }; G.lvl.resolve(p, .4); for (let i = 0; i < 24 && !G.lvl.canGo(p.x, p.z); i++) { const q = rnd(TAU), e = .5 + i * .15; p.x = x + Math.cos(q) * e; p.z = z + Math.sin(q) * e; } if (!G.lvl.canGo(p.x, p.z)) { p.x = G.P.x; p.z = G.P.z; } const r = o.kind === 'item' ? o.it.r : o.kind === 'sup' ? 4 : 5; const c = o.ink ? INKS[o.ink].c : r < 4 ? RARITY[r].c : r === 4 ? '#7fe0c0' : ORBS[o.orb].c; G.loot.push({ ...o, x0: x, z0: z, x: p.x, z: p.z, t: 0, r, c, label: o.kind === 'item' ? o.it.name : o.kind === 'sup' ? SUPPORTS[o.sup].n : o.ink ? inkName(o.ink) : ORBS[o.orb].s, hex: parseInt(c.slice(1), 16) }); if (r >= 2) sfx('drop' + (r === 3 ? 3 : r === 2 ? 2 : 1)); if (r === 3) { fx.light(p.x, 3, p.z, 0xff7a2a, 140, 1); gfx.shake = Math.max(gfx.shake, .3); } }
export function updateLoot(dt) {
  const P = G.P; for (let i = G.loot.length - 1; i >= 0; i--) { const l = G.loot[i]; l.t += dt; const k = Math.min(1, l.t / .45), x = l.x0 + (l.x - l.x0) * k, z = l.z0 + (l.z - l.z0) * k, y = .25 + Math.sin(k * Math.PI) * 1.7 + (k >= 1 ? Math.sin(G.t * 3 + i) * .06 : 0); l.cx = x; l.cy = y; l.cz = z; const big = l.r >= 2; fx.dot(x, y, z, big ? .9 : .55, l.hex, .9); if (l.r >= 1) fx.dot(x, y, z, big ? .8 : .45, 0xffffff, .7, 3, 1.2, G.t); if (big && k >= 1) { const h = l.r === 3 ? 9 : l.r === 5 ? 2 : 4.5; fx.ribbon([{ x, y: 0, z }, { x, y: h * .5, z }, { x, y: h, z }].reverse(), l.r === 3 ? .5 : .28, l.hex, .75, 1.4); if (chance(dt * 6)) fx.p({ x: x + rnd(-.3, .3), y: .2, z: z + rnd(-.3, .3), vy: rnd(1, 2.4), c: l.hex, s: .14, l: 1 }); }
    if (l.t > .5 && P.hp > 0) { const d = Math.hypot(P.x - l.x, P.z - l.z); if (d < 1.7 && !(l.full && G.t - l.full < 2)) { if (G.take(l)) { G.loot.splice(i, 1); fx.burst(x, y, z, 7, { c: l.hex, sp: 3, s: .16, l: .4 }); } else l.full = G.t; } } }
}
