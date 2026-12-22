/* Рисованные иконки. art(имя, класс='') возвращает HTML-строку <i class="ar ..."> размером 1em x 1em (размер задаёт font-size).
   Картинки: assets/ui/icons.webp (предметы, прозрачный фон) и icons-sk.webp (умения, картинка до краёв: обрезайте border-radius).
   Собирает tools/build-iconart.py, он же вписывает таблицу ниже. Знаки на камнях и часть силуэтов: game-icons.net, CC BY 3.0.
   Имена:
     предмет        art(item.icon)             'battle-axe', 'crossbow', 'crown', 'ring', 'chest', 'rune-stone' и т. д.
     умение, бафф   art('sk:' + skill.icon)    'sk:crossbow' не то же, что 'crossbow'; перекат 'sk:dodging'
     камень         art('gem:' + supportId)    'gem:fire'; обычное имя значка поддержки ('flame') тоже даёт камень
     сфера          art('orb:' + orbId)        'orb:spark'; 'sparkles', 'crystal-cluster', 'crystal-growth' дают то же
     склянки        'flask-hp', 'flask-mp' ('round-potion' = 'flask-hp')
     дороги         'stairs', 'burning-skull', 'crowned-skull'
     меню           'menu-bag', 'menu-skills', 'menu-tree', 'menu-set', 'menu-hero'
     характеристики 'attr:str', 'attr:dex', 'attr:int', 'attr:vit'
   Неизвестное имя: прежний одноцветный svg. drawArt(ctx, имя, x, y, размер) рисует на canvas, false пока картинка не загружена. */
import { ICONS } from './icons.js';
const SHEETS = /*АТЛАС*/[['assets/ui/icons.webp', 8, 7, 'battle-axe visored-helm breastplate gem:multi gem:power gem:area gem:haste gem:fire gem:cold gem:light gem:leech gem:echo gem:cull gem:corpse gem:pen gem:conc gem:prec gem:long gem:trig gem:curse flask-hp flask-mp crossbow wizard-staff gauntlet gloves metal-boot leather-boot boots hood leather-armor robe crown ring gem-pendant crossed-swords chest rune-stone orb:spark orb:chaos orb:crown orb:tear attr:str attr:dex attr:int attr:vit menu-hero burning-skull crowned-skull stairs menu-bag=knapsack menu-skills=spell-book menu-tree=family-tree menu-set=cog'],
  ['assets/ui/icons-sk.webp', 6, 6, 'sk:battle-axe sk:quake-stomp sk:earth-crack sk:whirlwind sk:shouting sk:crossbow sk:arrow-cluster sk:ice-bomb sk:heavy-rain sk:sentry-gun sk:lightning-arc sk:fireball sk:frozen-ring sk:chain-lightning sk:burning-meteor sk:dodging sk:spinning-blades sk:bleeding-wound sk:shield-bash sk:earth-spit sk:ricochet sk:jump-across sk:supersonic-arrow sk:poison-gas sk:ice-spear sk:lightning-storm sk:teleport sk:fire-wave sk:fire-gem sk:wingfoot sk:stone-block sk:droplets']]/*КОНЕЦ*/;
const AT = {}, IMG = [];
SHEETS.forEach(([, cols, , names], s) => names.split(' ').forEach((g, i) => g.split('=').forEach(n => { AT[n] = [s, i % cols, i / cols | 0]; })));
const ALIAS = { sparkles: 'orb:spark', 'crystal-cluster': 'orb:chaos', 'crystal-growth': 'orb:crown', 'round-potion': 'flask-hp', 'thrown-daggers': 'gem:multi', biceps: 'gem:power', expand: 'gem:area', stopwatch: 'gem:haste', flame: 'gem:fire', 'snowflake-2': 'gem:cold', 'lightning-helix': 'gem:light', droplets: 'gem:leech', 'echo-ripples': 'gem:echo', guillotine: 'gem:cull', 'mine-explosion': 'gem:corpse', 'armor-punch': 'gem:pen', 'concentric-crescents': 'gem:conc', 'eye-target': 'gem:prec', hourglass: 'gem:long', 'target-shot': 'gem:trig', 'cursed-star': 'gem:curse' };
const cell = n => AT[n] || AT[ALIAS[n]] || (n && n.startsWith('sk:') ? AT[n.slice(3)] || AT[ALIAS[n.slice(3)]] : null);
if (typeof document !== 'undefined') { const st = document.createElement('style'); st.textContent = '.ar{display:inline-block;width:1em;height:1em;flex:none;vertical-align:middle;background-repeat:no-repeat;pointer-events:none}' + SHEETS.map(([u, c, r], i) => `.ar${i}{background-image:url(${u});background-size:${c * 100}% ${r * 100}%}`).join(''); document.head.prepend(st); }
export const hasArt = n => !!cell(n);
export function art(n, ext = '') {
  const a = cell(n); if (!a) return `<svg class="i ${ext}" viewBox="0 0 512 512" aria-hidden="true"><path d="${ICONS[n] || ICONS[String(n).replace(/^\w+:/, '')] || ICONS['rune-stone']}"/></svg>`;
  const [, c, r] = SHEETS[a[0]], p = (i, k) => k > 1 ? +(i / (k - 1) * 100).toFixed(3) : 0;
  return `<i class="ar ar${a[0]}${ext ? ' ' + ext : ''}" role="img" aria-hidden="true" style="background-position:${p(a[1], c)}% ${p(a[2], r)}%"></i>`;
}
export function drawArt(ctx, n, x, y, size) {
  const a = cell(n); if (!a) return false; const [u, c, r] = SHEETS[a[0]]; let im = IMG[a[0]]; if (!im) { im = IMG[a[0]] = new Image(); im.src = u; }
  if (!im.complete || !im.naturalWidth) return false; const w = im.naturalWidth / c, h = im.naturalHeight / r; ctx.drawImage(im, a[1] * w, a[2] * h, w, h, x, y, size, size); return true;
}
