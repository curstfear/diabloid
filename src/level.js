// Генерация уровней, декор, столкновения, поиск пути
import * as THREE from 'three';
import { A, propMat } from './assets.js';
import { fx } from './fx.js';
import { gfx, amb, groundMaterial, T } from './gfx.js';
import { rnd, irnd, pick, chance, shuffle, wpick, TAU, clamp } from './util.js';

export const CELL = 4, N = 46, SUB = 2, M = N * 2;
export const BIOMES = {
  grave: { ground: 'grave', out: true, gore: .5, sun: 0x9fc0ea, sunI: 1.5, hemi: [0x7f9cc0, 0x1c1a16, .62], hero: [0xffc48a, 30], fog: 0x0b1218, fogD: .014, torch: 0xffa040, wall: [1, 1, 1], ember: [0, 0, 0], sh: [.8, .98, 1.16], li: [1.06, 1.01, .93], mist: [.36, .48, .58, .15], expo: 1.3 },
  crypt: { ground: 'crypt', sun: 0x8fb5a8, shaft: 0x8a9aa0, sunI: .55, hemi: [0x6d8a8c, 0x171310, .5], hero: [0xffbe80, 38], fog: 0x040707, fogD: .012, torch: 0xff8a30, wall: [.95, 1, .97], ember: [0, 0, 0], sh: [.82, 1.02, 1.04], li: [1.08, 1, .9], mist: [.3, .42, .38, .1], expo: 1.35 },
  abyss: { ground: 'abyss', sun: 0xc4b4c4, shaft: 0xa04a2c, sunI: .75, hemi: [0x5c6076, 0x451408, .5], hero: [0xffd0a8, 34], fog: 0x120504, fogD: .013, torch: 0xff5a1c, wall: [.74, .68, .68], ember: [.06, .01, .003], sh: [1.06, .9, .95], li: [1.08, .98, .88], mist: [.5, .16, .08, .13], expo: 1.25 },
  marsh: { ground: 'grave', out: true, mus: 'grave', gt: [.62, .82, .48], gore: .6, sun: 0xa8d890, sunI: 1.25, hemi: [0x86a878, 0x1a2010, .62], hero: [0xffc890, 32], fog: 0x0b1408, fogD: .021, torch: 0xb8ff5a, wall: [.86, 1, .78], ember: [0, 0, 0], sh: [.84, 1.08, .8], li: [1.04, 1.04, .84], mist: [.34, .52, .2, .27], expo: 1.3 },
  snow: { ground: 'grave', out: true, mus: 'grave', gt: [1.5, 1.75, 2.1], gore: .5, sun: 0xc8dcff, sunI: 1.5, hemi: [0xa8c0e0, 0x2c3440, .62], hero: [0xffd0a0, 28], fog: 0x18222e, fogD: .02, torch: 0xffa850, wall: [.95, 1.05, 1.2], ember: [0, 0, 0], sh: [.84, .98, 1.2], li: [1.02, 1.02, 1.02], mist: [.62, .72, .86, .22], expo: 1.2 },
  frost: { ground: 'crypt', mus: 'crypt', gt: [.92, 1.12, 1.45], sun: 0xa8d0ff, shaft: 0x9ac4e8, sunI: .85, hemi: [0x86a8cc, 0x182434, .6], hero: [0xffcfa0, 34], fog: 0x060d16, fogD: .014, torch: 0x6cc4ff, wall: [.82, 1, 1.26], ember: [0, .004, .012], sh: [.78, .98, 1.22], li: [1, 1.02, 1.04], mist: [.5, .68, .9, .17], expo: 1.35 },
  void: { ground: 'abyss', mus: 'abyss', gt: [.82, .66, 1.02], lava: [1.5, .3, 3.2], sun: 0xb49ae0, shaft: 0x7a4ab0, sunI: .8, hemi: [0x6c5c90, 0x220a38, .55], hero: [0xffd0b8, 34], fog: 0x0a0414, fogD: .015, torch: 0xb468ff, wall: [.76, .66, .92], ember: [.022, .004, .05], sh: [.98, .84, 1.16], li: [1.04, .96, 1.02], mist: [.38, .16, .56, .16], expo: 1.32 },
  town: { ground: 'grave', out: true, mus: 'title', gt: [1.12, 1, .82], gore: .15, sun: 0xb0b8d8, sunI: 1.35, hemi: [0x98a0b8, 0x2a2016, .7], hero: [0xffc890, 30], fog: 0x0e1016, fogD: .013, torch: 0xffa040, wall: [1, .97, .92], ember: [0, 0, 0], sh: [.9, .96, 1.1], li: [1.1, 1, .88], mist: [.42, .42, .46, .1], expo: 1.35 },
};
const AOS = N * 6;
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3();

