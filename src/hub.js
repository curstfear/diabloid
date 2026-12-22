// Окна лагеря: разговор и задания, кузнец, тайник, выбор дороги, финал
import { G, mlvl } from './state.js';
import { sfx } from './audio.js';
import { art } from './iconart.js';
import { ui, cell, card, showPanel, closePanel, resLine, xBtn } from './ui.js';
import { ACTS, NZ, PER, ROM, NPC, QUESTS, Q, qs, questsOf, goal, giver, rewardText, zoneFor, actOf, first, where, ORBN, plural } from './campaign.js';
import { SUPPORTS, ORBS, SLOTS, RARITY, genItem, forWhom, canWear } from './data.js';
import { store, claim, choices, marks, stashList, stashPut, stashTake, STASH, BAG, pathOptions, descend } from './game.js';
import { BRES } from './enemies.js';

let H = null; const HR = '<i class="hr"></i>';
const frame = (t, sub, body, cls = '') => showPanel(`<div class="hbar"><h2>${t}</h2><span>${sub}</span>${xBtn}</div><div class="body ${cls}">${body}</div>`, 'hub');
const redraw = () => { const y = document.querySelector('#panel .scr')?.scrollTop || 0; ({ talk, stash, way, forge })[H.k](); const e = document.querySelector('#panel .scr'); if (e) e.scrollTop = y; };

// ---------- разговор ----------
ui.talk = npc => { H = { k: 'talk', npc, pick: null }; const s = G.save, a = Math.min(5, actOf(s.prog)); H.hi = s.done && qs(s, 'm6') === 3 ? 'Печати целы, мир спит. А внизу опять кто-то скребётся. Спуск без дна открыт, если тебе скучно.' : null; if (npc === 'elder' && !s.seen['act' + a]) { s.seen['act' + a] = 1; H.hi = ACTS[a].hi; store(); } talk(); };
function talk() {
  const s = G.save, n = NPC[H.npc], l = questsOf(s, H.npc), rank = q => [1, 2, 0][qs(s, q.id)] ?? 3; l.sort((a, b) => rank(a) - rank(b));
  const one = q => { const k = qs(s, q.id), ch = k === 2 ? choices(q) : null; return `<div class="q s${k}"><div><h3>${q.n}</h3><p>${k === 2 ? q.ok : k ? q.g + (q.c ? `, ${s.q[q.id].c || 0} из ${q.c}` : '') + '. ' + place(q) : q.ask}</p><p class="rw">Награда: ${rewardText(q.rw)}</p>${ch ? `<div class="ch">${ch.map((it, i) => it.st ? cell(it, null, 0, H.pick?.q === q && H.pick.i === i).replace('data-i=', `data-hc="${q.id}:${i}" data-x=`) : `<button class="gm ${H.pick?.q === q && H.pick.i === i ? 'on' : ''}" data-hc="${q.id}:${i}" style="--c:${SUPPORTS[it.sup].c}">${art('gem:' + it.sup)}<b>${SUPPORTS[it.sup].n}</b><span>${SUPPORTS[it.sup].d((s.sup[it.sup] || 0) + 1)}</span></button>`).join('')}</div>` : ''}</div>${k === 1 ? '' : `<button class="btn ${k ? 'red' : ''}" data-ha="${k ? 'claim' : 'take'}:${q.id}" ${ch && H.pick?.q !== q ? 'disabled' : ''}>${k ? ch && H.pick?.q !== q ? 'Выберите' : 'Забрать' : 'Берусь'}</button>`}</div>`; };
  const shop = H.npc === 'smith' ? '<button class="btn" data-ha="forge">Заказать вещь</button>' : '', it = H.pick && choices(H.pick.q)?.[H.pick.i];
  frame(n.n, n.r, `<div class="tk scr"><p class="say">${H.hi || (l.some(q => qs(s, q.id) !== 1) ? 'Есть разговор.' : n.idle)}</p>${shop ? `<div class="row">${shop}</div>` : ''}${l.map(one).join('')}</div>${it?.st ? card(it, null, `<button class="btn s" data-ha="claim:${H.pick.q.id}">Забрать</button>`) : ''}`);
}
const place = q => `${zoneFor(q.z).n}, ${where(q.z)}`;

