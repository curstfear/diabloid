// Росчерк: рисунок пальцем задаёт путь умения, а знаки в рисунке добавляют ему свойства
import { G } from './state.js';
import { gfx } from './gfx.js';
import { fx, C, G as GR } from './fx.js';
import { sfx } from './audio.js';
import { rnd, angDiff, TAU, clamp } from './util.js';
import { hurtFoe, volley, breakIn, shot, zone, drawShot } from './combat.js';

// fly: летит от героя по линии. run: сам герой бежит по линии. spot: удары ложатся вдоль линии. walk: область ползёт по линии. wall: стена по форме линии
export const STROKE = { w2: 'fly', w5: 'fly', w7: 'run', w8: 'spot', r1: 'fly', r2: 'spot', r3: 'walk', r5: 'spot', r8: 'fly', m1: 'fly', m4: 'spot', m5: 'fly', m6: 'walk', m8: 'wall' };
export const SHOW = { fly: 'Умение летит от вас по этой линии', run: 'Вы пронесётесь по этой линии', spot: 'Удары лягут вдоль этой линии', walk: 'Область проползёт по этой линии', wall: 'Стена встанет по этой линии' };
export const ownStart = id => STROKE[id] === 'fly' || STROKE[id] === 'run' || id === 'w8'; // линия начинается у героя
export const SIGN = {
  split: { n: 'Излом', d: 'Острый угол. Из него вылетают два осколка' }, boom: { n: 'Узел', d: 'Линия пересекла себя. Там взрыв' },
  loop: { n: 'Круг', d: 'Конец линии вернулся к ней самой. Земля внутри горит' }, pull: { n: 'Спираль', d: 'Полтора витка в одну сторону. Стягивает врагов' },
};
export const INKS = {
  blood: { n: 'Кровавые', c: '#e0392c', d: '4% урона умения лечит вас' }, frost: { n: 'Ледяные', c: '#7ccaff', d: 'Умение намного чаще замораживает' }, ash: { n: 'Пепельные', c: '#ff8a3a', d: 'Линия 2,5 с тлеет и жжёт врагов' },
  bone: { n: 'Костяные', c: '#e8dcc0', d: 'Знаки бьют на 60% сильнее' }, abyss: { n: 'Чернила бездны', c: '#b07ae8', d: 'Знаки срабатывают ещё раз, вполсилы' },
};
export const SIGN_RANK = [1, 4, 9, 15], signMax = r => SIGN_RANK.filter(q => r >= q).length;
export const maxLen = (id, r) => (ownStart(id) ? 13 : 11) + Math.min(20, r) * .45;
export const DS = .4; // шаг точек готовой линии
const hyp = Math.hypot, LIM = id => ownStart(id) ? [-6.5, 6.5, -4, 13] : [-6, 6, -6, 6]; export const limits = LIM;