export class Level {
  constructor(biome, opt = {}) {
    this.b = BIOMES[biome]; this.biome = biome; this.opt = opt; this.g = new Uint8Array(N * N); this.seen = new Uint8Array(N * N); this.rooms = []; this.solids = new Map(); this.lights = []; this.flames = []; this.breaks = []; this.spots = []; this.inst = {}; this.group = new THREE.Group(); this.occ = []; this.stains = [];
    this.tor = shuffle(['t_chair', 't_guillotine', 't_rack', 't_gallows', 't_spikechair', 't_maiden', 't_cross', 't_cage', 't_stocks', 't_gibbet', 't_crane']).slice(0, 4); this.dead = shuffle(['c_corpse_A', 'c_corpse_B', 'c_corpse_D', 'c_corpse_K']).slice(0, 2).concat('c_corpse_C'); this.pole = shuffle(['c_spikehead', 'c_spikeheads', 'c_spikeskulls', 'c_spikeskull']).slice(0, 2);
    this.flow = new Uint16Array(M * M); this.subBlock = new Uint8Array(M * M); this.queue = new Int32Array(M * M);
    if (opt.title) this.genTitle(); else if (opt.town) this.genTown(); else if (opt.boss) this.genBoss(); else this.gen();
    this.start = this.rooms[0]; this.exit = this.rooms[this.exitI];
    this.buildGround(); this.b.out ? this.decorOut() : this.decorIn(); for (const r of this.rooms) this.furnish(r);
    this.buildSubs(); this.applyMood(); this.buildStains(); this.buildAO(); this.buildShafts(); this.buildFlames(); this.buildMist(); gfx.scene.add(this.group);
  }
  wx(i) { return (i - N / 2) * CELL + CELL / 2; } ci(x) { return Math.floor(x / CELL + N / 2); }
  at(i, j) { return i >= 0 && j >= 0 && i < N && j < N ? this.g[j * N + i] : 0; }
  floorAt(x, z) { return this.at(this.ci(x), this.ci(z)); }
  carve(x, z, w, h) { for (let j = z; j < z + h; j++) for (let i = x; i < x + w; i++) if (i > 2 && j > 2 && i < N - 3 && j < N - 3) this.g[j * N + i] = 1; }
  carveRoom(r) { if (!this.b.out) { this.carve(r.x, r.z, r.w, r.h); if (!r.big && r.w > 4 && chance(.4)) { this.g[r.z * N + r.x] = 0; this.g[(r.z + r.h - 1) * N + r.x + r.w - 1] = 0; } return; }
    const cx = r.x + r.w / 2 - .5, cz = r.z + r.h / 2 - .5; for (let j = r.z - 1; j <= r.z + r.h; j++) for (let i = r.x - 1; i <= r.x + r.w; i++) { const d = Math.hypot((i - cx) / (r.w / 2), (j - cz) / (r.h / 2)); if (d < 1.02 + (r.big ? 0 : rnd(-.12, .2))) this.carve(i, j, 1, 1); } }
  corridor(a, b) { const w = 2; let x = a.cx, z = a.cz; const hx = chance(.5); const goX = () => { const x0 = Math.min(x, b.cx), x1 = Math.max(x, b.cx); this.carve(x0, z, x1 - x0 + w, w); x = b.cx; }; const goZ = () => { const z0 = Math.min(z, b.cz), z1 = Math.max(z, b.cz); this.carve(x, z0, w, z1 - z0 + w); z = b.cz; }; hx ? (goX(), goZ()) : (goZ(), goX()); }
  tryRoom(from, w, h) {
    for (let t = 0; t < 40; t++) { const a = rnd(TAU), d = rnd(1.5, 3.2); const cx = Math.round(from.cx + Math.cos(a) * ((from.w + w) / 2 + d)), cz = Math.round(from.cz + Math.sin(a) * ((from.h + h) / 2 + d)); const r = { x: cx - (w >> 1), z: cz - (h >> 1), w, h, cx, cz };
      if (r.x < 4 || r.z < 4 || r.x + w > N - 5 || r.z + h > N - 5) continue;
      if (this.rooms.some(o => r.x < o.x + o.w + 1 && r.x + w + 1 > o.x && r.z < o.z + o.h + 1 && r.z + h + 1 > o.z)) continue; return r; } return null; }
  push(r, kind) { r.kind = kind; r.wx = this.wx(r.cx); r.wz = this.wx(r.cz); this.rooms.push(r); this.carveRoom(r); return r; }
  gen() {
    const c = N >> 1; let last = this.push({ x: c - 2, z: c - 2, w: 4, h: 4, cx: c, cz: c }, 'start'); const main = this.opt.size || 7;
    for (let i = 0; i < main; i++) { const end = i === main - 1; let r; for (let k = 0; k < 6 && !r; k++) r = this.tryRoom(last, end ? 6 : irnd(4, 7), end ? 6 : irnd(4, 7)); if (!r) { const o = pick(this.rooms); r = this.tryRoom(o, 5, 5); if (!r) continue; last = o; } this.corridor(last, r); r.from = last; last = this.push(r, end ? 'exit' : 'fight'); }
    if (last.kind === 'fight') last.kind = 'exit'; this.exitI = this.rooms.indexOf(last);
    const kinds = shuffle(['altar', 'shrine', 'treasure', 'shrine']); const base = this.rooms.filter(r => r.kind === 'fight');
    for (let i = 0; i < 4; i++) { const o = pick(base); if (!o) break; const r = this.tryRoom(o, irnd(3, 4) + (kinds[i] === 'altar' ? 1 : 0), irnd(3, 4) + (kinds[i] === 'altar' ? 1 : 0)); if (r) { this.corridor(o, r); this.push(r, kinds[i]); } }
  }
  genBoss() { const c = N >> 1; const a = this.push({ x: c - 2, z: c + 6, w: 4, h: 4, cx: c, cz: c + 8 }, 'start'); const b = this.push({ x: c - 4, z: c - 5, w: 9, h: 9, cx: c, cz: c - 1, big: true }, 'boss'); this.corridor(a, b); this.exitI = 1; }
  genTown() { const c = N >> 1; this.push({ x: c - 4, z: c - 4, w: 9, h: 9, cx: c, cz: c, big: true }, 'town'); this.exitI = 0; }
  genTitle() { const c = N >> 1; this.push({ x: c - 3, z: c - 3, w: 6, h: 6, cx: c, cz: c }, 'title'); this.exitI = 0; }

  // ---------- размещение ----------
  put(type, x, z, rot = 0, sc = 1, y = 0, solid = 0) {
    if (!A.props[type]) { console.warn('нет модели', type); return; } _e.set(0, rot, 0); _q.setFromEuler(_e); const s = Array.isArray(sc) ? _s.set(...sc) : _s.set(sc, sc, sc);
    const it = { m: new THREE.Matrix4().compose(_p.set(x, y, z), _q, s), x, z, on: true, type, rot }; (this.inst[type] ||= { list: [], mesh: null }).list.push(it); if (solid) it.solid = this.addSolid(x, z, solid); return it; }
  key(x, z) { return this.ci(x) * 1000 + this.ci(z); }
  addSolid(x, z, r) { const s = { x, z, r }; const q = r + 1.4; for (let i = this.ci(x - q); i <= this.ci(x + q); i++) for (let j = this.ci(z - q); j <= this.ci(z + q); j++) { const k = i * 1000 + j; let a = this.solids.get(k); if (!a) this.solids.set(k, a = []); if (!a.includes(s)) a.push(s); } return s; }
  removeSolid(s) { s.r = -99; }
  light(x, y, z, color, int = 1, size = 1) { this.lights.push({ x, y, z, color: new THREE.Color(color), int, ph: rnd(9) }); }
  flame(x, y, z, size = 1, color = this.b.torch) { this.flames.push({ x, y, z, size, color: new THREE.Color(color) }); }

