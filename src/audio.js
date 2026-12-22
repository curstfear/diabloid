// Звук: записанные спрайты (assets/sfx, сборка tools/build-sfx.py), фон областей и музыка из зацикленных файлов
import { G } from './state.js';
export const snd = { on: true, music: true };
export const mood = { biome: 'grave', heat: 0, boss: false, title: false };
const SFXV = 1, AMBV = 1, MUSV = .7, DIR = 'assets/';
let ac, sb, ab, am, mb, mlp, duck, meta, tracks; const bufs = {}, last = {}, lastV = {}, voices = [];
const vis = () => typeof document === 'undefined' || !document.hidden, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), to = (p, v, tau, t = ac.currentTime) => { p.cancelScheduledValues(t); p.setTargetAtTime(v, t, tau); };
const node = (g, dst) => { const n = ac.createGain(); n.gain.value = g; n.connect(dst); return n; };

export function initAudio() {
  if (ac) { if (ac.state !== 'running' && vis()) ac.resume()?.catch?.(() => { }); return; }
  try { ac = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); } catch { return; }
  const lim = ac.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 6; lim.ratio.value = 14; lim.attack.value = .002; lim.release.value = .16; lim.connect(ac.destination);
  sb = node(snd.on ? SFXV : 0, lim); ab = node(snd.on ? AMBV : 0, lim); am = node(1, ab);
  mb = node(snd.music ? MUSV : 0, lim); duck = node(1, mb); mlp = ac.createBiquadFilter(); mlp.type = 'lowpass'; mlp.frequency.value = 20000; mlp.Q.value = .4; mlp.connect(duck);
  if (ac.state !== 'running') ac.resume()?.catch?.(() => { }); load(); setInterval(tick, 200);
}
export function setSound(on, music) { snd.on = on; snd.music = music; if (ac) { to(sb.gain, on ? SFXV : 0, .05); to(ab.gain, on ? AMBV : 0, .1); to(mb.gain, music ? MUSV : 0, .15); } }

// ---------- загрузка ----------
const get = async (u, k = 'arrayBuffer') => { const r = await fetch(DIR + u); if (!r.ok) throw r.status; return r[k](); };
const dec = (c, a) => new Promise((ok, no) => { const p = c.decodeAudioData(a, ok, no); p?.catch?.(() => { }); });
// музыка и фон хранятся в 32 кГц: на треть меньше памяти телефона
const lo = async u => { const a = await get(u); let c = ac; try { c = new OfflineAudioContext(2, 1, 32000); return await dec(c, a.slice(0)); } catch { return dec(ac, a); } };
// декодеры по-разному срезают начало mp3, поэтому сдвиг ищем по щелчку-метке
const mark = b => { const d = b.getChannelData(0), n = Math.min(d.length, b.sampleRate * .25 | 0); let m = 0, k = 0; for (let i = 0; i < n; i++) { const q = Math.abs(d[i]); if (q > m) { m = q; k = i; } } return k / b.sampleRate - meta.mark; };
async function load() {
  get('music/music.json', 'json').then(j => tracks = j).catch(() => tracks = {});
  try { meta = await get('sfx/sfx.json', 'json'); } catch { return; }
  for (const f of [...new Set(Object.values(meta.sfx).map(s => s.f))]) try { const b = await dec(ac, await get(`sfx/${f}.mp3`)); bufs[f] = { b, off: mark(b) }; } catch { }
}

