// Запуск, титульный экран, главный цикл
import * as THREE from 'three';
import { G } from './state.js';
import { gfx, initGfx, render, updateCamera, setTier, adapt, resize, T } from './gfx.js';
import { A, loadAll, makeChar, weapon, Animator } from './assets.js';
import { fx, initFx, C, G as GR } from './fx.js';
import { initAudio, setSound, sfx, mood, audioDebug } from './audio.js';
import { Level } from './level.js';
import { CLASSES, SKILLS, TREE, genItem } from './data.js';
import { Foe } from './enemies.js'; import * as BLD from './build.js';
import { derive } from './player.js';
import { heroes, dropHero, MAXH, newSave, store, enterZone, clearZone, tick, delta } from './game.js';
import { UI, ui, I, buildHud, bindKeys, closePanel, openPanel } from './ui.js';
import { rnd, chance, angDiff, TAU } from './util.js';
import * as VN from './veins.js'; import * as STK from './stroke.js';
import { off, early, initOffline, update } from './offline.js';

const $ = s => document.querySelector(s), DBG = new URLSearchParams(location.search); const SKEY = 'diabloid.set';
G.set = Object.assign({ q: 'auto', snd: 1, mus: 1, shake: 1, vib: 1, salv: 0, ui: 1 }, (() => { try { return JSON.parse(localStorage.getItem(SKEY)); } catch { return {}; } })());
ui.applySet = () => { const o = G.set; document.documentElement.style.setProperty('--u', UI[o.ui] || .76); ui.home?.(); try { localStorage.setItem(SKEY, JSON.stringify(o)); } catch { } setSound(!!o.snd, !!o.mus); gfx.shakeOn = !!o.shake; const t = o.q === 'auto' ? null : +o.q; if (t !== null && t !== gfx.tier) { gfx.prScale = 1; setTier(t); } };
const fade = $('#fade'), wait = ms => new Promise(r => setTimeout(r, ms));
let tit = null;
async function through(a, b, fn) { fade.innerHTML = `<b></b><span></span>`; fade.children[0].textContent = a; fade.children[1].textContent = b; fade.classList.add('on'); await wait(380); await fn(); await Promise.race([wait(a ? 650 : 120), new Promise(r => fade.onclick = r)]); fade.classList.remove('on'); }
const TIPS = ['Перекат даёт миг неуязвимости. Катитесь сквозь удар, а не от него.', 'Потяните кнопку умения, чтобы прицелиться. Просто нажмите, и герой выберет цель сам.', 'Красная область на земле покажет, куда придётся удар.', 'Заполните шкалу под здоровьем босса, и он будет оглушён.', 'Камень поддержки можно вставить сразу в несколько умений.', 'Стрелка на краю карты ведёт к хранителю зоны.', 'Склянки пополняются за убийства.', 'Росчерк: в окне умения нарисуйте пальцем, как оно полетит. Углы, петли и спирали добавляют силу.', 'Жилы переносят силу одной вещи в другую. Кнопка в сумке, под героем.'];
ui.go = () => { const z = G.save.depth; const { n } = zoneName(); return through(n, TIPS[z % TIPS.length], () => { $('#panel').hidden = true; $('#hud').style.visibility = ''; enterZone(); if (z === 1 && !G.save.seen.start) tutorial(); }); };
import { zoneFor } from './data.js'; const zoneName = () => zoneFor(G.save.depth);
function endTitle() { mood.title = false; if (!tit) return; tit.heroes.forEach(h => gfx.scene.remove(h.obj)); tit = null; $('#title').hidden = true; }
ui.toTitle = () => through('', '', () => { $('#panel').hidden = true; $('#hud').hidden = true; $('#hud').style.visibility = ''; G.P?.dispose(); G.P = null; $('#o').getContext('2d').clearRect(0, 0, 9e3, 9e3); title(); });