  buildGround() {
    const P = [], U = [], I = []; const pad = this.b.out ? 5 : 1, gs = { crypt: 7, grave: 8, abyss: 9 }[this.b.ground]; let n = 0;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { let near = false; for (let b = -pad; b <= pad && !near; b++) for (let a = -pad; a <= pad; a++) if (this.at(i + a, j + b)) { near = true; break; } if (!near) continue;
      const x = this.wx(i) - 2, z = this.wx(j) - 2; for (const [a, b] of [[0, 0], [4, 0], [0, 4], [4, 4]]) { P.push(x + a, 0, z + b); U.push((x + a) / gs, -(z + b) / gs); } I.push(n, n + 2, n + 1, n + 1, n + 2, n + 3); n += 4; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    this.ground = new THREE.Mesh(g, groundMaterial(this.b.ground, this.aoTex = new THREE.DataTexture(new Uint8Array(AOS * AOS).fill(255), AOS, AOS, THREE.RedFormat), N * CELL, this.b)); this.ground.receiveShadow = true; this.group.add(this.ground);
  }
  edges(fn) { for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) if (this.at(i, j)) { const x = this.wx(i), z = this.wx(j); if (!this.at(i, j - 1)) fn(x, z - 2, 0, 0, 1, true, i, j); if (!this.at(i - 1, j)) fn(x - 2, z, Math.PI / 2, 1, 0, true, i, j); if (!this.at(i, j + 1)) fn(x, z + 2, Math.PI, 0, -1, false, i, j); if (!this.at(i + 1, j)) fn(x + 2, z, -Math.PI / 2, -1, 0, false, i, j); } }
  decorIn() {
    let k = 0; const ab = this.b.ground === 'abyss', corners = new Map();
    this.edges((x, z, r, nx, nz, back) => {
      const type = back ? wpick({ wall: 10, wall_cracked: 1.5, wall_arched: 2, wall_broken: ab ? 2 : 0 }) : 'wall_low';
      this.put(type, x, z, r, 1); k++;
      for (const s of [-2, 2]) { const px = x + (nz ? s : 0), pz = z + (nx ? s : 0), key = px + ',' + pz; const c = corners.get(key) || { x: px, z: pz, a: 0, b: 0, back: 0 }; if (nx) c.a++; else c.b++; if (back) c.back++; corners.set(key, c); }
      if (!back) return;
      if (k % 3 === 0) { this.put('torch_mounted', x + nx * .46, z + nz * .46, r, 1.25, 2.2); const lx = x + nx * 1, lz = z + nz * 1; this.flame(lx, 3.12, lz, 1); this.light(lx + nx * .7, 3.1, lz + nz * .7, this.b.torch); }
      else if (type === 'wall' && chance(.16)) this.put(pick(['banner_red', 'banner_patternA_red', 'banner_thin_red']), x + nx * .5, z + nz * .5, r, 1, 0);
      else if (type === 'wall' && chance(.3)) { this.put('chains', x + nx * .5, z + nz * .5, r, 1, 0); if (chance(.7)) { this.put(pick(['c_hang', 'c_hang2']), x + nx * .95, z + nz * .95, r + rnd(-.5, .5), .92, 3.5); this.stain(x + nx * 1.2, z + nz * 1.2, 1.5); this.put('c_guts', x + nx * 1.3, z + nz * 1.3, rnd(TAU), 1); return; } }
      const sx = nz ? rnd(-1.3, 1.3) : nx * 1.35, sz = nx ? rnd(-1.3, 1.3) : nz * 1.35;
      if (chance(.2)) this.breakable(pick(['barrel_large', 'barrel_small', 'box_large', 'box_small', 'crates_stacked']), x + sx, z + sz);
      else if (chance(.1)) this.put(pick(['h_coffin', 'h_coffin_open', 'column', ...this.pole]), x + sx, z + sz, rnd(TAU), 1, 0, .8);
      else if (chance(.1)) { const t = pick(this.tor); if (!/gallows|crane|rack/.test(t)) this.torture(t, x + nx * 1.6 + (nz ? sx : 0), z + nz * 1.6 + (nx ? sz : 0), r); }
      else if (chance(.09)) { this.put(pick(['c_pile', 'c_skulls', 'c_skulls']), x + sx, z + sz, rnd(TAU), rnd(.8, 1.1), 0, .6); this.stain(x + sx, z + sz, 1.6); }
      else if (chance(.18)) { this.put('candle_triple', x + sx, z + sz, rnd(TAU), 1); this.flame(x + sx, 1.42, z + sz, .32); if (chance(.5)) this.light(x + sx, 1.6, z + sz, 0xffb060, .45); }
    });
    for (const c of corners.values()) if (c.a && c.b) this.put(c.back ? 'pillar' : 'pillar_low', c.x, c.z, 0, [1.02, c.back ? 1.03 : 1, 1.02]);
  }
  decorOut() {
    this.edges((x, z, r) => this.put(chance(.16) ? 'h_fence_broken' : 'h_fence', x, z, r, 1)); // ограда стоит на каждой границе: где её нет, там можно пройти
    for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { if (this.at(i, j)) continue; let d = 9, front = false; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) if (this.at(i + a, j + b)) { const q = Math.max(Math.abs(a), Math.abs(b)); if (q < d) d = q; if (a < 0 && b <= 0 || b < 0 && a <= 0) front = true; } if (d > 3) continue;
      const x = this.wx(i), z = this.wx(j), ox = rnd(-1, 1), oz = rnd(-1, 1);
      if (d === 1) { if (chance(.5)) this.grave(x + ox, z + oz, rnd(-.3, .3) + (chance(.5) ? 0 : Math.PI / 2)); else if (chance(front ? .25 : .6)) this.put(pick(['h_tree_dead_large', 'h_tree_dead_medium', 'h_tree_dead_small']), x + ox, z + oz, rnd(TAU), rnd(1, 1.6)); }
      else if (chance(front ? .4 : .7)) this.put(pick(['h_tree_dead_large', 'h_tree_pine_orange_large', 'h_tree_pine_orange_medium', 'h_tree_pine_orange_large']), x + ox, z + oz, rnd(TAU), rnd(.9, 1.5)); }
  }
  stain(x, z, s, a = .8) { this.stains.push([x, z, s, a]); }
  torture(t, x, z, rot = 0) { // пыточный снаряд с жертвой
    const R = { t_gallows: 1.2, t_crane: 1, t_rack: 1.1, t_guillotine: 1, t_cage: 1.15 }[t] || .8; this.put(t, x, z, rot, 1, 0, R); this.stain(x, z, rnd(1.7, 2.4)); const c = Math.cos(rot), n = Math.sin(rot), at = (u, v) => [x + u * c + v * n, z - u * n + v * c];
    if (t === 't_gallows') { this.put(pick(['c_hang', 'c_hang2']), ...at(rnd(-.9, .9), 0), rot + rnd(-1, 1), .85, 3.4); this.put('c_guts', ...at(rnd(-1, 1), .5), rnd(TAU)); }
    else if (t === 't_cage') this.put(pick(this.dead), ...at(0, 0), rnd(TAU), .62, .12); else if (t === 't_guillotine') { this.put('c_head', ...at(.2, 1.5), rnd(TAU), 1); this.put('c_corpse_B', ...at(0, -2), rot + Math.PI / 2, .9); }
    else if (chance(.7)) { this.put(pick(['c_arm', 'c_leg', 'c_hand', 'c_guts']), ...at(rnd(-1, 1), rnd(.8, 1.4)), rnd(TAU), 1); this.put(pick(['c_heart', 'c_guts', 'c_head']), ...at(rnd(-1, 1), rnd(.8, 1.4)), rnd(TAU), 1); }
  }
  buildAO() { // мягкая тень на полу у стен и под предметами
    const t = this.aoTex, D = t.image.data, k = CELL / 6, L = N * CELL / 2; for (let j = 0; j < AOS; j++) for (let i = 0; i < AOS; i++) { const x = (i + .5) * k - L, z = (j + .5) * k - L, ci = this.ci(x), cj = this.ci(z); if (this.b.out) continue; let v = 1; if (!this.at(ci, cj)) v = .12; else for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (!a && !b || this.at(ci + a, cj + b)) continue; const cx = this.wx(ci + a), cz = this.wx(cj + b), d = Math.hypot(Math.max(0, Math.abs(x - cx) - 2), Math.max(0, Math.abs(z - cz) - 2)); v = Math.min(v, 1 - .8 * Math.exp(-Math.max(0, d - .35) / .75)); } D[j * AOS + i] = v * 255; }
    const seen = new Set(); for (const a of this.solids.values()) for (const s of a) { if (seen.has(s) || s.r < 0) continue; seen.add(s); const R = s.r + 1.3; for (let j = Math.floor((s.z - R + L) / k); j <= (s.z + R + L) / k; j++) for (let i = Math.floor((s.x - R + L) / k); i <= (s.x + R + L) / k; i++) { if (i < 0 || j < 0 || i >= AOS || j >= AOS) continue; const d = Math.hypot((i + .5) * k - L - s.x, (j + .5) * k - L - s.z); D[j * AOS + i] *= 1 - .6 * Math.exp(-Math.max(0, d - s.r * .75) / .5); } }
    t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  }
  buildShafts() { // столбы лунного света с пылью; камера всегда смотрит с одной стороны, поэтому хватает плоскостей
    const P = [], U = [], I = [], up = [-2.6, 6.5, 1.1], q = Math.SQRT1_2; let n = 0; for (const r of this.rooms) { const m = r.kind === 'boss' ? 4 : r.w * r.h > 24 ? 2 : 1; for (let i = 0; i < m; i++) { if (chance(this.b.out ? .5 : .3)) continue; const x = r.wx + rnd(-r.w, r.w) * 1.2, z = r.wz + rnd(-r.h, r.h) * 1.2, w = rnd(1.1, 2.3), o = rnd(9); if (!this.floorAt(x, z)) continue;
      for (const [s, v] of [[-1, 0], [1, 0], [-1, 1], [1, 1]]) { const k = v ? .7 : 1; P.push(x + s * w * q * k + up[0] * v, .06 + up[1] * v, z - s * w * q * k + up[2] * v); U.push(s, v, o); } I.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4;
      for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { P.push(x + a * w * 1.35, .055, z + b * w * 1.35); U.push(a, b + 10, o); } I.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4; } } if (!n) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('u', new THREE.Float32BufferAttribute(U, 3)); g.setIndex(I); const c = new THREE.Color(this.b.shaft ?? this.b.sun);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { n: gfx.noise, t: gfx.time, c: { value: c } }, vertexShader: 'attribute vec3 u; varying vec3 v; void main(){ v=u; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `uniform sampler2D n; uniform float t; uniform vec3 c; varying vec3 v; void main(){ float a;
      if(v.y>5.){ vec2 p=vec2(v.x,v.y-10.); float r=length(p); a=smoothstep(1.,.15,r+(texture2D(n,p*.2+v.z).r-.5)*.5)*smoothstep(1.,.8,r)*.085; }
      else { float s=texture2D(n,vec2(v.x*.16+v.z,v.z+t*.006)).r, d=texture2D(n,vec2(v.x*.5+v.z+t*.01,v.y*1.2-t*.012)).b; a=smoothstep(1.,.25,abs(v.x))*smoothstep(1.,.55,v.y)*smoothstep(-.02,.18,v.y)*(.35+s)*.15; a+=smoothstep(.78,.86,d)*a*3.; }
      gl_FragColor=vec4(c*a,1.); }` })); m.frustumCulled = false; m.renderOrder = 4; m.userData.hi = 1; m.visible = gfx.tier > 0; this.group.add(m); }
  buildStains() { const n = this.stains.length; if (!n) return; const g = fx.decals.geometry.clone(), c = new Float32Array(n * 4), im = new THREE.InstancedMesh(g, fx.dm, n); this.stains.forEach(([x, z, s, a], i) => { c.set([.075, .005, .004, a], i * 4); im.setMatrixAt(i, _m.compose(_p.set(x, .012 + i * .00006, z), _q.setFromEuler(_e.set(0, rnd(TAU), 0)), _s.set(s, 1, s))); }); g.setAttribute('dc', new THREE.InstancedBufferAttribute(c, 4)); im.frustumCulled = false; im.userData.own = g; this.group.add(im); }
  grave(x, z, r) { this.put(pick(['h_grave_A', 'h_grave_B', 'h_gravestone', 'h_gravemarker_A', 'h_gravemarker_B', 'h_grave_A_destroyed', 'h_plaque']), x, z, r, rnd(.9, 1.15)); }
  breakable(type, x, z, sc = 1) { const r = { barrel_large: .85, box_large: .8, crates_stacked: 1.05, chest: .9, chest_gold: 1 }[type] || .5; const it = this.put(type, x, z, type.startsWith('chest') ? Math.PI / 4 : rnd(TAU), sc, 0, r); if (it) { it.r = r; it.chest = type.startsWith('chest'); it.gold = type === 'chest_gold'; this.breaks.push(it); } return it; }
  furnish(r) {
    const out = this.b.out, hw = r.w * 2 - 2, hh = r.h * 2 - 2; const free = (x, z, m = 1.2) => this.floorAt(x - m, z - m) && this.floorAt(x + m, z + m) && this.floorAt(x + m, z - m) && this.floorAt(x - m, z + m);
    const ox = r.wx + (r.w % 2 ? 0 : -2), oz = r.wz + (r.h % 2 ? 0 : -2); r.wx = ox; r.wz = oz;
    if (r.kind === 'title') { this.titleDecor(r); return; } if (r.kind === 'town') { this.townDecor(r); return; }
    if (r.kind === 'boss') { for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + .39, x = ox + Math.cos(a) * 12.5, z = oz + Math.sin(a) * 12.5; if (out) { this.put('h_shrine', x, z, 0, 1.3, 0, .8); this.flame(x, 3.3, z, 1.2); } else { this.put('column', x, z, 0, [1.5, 1.8, 1.5], 0, .8); this.flame(x, 2.9, z, 1.6); } this.light(x, 3.6, z, this.b.torch, 1.2); const b = a + .39, u = ox + Math.cos(b) * 13.6, v = oz + Math.sin(b) * 13.6; this.put(i % 4 === 1 ? 'c_flesh' : i % 2 ? 'c_pile' : pick(this.pole), u, v, rnd(TAU), i % 4 === 1 ? 1.2 : 1, 0, .5); this.stain(u, v, 2.4); if (i % 2) { const q = rnd(3, 9); this.stain(ox + Math.cos(b) * q, oz + Math.sin(b) * q, rnd(1.6, 3)); this.put(pick(this.dead), ox + Math.cos(a) * 11, oz + Math.sin(a) * 11, rnd(TAU), 1); } } if (out) this.put('h_crypt', ox, oz - 15.5, 0, 1.2, 0, 4); }
    else if (r.w >= 5 && r.h >= 5 && !out && chance(.75)) { for (const a of [-1, 1]) for (const b of [-1, 1]) { const x = ox + a * hw * .5, z = oz + b * hh * .5; this.put(chance(.4) ? 'pillar_decorated' : 'pillar', x, z, 0, 1, 0, 1); } }
    else if (out && r.kind === 'fight') { if (chance(.4)) { this.put('h_crypt', ox, oz, pick([0, Math.PI / 2]), .8); r.blocked = true; const t = this.inst.h_crypt.list.at(-1).rot ? 1 : 0, S = (a, b, q) => this.addSolid(ox + (t ? b : a), oz + (t ? a : b), q); for (const b of [-1, 0, 1]) S(0, b, 2.2); for (const a of [-1, 1]) for (const b of [-1, 1]) S(a * 1.8, b * 2.6, .55); } else for (let i = 0; i < 7; i++) { const a = irnd(-2, 2) * 3.2, b = irnd(-2, 2) * 3.4, x = ox + a, z = oz + b; if (free(x, z) && !this.hitSolid(x, z, 1)) { this.grave(x, z, 0); this.addSolid(x, z, .7); } } }
    const cnt = r.w * r.h / 9 | 0;
    for (let i = 0; i < cnt; i++) { const x = ox + rnd(-hw, hw), z = oz + rnd(-hh, hh); if (!free(x, z)) continue; { const t = Math.random(); if (t < .5) this.put(pick(['h_bone_A', 'h_bone_B', 'h_bone_C', 'h_ribcage', 'h_skull']), x, z, rnd(TAU), rnd(.9, 1.15), .08); else { this.stain(x, z, rnd(1.1, 2.2)); if (t < .78) { this.put(pick(this.dead), x, z, rnd(TAU), rnd(.95, 1.05)); if (chance(.4)) this.put('c_guts', x + .5, z + .4, rnd(TAU), 1); } else for (let q = 0; q < 2; q++) this.put(pick(['c_arm', 'c_leg', 'c_hand', 'c_guts', 'c_heart', 'c_head']), x + rnd(-.8, .8), z + rnd(-.8, .8), rnd(TAU), 1); } } if (chance(.4) && !out && r.kind !== 'boss') this.put('floor_tile_small_weeds_A', x + 1, z, rnd(TAU), 1, -.04); }
    if (r.kind === 'fight' || r.kind === 'exit') {
      for (let i = 0; i < irnd(1, 4); i++) { const x = ox + rnd(-hw, hw), z = oz + rnd(-hh, hh); if (!free(x, z, 1.6) || this.hitSolid(x, z, 1.4)) continue; const t = Math.random(); if (t < .55) { const n = irnd(1, 3); for (let k = 0; k < n; k++) { const a = x + rnd(-1.4, 1.4), b = z + rnd(-1.4, 1.4); if (!this.hitSolid(a, b, .8)) this.breakable(pick(['barrel_large', 'barrel_small', 'box_small', 'box_large']), a, b); } } else if (t < .82) this.torture(pick(this.tor), x, z, pick([0, Math.PI / 2, Math.PI / 4, rnd(TAU)])); else if (t < .9) { this.put(out ? 'h_coffin_open' : 'pit', x, z, rnd(TAU), 1, 0, 1.1); if (!out) { this.flame(x, .5, z, 1.1); this.light(x, 1.6, z, this.b.torch, .9); } } else { this.put(pick(['h_skull_candle', 'c_pile', 'c_flesh']), x, z, rnd(TAU), 1, 0, .8); this.stain(x, z, 2.2); } }
      if (out) for (let i = 0; i < 3; i++) { const a = rnd(TAU), x = ox + Math.cos(a) * hw * .95, z = oz + Math.sin(a) * hh * .95; if (free(x, z, .6) && !this.hitSolid(x, z, .8)) { this.put('h_post_lantern', x, z, a, 1.1, 0, .35); this.flame(x + Math.sin(a) * 1.26, 2.5, z + Math.cos(a) * 1.26, .5, 0xffa030); this.light(x + Math.sin(a) * 1.2, 2.4, z + Math.cos(a) * 1.2, 0xffa040, 1.1); } }
      for (let i = 0; i < irnd(1, 3); i++) { const a = rnd(TAU), x = ox + Math.cos(a) * hw * .9, z = oz + Math.sin(a) * hh * .9; if (free(x, z, .5) && !this.hitSolid(x, z, .7)) { this.put(pick(this.pole), x, z, rnd(TAU), rnd(.85, 1.1), 0, .25); this.stain(x, z, 1); } }
      if (chance(.3)) this.breakable('chest', ox + rnd(-hw, hw) * .8, oz + rnd(-hh, hh) * .8);
    }
    if (r.kind === 'start') { const n = out ? 'h_lantern_standing' : 'candle_triple'; for (const s of [-1, 1]) { this.put(n, ox + 3 * s, oz - 3 * s, 0, 1.4, 0, .4); this.flame(ox + 3 * s, out ? .5 : 1.95, oz - 3 * s, .5); } this.light(ox + 3, 1.5, oz - 3, 0xffb060, .9); }
    if (r.kind === 'treasure') { this.breakable('chest_gold', ox, oz, 1.15); this.light(ox, 2.5, oz, 0xffc860, 1.1); for (const s of [-1, 1]) this.put('coin_stack_medium', ox + 1.7 * s, oz + .8, rnd(TAU), .9); }
    if (r.kind === 'altar') this.stain(ox, oz, 3);
    if (r.kind === 'shrine' || r.kind === 'altar') { this.put(r.kind === 'shrine' ? 'h_shrine_candles' : 'h_plaque_candles', ox, oz, Math.PI / 4, r.kind === 'shrine' ? 1.5 : 1.7, 0, 1); this.spots.push({ kind: r.kind, x: ox, z: oz, room: r }); }
    r.free = free;
  }
  // лагерь: костёр посередине, часовня в глубине, у ворот путевой камень
  townDecor(r) {
    const P = (t, x, z, a = 0, s = 1, solid = 0, y = 0) => this.put(t, r.wx + x, r.wz + z, a, s, y, solid), F = (x, y, z, s, c) => this.flame(r.wx + x, y, r.wz + z, s, c), Li = (x, y, z, c, i) => this.light(r.wx + x, y, r.wz + z, c, i);
    F(0, .5, 0, 1.15, 0xff6a1a); F(.25, .3, .15, .7, 0xff4a10); F(-.25, .35, -.05, .8, 0xff5a14); Li(0, 1.7, 0, 0xff8a3a, 1.5); this.addSolid(r.wx, r.wz, .9);
    P('h_crypt', -7.5, -10.5, Math.PI / 4, .85); for (const [a, b] of [[-1, -1], [0, 0], [1, 1]]) this.addSolid(r.wx - 7.5 + a, r.wz - 10.5 + b, 2.3); for (const s of [-1, 1]) { P('h_skull_candle', -4.6 + s * 1.9, -7.9 - s * 1.9, .4, 1, .5); F(-4.6 + s * 1.9, 1.1, -7.9 - s * 1.9, .3); } Li(-5, 1.6, -8, 0xffb060, .8);
    P('keg', 9, -4.6, .3, 1, .9); P('barrel_large', 8.8, -2.3, 0, 1, .8); P('table_medium_broken', 7.4, -5.6, 1.5, 1, .9); P('crates_stacked', 10.4, -.6, .4, 1, 1); P('pit', 4.9, -5.5, 0, .85, 1.1); F(4.9, .5, -5.5, 1); Li(5.2, 1.7, -4.8, 0xff7a2a, 1); // кузня
    P('trunk_medium_A', -10, 1, .6, 1, .7); P('box_large', -9.7, 4.6, 1.1, 1, .8); P('c_spikehead', -10.6, 3, 0, 1, .3); P('h_post_lantern', -6.4, 5.4, 2.4, 1.1, .35); F(-6.4 + Math.sin(2.4) * 1.26, 2.5, 5.4 + Math.cos(2.4) * 1.26, .5, 0xffa030); Li(-5.8, 2.4, 4.6, 0xffa040, 1); // стан ловчей
    P('chest_gold', 5.6, 4.4, -Math.PI * .75, 1.25, 1.1); for (const s of [-1, 1]) { P('candle_triple', 5.6 + 1.6 * s, 4.4 - 1.6 * s, 0, 1.2, .4); F(5.6 + 1.6 * s, 1.68, 4.4 - 1.6 * s, .35); } Li(5.4, 1.8, 4, 0xffb860, .8); // тайник
    for (const s of [-1, 1]) { P('h_shrine', 1.5 + 2.7 * s, -10.6, 0, 1.25, .8); F(1.5 + 2.7 * s, 3.2, -10.6, .9, 0x7fd8ff); } Li(1.5, 2.8, -9.8, 0x7fd8ff, 1.2); this.addSolid(r.wx + 1.5, r.wz - 12, 1.4); P('h_plaque_candles', 1.5, -12, 0, 1.6); // путевой камень
    for (const [t, x, z, a, s] of [['h_grave_A', -12, -5, .3, 1], ['h_gravestone', -12.6, -2.6, .1, 1], ['h_grave_B', -11, -7.4, .5, 1], ['h_gravemarker_A', 11.6, 3.6, .2, 1], ['h_gravemarker_B', 12, 6, -.2, 1]]) P(t, x, z, a, s, .6);
    for (let i = 0; i < (this.opt.won || 0); i++) { const a = -.35 + i * .34, x = Math.cos(a + 2.2) * 13, z = Math.sin(a + 2.2) * 13; P(['c_spikehead', 'c_spikeskull', 'c_spikeheads'][i % 3], x, z, a, 1.35, .35); this.stain(r.wx + x, r.wz + z, 1.2); F(x + .7, .35, z, .3); } // трофеи за убитых боссов
    for (let i = 0; i < 9; i++) { const a = rnd(TAU), d = rnd(5, 13); if (!this.hitSolid(r.wx + Math.cos(a) * d, r.wz + Math.sin(a) * d, 1)) P(pick(['h_bone_A', 'h_bone_B', 'floor_tile_small_weeds_A']), Math.cos(a) * d, Math.sin(a) * d, rnd(TAU), 1, 0, -.02); } }
  // цели заданий ставятся в готовую зону; потом заново считаем, где можно пройти
  questSpot(p, kind, o) { const a = Math.PI / 4, col = this.b.torch;
    if (kind === 'purge') { this.put('pit', p.x, p.z, a, 1, 0, 1.15); this.flame(p.x, .6, p.z, 1.5, 0xff5a2a); this.light(p.x, 2, p.z, 0xff6a2a, 1.2); for (let i = 0; i < 3; i++) this.put('c_skulls', p.x + Math.cos(i * 2.1) * 1.9, p.z + Math.sin(i * 2.1) * 1.9, i, .8); }
    else if (kind === 'rescue') { this.put('t_cage', p.x, p.z, a, 1.25, 0, 1.4); this.light(p.x, 2.6, p.z, 0xffc070, 1.1); }
    else { this.put('h_plaque_candles', p.x, p.z, a, 1.5, 0, .9); this.light(p.x, 2.4, p.z, 0xffd080, 1.2); this.flame(p.x, 1.5, p.z, .5, col); }
    this.stain(p.x, p.z, 2.2); const s = { kind: 'quest', t: kind, x: p.x, z: p.z, ...o }; this.spots.push(s); return s; }
  titleDecor(r) { for (const [t, x, z, a, s] of [['h_crypt', -6.5, -6.5, Math.PI / 4, .85], ['h_tree_dead_large', -1, -9, 1, 1.6], ['h_tree_dead_large', -9.5, -.5, 3, 1.5], ['h_grave_A', 3.4, -5.4, .5, 1.1], ['h_grave_B', -5.6, 3.2, 1.2, 1.1], ['h_gravestone', 5.6, -3.4, .2, 1.1], ['h_ribcage', 2.6, 2.6, .4, .9], ['c_skulls', -2.6, 2.6, .5, .8], ['c_corpse_K', 3.4, 1.2, 2, 1], ['c_spikeheads', -4.6, -2.2, 0, 1], ['c_spikeskulls', 4.9, -1.2, 1, 1], ['c_pile', -5, .8, 1, .9], ['h_post_lantern', 4.6, -6.9, .8, 1.2]]) this.put(t, r.wx + x, r.wz + z, a, s); for (const [x, z, s] of [[3.4, 1.2, 1.8], [-5, .8, 2], [-2.6, 2.6, 1.3], [-4.6, -2.2, 1.2]]) this.stain(r.wx + x, r.wz + z, s); this.flame(r.wx, .5, r.wz, 1.05, 0xff6a1a); this.flame(r.wx + .22, .3, r.wz + .15, .6, 0xff4a10); this.flame(r.wx - .22, .35, r.wz - .05, .7, 0xff5a14); this.light(r.wx, 1.5, r.wz, 0xff8a3a, 1.1); this.light(r.wx + 4.6, 3, r.wz - 6, 0xffa040, 1); }

  // ---------- видимость ----------
  refresh(cx, cz, force) {
    const k = this.ci(cx) * 100 + this.ci(cz); if (k === this.rk && !force && !this.dirty) return; this.rk = k; this.dirty = false; const R = 27, sh = T().shadow > 0;
    for (const [type, o] of Object.entries(this.inst)) {
      if (!o.mesh) { o.mesh = new THREE.InstancedMesh(A.props[type], propMat(type), o.list.length); o.mesh.frustumCulled = false; o.mesh.castShadow = !/banner|weeds|bone|coin|chains|c_guts|c_hand/.test(type); o.mesh.receiveShadow = true; this.group.add(o.mesh); }
      let n = 0; for (const it of o.list) if (it.on && Math.abs(it.x - cx) < R && Math.abs(it.z - cz) < R && Math.hypot(it.x - cx, it.z - cz) < R) o.mesh.setMatrixAt(n++, it.m); o.mesh.count = n; o.mesh.visible = n > 0; o.mesh.instanceMatrix.needsUpdate = true; }
    const ci = this.ci(cx), cj = this.ci(cz); for (let b = -4; b <= 4; b++) for (let a = -4; a <= 4; a++) if (a * a + b * b < 19) { const i = ci + a, j = cj + b; if (i >= 0 && j >= 0 && i < N && j < N) this.seen[j * N + i] = 1; } this.seenDirty = true;
  }
  updateLights(dt, hx, hz) {
    const pool = gfx.torchLights, t = gfx.time.value; this.lt = (this.lt || 0) - dt;
    if (this.lt <= 0) { this.lt = .25; for (const l of this.lights) l.d = (l.x - hx) ** 2 + (l.z - hz) ** 2; const best = this.lights.filter(l => l.d < 420).sort((a, b) => a.d - b.d).slice(0, pool.length); const used = new Set(pool.map(p => p.userData.src)); for (const p of pool) if (p.userData.src && !best.includes(p.userData.src)) p.userData.out = true; for (const b of best) if (!used.has(b)) { const f = pool.find(p => !p.userData.src); if (f) { f.userData.src = b; f.userData.out = false; f.userData.k = 0; f.position.set(b.x, b.y, b.z); f.color.copy(b.color); } } }
    for (const p of pool) { const u = p.userData; if (!u.src) { p.intensity = 0; continue; } u.k = clamp((u.k || 0) + (u.out ? -dt * 4 : dt * 3)); if (u.out && u.k <= 0) { u.src = null; u.out = false; p.intensity = 0; continue; } const s = u.src; p.intensity = 34 * s.int * u.k * (.82 + .12 * Math.sin(t * 11 + s.ph) + .1 * Math.sin(t * 23.7 + s.ph * 3)); }
  }
  applyMood() { const b = this.b; gfx.sun.color.set(b.sun); gfx.sun.intensity = b.sunI * 1.6; gfx.hemi.color.set(b.hemi[0]); gfx.hemi.groundColor.set(b.hemi[1]); gfx.hemi.intensity = b.hemi[2] * 1.5; gfx.heroLight.color.set(b.hero[0]); gfx.heroI = b.hero[1]; gfx.scene.fog = new THREE.FogExp2(b.fog, b.fogD); gfx.scene.background.set(b.fog); amb.uAmS.value.set(b.hemi[0]).multiplyScalar(b.hemi[2] * .8); amb.uAmG.value.set(b.torch).multiplyScalar(.16); (gfx.gore ||= { value: 1 }).value = b.gore ?? 1; gfx.wallTint ||= { value: new THREE.Color() }; gfx.wallTint.value.setRGB(...b.wall); gfx.ember ||= { value: new THREE.Color() }; gfx.ember.value.setRGB(...b.ember); const u = gfx.final.uniforms; u.shadowTint.value.setRGB(...b.sh); u.lightTint.value.setRGB(...b.li); u.expo.value = b.expo; for (const p of gfx.torchLights) { p.userData.src = null; p.intensity = 0; } }
  buildFlames() {
    const n = this.flames.length; if (!n) return; const g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n * 2); this.flames.forEach((f, i) => { P.set([f.x, f.y, f.z], i * 3); C.set(f.color.toArray(), i * 3); S.set([f.size, rnd(20)], i * 2); });
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('s', new THREE.BufferAttribute(S, 2));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: gfx.time, n: gfx.noise, h: (gfx.pxH ||= { value: 800 }) }, vertexShader: `attribute vec3 color; attribute vec2 s; uniform float h; varying vec3 c; varying float o; void main(){ c=color; o=s.y; vec4 p=modelViewMatrix*vec4(position,1.); p.z+=.35; gl_Position=projectionMatrix*p; gl_PointSize=s.x*1.7*h*projectionMatrix[1][1]*.5/-p.z; }`,
      fragmentShader: `uniform sampler2D n; uniform float t; varying vec3 c; varying float o; void main(){ vec2 p=gl_PointCoord*2.-1.; p.y=-p.y; float q=texture2D(n,vec2(p.x*.16+o,p.y*.14-t*.75+o)).r, w=texture2D(n,vec2(p.x*.3+o*2.,p.y*.25-t*1.3)).r; p.x+=(q-.5)*.55*(p.y+1.)*.7; float y=(p.y+.62)*.78; float r=length(vec2(p.x*(1.9+max(y,0.)*2.1),y<0.?y*2.6:y*.78)); float f=smoothstep(.95,.1,r+(w-.45)*.75*max(y+.1,0.)); float g=exp(-dot(p,p)*3.2)*.16; vec3 k=mix(c,vec3(1.,.93,.7),smoothstep(.45,1.,f)); gl_FragColor=vec4(k*(f*f*2.1)+c*g,1.); }` });
    const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 5; this.group.add(pts);
  }
  buildMist() { const c = this.b.mist; const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: gfx.time, n: gfx.noise, c: { value: new THREE.Vector4(...c) } }, vertexShader: `varying vec3 w; void main(){ vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; gl_Position=projectionMatrix*viewMatrix*q; }`, fragmentShader: `uniform sampler2D n; uniform float t; uniform vec4 c; varying vec3 w; void main(){ float a=texture2D(n,w.xz*.018+vec2(t*.006,t*.004)).r*texture2D(n,w.zx*.03-vec2(t*.008,-t*.003)).a; gl_FragColor=vec4(c.rgb*.5,smoothstep(.12,.62,a)*c.a*2.2); }` }); this.mist = new THREE.Mesh(new THREE.PlaneGeometry(70, 70).rotateX(-Math.PI / 2), m); this.mist.position.y = .55; this.mist.renderOrder = 3; this.group.add(this.mist); }

  // ---------- физика ----------
  hitSolid(x, z, r) { const a = this.solids.get(this.key(x, z)); if (a) for (const s of a) if (Math.hypot(s.x - x, s.z - z) < s.r + r) return s; return null; }
  resolve(p, r) {
    for (let it = 0; it < 2; it++) {
      const ci = this.ci(p.x), cj = this.ci(p.z), pad = this.b.out ? .15 : .45;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (this.at(ci + a, cj + b)) continue; const x0 = this.wx(ci + a) - 2 - pad, x1 = x0 + 4 + pad * 2, z0 = this.wx(cj + b) - 2 - pad, z1 = z0 + 4 + pad * 2; const nx = clamp(p.x, x0, x1), nz = clamp(p.z, z0, z1); let dx = p.x - nx, dz = p.z - nz; const d2 = dx * dx + dz * dz;
        if (d2 > r * r) continue; if (d2 > 1e-8) { const d = Math.sqrt(d2), k = (r - d) / d; p.x += dx * k; p.z += dz * k; } else { const l = p.x - x0, R = x1 - p.x, t = p.z - z0, B = z1 - p.z, m = Math.min(l, R, t, B); if (m === l) p.x = x0 - r; else if (m === R) p.x = x1 + r; else if (m === t) p.z = z0 - r; else p.z = z1 + r; } }
      const seen = this.solids.get(this.key(p.x, p.z)); if (seen) for (const s of seen) { const dx = p.x - s.x, dz = p.z - s.z, d = Math.hypot(dx, dz), R = s.r + r; if (d < R && d > 1e-4) { p.x = s.x + dx / d * R; p.z = s.z + dz / d * R; } }
    } return p;
  }
  los(ax, az, bx, bz, solid = true) { const d = Math.hypot(bx - ax, bz - az), n = Math.ceil(d / .7); for (let i = 1; i < n; i++) { const x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n; if (!this.floorAt(x, z)) return false; if (solid && this.hitSolid(x, z, .1)) return false; } return true; }
  buildSubs() { for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const x = (i - N) * SUB + 1, z = (j - N) * SUB + 1; this.subBlock[j * M + i] = !this.floorAt(x, z) || this.hitSolid(x, z, .5) ? 1 : 0; }
    // достижимость от старта
    const F = this.reach = new Uint8Array(M * M), Q = []; const s = this.start; for (let b = -1; b <= 1 && !Q.length; b++) for (let a = -1; a <= 1; a++) { const k = (this.si(s.wz) + b) * M + this.si(s.wx) + a; if (!this.subBlock[k]) { Q.push(k); F[k] = 1; break; } }
    for (let h = 0; h < Q.length; h++) for (const o of [1, -1, M, -M]) { const k = Q[h] + o; if (!F[k] && !this.subBlock[k]) { F[k] = 1; Q.push(k); } }
    this.okAll = this.rooms.every(r => { for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) if (F[(this.si(r.wz) + b) * M + this.si(r.wx) + a]) return true; return false; }) && this.rooms.length > (this.opt.boss || this.opt.title ? 0 : 6); }
  // Каждая клетка пола должна быть доступна герою его настоящим размером: шаг полметра, заливка от входа
  walkable(r = .55) {
    const S = .5, K = N * CELL / S, W = new Uint8Array(K * K), Q = [], pad = (this.b.out ? .15 : .45) + r, H = N * CELL / 2;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (this.at(i, j)) for (let b = 0; b < 8; b++) for (let a = 0; a < 8; a++) { const lx = a * S + .25, lz = b * S + .25, x = this.wx(i) - 2 + lx, z = this.wx(j) - 2 + lz, u = lx < pad ? -1 : lx > 4 - pad ? 1 : 0, v = lz < pad ? -1 : lz > 4 - pad ? 1 : 0; if (u && !this.at(i + u, j) || v && !this.at(i, j + v) || u && v && !this.at(i + u, j + v) || this.hitSolid(x, z, r)) continue; W[(j * 8 + b) * K + i * 8 + a] = 1; }
    const ix = v => Math.floor((v + H) / S), s0 = ix(this.start.wz) * K + ix(this.start.wx); for (let d = 0; d < 14 && !Q.length; d++) for (const e of [d, -d, d * K, -d * K]) if (W[s0 + e]) { Q.push(s0 + e); W[s0 + e] = 2; break; }
    for (let h = 0; h < Q.length; h++) for (const d of [1, -1, K, -K]) if (W[Q[h] + d] === 1) { W[Q[h] + d] = 2; Q.push(Q[h] + d); }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (this.at(i, j)) { let n = 0; for (let b = 0; b < 8; b++) for (let a = 0; a < 8; a++) if (W[(j * 8 + b) * K + i * 8 + a] === 1) n++; if (n > 6) return false; } return true;
  }
  canGo(x, z) { return this.reach[this.si(z) * M + this.si(x)] === 1; }
  si(x) { return Math.floor(x / SUB + N); }
  updateFlow(x, z) { const s = this.si(z) * M + this.si(x); if (s === this.fs && !this.flowDirty) return; this.fs = s; this.flowDirty = false; const F = this.flow, Q = this.queue, B = this.subBlock; F.fill(65535); let h = 0, t = 0; F[s] = 0; Q[t++] = s; while (h < t) { const c = Q[h++], d = F[c] + 1; if (d > 34) break; for (const o of [1, -1, M, -M]) { const k = c + o; if (F[k] === 65535 && !B[k]) { F[k] = d; Q[t++] = k; } } } }
  steer(x, z, out) { const i = this.si(x), j = this.si(z), F = this.flow; let best = F[j * M + i], bi = 0, bj = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (!a && !b) continue; const v = F[(j + b) * M + i + a]; if (a && b && (F[j * M + i + a] === 65535 || F[(j + b) * M + i] === 65535)) continue; if (v < best) { best = v; bi = a; bj = b; } } if (!bi && !bj) { out.x = out.z = 0; return false; } const tx = (i + bi - N) * SUB + 1 - x, tz = (j + bj - N) * SUB + 1 - z, d = Math.hypot(tx, tz) || 1; out.x = tx / d; out.z = tz / d; return true; }
  randomIn(r, m = 1.4, tries = 30) { const hw = r.w * 2 - 1.5, hh = r.h * 2 - 1.5; for (let i = 0; i < tries; i++) { const x = r.wx + rnd(-hw, hw), z = r.wz + rnd(-hh, hh); if (this.floorAt(x, z) && !this.hitSolid(x, z, m) && this.reach?.[this.si(z) * M + this.si(x)] !== 0) return { x, z }; } return { x: r.wx, z: r.wz }; }
  dispose() { gfx.scene.remove(this.group); this.aoTex.dispose(); this.group.traverse(o => { if (o.isInstancedMesh) { o.dispose(); o.userData.own?.dispose(); } else if (o.isMesh || o.isPoints) { o.geometry.dispose(); o.material.dispose(); } }); }
}