// ---------- кузнец ----------
const COST = { 1: ['spark', 4], 2: ['chaos', 4] }, SWAP = [['spark', 6, 'chaos'], ['chaos', 5, 'crown']], num = (o, n) => `${n} ${plural(n, ORBN[o])}`;
function forge() {
  const s = G.save, r = H.r ||= 1, [o, c] = COST[r], ok = s.orbs[o] >= c && s.bag.length < BAG;
  frame('Кузня', 'Горд', `<div class="tk scr"><p class="say">Вещь выйдет под вашего героя, сила зависит от пройденного пути.</p>
  <div class="seg">${[1, 2].map(k => `<button data-ha="rar:${k}" class="${r === k ? 'on' : ''}">${RARITY[k].n.replace('ий', 'ая')}: ${num(...COST[k])}</button>`).join('')}</div>
  <div class="fg">${Object.entries(SLOTS).filter(([k]) => k !== 'ring2').map(([k, n]) => `<button data-ha="make:${k}" ${ok ? '' : 'disabled'}>${art({ weapon: 'crossed-swords', helm: 'visored-helm', chest: 'breastplate', gloves: 'gauntlet', boots: 'metal-boot', amulet: 'gem-pendant', ring: 'ring' }[k])}<span>${n}</span></button>`).join('')}</div>
  <div class="ob">${Object.entries(ORBS).map(([k, v]) => `<span style="color:${v.c}">${art('orb:' + k)}<b>${s.orbs[k]}</b></span>`).join('')}${SWAP.map(([a, n, b], i) => `<button class="btn s q" data-ha="swap:${i}" ${s.orbs[a] >= n ? '' : 'disabled'}>${num(a, n)} на ${num(b, 1)}</button>`).join('')}</div></div>${H.it ? card(H.it, null, '<button class="btn s" data-ha="unit">Хорошо</button>') : ''}`);
}

// ---------- тайник ----------
ui.stash = () => { H = { k: 'stash', it: null }; stash(); };
function stash() {
  const s = G.save, l = stashList(), g = (a, max, side) => a.map(it => cell(it, null, 0, H.it === it.id).replace('data-i=', `data-hs="${side}" data-i=`)).join('') + cell(null).repeat(Math.max(0, max - a.length));
  const it = H.it && [...s.bag, ...l].find(x => x.id === H.it), inBag = it && s.bag.includes(it);
  frame('Тайник', 'Общий для всех ваших героев', `<div class="two"><div class="bagw"><h3>Сумка <span>${s.bag.length}/${BAG}</span></h3><div class="bag scr">${g(s.bag, BAG, 'b')}</div></div><div class="bagw"><h3>Тайник <span>${l.length}/${STASH}</span></h3><div class="bag scr">${g(l, STASH, 's')}</div></div></div>${it ? card(it, null, `<button class="btn s" data-ha="${inBag ? 'put' : 'get'}">${inBag ? 'Положить' : 'Забрать'}</button>`, inBag ? 'r' : 'l') : ''}`, 'st');
}

// ---------- дорога ----------
ui.way = () => { const s = G.save; H = { k: 'way', a: Math.min(s.prog > NZ ? 6 : 5, actOf(s.prog)) }; way(); };
function way() {
  const s = G.save, deep = s.prog > NZ, tabs = ACTS.map((a, i) => [ROM[i], first(i) <= s.prog]).concat(deep ? [['Без дна', true]] : []); let rows;
  if (H.a < 6) rows = [0, 1, 2, 3, 4].map(i => first(H.a) + i).map(d => { const z = zoneFor(d), open = d <= s.prog, q = QUESTS.filter(q => q.z === d && [1].includes(qs(s, q.id))); return `<button data-ha="zone:${d}" ${open ? '' : 'disabled'} class="${d === s.prog ? 'now' : ''}"><i>${z.boss ? art('crowned-skull') : d}</i><span><b>${open ? z.n : 'Дальше пока не пройти'}</b>${q.length && open ? `<em>${q.map(q => q.n).join(', ')}</em>` : d < s.prog ? '<em class="ok">Пройдено</em>' : open ? '<em>Вы дошли сюда</em>' : ''}</span></button>`; });
  else { const top = Math.max(s.best, NZ + 1); rows = [top, top - 1, top - 2, top - 5, top - 10].filter(d => d > NZ).map(d => `<button data-ha="zone:${d}" class="${d === top ? 'now' : ''}"><i>${zoneFor(d).boss ? art('crowned-skull') : d - NZ}</i><span><b>${zoneFor(d).n}</b><em>Ступень ${d - NZ}</em></span></button>`); }
  frame('Дорога', H.a < 6 ? `Акт ${ROM[H.a]}. ${ACTS[H.a].n}` : 'Спуск без дна', `<div class="wt">${tabs.map(([n, o], i) => `<button data-ha="act:${i}" class="${H.a === i ? 'on' : ''}" ${o ? '' : 'disabled'}>${n}</button>`).join('')}</div>${G.away ? `<button class="btn bk" data-ha="back">Вернуться: ${G.away.zone.n}</button>` : ''}<div class="wz scr">${rows.join('')}</div>`, 'wy');
}
ui.paths = d => { const o = ui.po = pathOptions(), z = zoneFor(d), n = ['Прямой путь', 'Тёмный путь', 'Проклятый путь'], i = ['stairs', 'burning-skull', 'crowned-skull']; ui.pd = d; showPanel(`<div class="paths scr"><h2>${z.n}</h2><p>${z.boss ? '<em>Впереди босс.</em> ' : ''}${where(d)}. Чем опаснее путь, тем богаче добыча.</p><p class="bres">${resLine(BRES[z.b])}</p><div class="pl">${o.map((p, k) => `<button data-path="${k}" class="g${k}"><span class="gi">${art(i[k])}</span><span class="gt"><b>${n[k]}</b>${p.mods.map(m => `<span>${m.n}</span>`).join('') || '<span class="no">Без испытаний</span>'}${p.q ? `<em>Редкость добычи +${p.q}%</em>` : ''}</span></button>`).join('')}</div><div class="row">${G.town ? '' : '<button class="btn" data-ha="town">В лагерь</button>'}<button class="btn q" data-a="close">${G.town ? 'Остаться' : 'Ещё осмотреться'}</button></div></div>`, 'way', true); };