function even(p, ds) { const o = [p[0]]; let [x, z] = p[0], need = ds; for (let i = 1; i < p.length; i++) { let [X, Z] = p[i], d = hyp(X - x, Z - z); while (d >= need) { x += (X - x) / d * need; z += (Z - z) / d * need; o.push([x, z]); need = ds; d = hyp(X - x, Z - z); } need -= d; x = X; z = Z; } return o; }
const smooth = p => p.map((q, i) => i && i < p.length - 1 ? [(p[i - 1][0] + 2 * q[0] + p[i + 1][0]) / 4, (p[i - 1][1] + 2 * q[1] + p[i + 1][1]) / 4] : q);
const ang = (p, i, j) => Math.atan2(p[j][0] - p[i][0], p[j][1] - p[i][1]);
// сырые точки пальца -> ровная линия и знаки
export function read(raw, max = 99) {
  let p = smooth(even(raw, .2)); if (p.length > 1) p = even(p, DS); p = p.slice(0, Math.max(2, Math.floor(max / DS) + 1)); const n = p.length, S = []; if (n < 4) return { p, len: (n - 1) * DS, signs: S };
  // угол: резкий поворот, вокруг которого линия почти прямая
  let last = -9; for (let i = 2; i < n - 2; i++) { const t = Math.abs(angDiff(ang(p, i - 2, i), ang(p, i, i + 2))); if (t < 1.05) continue; let best = i, bt = t; for (let j = i + 1; j < Math.min(n - 2, i + 3); j++) { const q = Math.abs(angDiff(ang(p, j - 2, j), ang(p, j, j + 2))); if (q > bt) { bt = q; best = j; } } const a = Math.max(0, best - 5), b = Math.min(n - 1, best + 5), m1 = best - 1, m2 = best + 1; const bend = (u, v) => v - u < 3 ? 0 : Math.abs(angDiff(ang(p, u, u + 1), ang(p, v - 1, v))); if (bend(a, m1) < .85 && bend(m2, b) < .85 && best - last > 3) { S.push({ k: 'split', i: best }); last = best; } i = best + 2; }
  // пересечение: узел; если линия почти сразу кончилась, это замкнутый круг
  const area = (a, b) => { let s = 0, x = 0, z = 0; for (let i = a; i <= b; i++) { const q = p[i], w = p[i === b ? a : i + 1]; s += q[0] * w[1] - w[0] * q[1]; x += q[0]; z += q[1]; } return { r: Math.sqrt(Math.abs(s) / 2 / Math.PI), x: x / (b - a + 1), z: z / (b - a + 1) }; };
  let loop = null, lk = -9; const cr = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  for (let j = 3; j < n - 1; j++) for (let i = 0; i < j - 2; i++) { const a = p[i], b = p[i + 1], c = p[j], d = p[j + 1]; if (cr(a, b, c) * cr(a, b, d) >= 0 || cr(c, d, a) * cr(c, d, b) >= 0) continue; const g = area(i + 1, j); if (g.r < .45) continue; if ((n - 1 - j) * DS < 1.3) loop ||= { k: 'loop', i: n - 1, ...g }; else if (j - lk > 4) { S.push({ k: 'boom', i: j }); lk = j; } }
  if (!loop) { const e = p[n - 1]; let bi = -1, bd = 1.05; for (let i = 0; i < n - 9; i++) { const d = hyp(p[i][0] - e[0], p[i][1] - e[1]); if (d < bd) { bd = d; bi = i; } } if (bi >= 0) { const g = area(bi, n - 1); if (g.r > .75) loop = { k: 'loop', i: n - 1, ...g }; } } if (loop) S.push(loop);
  // спираль: полтора витка в одну сторону
  let sum = 0, lo = [0, 1], hi = [0, 1], top = 0, tr = null; for (let i = 1; i < n - 1; i++) { sum += angDiff(ang(p, i - 1, i), ang(p, i, i + 1)); if (sum < lo[0]) lo = [sum, i]; if (sum > hi[0]) hi = [sum, i]; const a = sum - lo[0], b = hi[0] - sum; if (a > top) { top = a; tr = [lo[1], i]; } if (b > top) { top = b; tr = [hi[1], i]; } } if (top > 8.6) { const w = p.slice(tr[0], tr[1] + 2); S.push({ k: 'pull', i: tr[1], x: w.reduce((s, q) => s + q[0], 0) / w.length, z: w.reduce((s, q) => s + q[1], 0) / w.length }); }
  S.sort((a, b) => a.i - b.i); for (const s of S) { s.x ??= p[s.i][0]; s.z ??= p[s.i][1]; } return { p, len: (n - 1) * DS, signs: S };
}
const cache = new WeakMap();
// готовый росчерк умения для боя, null если его нет
export function strokeOf(s, id, rank) { const q = s.str?.[id]; if (!q?.p || !STROKE[id] || rank < 1) return null; let c = cache.get(q); if (!c || c.r !== rank || c.ink !== q.ink) { const f = read(q.p, maxLen(id, rank)); if (f.p.length < 4) return null; c = { ...f, r: rank, ink: s.inks?.[q.ink] ? q.ink : null, act: f.signs.slice(0, signMax(rank)) }; cache.set(q, c); } return c; }
export const SIGN_COST = .12;
export function strokeMods(m, c) { m.str = c; m.cost *= 1 + SIGN_COST * c.act.length; if (c.ink === 'blood') m.leech += 4; if (c.ink === 'frost') m.freeze += .3; m.sign = c.ink === 'bone' ? 1.6 : 1; return m; }