function title() {
  clearZone(); G.mode = 'title'; mood.biome = 'grave'; mood.heat = 0; mood.boss = false; mood.title = true; gfx.lowLife = 0; gfx.hurt = 0; G.lvl = new Level('grave', { title: true }); const r = G.lvl.start, cx = r.wx, cz = r.wz; G.lvl.refresh(cx, cz, true); hs = heroes(); const sv = hs[0];
  const logs = new THREE.Group(), lg = new THREE.CylinderGeometry(.13, .16, 1.7, 7), lm = new THREE.MeshStandardMaterial({ color: 0x2c1d14, roughness: 1 }); for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(lg, lm); m.rotation.set(1.15, i / 5 * TAU, 0, 'YXZ'); m.position.set(cx + Math.sin(i / 5 * TAU) * .38, .32, cz + Math.cos(i / 5 * TAU) * .38); m.castShadow = true; logs.add(m); } G.lvl.group.add(logs);
  const mk = (cls, x, z, w, anim) => { const c = CLASSES[cls], o = makeChar(c.model, { rim: 0x3a4a5c }); o.userData.hr.add(weapon(w, {})); if (cls === 'war') o.userData.hl.add(weapon('shield_spikes', {})); o.position.set(cx + x, 0, cz + z); o.rotation.y = Math.atan2(-x, -z) + (x > 0 ? 1 : -.2); gfx.scene.add(o); const an = new Animator(o, false); an.play(anim); return { cls, obj: o, an, idle: anim }; };
  tit = { cx, cz, cls: sv?.cls || 'war', heroes: [mk('war', -2.5, .7, 'axe_1handed', 'Idle'), mk('ran', -.5, -2.5, 'crossbow_1handed', 'Idle_Combat'), mk('mag', 2.1, -1.3, 'staff', 'Idle')], t: 0, f: new THREE.Vector3(cx - .3, .7, cz - .6) }; tit.heroes.forEach(h => { h.obj.lookAt(cx + 5, 0, cz + 5.5); h.obj.rotation.x = h.obj.rotation.z = 0; }); gfx.heroLight.position.set(cx + 2.4, 3.6, cz + 2.8); gfx.heroLight.intensity = 30; titleUI('home'); $('#title').hidden = false;
}
const what = s => `${CLASSES[s.cls].name}, уровень ${s.lv}`, where = s => `${zoneFor(s.depth).n}, глубина ${s.depth}`;
let hs = [], view = 'home';
function titleUI(v = view) {
  view = v = hs.length ? v : 'new'; const el = $('#title'), s = hs[0], y = el.querySelector('.hl'), at = y && [y.scrollLeft, y.scrollTop]; let h;
  if (v === 'new') h = `<div class="pick">${Object.entries(CLASSES).map(([k, c]) => `<button data-c="${k}" class="${k === tit.cls ? 'on' : ''}" aria-pressed="${k === tit.cls}"><i class="m-${k}"></i><span>${c.name}</span></button>`).join('')}</div><p>${CLASSES[tit.cls].blurb}</p><div class="row"><button class="btn red" data-a="new">Начать игру</button>${s ? `<button class="btn q" data-a="${hs.length > 1 ? 'list' : 'home'}">Назад</button>` : ''}</div>`;
  else if (v === 'list') h = `<div class="hl scr">${hs.map(s => `<div class="hc"><button data-h="${s.id}"><i class="m-${s.cls}"></i><span><b>${s.name}</b><span>${what(s)}</span><small>${where(s)}</small></span></button><button class="del" data-del="${s.id}" aria-label="Удалить героя: ${s.name}"></button></div>`).join('')}</div><div class="row">${hs.length < MAXH ? '<button class="btn" data-a="fresh">Новый герой</button>' : ''}<button class="btn q" data-a="home">Назад</button></div>`;
  else h = `<div class="who"><h2>${s.name}</h2><p>${what(s)}<br>${where(s)}</p></div><div class="row"><button class="btn red" data-a="cont">Продолжить</button>${hs.length > 1 ? `<button class="btn q" data-a="list">Все герои: ${hs.length}</button>` : '<button class="btn q" data-a="list">Герои</button>'}</div>`;
  el.innerHTML = `<h1 class="logo">Diabloid</h1><div id="off"></div><div class="cls v-${v}">${h}</div>`; if (at && v === 'list') [el.lastChild.firstChild.scrollLeft, el.lastChild.firstChild.scrollTop] = at; offUI();
  el.onclick = e => { const b = e.target.closest('button'); if (!b) return; const d = b.dataset; initAudio(); if (d.a === 'upd') return update(); full(); if (d.a !== 'new' && d.a !== 'cont' && !d.h) sfx('ui');
    if (d.c) choose(d.c); else if (d.a === 'new') start(newSave(tit.cls)); else if (d.a === 'cont') start(hs[0]); else if (d.h) start(hs.find(s => s.id === d.h));
    else if (d.del) { titleUI(); const c = el.querySelector(`[data-del="${d.del}"]`).parentNode; c.classList.add('ask'); c.innerHTML = `<p>Удалить героя навсегда?</p><button class="btn red s" data-kill="${d.del}">Удалить</button><button class="btn q s" data-a="list">Оставить</button>`; }
    else if (d.kill) { dropHero(d.kill); hs = heroes(); if (hs[0]) tit.cls = hs[0].cls; titleUI(); } else if (d.a) { if (d.a === 'home' && hs[0]) tit.cls = hs[0].cls; titleUI(d.a === 'fresh' ? 'new' : d.a); } };
}
function offUI() { const e = $('#off'); if (e) e.innerHTML = off.fresh ? '<button class="btn s" data-a="upd">Обновить игру</button>' : `<span>${off.text}</span>`; } off.on = offUI;
function choose(c) { tit.cls = c; titleUI(); const h = tit.heroes.find(h => h.cls === c); h.an.play({ war: 'Taunt', ran: '2H_Ranged_Aiming', mag: 'Spellcast_Raise' }[c], { once: true, force: true, fade: .15 }); h.back = 1.5; fx.ring(h.obj.position.x, h.obj.position.z, 1.9, 0xe8843a, .5); }
function start(s) { navigator.storage?.persist?.().catch(() => { }); sfx('portal'); G.save = s; store(); through(zoneName().n, 'Глубина ' + s.depth, () => { endTitle(); enterZone(); buildHud(); ui.resizeOv(); if (s.depth === 1 && !s.seen.start) tutorial(); }); }
function full() { const d = document.documentElement; if (matchMedia('(pointer:coarse)').matches && !document.fullscreenElement && d.requestFullscreen) d.requestFullscreen({ navigationUI: 'hide' }).catch(() => { }); }
const touch = matchMedia('(pointer:coarse)').matches;
function tutorial() { const steps = [[touch ? 'Ведите пальцем в левой части экрана, чтобы идти' : 'WASD — идти, левая кнопка мыши — бить', () => G.t0 && Math.hypot(G.P.x - G.t0.x, G.P.z - G.t0.z) > 3], [touch ? 'Держите большую кнопку справа, чтобы бить ближайшего врага' : 'Держите левую кнопку мыши рядом с врагом', () => G.save.kills > 1], [touch ? 'Малые кнопки — умения. Нажмите или потяните, чтобы прицелиться' : 'Клавиша 1 — умение, пробел — перекат', () => G.P.cds[1] > 0 || G.P.cds[2] > 0], ['Найдите хранителя: стрелка на карте укажет путь', () => (G.hintT = (G.hintT || 0) + 1) > 330]]; let i = 0; G.t0 = null; setTimeout(() => { if (!G.P) return; G.t0 = { x: G.P.x, z: G.P.z }; const lv = G.lvl; ui.hint(steps[0][0]); G.tut = () => { if (G.lvl !== lv || G.mode === 'title') { ui.hint(''); G.tut = null; return; } if (steps[i][1]()) { i++; if (i >= steps.length) { ui.hint(''); G.tut = null; } else ui.hint(steps[i][0]); } }; }, 1500); }