// ---------- финал ----------
ui.ending = () => { const s = G.save, h = Math.floor(s.time / 3600), m = Math.round(s.time % 3600 / 60); sfx('level'); showPanel(`<div class="end scr"><h2>Имя стёрто</h2>${HR}<p>Безымянный рассыпался, и никто не смог вспомнить, как он выглядел. Мёртвые легли там, где стояли. Над погостом впервые за сто лет запел петух, хотя петухов здесь давно нет.</p><p>Лазарь запишет в книгу одно имя: <b>${s.name}</b>.</p><div class="es"><span>Время<b>${h ? h + ' ч ' : ''}${m} мин</b></span><span>Уровень<b>${s.lv}</b></span><span>Убито<b>${s.kills}</b></span><span>Смертей<b>${s.deaths}</b></span></div><p class="dn">Открыт спуск без дна: зоны, которые не кончаются и становятся всё злее. Дорога туда в лагере, у путевого камня.</p><div class="row"><button class="btn red" data-ha="town">В лагерь</button></div></div>`, 'dim fin', false); };

G.hubClick = (d, t) => {
  if (d.hc) { const [id, i] = d.hc.split(':'), p = { q: Q[id], i: +i }; H.pick = H.pick?.q === p.q && H.pick.i === p.i ? null : p; sfx('ui'); redraw(); return true; } if (d.hs) { H.it = H.it === d.i ? null : d.i; sfx('ui'); redraw(); return true; } if (!d.ha) { if (d.a === 'unsel' && H) { H.pick = H.it = null; redraw(); return true; } return false; }
  const s = G.save, [a, v] = d.ha.split(':');
  if (a === 'take') { s.q[v] = { s: 1 }; sfx('equip'); marks(); store(); redraw(); }
  else if (a === 'claim') { if (claim(Q[v], H.pick?.i)) { H.pick = null; G.P.stats(); redraw(); } }
  else if (a === 'forge') { sfx('ui'); H = { k: 'forge', r: 1 }; redraw(); } else if (a === 'rar') { sfx('ui'); H.r = +v; H.it = null; redraw(); } else if (a === 'unit') { H.it = null; redraw(); }
  else if (a === 'make') { const [o, c] = COST[H.r]; if (s.orbs[o] < c || s.bag.length >= BAG) return true; s.orbs[o] -= c; const it = genItem(Math.max(1, Math.round(mlvl(Math.min(s.prog, NZ)))), s.cls, H.r, v); it.nu = 1; s.bag.push(it); H.it = it; sfx('craft'); ui.badge('bag'); store(); redraw(); }
  else if (a === 'swap') { const [o, n, b] = SWAP[+v]; if (s.orbs[o] >= n) { s.orbs[o] -= n; s.orbs[b]++; sfx('craft'); store(); redraw(); } }
  else if (a === 'put' || a === 'get') { const r = a === 'put' ? stashPut(H.it) : stashTake(H.it); if (r === true) { sfx('equip'); H.it = null; } else { sfx('no'); ui.toast(r, '#ff8a6a'); t.textContent = r; return true; } redraw(); }
  else if (a === 'act') { sfx('ui'); H.a = +v; redraw(); } else if (a === 'zone') { const z = +v; if (z === 1) { descend({ mods: [], q: 0 }, 1); ui.go(); } else { sfx('ui'); ui.paths(z); } } else if (a === 'back') ui.go('back'); else if (a === 'town') ui.go('town');
  return true;
};
