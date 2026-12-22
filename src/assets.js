// Загрузка моделей: gz-glb, один атлас, персонажи сливаются в один SkinnedMesh
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { envMaterial, charMaterial } from './gfx.js';

export const A = { props: {}, chars: {}, clips: {}, atlas: null };
const loader = new GLTFLoader();
async function glb(url, prog) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  const total = +r.headers.get('content-length') || 0; let got = 0; const chunks = []; const rd = r.body.getReader();
  for (;;) { const { done, value } = await rd.read(); if (done) break; chunks.push(value); got += value.length; prog(got, total); }
  let blob = new Blob(chunks); const head = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
  if (head[0] === 0x1f && head[1] === 0x8b) blob = await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).blob();
  return loader.parseAsync(await blob.arrayBuffer(), '');
}
function flat(parts) { // [{geo, matrix, bone?}] -> geometry
  const skinned = parts.some(p => p.bone !== undefined || p.skin); let nv = 0, ni = 0; for (const p of parts) { nv += p.geo.attributes.position.count; ni += p.geo.index ? p.geo.index.count : p.geo.attributes.position.count; }
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), U = new Float32Array(nv * 2), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), SI = skinned && new Uint8Array(nv * 4), SW = skinned && new Float32Array(nv * 4);
  const v = new THREE.Vector3(), nm = new THREE.Matrix3(); let o = 0, q = 0;
  for (const p of parts) { const a = p.geo.attributes, n = a.position.count; nm.getNormalMatrix(p.matrix);
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(p.matrix).toArray(P, (o + i) * 3); v.fromBufferAttribute(a.normal, i).applyMatrix3(nm).normalize().toArray(N, (o + i) * 3); U[(o + i) * 2] = a.uv.getX(i); U[(o + i) * 2 + 1] = a.uv.getY(i);
      if (skinned) { const k = (o + i) * 4; if (p.skin) for (let c = 0; c < 4; c++) { SI[k + c] = a.skinIndex.getComponent(i, c); SW[k + c] = a.skinWeight.getComponent(i, c); } else { SI[k] = p.bone; SW[k] = 1; } } }
    if (p.geo.index) for (let i = 0; i < p.geo.index.count; i++) I[q++] = p.geo.index.getX(i) + o; else for (let i = 0; i < n; i++) I[q++] = i + o; o += n; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setIndex(new THREE.BufferAttribute(I, 1));
  if (skinned) { g.setAttribute('skinIndex', new THREE.BufferAttribute(SI, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(SW, 4)); }
  g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}

