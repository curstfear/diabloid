// Рендер: материалы, свет, постобработка, качество
import * as THREE from 'three';

export const CAM_YAW = Math.PI / 4;
const TIERS = [
  { name: 'low', pr: 1, msaa: 0, shadow: 0, torches: 2, fx: 1, bloom: 1, parts: 500 },
  { name: 'med', pr: 1.4, msaa: 2, shadow: 1024, torches: 3, fx: 2, bloom: 1, parts: 900 },
  { name: 'high', pr: 1.9, msaa: 4, shadow: 2048, torches: 5, fx: 3, bloom: 1, parts: 1600 },
];
export const gfx = { tier: 1, prScale: 1, time: { value: 0 }, heroV: { value: new THREE.Vector3(0, 0, -20) }, hurt: 0, flash: 0, lowLife: 0, desat: 0, shake: 0, kick: new THREE.Vector3(), zoom: 1 };
export const T = () => TIERS[gfx.tier];

const FS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
const pass = (frag, uniforms) => new THREE.ShaderMaterial({ vertexShader: FS, fragmentShader: `varying vec2 vUv;\n` + frag, uniforms, depthTest: false, depthWrite: false });
let quad, qScene, qCam, mBright, mDown, mUp, mFinal, rt, chain = [];

export function initGfx(canvas) {
  const r = gfx.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', alpha: false, stencil: false });
  r.toneMapping = THREE.NoToneMapping; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false;
  gfx.half = !!(r.extensions.has('EXT_color_buffer_float') || r.extensions.has('EXT_color_buffer_half_float'));
  const scene = gfx.scene = new THREE.Scene(); scene.background = new THREE.Color(0x020304);
  gfx.camera = new THREE.PerspectiveCamera(36, 1, 1, 90);
  gfx.camTarget = new THREE.Vector3(); gfx.camPos = new THREE.Vector3();
  gfx.hemi = new THREE.HemisphereLight(0x8fa8c0, 0x1a1512, .5); scene.add(gfx.hemi);
  gfx.sun = new THREE.DirectionalLight(0x9db8e0, 1); scene.add(gfx.sun, gfx.sun.target);
  Object.assign(gfx.sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 50 });
  gfx.sun.shadow.bias = -.0008; gfx.sun.shadow.normalBias = .05; gfx.sun.shadow.radius = 2.6;
  gfx.heroLight = new THREE.PointLight(0xffc890, 20, 15, 1.6); scene.add(gfx.heroLight);
  gfx.torchLights = []; gfx.fxLights = [];
  qScene = new THREE.Scene(); qCam = new THREE.Camera(); quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qScene.add(quad);
  mBright = pass(`uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1., (i==0||i==2)?-1.:1.)*px; vec3 s=min(texture2D(t,vUv+o).rgb,vec3(12.)); c+=s; } c*=.25; float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(.85,2.6,l),1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
  mDown = pass(`uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=texture2D(t,vUv).rgb*4.; c+=texture2D(t,vUv-px).rgb+texture2D(t,vUv+px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv-vec2(px.x,-px.y)).rgb; gl_FragColor=vec4(c/8.,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
  mUp = pass(`uniform sampler2D t,b; uniform vec2 px; void main(){ vec3 c=vec3(0.); c+=texture2D(t,vUv+vec2(-px.x*2.,0.)).rgb+texture2D(t,vUv+vec2(px.x*2.,0.)).rgb+texture2D(t,vUv+vec2(0.,px.y*2.)).rgb+texture2D(t,vUv-vec2(0.,px.y*2.)).rgb; c+=2.*(texture2D(t,vUv+px).rgb+texture2D(t,vUv-px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv-vec2(px.x,-px.y)).rgb); gl_FragColor=vec4(c/12.*.9+texture2D(b,vUv).rgb,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() } });
  mFinal = pass(`uniform sampler2D t,b; uniform float time,hurt,low,desat,flash,shp; uniform vec2 px; uniform vec4 shk; uniform vec3 shadowTint, lightTint; uniform float expo;
    vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
    float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
    void main(){
      vec2 d=vUv-.5; float r=dot(d,d); vec2 uv=vUv;
      if(shk.w>0.){ vec2 q=(vUv-shk.xy)*vec2(px.y/px.x,1.); float e=length(q)+1e-4, w=smoothstep(.07,0.,abs(e-shk.z))*shk.w; uv-=q/e*w*vec2(px.x/px.y,1.); }
      vec2 ca=d*r*(.003+hurt*.05);
      vec3 c0=texture2D(t,uv).rgb, c=c0; if(hurt>.01||shp>0.){ c.r=texture2D(t,uv+ca).r; c.b=texture2D(t,uv-ca).b; }
      if(shp>0.){ vec3 s=min(texture2D(t,uv+vec2(px.x,0.)).rgb,3.)+min(texture2D(t,uv-vec2(px.x,0.)).rgb,3.)+min(texture2D(t,uv+vec2(0.,px.y)).rgb,3.)+min(texture2D(t,uv-vec2(0.,px.y)).rgb,3.); c=max(c+clamp(min(c0,3.)-s*.25,-.12,.12)*shp,0.); }
      c+=texture2D(b,uv).rgb*.55; c*=expo;
      float l=dot(c,vec3(.25,.6,.15)); c=mix(vec3(l),c,1.08-desat);
      l=dot(c,vec3(.3,.6,.1)); c=mix(aces(c),clamp(c*aces(vec3(l)).r/(l+1e-4),0.,1.),.35); l=dot(c,vec3(.3,.6,.1));
      c*=mix(shadowTint,lightTint,smoothstep(0.,.55,l)); c=mix(c,c*c*(3.-2.*c),.35);
      float vig=1.-smoothstep(.12,.62,r)*.85; c*=vig;
      float edge=smoothstep(.08,.5,r); float pulse=.65+.35*sin(time*5.);
      c=mix(c,vec3(.42,.02,.01)*(l+.25),edge*(hurt*.9+low*.75*pulse)); c+=flash;
      c=pow(max(c,0.),vec3(1./2.2)); c+=(h(vUv*917.+fract(time)*7.)-.5)*.02;
      gl_FragColor=vec4(c,1.); }`,
    { t: { value: null }, b: { value: null }, time: gfx.time, px: { value: new THREE.Vector2(1, 1) }, shk: { value: new THREE.Vector4() }, shp: { value: 0 }, hurt: { value: 0 }, low: { value: 0 }, desat: { value: 0 }, flash: { value: 0 }, expo: { value: 1.25 }, shadowTint: { value: new THREE.Color(.86, .98, 1.1) }, lightTint: { value: new THREE.Color(1.06, 1, .93) } });
  gfx.final = mFinal; makeNoise(); setTier(gfx.tier);
  addEventListener('resize', resize); return gfx;
}

export function setTier(i) {
  gfx.tier = Math.max(0, Math.min(2, i)); const t = T(), s = gfx.scene;
  gfx.renderer.shadowMap.enabled = t.shadow > 0; gfx.sun.castShadow = t.shadow > 0;
  if (gfx.sun.shadow.map) { gfx.sun.shadow.map.dispose(); gfx.sun.shadow.map = null; }
  if (t.shadow) gfx.sun.shadow.mapSize.set(t.shadow, t.shadow);
  const fit = (arr, n) => { while (arr.length > n) { const l = arr.pop(); s.remove(l); l.dispose(); } while (arr.length < n) { const l = new THREE.PointLight(0xff9040, 0, 13, 1.7); s.add(l); arr.push(l); } };
  fit(gfx.torchLights, t.torches); fit(gfx.fxLights, t.fx); gfx.fxLights.forEach(l => { l.userData.life = 0; l.intensity = 0; });
  s.traverse(o => { if (o.userData.hi) o.visible = gfx.tier > 0; if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => { if (m.userData.nrm) m.normalMap = gfx.tier > 0 ? m.userData.nrm : null; m.needsUpdate = true; }); });
  resize();
}

export function resize() {
  const w = innerWidth, h = innerHeight, t = T();
  const pr = Math.min(devicePixelRatio || 1, t.pr) * gfx.prScale;
  const W = Math.max(2, Math.round(w * pr)), H = Math.max(2, Math.round(h * pr));
  gfx.renderer.setPixelRatio(1); gfx.renderer.setSize(W, H, false); gfx.W = W; gfx.H = H;
  rt?.dispose(); chain.forEach(c => c.dispose()); chain = [];
  const type = gfx.half ? THREE.HalfFloatType : THREE.UnsignedByteType;
  rt = new THREE.WebGLRenderTarget(W, H, { type, samples: t.msaa, depthBuffer: true });
  let cw = W >> 2, ch = H >> 2; for (let i = 0; i < 4; i++) { chain.push(new THREE.WebGLRenderTarget(Math.max(2, cw), Math.max(2, ch), { type, depthBuffer: false })); cw >>= 1; ch >>= 1; }
  chain.push(new THREE.WebGLRenderTarget(chain[0].width, chain[0].height, { type, depthBuffer: false }), new THREE.WebGLRenderTarget(chain[1].width, chain[1].height, { type, depthBuffer: false }), new THREE.WebGLRenderTarget(chain[2].width, chain[2].height, { type, depthBuffer: false }));
  const c = gfx.camera; c.aspect = w / h; c.updateProjectionMatrix();
}
const blit = (m, to) => { quad.material = m; gfx.renderer.setRenderTarget(to); gfx.renderer.render(qScene, qCam); };

export function render() {
  const r = gfx.renderer; r.info.reset();
  r.setRenderTarget(rt); r.render(gfx.scene, gfx.camera);
  mBright.uniforms.t.value = rt.texture; mBright.uniforms.px.value.set(1 / rt.width, 1 / rt.height); blit(mBright, chain[0]);
  for (let i = 1; i < 4; i++) { mDown.uniforms.t.value = chain[i - 1].texture; mDown.uniforms.px.value.set(1 / chain[i - 1].width, 1 / chain[i - 1].height); blit(mDown, chain[i]); }
  let src = chain[3];
  for (let i = 2; i >= 0; i--) { const to = chain[4 + i]; mUp.uniforms.t.value = src.texture; mUp.uniforms.b.value = chain[i].texture; mUp.uniforms.px.value.set(.5 / src.width, .5 / src.height); blit(mUp, to); src = to; }
  const u = mFinal.uniforms; u.t.value = rt.texture; u.b.value = src.texture; u.hurt.value = gfx.hurt; u.low.value = gfx.lowLife; u.desat.value = gfx.desat; u.flash.value = gfx.flash; u.px.value.set(1 / rt.width, 1 / rt.height); u.shp.value = gfx.tier > 1 ? .7 : 0;
  const k = gfx.shk; if (k && k.t < k.l) { toScreen(k.x, .3, k.z, _o); const e = k.t / k.l; u.shk.value.set(_o.x / innerWidth, 1 - _o.y / innerHeight, k.r * (.15 + .85 * Math.sqrt(e)), .022 * (1 - e) ** 2); } else u.shk.value.w = 0;
  blit(mFinal, null);
}

// автоподстройка под скорость телефона
let acc = 0, n = 0, cool = 3;
export function adapt(dt, auto, onTier) {
  if (!auto || document.hidden) return; cool -= dt; if (dt > .2) return; acc += dt; n++;
  if (acc < 1.6) return; const ms = acc / n * 1000; acc = 0; n = 0; if (cool > 0) return;
  if (ms > 25) { if (gfx.prScale > .72) { gfx.prScale -= .14; resize(); } else if (gfx.tier > 0) { gfx.prScale = .9; setTier(gfx.tier - 1); onTier?.(); } cool = 3; }
}

export function updateCamera(dt, focus, snap) {
  const c = gfx.camera, asp = c.aspect; gfx.camTarget.lerp(focus, snap ? 1 : 1 - Math.exp(-7 * dt));
  const dist = (asp > 1.2 ? 23.5 : asp > .8 ? 25 : 28) * gfx.zoom, pitch = .9;
  const y = Math.sin(pitch) * dist, h = Math.cos(pitch) * dist;
  gfx.camPos.set(gfx.camTarget.x + Math.sin(CAM_YAW) * h, gfx.camTarget.y + y, gfx.camTarget.z + Math.cos(CAM_YAW) * h);
  gfx.shake = Math.max(0, gfx.shake - dt * 2.6); gfx.kick.multiplyScalar(Math.exp(-12 * dt));
  const s = gfx.shake * gfx.shake * .55 * (gfx.shakeOn === false ? 0 : 1), t = gfx.time.value * 38;
  c.position.copy(gfx.camPos).add(gfx.kick); c.position.x += Math.sin(t) * s; c.position.y += Math.sin(t * 1.3 + 2) * s; c.position.z += Math.cos(t * .9) * s;
  c.lookAt(gfx.camTarget.x, gfx.camTarget.y + .9, gfx.camTarget.z); c.updateMatrixWorld();
  gfx.heroV.value.copy(focus).setY(focus.y + 1).applyMatrix4(c.matrixWorldInverse);
  gfx.sun.target.position.copy(gfx.camTarget); gfx.sun.position.copy(gfx.camTarget).add(gfx.sunOff || (gfx.sunOff = new THREE.Vector3(-7, 16, 3))); gfx.sun.target.updateMatrixWorld();
  if (gfx.shk) gfx.shk.t += dt; gfx.hurt = Math.max(0, gfx.hurt - dt * 2); gfx.flash = Math.max(0, gfx.flash - dt * 3);
}
const _v = new THREE.Vector3(), _o = {};
export function toScreen(x, y, z, out) { _v.set(x, y, z).project(gfx.camera); out.x = (_v.x * .5 + .5) * innerWidth; out.y = (-_v.y * .5 + .5) * innerHeight; out.ok = _v.z < 1; return out; }

// ---------- шум ----------
function tileNoise(S, cells, seed) { // тайловый value-noise
  const g = new Float32Array(cells * cells); let s = seed; for (let i = 0; i < g.length; i++) { s = (s * 16807) % 2147483647; g[i] = s / 2147483647; }
  const o = new Float32Array(S * S); const sm = t => t * t * (3 - 2 * t);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const fx = x / S * cells, fy = y / S * cells, ix = fx | 0, iy = fy | 0, tx = sm(fx - ix), ty = sm(fy - iy), jx = (ix + 1) % cells, jy = (iy + 1) % cells; const a = g[iy * cells + ix], b = g[iy * cells + jx], c = g[jy * cells + ix], d = g[jy * cells + jx]; o[y * S + x] = (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty; }
  return o;
}
function fbm(S, c, oct, seed) { const o = new Float32Array(S * S); let a = .5, sum = 0; for (let i = 0; i < oct; i++) { const n = tileNoise(S, c << i, seed + i * 977); for (let k = 0; k < o.length; k++) o[k] += n[k] * a; sum += a; a *= .5; } for (let k = 0; k < o.length; k++) o[k] /= sum; return o; }
function voronoi(S, cells, seed, jit = .85) { // d1,d2, id
  const px = [], py = [], id = []; let s = seed; const R = () => (s = (s * 48271) % 2147483647) / 2147483647;
  for (let i = 0; i < cells * cells; i++) { px.push(.5 + (R() - .5) * jit); py.push(.5 + (R() - .5) * jit); id.push(R()); }
  const e = new Float32Array(S * S), I = new Float32Array(S * S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const fx = x / S * cells, fy = y / S * cells, ix = fx | 0, iy = fy | 0; let a = 9, b = 9, k = 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const q = ((iy + j + cells) % cells) * cells + (ix + i + cells) % cells; const dx = ix + i + px[q] - fx, dy = iy + j + py[q] - fy, d = Math.sqrt(dx * dx + dy * dy); if (d < a) { b = a; a = d; k = q; } else if (d < b) b = d; } e[y * S + x] = b - a; I[y * S + x] = id[k]; }
  return [e, I];
}
function dataTex(S, fn, srgb) { const d = new Uint8Array(S * S * 4); for (let i = 0; i < S * S; i++) { const c = fn(i); d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = c[3] ?? 255; } const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; }
function makeNoise() {
  const S = 256, a = fbm(S, 4, 6, 11), b = voronoi(S, 7, 5)[0], c = fbm(S, 32, 3, 77), d = fbm(S, 3, 3, 400);
  gfx.noise = { value: dataTex(S, i => [Math.min(255, Math.max(0, (a[i] - .5) * 2.4 + .5) * 255), Math.min(1, b[i] * 6) * 255, c[i] * 255, Math.min(1, Math.max(0, (d[i] - .5) * 2.2 + .5)) * 255]) };
}

// ---------- материалы ----------
// Карта нормалей: xy — нормаль, b — шероховатость (нижняя половина: камень, кожа, ткань; верхняя: металл). aAO — запечённое затенение углов
export const amb = { uAmS: { value: new THREE.Color(.2, .22, .25) }, uAmG: { value: new THREE.Color(.12, .07, .04) } };
const V_AO = '#include <common>\nattribute float aAO; varying float vAO;', V_AO2 = '#include <uv_vertex>\n vAO=aAO;';
const F_NT = `vec3 gNt=vec3(.5,.5,.4);
      #ifdef USE_NORMALMAP
      gNt=texture2D(normalMap,vNormalMapUv).xyz;
      #endif
      float gMet=smoothstep(.49,.53,gNt.z), gRg=gNt.z<.51?gNt.z*2.125:(gNt.z-.5255)*2.125;`;
const F_NRM = k => `
      #ifdef USE_NORMALMAP
      { vec3 q=vec3(gNt.xy*2.-1.,0.); q.xy*=${k}; q.z=sqrt(max(.1,1.-dot(q.xy,q.xy))); normal=normalize(tbn*q); }
      #endif
      if(!(dot(normal,normal)>.2)) normal=vec3(0.,0.,1.);`;
// вместо карты окружения: небо сверху, отсвет огня снизу; прямой свет тоже гаснет в щелях
const F_AO = `{ float ao=vAO; reflectedLight.indirectDiffuse*=ao; reflectedLight.directDiffuse*=mix(1.,ao,.72); reflectedLight.directSpecular*=min(1.,ao*ao*1.25);
      #ifdef USE_NORMALMAP
      vec3 V=normalize(vViewPosition), R=reflect(-V,normal); float ry=dot(R,viewMatrix[1].xyz), rg=material.roughness; vec3 F0=mix(vec3(.035),diffuseColor.rgb*1.5,metalnessFactor); float fr=pow(1.-max(0.,dot(normal,V)),5.);
      vec3 env=mix(uAmG,uAmS,smoothstep(-.6*rg-.15,.6*rg+.25,ry)); reflectedLight.indirectSpecular+=env*(F0+(max(vec3(1.-rg),F0)-F0)*fr)*(1.35-rg)*ao*ao*3.;
      #endif
      }`;
const NOISE_FN = `
uniform sampler2D uNoise; 
vec4 tri(vec3 p, vec3 n){ vec3 a=abs(n); a/=a.x+a.y+a.z; return texture2D(uNoise,p.zy)*a.x+texture2D(uNoise,p.xz)*a.y+texture2D(uNoise,p.xy)*a.z; }
float dith(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }`;

export function envMaterial(atlas, opt = {}) {
  const m = new THREE.MeshStandardMaterial({ map: atlas, roughness: opt.rough ?? .84, metalness: 0 }); if (opt.nrm) { m.userData.nrm = opt.nrm; if (gfx.tier > 0) m.normalMap = opt.nrm; }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNoise: gfx.noise, ...amb, uHeroV: gfx.heroV, uEmb: (gfx.ember ||= { value: new THREE.Color(0) }), uWet: (gfx.wallTint ||= { value: new THREE.Color(1, 1, 1) }), uGore: (gfx.gore ||= { value: 1 }) });
    s.vertexShader = s.vertexShader.replace('#include <common>', V_AO + 'varying vec3 vW;').replace('#include <uv_vertex>', V_AO2).replace('#include <project_vertex>', `#include <project_vertex>
      vec4 wp_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      wp_=instanceMatrix*wp_;
      #endif
      vW=(modelMatrix*wp_).xyz;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform sampler2D uNoise; uniform vec3 uHeroV,uEmb,uWet,uAmS,uAmG; uniform float uGore; varying float vAO; float gBl; float dith(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }`)
      .replace('#include <map_fragment>', `
      if(vW.y>.35){ vec3 p=-vViewPosition; if(p.z>uHeroV.z+.9){ float d=length(p.xy/-p.z-uHeroV.xy/-uHeroV.z)*-uHeroV.z; if(smoothstep(1.5,3.1,d)<dith(gl_FragCoord.xy)) discard; } }
      #include <map_fragment>
      ${F_NT}
      vec4 n1=texture2D(uNoise,vec2(vW.x-vW.z*.7+vW.y*.2,vW.z*.4+vW.y)*.105);
      diffuseColor.rgb*=uWet*mix(.66,1.28,n1.r)*mix(.6,1.,smoothstep(-.1,1.1,vW.y));
      gBl=smoothstep(.70,.84,n1.a)*(1.-smoothstep(.3,2.9,vW.y))*uGore; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.05,.004,.003),gBl*.8);`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n roughnessFactor=mix(max(gRg,mix(${opt.rmin ?? .72},.3,gMet)),.36,gBl);`).replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gMet*.8;')
      .replace('#include <normal_fragment_maps>', F_NRM('1.15')).replace('#include <aomap_fragment>', F_AO)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n totalEmissiveRadiance+=uEmb*(1.-smoothstep(0.,1.7,vW.y))*(.5+n1.r);`);
  };
  m.customProgramCacheKey = () => 'env7' + (opt.rmin ?? ''); return m;
}

export function charMaterial(atlas, o = {}) {
  const m = new THREE.MeshStandardMaterial({ map: atlas, roughness: .62, metalness: 0 });
  if (o.nrm) { m.userData.nrm = o.nrm; if (gfx.tier > 0) m.normalMap = o.nrm; }
  const u = m.userData.u = { uFlash: { value: 0 }, uEye: { value: new THREE.Color(o.eye ?? 0x000000) }, uTint: { value: new THREE.Color(o.tint ?? 0xffffff) }, uDis: { value: 0 }, uRim: { value: new THREE.Color(o.rim ?? 0x223344) }, uFrost: { value: 0 }, uFade: { value: 1 } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u, { uNoise: gfx.noise, ...amb });
    s.vertexShader = s.vertexShader.replace('#include <common>', V_AO + 'varying vec3 vO; varying vec3 vON;').replace('#include <uv_vertex>', V_AO2).replace('#include <begin_vertex>', '#include <begin_vertex>\n vO=position; vON=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO,vON; uniform float uFlash,uDis,uFrost,uFade; uniform vec3 uEye,uTint,uRim,uAmS,uAmG; varying float vAO; ${NOISE_FN}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      ${F_NT}
      bool eye=vMapUv.x>1.2; float dis=1.;
      if(uDis>0.){ dis=tri(vO*.42,vON).r*.6+tri(vO*1.3,vON).r*.4; if(dis<uDis) discard; } if(uFade<1.&&uFade<dith(gl_FragCoord.xy)) discard;
      if(eye) diffuseColor.rgb=vec3(.02); diffuseColor.rgb*=uTint;
      float lum=dot(diffuseColor.rgb,vec3(.33)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.45,.72,1.)*(lum*.8+.25),uFrost*.75);`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor=mix(gRg,.2,uFrost);`).replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gMet*.8;')
      .replace('#include <normal_fragment_maps>', F_NRM('1.')).replace('#include <aomap_fragment>', F_AO)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if(eye) totalEmissiveRadiance+=uEye; totalEmissiveRadiance+=diffuseColor.rgb*.15*vAO;
      float fz=1.-abs(dot(normal,normalize(vViewPosition))), rim=fz*fz*sqrt(fz)*(.45+.55*normal.y); totalEmissiveRadiance+=uRim*max(rim,0.)*vAO*1.25+uFlash*(diffuseColor.rgb*1.6+vec3(1.,.72,.5)*(.1+.9*fz*fz)*.6);
      if(uDis>0.) totalEmissiveRadiance+=vec3(3.,1.1,.25)*smoothstep(uDis+.09,uDis,dis)*uDis*1.3;`);
  };
  m.customProgramCacheKey = () => 'char7'; return m;
}