// ---------- эффекты ----------
// GAP: реже этого один звук не повторяется; MAXV: сколько копий звучит сразу; FIX: без случайной высоты
const GAP = { hit: .04, crit: .06, step: .16, stepg: .16, swing: .06, boom: .07, ice: .09, zap: .08, slam: .07, roar: .4, roarBoss: .6, cry: .4, hurt: .09, hurtv: 1.6, wake: 9, hitfire: .12, hitcold: .12, hitlight: .12, spark: .06, bones: .05, orb: .06, portal: .5, summon: .5 };
const MAXV = { hit: 4, crit: 3, bones: 4, boom: 4, slam: 4, step: 2, stepg: 2, roar: 2, spark: 4, wake: 1, ui: 2, swing: 3, orb: 3, drop2: 3 }, FIX = { drop3: 1, level: 1, bell: 1, die: 1, bossDie: 1, heart: 1 }, DUCK = { roarBoss: .5, level: .45, drop3: .35, bell: .4, die: .3, bossDie: .4, cry: .7, roar: .75 };
const ALL = 26;
export function sfx(n, v = 1, x, z) {
  if (!ac || !snd.on || !meta || ac.state !== 'running') return; if (n === 'step' && (mood.amb || mood.biome) === 'grave' && meta.sfx.stepg) n = 'stepg';
  const d = meta.sfx[n], s = d && bufs[d.f]; if (!s) return; const t = ac.currentTime; if (last[n] !== undefined && t - last[n] < (GAP[n] ?? .03)) return;
  let g = v, pan = 0; if (x !== undefined && G.P) { const dx = x - G.P.x, dz = z - G.P.z, r = Math.hypot(dx, dz); if (r > 34) return; const q = Math.max(0, r - 5) / 10; g /= 1 + q * q; pan = clamp((dx - dz) * .7071 / 13, -1, 1) * .75; } if (g < .02) return;
  last[n] = t; for (let i = voices.length - 1; i >= 0; i--) if (voices[i].end <= t) voices.splice(i, 1);
  const same = voices.filter(o => o.n === n); if (same.length >= (MAXV[n] || 3)) drop(same[0], t); else if (voices.length >= ALL) { let w = voices[0]; for (const o of voices) if (o.g < w.g) w = o; if (w.g > g) return; drop(w, t); }
  let k = Math.random() * d.v.length | 0; if (d.v.length > 1 && k === lastV[n]) k = (k + 1) % d.v.length; lastV[n] = k; const [at, len] = d.v[k], rate = FIX[n] ? 1 : .94 + Math.random() * .12;
  try {
    const o = ac.createBufferSource(), a = ac.createGain(); o.buffer = s.b; o.playbackRate.value = rate; a.gain.value = g; o.connect(a); if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; a.connect(p); p.connect(sb); } else a.connect(sb);
    o.start(t, Math.max(0, at + s.off), len + .02); voices.push({ n, o, a, g, end: t + len / rate + .02 }); o.onended = () => a.disconnect();
    if (DUCK[n] && g > .4) { const p = duck.gain; p.cancelScheduledValues(t); p.setTargetAtTime(DUCK[n], t, .06); p.setTargetAtTime(1, t + len * .5, .55); }
  } catch { }
}
function drop(v, t) { voices.splice(voices.indexOf(v), 1); try { v.a.gain.setTargetAtTime(0, t, .012); v.o.stop(t + .06); } catch { } }

// ---------- фон области ----------
let amb = null, ambK = null;
function ambience() {
  const q = mood.amb || mood.biome, k = snd.on && meta?.amb[q] ? q : null; if (k === ambK) return; ambK = k; const old = amb; amb = null; if (old) { to(old.g.gain, 0, .5); old.o.stop(ac.currentTime + 2.5); } if (!k) return;
  lo(`sfx/amb_${k}.mp3`).then(b => { if (ambK !== k) return; const [s, len] = meta.amb[k], off = mark(b), o = ac.createBufferSource(), g = node(0, am); o.buffer = b; o.loop = true; o.loopStart = s + off; o.loopEnd = s + off + len; o.connect(g); o.start(0, s + off + Math.random() * len); to(g.gain, 1, 1.2); o.onended = () => g.disconnect(); amb = { o, g }; }).catch(() => { });
}