const foc = new THREE.Vector3(), _t = new THREE.Vector3(); let prev = 0, still = ''; // под непрозрачным окном бой не перерисовываем: телефон быстрее отвечает на нажатия
export function step(dt) {
  const raw = dt; gfx.time.value += dt; if (tit) { tit.t += dt; const a = tit.t * .1; const port = innerHeight > innerWidth, ch = tit.heroes.find(h => h.cls === tit.cls).obj.position; tit.k ||= tit.f.clone(); _t.copy(tit.f).lerp(ch, port ? .82 : .22).setY(tit.f.y); tit.k.lerp(_t, 1 - Math.exp(-3.5 * dt)); foc.copy(tit.k); foc.x += Math.sin(a) * .3; foc.z -= Math.sin(a) * .3; gfx.zoom = port ? .66 : .52; updateCamera(dt, foc, tit.t < .1); const c = gfx.camera; c.position.set(foc.x + 6.6 * (gfx.zoom / .52), 3.4, foc.z + 7.8 * (gfx.zoom / .52)); c.lookAt(foc.x, port ? .75 : 1.0, foc.z); c.updateMatrixWorld(); gfx.heroV.value.set(0, 0, -.5); tit.heroes.forEach(h => { if (h.back && (h.back -= dt) <= 0) h.an.play(h.idle, { fade: .4 }); h.an.update(dt); h.obj.userData.u.uRim.value.set(h.cls === tit.cls ? 0x8a5a34 : 0x2a3642); }); G.t += dt; if (chance(dt * 22)) fx.p({ x: tit.cx + rnd(-.4, .4), y: .8, z: tit.cz + rnd(-.4, .4), vx: rnd(-.5, .5), vz: rnd(-.5, .5), vy: rnd(1.6, 3.6), c: C.fire, s: .07, l: rnd(.8, 1.8), dr: .3, i: 3 }); G.lvl.updateLights(dt, tit.cx, tit.cz); G.lvl.mist.position.set(tit.cx, .5, tit.cz); fx.update(dt); fx.flush(tit.heroes.map(h => ({ x: h.obj.position.x, z: h.obj.position.z, r: .5, obj: h.obj }))); render(); return; }
  if (!G.P || !G.lvl) return; if (G.mode === 'pause') { const c = $('#panel').className, k = innerWidth + 'x' + innerHeight + c; if (c === 'dim' || still !== k) { still = k; render(); } return; } still = ''; if (G.stop > 0) { G.stop -= dt; dt *= .06; } if (G.slowT > 0) { G.slowT -= dt; dt *= .32; } gfx.zoom += ((G.boss ? 1.14 : 1) - gfx.zoom) * Math.min(1, raw * 1.5); G.tut?.(); if (G.mode === 'dead') gfx.desat = Math.min(.85, gfx.desat + raw * .7);
  tick(dt, I); foc.set(G.P.x + G.P.mv.x * .9, 0, G.P.z + G.P.mv.z * .9); updateCamera(raw, foc); ui.frame(raw); fx.flush([G.P, ...G.foes.filter(f => !f.dead)]); render();
}
function loop(t) { requestAnimationFrame(loop); const dt = Math.min(.05, (t - prev) / 1000 || .016), real = (t - prev) / 1000; prev = t; if (G.manual) return; try { step(dt); } catch (e) { if (!G.err) { G.err = e; console.error(e); } } adapt(real, G.set.q === 'auto' && G.mode === 'play'); }