// ---------- земля: фото-текстуры, нормаль в rg, высота в b ----------
const cache = {};
export function groundTextures(kind) {
  if (cache[kind]) return cache[kind]; const L = new THREE.TextureLoader(), ps = []; const t = (n, srgb) => { let ok; ps.push(new Promise(r => ok = r)); const x = L.load(`assets/m/g_${n}.webp?v=7`, ok, undefined, ok); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = 4; if (srgb) x.colorSpace = THREE.SRGBColorSpace; return x; };
  const c = cache[kind] = { map: t(kind, true), nrm: t(kind + '_n') }; c.ready = Promise.all(ps); return c;
}
export function groundMaterial(kind, ao, size, o = {}) {
  const { map, nrm } = groundTextures(kind);
  const m = new THREE.MeshStandardMaterial({ map, normalMap: nrm, roughness: .88, metalness: 0, normalScale: new THREE.Vector2(1.15, 1.15) }); if (o.gt) m.color.setRGB(...o.gt);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNoise: gfx.noise, uTime: gfx.time, uAO: { value: ao }, uSz: { value: size }, uLava: { value: kind === 'abyss' ? 1 : 0 }, uLC: { value: new THREE.Vector3(...(o.lava || [3.4, .75, .1])) } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>', '#include <project_vertex>\n vW=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D uNoise,uAO; uniform float uTime,uLava,uSz; uniform vec3 uLC; float gAO; float gWet,gBl;')
      .replace('#include <map_fragment>', `#include <map_fragment>
      vec4 mac=texture2D(uNoise,vW.xz*.021), mac2=texture2D(uNoise,vW.zx*.057+.3), nt=texture2D(normalMap,vNormalMapUv); gAO=texture2D(uAO,vW.xz/uSz+.5).r; gAO*=mix(.55,1.,smoothstep(.0,.5,nt.b));
      diffuseColor.rgb*=mix(.5,1.5,mac.r*.6+mac2.r*.4);
      gWet=smoothstep(.56,.74,mac2.a*.7+mac.a*.3+(.5-nt.b)*.35); diffuseColor.rgb*=1.-gWet*.45;
      gBl=smoothstep(.70,.80,mac2.r+(.5-nt.b)*.16); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.045,.0035,.003),gBl*.82);
      float lava=uLava*smoothstep(.34,.12,nt.b)*smoothstep(.47,.64,mac.r*.55+mac2.a*.45);`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(mix(mix(.98,.8,nt.b),.3,gWet),.36,gBl);')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=gAO; reflectedLight.directDiffuse*=mix(1.,gAO,.85); reflectedLight.directSpecular*=gAO;')
      .replace('#include <normal_fragment_maps>', `vec3 mapN=vec3(nt.xy*2.-1.,0.); mapN.xy*=normalScale*(1.-max(gWet,gBl)*.7); mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy))); normal=normalize(tbn*mapN);`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance+=uLC*lava*(.55+.45*sin(uTime*1.3+mac.r*14.+vW.x*.4));');
  };
  m.customProgramCacheKey = () => 'ground8'; return m;
}