// ---------- музыка ----------
// колода = основа области и боевой слой с общей точкой отсчёта; следующая копия файла ложится ровно через loop секунд поверх хвоста
let deck = null, want = null, fetchId = 0, pre = null; const FADE = 2.5;
function layer(dk, key, buf, gain) { const T = tracks[key]; return { key, buf, loop: T.loop, g: node(gain, dk.g), v: T.gain ?? 1, i: Math.max(0, Math.floor((ac.currentTime - dk.t0) / T.loop)), src: new Set() }; }
function plan(dk) {
  const now = ac.currentTime; for (const l of dk.lay) for (; ;) {
    const t = dk.t0 + l.i * l.loop; if (t > now + 1.2) break; const late = Math.max(0, now + .03 - t); l.i++; if (late >= l.buf.duration - .05) continue;
    const o = ac.createBufferSource(); o.buffer = l.buf; const e = ac.createGain(); if (late) { e.gain.setValueAtTime(0, t + late); e.gain.linearRampToValueAtTime(1, t + late + .05); } o.connect(e); e.connect(l.g); o.start(t + late, late); l.src.add(o); o.onended = () => { l.src.delete(o); e.disconnect(); };
  }
}
function retire(dk, f = FADE) { const t = ac.currentTime, p = dk.g.gain; p.cancelScheduledValues(t); p.setValueAtTime(p.value, t); p.linearRampToValueAtTime(0, t + f); setTimeout(() => { for (const l of dk.lay) { l.src.forEach(o => { try { o.stop(); } catch { } }); l.buf = null; } dk.lay = []; dk.g.disconnect(); }, f * 1000 + 200); }
async function change(k) {
  want = k; const id = ++fetchId; if (!k) { if (deck) retire(deck, 1); deck = null; return; } let b; try { b = await lo('music/' + tracks[k].file); } catch { if (id === fetchId && deck) { retire(deck); deck = null; } return; } if (id !== fetchId) return;
  const old = deck, t = ac.currentTime, dk = deck = { key: k, t0: t + .08, g: node(0, mlp), lay: [] }; dk.lay.push(layer(dk, k, b, tracks[k].gain ?? 1)); const p = dk.g.gain; p.setValueAtTime(0, t); p.linearRampToValueAtTime(1, t + (old ? FADE : 1.6)); if (old) retire(old); plan(dk);
  const f = k + '_fight'; if (!tracks[f]) return; try { b = await lo('music/' + tracks[f].file); } catch { return; } if (deck !== dk) return; dk.fight = layer(dk, f, b, 0); dk.lay.push(dk.fight); plan(dk);
}

// ---------- раз в 200 мс: что должно играть, слои, сердцебиение ----------
let beat = 0, lp = 0, hot = -1;
function tick() {
  if (!ac || ac.state !== 'running' || !vis()) return; const t = ac.currentTime; ambience();
  if (tracks) {
    const k = !snd.music ? null : mood.title && tracks.title ? 'title' : mood.boss && tracks.boss ? 'boss' : tracks[mood.biome] ? mood.biome : null; if (k !== want) change(k); if (deck) plan(deck);
    if (snd.music && G.zone?.boss && tracks.boss && pre !== G.lvl && deck && !mood.boss) { pre = G.lvl; fetch(DIR + 'music/' + tracks.boss.file).then(r => r.arrayBuffer()).catch(() => { }); } // бой с боссом начнётся без задержки
    if (deck?.fight) { const h = clamp((mood.heat - .22) / .4), q = h * h * (3 - 2 * h); if (Math.abs(q - hot) > .01 || deck.fight.hot === undefined) { to(deck.fight.g.gain, q * deck.fight.v, q > hot || deck.fight.hot === undefined ? .5 : 1.7); hot = q; deck.fight.hot = 1; } }
  }
  const m = G.mode === 'pause' ? 750 : G.mode === 'dead' ? 1100 : 20000; if (m !== lp) { lp = m; to(mlp.frequency, m, m > 9e3 ? .35 : .18); to(am.gain, m > 9e3 ? 1 : .5, .3); }
  const P = G.P, h = P && G.mode === 'play' && !P.dead ? P.hp / P.S.life : 1; if (h < .3 && h > 0 && t > beat) { beat = t + .72 + h * 1.3; sfx('heart', .75 + (.3 - h) * 1.2); }
}

if (typeof document !== 'undefined') {
  for (const e of ['pointerup', 'touchend', 'keydown']) document.addEventListener(e, () => initAudio(), { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume()?.catch?.(() => { }); });
}
export const audioDebug = () => ({ ac, sb, mb, ab, am, bufs, meta, tracks, deck, want, voices, amb, ambK, mlp, duck });