// линия в мире: начало в (x, z), «вверх» на рисунке смотрит туда, куда бьёт герой
export function lay(c, x, z, dir) { const s = Math.sin(dir), k = Math.cos(dir); return c.p.map(([r, f]) => ({ x: x + s * f - k * r, z: z + k * f + s * r })); }
const spot = (q, x, z, dir) => { const s = Math.sin(dir), k = Math.cos(dir); return { x: x + s * q.z - k * q.x, z: z + k * q.z + s * q.x }; };
export function ink(W, c, a) { if (W.length > 1) fx.strip(W.map(p => ({ x: p.x, y: .12, z: p.z })), .5, c, a, 1.8); }

export function strokeCasts(CAST, { rad, AR, EL, extra, lob, burstEl, muzzle, burnAt }) {
  const el = a => a.m.el || a.sk.el, col = a => a.m.str.ink ? parseInt(INKS[a.m.str.ink].c.slice(1), 16) : EL(a), one = (P, a, sk) => ({ ...a, sk: { ...a.sk, ...sk }, m: { ...a.m, proj: -P.S.g('proj') } });
  const trace = (W, c, T = .55) => { let t = 0; fx.list.push({ upd: dt => { t += dt; ink(W, c, Math.max(0, 1 - t / T) * .9); return t >= T; } }); };
  // сам знак
  function sign(P, a, k, q, x, z, dir) {
    const c = EL(a), R = AR(P, a.m), K = k * (a.m.sign || 1), w = { ...a, m: { ...a.m, str: null } }; fx.light(x, 2, z, c, 60, .3);
    if (q.k === 'split') for (const s of [-.42, .42]) shot({ x, z, y: 1.2, dir: dir + s, sp: 19, r: .45, life: .5, own: true, a: w, k: K * .5, c, kind: 'bone', el: el(a), pierce: 3 });
    else if (q.k === 'boom') { const r = 2.5 * R; rad(P, w, x, z, r, K * .75, { knock: 5, stun: 2 }); burstEl(w, x, z, r); gfx.shake = Math.max(gfx.shake, .4); }
    else if (q.k === 'loop') { const e = el(a), r = clamp(q.r * 1.12, 1.3, 3.6) * Math.sqrt(R), at = q.w; zone({ x: at.x, z: at.z, r, t: 3.6 * a.m.dur, ty: e === 'cold' ? GR.frost : e === 'chaos' ? GR.aura : GR.fire, c, el: e, pct: .13 * K * Math.min(1.7, Math.max(.8, a.sk.pct)), tick: .4, own: true, a: w }); fx.ring(at.x, at.z, r * 1.2, c, .5, 2); fx.burst(at.x, .3, at.z, 14, { c, sp: r * 2.4, s: .4, l: .6, up: 2 }); sfx('fire', .6, at.x, at.z); }
    else { const at = q.w, r = 6 * R; let t = 0; fx.ground(GR.rune, { x: at.x, z: at.z, r: 2.2, c, dur: 1 }); sfx('summon', .5, at.x, at.z); fx.list.push({ upd: dt => { t += dt; for (const f of G.foes) if (!f.dead && !f.boss) { const dx = at.x - f.x, dz = at.z - f.z, d = hyp(dx, dz); if (d < r && d > 1) { const v = dt * 62 * K ** .3 / f.mass; f.kv.x += dx / d * v; f.kv.z += dz / d * v; } } if (gfx.tier || t % .1 < .05) for (let i = 0; i < 2; i++) { const g = rnd(TAU), d = r * rnd(.4, .8); fx.p({ x: at.x + Math.sin(g) * d, y: rnd(.2, 1.4), z: at.z + Math.cos(g) * d, vx: -Math.sin(g) * d * 2 + Math.cos(g) * 3, vz: -Math.cos(g) * d * 2 - Math.sin(g) * 3, c, s: .3, l: .45, dr: .2 }); } return t > .95; } }); rad(P, w, at.x, at.z, r * .6, K * .35, { lite: true, stun: 1 }); }
  }
  const fire = (P, a, k, q, x, z, dir) => { sign(P, a, k, q, x, z, dir); if (a.m.str.ink === 'abyss') fx.later(.7, () => { if (P.hp > 0 && G.P === P) sign(P, a, k * .5, q, x, z, dir); }); };
  const signsOf = (a, x, z, dir) => a.m.str.act.map(q => ({ ...q, w: spot(q, x, z, dir) }));
  const smoulder = (P, a, k, p) => zone({ x: p.x, z: p.z, r: .95, t: 2.5, ty: GR.fire, c: C.fire, el: 'fire', pct: .035 * k * Math.min(1.6, a.sk.pct), tick: .4, own: true, a: { ...a, m: { ...a.m, str: null } } });
  // бегунок по линии. on(x, z, dir, i) каждый шаг, end в конце или у стены
  function runner(P, a, k, W, Q, sp, on, end) { let d = 0, i = 0, qi = 0; const n = W.length - 1, ash = a.m.str.ink === 'ash'; const dirAt = j => Math.atan2(W[Math.min(n, j + 1)].x - W[Math.min(n - 1, j)].x, W[Math.min(n, j + 1)].z - W[Math.min(n - 1, j)].z);
    const pass = j => { if (ash && j % 4 === 2) smoulder(P, a, k, W[j]); while (qi < Q.length && Q[qi].i <= j) { const q = Q[qi++]; fire(P, a, k, q, W[j].x, W[j].z, dirAt(Math.max(0, j - 3))); } };
    fx.list.push({ upd: dt => { d += sp * dt; const to = Math.min(n, Math.floor(d / DS)); let cut = false; while (i < to) { i++; if (!G.lvl.floorAt(W[i].x, W[i].z)) { i--; cut = true; break; } on(W[i].x, W[i].z, dirAt(i), i, 0); pass(i); } const f = cut ? 0 : clamp(d / DS - i), A = W[i], B = W[Math.min(n, i + 1)], x = A.x + (B.x - A.x) * f, z = A.z + (B.z - A.z) * f; if (cut || i >= n) { end?.(W[i].x, W[i].z, dirAt(i), cut); return true; } on(x, z, dirAt(i), i, dt); } }); }
  const hits = (P, a, r, o = {}) => { const H = new Map(); return (x, z, dir, k) => { for (const f of G.foes) if (!f.dead && hyp(f.x - x, f.z - z) < r + f.r) { const l = H.get(f); if (l && G.t - l[0] < .4) continue; H.set(f, [G.t]); hurtFoe(f, { sk: a.sk, m: a.m, k: k * (l ? .6 : 1) * (o.vol ? volley(a, f) : 1), x: x - Math.sin(dir), z: z - Math.cos(dir), knock: 2, ...o }); } breakIn(x, z, r); }; };
  const FLY = {
    w2(P, a, k) { const R = AR(P, a.m), n = 1 + extra(P, a.m); sfx('slam'); gfx.shake = Math.max(gfx.shake, .5); return { n, sp: 26, spread: .42, r: 1.2 * R, o: { knock: 4, stun: 2 }, draw(x, z, dir, i, dt) { if (dt || i % 3) return; fx.crack(x + rnd(-.2, .2), z + rnd(-.2, .2), 1.5 * R, EL(a), 1.8); fx.burst(x, .2, z, 6, { c: EL(a), sp: 4, s: .4, l: .45, up: 2 }); fx.burst(x, .2, z, 3, { c: 0x5a4c40, ad: 0, i: 1, ty: 2, sp: 6, s: .24, g: -20, l: .7, up: 1.6 }); if (a.m.trail && i % 6 === 0) burnAt(P, a, x, z, 1.4 * R, 3, k); }, end(x, z) { rad(P, a, x, z, 2.3 * R, k * .8, { knock: 4, stun: 2 }); burstEl(a, x, z, 2.3 * R); } }; },
    w5(P, a, k) { const r = 1.25 * AR(P, a.m); let s = 0; sfx('swing'); return { n: 1 + extra(P, a.m), sp: 17, spread: .42, r, o: { knock: 1, lite: true }, draw(x, z, dir, i, dt) { if (!dt) return; s += dt * 24; fx.slash(x, 1.1, z, s, r, EL(a), { span: 2.6, dur: .1, tilt: .05 }); fx.dot(x, 1.1, z, 1.1, EL(a), .7); }, end(x, z) { const H = hits(P, a, r, { knock: 1, lite: true }); let t = 0; const d0 = hyp(P.x - x, P.z - z), T = Math.max(.15, d0 / 22), x0 = x, z0 = z; fx.list.push({ upd: dt => { t += dt; s += dt * 24; const q = Math.min(1, t / T); x = x0 + (P.x - x0) * q; z = z0 + (P.z - z0) * q; fx.slash(x, 1.1, z, s, r, EL(a), { span: 2.6, dur: .1, tilt: .05 }); fx.dot(x, 1.1, z, 1.1, EL(a), .7); H(x, z, 0, k); return q >= 1; } }); } }; },
    r1(P, a, k) { const n = (7 + extra(P, a.m) * 2) * (a.m.nova ? 2 : 1); sfx('shoot'); fx.light(P.x, 1.6, P.z, EL(a), 30, .15); return { n, sp: 25, spread: a.m.nova ? TAU / n : a.m.tight ? .06 : .15, r: .4, k: k * .85, draw: tail(a, 'arrow', 25) }; },
    m1(P, a, k) { sfx('fire'); const r = a.sk.r * AR(P, a.m); return { n: 1 + extra(P, a.m), sp: 14.5, spread: .26, r: .6, k: k * .6, draw: tail(a, 'fireball', 14.5), end(x, z) { rad(P, a, x, z, r, k, { knock: 6, stun: 1.5 }); burstEl(a, x, z, r); if (a.m.burnZone) burnAt(P, a, x, z, r * .9, 4, k); gfx.shake = Math.max(gfx.shake, .45); } }; },
    m5(P, a, k) { sfx('ice', .7); a.m = { ...a.m, crit: a.m.crit + .12 }; return { n: 1 + extra(P, a.m), sp: 22, spread: .2, r: .55 * AR(P, a.m), k, draw: tail(a, 'bone', 22) }; },
  };
  const tail = (a, kind, sp) => { const s = { y: 1.3, c: EL(a), kind, sp, t: 0, life: 9, tr: [] }; return (x, z, dir, i, dt) => { if (!dt) return; s.t += dt; s.x = x; s.z = z; s.dir = dir; drawShot(s, dt); }; };
  function fly(P, a, k) {
    a = { ...a }; const o = FLY[a.sk.id](P, a, k), H0 = o.r, mid = o.n >> 1; for (let i = 0; i < o.n; i++) { const dir = a.dir + (o.n > 1 && !(a.m.nova && a.sk.id === 'r1') ? (i - (o.n - 1) / 2) : i - mid) * o.spread, W = lay(a.m.str, P.x, P.z, dir), Q = i === mid ? signsOf(a, P.x, P.z, dir) : [], hit = hits(P, a, H0, { ...o.o, vol: true }); const draw = i === mid ? o.draw : FLY[a.sk.id] === FLY.w5 || FLY[a.sk.id] === FLY.w2 ? o.draw : tail(a, a.sk.id === 'r1' ? 'arrow' : a.sk.id === 'm1' ? 'fireball' : 'bone', o.sp); if (i === mid) trace(W, col(a)); const b = i === mid ? a : { ...a, m: { ...a.m, str: { ...a.m.str, ink: null } } }; runner(P, b, k, W, Q, o.sp, (x, z, d, j, dt) => { draw(x, z, d, j, dt); hit(x, z, d, o.k ?? k); }, o.end); }
  }
  function beam(P, a, k) { // пробивной выстрел: вся линия разом
    const n = 1 + extra(P, a.m), m = { ...a.m, crit: a.m.crit + .2 }, c = EL(a), mid = n >> 1; sfx('shoot'); sfx('boom', .6); gfx.shake = Math.max(gfx.shake, .6); P.kv.x -= Math.sin(a.dir) * 9; P.kv.z -= Math.cos(a.dir) * 9;
    for (let q = 0; q < n; q++) { const dir = a.dir + (q - (n - 1) / 2) * .16, W = lay(a.m.str, P.x, P.z, dir); let e = 1; while (e < W.length && G.lvl.floorAt(W[e].x, W[e].z)) e++; W.length = Math.max(2, e); const H = hits(P, { ...a, m }, .75, { knock: 9, stun: 3 }); W.forEach((p, i) => H(p.x, p.z, i ? Math.atan2(p.x - W[i - 1].x, p.z - W[i - 1].z) : dir, k * .9)); let t = 0; const V = W.map(p => ({ x: p.x, y: 1.2, z: p.z })); fx.list.push({ upd: dt => { t += dt; const f = 1 - t / .34; if (f <= 0) return true; fx.ribbon(V, .75 * f, c, f, 2.6, false); } }); const l = W[W.length - 1]; fx.hitSpark(l.x, 1.2, l.z, c, 0, 0, true); if (q === mid) { trace(W, col(a), .8); if (a.m.str.ink === 'ash') W.forEach((p, i) => i % 4 === 2 && smoulder(P, a, k, p)); signsOf(a, P.x, P.z, dir).filter(s => s.i < W.length).forEach((s, i) => fx.later(.05 + i * .09, () => fire(P, a, k, s, W[s.i].x, W[s.i].z, Math.atan2(W[s.i].x - W[Math.max(0, s.i - 3)].x, W[s.i].z - W[Math.max(0, s.i - 3)].z)))); } } }
  // знаки для умений, которые не летят: срабатывают по очереди вдоль линии за время T
  function late(P, a, k, W, x, z, T) { const n = W.length - 1; for (const s of signsOf(a, x, z, a.dir)) { const p = W[Math.min(n, s.i)], b = W[Math.max(0, Math.min(n, s.i) - 3)]; if (G.lvl.floorAt(p.x, p.z)) fx.later(.15 + T * s.i / n, () => { if (P.hp > 0 && G.P === P) fire(P, a, k, s, p.x, p.z, Math.atan2(p.x - b.x, p.z - b.z)); }); } if (a.m.str.ink === 'ash') W.forEach((p, i) => i % 4 === 2 && G.lvl.floorAt(p.x, p.z) && fx.later(T * i / n, () => smoulder(P, a, k, p))); }
  const along = (W, n) => Array.from({ length: n }, (_, i) => W[Math.round((W.length - 1) * (n < 2 ? .5 : i / (n - 1)))]).filter(p => G.lvl.floorAt(p.x, p.z));
  const SPOT = {
    w8(P, a, k, W) { const n = 3 + (a.m.pulses || 0) + extra(P, a.m), R = a.sk.r * AR(P, a.m) * .66; along(W, n).forEach((p, i) => fx.later(i * .2, () => { const { x, z } = p; rad(P, a, x, z, R, k * (.8 + i * .16), { knock: 5, stun: 3 }); fx.crack(x, z, R * 1.05, EL(a), 1.8); fx.ring(x, z, R * 1.2, EL(a), .4); fx.light(x, 2, z, EL(a), 80, .3); fx.smoke(x, .3, z, 5, 0x3a332c, 1.5, 1.1, 5); fx.burst(x, .2, z, 10, { c: EL(a), sp: 6, s: .4, l: .5, up: 2.4 }); gfx.shake = Math.max(gfx.shake, .6); sfx('slam', .8, x, z); if (a.m.burnZone) burnAt(P, a, x, z, R * .8, 4, k * .6); })); return n * .2; },
    r2(P, a, k, W) { const n = 3 + extra(P, a.m); sfx('swing', .6); along(W, n).forEach((p, i) => fx.later(i * .09, () => lob(P, { ...a, sk: { ...a.sk, r: a.sk.r * .72 } }, p.x, p.z, k * .5))); return .5 + n * .09; },
    r5(P, a, k, W) { along(W, 4 + extra(P, a.m)).forEach(p => OLD.r5(P, { ...one(P, a, { r: a.sk.r * .62 }), px: p.x, pz: p.z }, k * .7)); return .5; },
    m4(P, a, k, W) { const n = 3 + extra(P, a.m); along(W, n).forEach((p, i) => fx.later(i * .17, () => OLD.m4(P, { ...one(P, a, { r: a.sk.r * .7 }), px: p.x, pz: p.z }, k * .5))); return .8 + n * .17; },
  };
  const OLD = {}; for (const id in STROKE) OLD[id] = CAST[id].fire;
  const KIND = {
    fly: (P, a, k) => a.sk.id === 'r8' ? beam(P, a, k) : fly(P, a, k),
    spot(P, a, k) { const x = a.sk.aim === 'self' ? P.x : a.px, z = a.sk.aim === 'self' ? P.z : a.pz, W = lay(a.m.str, x, z, a.dir); trace(W, col(a), .9); const T = SPOT[a.sk.id](P, a, k, W); late(P, a, k, W, x, z, T); },
    walk(P, a, k) { const W = lay(a.m.str, a.px, a.pz, a.dir), n = W.length - 1, T = (a.sk.id === 'r3' ? 3 : 5) * a.m.dur; trace(W, col(a), T); OLD[a.sk.id](P, { ...a, m: { ...a.m, follow: 0 }, px: W[0].x, pz: W[0].z, walk: q => { const f = clamp(q) * n, i = Math.min(n - 1, f | 0), t = f - i; return { x: W[i].x + (W[i + 1].x - W[i].x) * t, z: W[i].z + (W[i + 1].z - W[i].z) * t }; } }, k * 1.15); late(P, a, k, W, a.px, a.pz, T); },
    wall(P, a, k) { const W = lay(a.m.str, a.px, a.pz, a.dir), T = 6 * a.m.dur, c = EL(a), e = el(a), K = k * (1 + .3 * extra(P, a.m)); sfx('fire'); trace(W, col(a), 1); W.forEach((p, i) => { if (i % 4) return; fx.later(i * .02, () => { const { x, z } = p; if (!G.lvl.floorAt(x, z)) return; zone({ x, z, r: 1.05, t: T, ty: e === 'cold' ? GR.frost : GR.fire, c, el: e, pct: a.sk.pct * K * .55, tick: .4, own: true, a }); fx.burst(x, .3, z, 7, { c, sp: 4, s: .6, l: .5, up: 2.5 }); if (e === 'fire') { let t = 0; fx.list.push({ upd: dt => { t += dt; if (Math.random() < dt * 9) fx.p({ x: x + rnd(-.7, .7), y: .3, z: z + rnd(-.7, .7), vy: rnd(2.4, 4), c, s: rnd(1, 1.6), s1: 1.2, l: rnd(.4, .7), ty: 5, ad: 0, i: 1.5, rs: 1 }); return t > T; } }); } }); }); fx.light(a.px, 2, a.pz, c, 80, .5); late(P, a, k, W, a.px, a.pz, .5); },
  };
  for (const id in STROKE) { const f = KIND[STROKE[id]]; if (f) CAST[id].fire = (P, a, k) => a.m.str ? f(P, a, k) : OLD[id](P, a, k); }
  // рывок: герой сам проходит линию
  const s7 = CAST.w7.start; CAST.w7.start = (P, a) => {
    if (!a.m.str) return s7(P, a); const W = lay(a.m.str, P.x, P.z, a.dir); let e = 1; while (e < W.length && G.lvl.canGo(W[e].x, W[e].z)) e++; W.length = e; if (e < 3) return s7(P, a); trace(W, col(a), .8);
    const Q = signsOf(a, P.x, P.z, a.dir).filter(q => q.i < e), n = e - 1, H = hits(P, a, 1.5 * AR(P, a.m), { knock: 12, stun: 4 }), l = W[n], T = clamp(n * DS / 24, .2, .8); let qi = 0, j0 = 0, bt = 0; sfx('swing'); fx.smoke(P.x, .2, P.z, 6, 0x3a342c, 1, .7, 3);
    P.leap = { x0: P.x, z0: P.z, x1: l.x, z1: l.z, t: 0, d: T, h: .12, pos: k => { const f = k * n, i = Math.min(n - 1, f | 0), t = f - i; return { x: W[i].x + (W[i + 1].x - W[i].x) * t, z: W[i].z + (W[i + 1].z - W[i].z) * t }; }, on: dt => { const j = Math.min(n, Math.round(P.leap.t / T * n)), d = Math.atan2(W[Math.min(n, j + 1)].x - W[Math.min(n - 1, j)].x, W[Math.min(n, j + 1)].z - W[Math.min(n - 1, j)].z); if (j < n) P.rot = d; fx.slash(P.x, 1, P.z, P.rot, 1.6, EL(a), { span: 2.4, dur: .12, tilt: 0 }); if ((bt -= dt) <= 0 && a.m.trail) { bt = .05; burnAt(P, a, P.x, P.z, 1.5, 3, 1); } for (; j0 <= j; j0++) { H(W[j0].x, W[j0].z, P.rot, 1); if (a.m.str.ink === 'ash' && j0 % 4 === 2) smoulder(P, a, 1, W[j0]); } while (qi < Q.length && Q[qi].i <= j) { const q = Q[qi++]; fire(P, a, 1, q, W[q.i].x, W[q.i].z, P.rot); } } };
  };
}