async function boot() {
  const bar = $('#bootbar'); if (await early()) return; try {
    const t = G.set.q === 'auto' ? (/iPhone|iPad|Macintosh/.test(navigator.userAgent) || (navigator.deviceMemory || 4) >= 6 ? 2 : 1) : +G.set.q; gfx.tier = DBG.has('q') ? +DBG.get('q') : t; initGfx($('#c')); await loadAll(p => bar.style.width = p * 100 + '%'); await Promise.all(['400 20px "Forum"', '500 16px "Alegreya Sans"', '800 16px "Alegreya Sans"', '700 60px "Grenze Gotisch"'].map(f => document.fonts.load(f, 'Ая Dd').catch(() => { }))); initFx(); ui.applySet(); bindKeys(); title(); ui.resizeOv(); addEventListener('resize', ui.resizeOv); if (DBG.has('debug')) Object.defineProperties(window, Object.getOwnPropertyDescriptors({ Foe, B: BLD, genItem, G, gfx, fx, I, step, start, newSave, ui, openPanel, closePanel, VN, STK, enterZone, A, THREE, TREE, drv: derive, dlt: it => { const d = delta(it, it.slot); return d.dps + d.ehp; }, sfx, mood, setSound, audioDebug, get skl() { return SKILLS[G.save.cls]; } })); requestAnimationFrame(loop); await wait(150); const b = $('#boot'); b.style.opacity = 0; setTimeout(() => b.remove(), 700); if (!DBG.has('debug') || DBG.has('sw')) initOffline();
  } catch (e) { console.error(e); $('#bootmsg').textContent = /webgl/i.test(e.message) ? 'Браузер не дал включить 3D-графику. Откройте игру в свежем Safari или Chrome.' : 'Не удалось загрузить игру. Проверьте связь и обновите страницу. (' + e.message + ')'; }
}
document.addEventListener('visibilitychange', () => { if (document.hidden) { store(); if (G.mode === 'play' && !DBG.has('debug')) openPanel('set'); } else initAudioIf(); }); const initAudioIf = () => { if (G.save) initAudio(); }; document.addEventListener('contextmenu', e => e.preventDefault()); document.addEventListener('gesturestart', e => e.preventDefault()); document.addEventListener('touchmove', e => { if (!e.target.closest?.('.scr,button,a')) e.preventDefault(); }, { passive: false });
boot();