export async function loadAll(onProg) {
  const pr = {}; const rep = k => (g, t) => { pr[k] = [g, t]; let a = 0; for (const x in pr) a += pr[x][0]; onProg(Math.min(1, a / 2400000)); };
  const tex = new THREE.TextureLoader().loadAsync('assets/atlas.webp');
  const [chars, anims, props, atlas] = await Promise.all([glb('assets/chars.glb.gz', rep(0)), glb('assets/anims.glb.gz', rep(1)), glb('assets/props.glb.gz', rep(2)), tex]);
  atlas.flipY = false; atlas.colorSpace = THREE.SRGBColorSpace; atlas.anisotropy = 2; A.atlas = atlas;
  A.envMat = envMaterial(atlas); A.wepMat = charMaterial(atlas, { rim: 0x1a222c });
  for (const c of anims.animations) { A.clips[c.name] = c; }
  // верх/низ тела — чтобы бить на бегу
  const low = /^(root|hips|upperleg|lowerleg|foot|toes)/; A.up = {}; A.low = {};
  for (const [n, c] of Object.entries(A.clips)) { A.up[n] = new THREE.AnimationClip(n + '^', c.duration, c.tracks.filter(t => !low.test(t.name))); A.low[n] = new THREE.AnimationClip(n + '_', c.duration, c.tracks.filter(t => low.test(t.name))); }
  props.scene.updateMatrixWorld(true);
  props.scene.traverse(o => { if (/^P_/.test(o.name)) { const parts = []; const inv = o.matrixWorld.clone().invert(); o.traverse(m => { if (m.isMesh) parts.push({ geo: m.geometry, matrix: inv.clone().multiply(m.matrixWorld) }); }); if (parts.length) A.props[o.name.slice(2)] = flat(parts); } });
  chars.scene.updateMatrixWorld(true);
  for (const o of [...chars.scene.children].flatMap(c => /^CHAR_/.test(c.name) ? [c] : c.children)) if (/^CHAR_/.test(o.name)) buildChar(o.name.slice(5), o);
}
function buildChar(id, src) {
  src.traverse(o => { if (o !== src && o.userData.name) o.name = THREE.PropertyBinding.sanitizeNodeName(o.userData.name); });
  const skins = [], rigid = []; src.traverse(m => { if (m.isSkinnedMesh) skins.push(m); else if (m.isMesh) rigid.push(m); });
  const sk = skins[0].skeleton, parts = skins.map(m => ({ geo: m.geometry, matrix: new THREE.Matrix4(), skin: true }));
  for (const m of rigid) { let b = m.parent; const mat = m.matrix.clone(); while (b && !sk.bones.includes(b)) { mat.premultiply(b.matrix); b = b.parent; } const i = sk.bones.indexOf(b); if (i < 0) continue; parts.push({ geo: m.geometry, matrix: sk.boneInverses[i].clone().invert().multiply(mat), bone: i }); }
  const geo = flat(parts); [...skins, ...rigid].forEach(m => m.removeFromParent());
  const g = new THREE.Group(); while (src.children.length) g.add(src.children[0]);
  const mesh = new THREE.SkinnedMesh(geo, charMaterial(A.atlas)); mesh.name = 'body'; mesh.frustumCulled = false; g.add(mesh); mesh.bind(new THREE.Skeleton(sk.bones, sk.boneInverses), new THREE.Matrix4());
  A.chars[id] = g;
}
// взрослые пропорции: меньше голова, длиннее ноги
export function makeChar(id, o = {}) {
  const inner = skClone(A.chars[id]), root = new THREE.Group(); root.add(inner); const body = inner.getObjectByName('body');
  body.material = charMaterial(A.atlas, o); body.castShadow = true; body.receiveShadow = false;
  const B = n => inner.getObjectByName(n); const leg = o.leg ?? 1.26, head = o.head ?? .66;
  B('head').scale.setScalar(head); for (const s of ['l', 'r']) { B('upperleg' + s).scale.set(1, leg, 1); B('foot' + s).scale.set(1, 1 / leg, 1); B('upperarm' + s).scale.set(.95, 1.12, .95); }
  B('chest').scale.set(o.chest ?? 1.08, 1.05, 1.04);
  inner.position.y = (leg - 1) * .42; root.userData = { inner, body, lift: inner.position.y, hr: B('handslotr'), hl: B('handslotl'), u: body.material.userData.u };
  root.scale.setScalar(o.scale ?? 1); return root;
}
export function weapon(name, o = {}) { const m = new THREE.Mesh(A.props['w_' + name], o.glow || o.tint ? charMaterial(A.atlas, { rim: o.glow ?? 0x1a222c, tint: o.tint }) : A.wepMat); m.castShadow = true; if (o.scale) m.scale.setScalar(o.scale); return m; }

// ---------- проигрыватель анимаций ----------
export class Animator {
  constructor(obj, layered) { this.mx = new THREE.AnimationMixer(obj); this.layered = layered; this.cur = {}; this.acts = {}; }
  act(set, name) { const k = set + name; if (!this.acts[k]) { const src = set === 'u' ? A.up : set === 'l' ? A.low : A.clips; if (!src[name]) { console.warn('нет клипа', name); name = 'Idle'; } this.acts[k] = this.mx.clipAction(src[name]); } return this.acts[k]; }
  _play(set, name, { speed = 1, once = false, fade = .15, at = 0, force = false, dur } = {}) {
    const a = this.act(set, name), p = this.cur[set]; if (dur) speed = a.getClip().duration / dur;
    if (p === a && !force) { a.timeScale = speed; return a; }
    a.reset(); a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = true; a.timeScale = speed; a.time = at; a.setEffectiveWeight(1); a.play();
    if (p && p !== a) { if (fade > 0) p.crossFadeTo(a, fade, false); else p.stop(); } this.cur[set] = a; return a;
  }
  play(name, o) { if (this.layered) { this._play('l', name, o); return this._play('u', name, o); } return this._play('f', name, o); }
  upper(name, o) { return this._play(this.layered ? 'u' : 'f', name, o); }
  lower(name, o) { if (this.layered) return this._play('l', name, o); }
  update(dt) { this.mx.update(dt); }
  reset() { this.mx.stopAllAction(); this.cur = {}; }
}
