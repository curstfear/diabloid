// Данные: классы, предметы, свойства, камни поддержки, древо талантов
import { rnd, irnd, pick, chance, wpick, clamp } from './util.js';

export const CLASSES = {
  war: { name: 'Воин', model: 'war', attr: 'Сила', blurb: 'Топор, ярость и живучесть. Бьёт вблизи и не отступает.', life: 80, mana: 45, wep: 'axe', offhand: 'w_shield_round', def: 'arm', sector: 0, color: '#c8553a' },
  ran: { name: 'Следопыт', model: 'ran', attr: 'Ловкость', blurb: 'Арбалет, залпы и ловушки. Держит дистанцию и двигается быстрее всех.', life: 64, mana: 50, wep: 'xbow', def: 'eva', sector: 1, color: '#7fa05a' },
  mag: { name: 'Чародей', model: 'mag', attr: 'Разум', blurb: 'Огонь, лёд и молния. Хрупкий, но сжигает толпу целиком.', life: 54, mana: 70, wep: 'staff', def: 'es', sector: 2, color: '#6d8fd0' },
};
CLASSES.war.name = 'Воин'; 

const plus = t => v => `+${v}${t}`, pc = t => v => `${v < 0 ? '' : '+'}${v}% ${t}`;
export const STATS = {
  life: plus(' к здоровью'), lifeP: pc('к максимуму здоровья'), mana: plus(' к мане'), manaP: pc('к максимуму маны'), regen: v => `+${v} здоровья в секунду`, mregen: pc('к восстановлению маны'),
  wdmg: pc('к урону этого оружия'), dmg: pc('к урону'), physD: pc('к физическому урону'), fireD: pc('к урону огнём'), coldD: pc('к урону холодом'), lightD: pc('к урону молнией'),
  addFire: plus(' урона огнём к ударам'), addCold: plus(' урона холодом к ударам'), addLight: plus(' урона молнией к ударам'),
  crit: pc('к шансу крита'), critM: pc('к силе крита'), aspd: pc('к скорости атаки'), arm: plus(' к броне'), armP: pc('к броне'), eva: plus(' к уклонению'), evaP: pc('к уклонению'), es: plus(' к энергощиту'), esP: pc('к энергощиту'),
  resF: pc('к сопротивлению огню'), resC: pc('к сопротивлению холоду'), resL: pc('к сопротивлению молнии'), resA: pc('ко всем сопротивлениям'),
  ms: pc('к скорости бега'), leech: v => `${String(v).replace('.', ',')}% урона возвращается здоровьем`, cdr: pc('к скорости перезарядки'), area: pc('к области действия'), pen: pc('к пробиванию сопротивлений'), cost: v => `${v < 0 ? '+' : '−'}${Math.abs(v)}% к расходу маны`, flask: pc('к зарядам склянок'), proj: v => `+${v} снаряд`, stun: pc('к оглушению'), ail: pc('к силе поджога, озноба и шока'), lifeKill: v => `+${v} здоровья за убийство`, manaKill: v => `+${v} маны за убийство`, rarity: pc('к редкости добычи'), xp: pc('к опыту'),
};
export const SPECIAL = {
  bloodMagic: 'Умения тратят здоровье вместо маны', cull: 'Добивает врагов, у которых меньше 15% здоровья', ifrit: 'Перекат оставляет огненный след', storm: 'Криты бьют молнией по соседним врагам', iceheart: 'Когда вас ранят, вспыхивает кольцо льда (раз в 4 с)', reaper: 'Убитые враги взрываются с шансом 35%', twin: 'Шанс 25% повторить умение бесплатно', iron: 'Броня действует и на стихийный урон',
  glass: 'Криты наносят на 60% больше урона', shadow: 'Перекат перезаряжается на 45% быстрее', mom: '30% урона сначала снимает ману', resonance: 'Любой удар может поджечь, заморозить или ударить током', frenzy: 'Убийства ускоряют атаку на 4 с, складывается до 6 раз', giant: 'Урон выше на 1% за каждые 25 единиц максимума здоровья', rage: 'Чем меньше здоровья, тем больше урон: до +60%', hunter: 'На 35% больше урона редким врагам и боссам', fate: 'Криты сокращают перезарядку умений на 0,15 с', abyss: 'Урон выше на 0,25% за каждую единицу максимума маны', triad: 'Удар стихией ослабляет врага к двум другим: +25% урона на 4 с',
  thorns: 'Ближний удар по вам возвращается врагу трёхкратно',
};

export const SLOTS = { weapon: 'Оружие', helm: 'Шлем', chest: 'Доспех', gloves: 'Перчатки', boots: 'Сапоги', amulet: 'Амулет', ring: 'Кольцо', ring2: 'Кольцо' };
export const RARITY = [{ n: 'Обычный', c: '#cfc7b4' }, { n: 'Магический', c: '#8ea6ff' }, { n: 'Редкий', c: '#f3d65b' }, { n: 'Уникальный', c: '#e0762f' }];
const TIERS = {
  axe: [['Ржавый колун', 'axe_1handed'], ['Топор палача', 'axe_1handed'], ['Костяная секира', 'Skeleton_Axe'], ['Боевой топор', 'axe_2handed'], ['Крушитель склепов', 'hammer_2handed']],
  xbow: [['Старый самострел', 'crossbow_1handed'], ['Охотничий арбалет', 'crossbow_1handed'], ['Арбалет мертвеца', 'Skeleton_Crossbow'], ['Осадный арбалет', 'crossbow_2handed'], ['Арбалет ловчего', 'crossbow_2handed']],
  staff: [['Сучковатый посох', 'staff'], ['Посох ученика', 'staff'], ['Посох костяника', 'Skeleton_Staff'], ['Рунный посох', 'staff'], ['Посох бездны', 'Skeleton_Staff']],
  helm: { arm: ['Гнутый шлем', 'Рогатый шлем', 'Шлем стража', 'Глухой шлем'], eva: ['Кожаный капюшон', 'Капюшон ловчего', 'Маска убийцы', 'Капюшон ночи'], es: ['Обод ученика', 'Венец провидца', 'Костяной венец', 'Венец бездны'] },
  chest: { arm: ['Ржавая кираса', 'Кольчуга', 'Латы стража', 'Чёрные латы'], eva: ['Рваная куртка', 'Клёпаная куртка', 'Плащ ловчего', 'Доспех теней'], es: ['Ветхая мантия', 'Мантия провидца', 'Шёлковая риза', 'Риза бездны'] },
  gloves: { arm: ['Латные рукавицы', 'Рукавицы стража'], eva: ['Кожаные перчатки', 'Перчатки вора'], es: ['Тканые перчатки', 'Перчатки мага'] },
  boots: { arm: ['Железные сапоги', 'Поножи стража'], eva: ['Мягкие сапоги', 'Сапоги ловчего'], es: ['Войлочные туфли', 'Туфли мага'] },
  amulet: ['Костяной амулет', 'Янтарный амулет', 'Нефритовый амулет', 'Амулет затмения'], ring: ['Железное кольцо', 'Рубиновое кольцо', 'Сапфировое кольцо', 'Кольцо бездны'],
};
const ICON = { axe: 'battle-axe', xbow: 'crossbow', staff: 'wizard-staff', arm: { helm: 'visored-helm', chest: 'breastplate', gloves: 'gauntlet', boots: 'metal-boot' }, eva: { helm: 'hood', chest: 'leather-armor', gloves: 'gloves', boots: 'leather-boot' }, es: { helm: 'crown', chest: 'robe', gloves: 'gloves', boots: 'boots' }, amulet: 'gem-pendant', ring: 'ring' };
// свойства: диапазон на 1-м уровне, рост за уровень, вес, где бывает
const W = 'weapon', AR = ['helm', 'chest', 'gloves', 'boots'], J = ['amulet', 'ring'], ALL = [W, ...AR, ...J];
export const AFFIX = [
  ['wdmg', 15, 35, 1.6, 12, [W], 'Жестокий'], ['dmg', 6, 12, .45, 7, [W, 'amulet', 'gloves', 'ring'], 'Гневный'], ['physD', 10, 20, .7, 5, [W, 'amulet'], 'Зазубренный'], ['fireD', 10, 20, .7, 5, [W, 'amulet', 'ring'], 'Пылающий'], ['coldD', 10, 20, .7, 5, [W, 'amulet', 'ring'], 'Морозный'], ['lightD', 10, 20, .7, 5, [W, 'amulet', 'ring'], 'Грозовой'],
  ['addFire', 1, 3, .75, 6, [W, 'gloves', 'ring'], 'Тлеющий'], ['addCold', 1, 3, .7, 6, [W, 'gloves', 'ring'], 'Ледяной'], ['addLight', 1, 4, .8, 6, [W, 'gloves', 'ring'], 'Искрящий'],
  ['crit', 12, 25, .9, 6, [W, 'gloves', 'amulet', 'helm'], 'Меткий'], ['critM', 8, 16, .6, 5, [W, 'gloves', 'amulet'], 'Смертельный'], ['aspd', 5, 9, .22, 6, [W, 'gloves', 'ring'], 'Проворный'],
  ['life', 8, 16, 2.6, 14, [...AR, ...J], 'Крепкий'], ['mana', 6, 12, 1.5, 6, [...AR, ...J], 'Ясный'], ['regen', 1, 2, .3, 5, [...AR, ...J], 'Живучий'], ['mregen', 10, 20, .6, 5, J, 'Мудрый'],
  ['arm', 8, 18, 3, 5, AR, 'Кованый'], ['eva', 8, 18, 3, 5, AR, 'Лёгкий'], ['es', 5, 10, 1.7, 5, AR, 'Мерцающий'],
  ['resF', 8, 16, .5, 7, [...AR, ...J], 'Закалённый'], ['resC', 8, 16, .5, 7, [...AR, ...J], 'Северный'], ['resL', 8, 16, .5, 7, [...AR, ...J], 'Заземлённый'], ['resA', 4, 7, .25, 3, J, 'Радужный'],
  ['pen', 4, 8, .2, 4, [W, 'amulet'], 'Пронзающий'], ['ms', 6, 10, .25, 14, ['boots'], 'Быстрый'], ['leech', 1, 2, .03, 3, [W, 'gloves', 'ring'], 'Вампирский'], ['cdr', 5, 9, .2, 4, ['helm', 'amulet'], 'Спешный'], ['area', 6, 10, .25, 4, [W, 'helm', 'amulet'], 'Широкий'], ['lifeKill', 2, 4, .5, 4, [W, 'ring', 'gloves'], 'Голодный'], ['manaKill', 1, 3, .2, 4, [W, 'ring'], 'Жадный'], ['rarity', 6, 12, .4, 4, ['ring', 'amulet', 'boots', 'helm'], 'Удачливый'], ['flask', 10, 20, .4, 3, ['chest', 'amulet'], 'Полный'],
];
const NOUN = ['Клык', 'Вой', 'Клятва', 'Прах', 'Шёпот', 'Скорбь', 'Гнев', 'Зов', 'Бич', 'Тень', 'Голод', 'Рок', 'Плач', 'Осколок'], OF = ['склепа', 'ворона', 'бездны', 'мертвеца', 'палача', 'зимы', 'пепла', 'бури', 'волка', 'змеи', 'пустоты', 'судьи', 'могилы', 'королей'];
export const UNIQUES = [
  { slot: W, name: 'Жажда Вурдалака', st: { wdmg: 60, leech: 5, lifeKill: 6 }, sp: 'frenzy', lore: 'Он пьёт раньше хозяина.' },
  { slot: W, name: 'Последний Довод', st: { wdmg: 85, crit: 60, aspd: 10 }, sp: 'cull', lore: 'После него не спорят.' },
  { slot: 'boots', name: 'Следы Ифрита', st: { ms: 22, resF: 30, fireD: 25 }, sp: 'ifrit', lore: 'Земля помнит каждый шаг.' },
  { slot: 'helm', name: 'Корона Бури', st: { crit: 45, addLight: 9, resL: 28 }, sp: 'storm', lore: 'Гром приходит на зов.' },
  { slot: 'chest', name: 'Ледяное Сердце', st: { life: 40, coldD: 30, resC: 35 }, sp: 'iceheart', lore: 'Оно не бьётся. Оно ждёт.' },
  { slot: 'gloves', name: 'Руки Жнеца', st: { dmg: 22, aspd: 12, life: 22 }, sp: 'reaper', lore: 'Урожай не кончается.' },
  { slot: 'ring', name: 'Кольцо Двойника', st: { dmg: 12, mana: 25, cdr: 12 }, sp: 'twin', lore: 'Кто-то повторяет твои жесты.' },
  { slot: 'ring', name: 'Кровавый Договор', st: { dmg: 40, life: 35, leech: 2 }, sp: 'bloodMagic', lore: 'Подписано не чернилами.' },
  { slot: 'amulet', name: 'Глаз Тысячи Стрел', st: { proj: 1, crit: 30, aspd: 8 }, sp: null, lore: 'Он не моргает.' },
  { slot: 'chest', name: 'Панцирь Горы', st: { armP: 80, life: 60, resA: 10 }, sp: 'thorns', lore: 'Гора не уворачивается.' },
  { slot: 'amulet', name: 'Сердце Стихий', st: { fireD: 25, coldD: 25, lightD: 25, resA: 12 }, sp: 'resonance', lore: 'Три голоса, один крик.' },
];
let uid = Date.now() % 1e9; const nid = () => (uid++).toString(36);
const affVal = (a, il) => { const v = rnd(a[1], a[2]) + a[3] * il * rnd(.7, 1); return Math.max(1, a[0] === 'leech' ? Math.round(v * 10) / 10 : Math.round(v)); };
const slotOf = s => s === 'ring2' ? 'ring' : s;
function rollBase(slot, il, cls) {
  const it = { id: nid(), slot, il, st: {}, r: 0, base: {} }; const q = (n, a = 0) => Math.min(n - 1, Math.floor(clamp((il + rnd(-3, 3)) / 26) * n));
  if (slot === W) { const k = CLASSES[cls].wep, t = TIERS[k][q(5)]; it.kind = k; it.name = t[0]; it.model = t[1]; it.icon = ICON[k]; const m = 10 * Math.pow(1.092, il - 1) + il * .6, f = rnd(.92, 1.1); const sp = { axe: [1.3, .78, 1.22, 6], xbow: [1.4, 0.63, 1.13, 8], staff: [1.25, .65, 1.35, 8] }[k]; it.base = { min: Math.round(m * sp[1] * f), max: Math.round(m * sp[2] * f), aspd: sp[0], crit: sp[3] }; }
  else if (J.includes(slot)) { it.name = TIERS[slot][q(4)]; it.icon = ICON[slot]; const im = pick(slot === 'ring' ? [['resF', 10], ['resC', 10], ['resL', 10], ['life', 8 + il]] : [['regen', 1 + il * .2 | 0], ['mana', 10 + il], ['dmg', 8]]); it.base = { im: [im[0], im[1]] }; }
  else { const d = chance(.7) ? CLASSES[cls].def : pick(['arm', 'eva', 'es']); const a = TIERS[slot][d]; it.def = d; it.name = a[q(a.length)]; it.icon = ICON[d][slot]; const m = { chest: 1, helm: .55, gloves: .4, boots: .4 }[slot]; it.base = { [d]: Math.round((d === 'es' ? 9 + il * 2.1 : 16 + il * 5.5) * m * rnd(.85, 1.15)) }; }
  return it;
}
export function rollAffixes(it, n, keep = []) {
  it.st = {}; it.aff = []; for (const [k, v] of keep) { it.st[k] = v; it.aff.push(k); } while (it.aff.length < n) { if (!addAffix(it)) break; } return it; }
export function addAffix(it) { const pool = AFFIX.filter(a => a[5].includes(it.slot) && !it.aff.includes(a[0])); if (!pool.length) return false; const o = {}; pool.forEach((a, i) => o[i] = a[4] * (it.def && ['arm', 'eva', 'es'].includes(a[0]) && a[0] !== it.def ? .15 : 1)); const a = pool[wpick(o)]; it.st[a[0]] = affVal(a, it.il); it.aff.push(a[0]); return a[0]; }
export function nameItem(it) { const bn = it.bn || (it.bn = it.name); if (it.r === 1) { const a = AFFIX.find(a => a[0] === it.aff[0]); it.name = bn; it.pre = a[6]; it.name = `${a[6]}: ${bn.toLowerCase()}`; } else if (it.r === 2) it.name = `${pick(NOUN)} ${pick(OF)}`; }
export function genItem(il, cls, r, slot) {
  slot ||= wpick({ weapon: 16, helm: 13, chest: 13, gloves: 12, boots: 12, amulet: 9, ring: 16 }); if (r === 3) { const u = pick(UNIQUES.filter(u => u.slot === slot)) || pick(UNIQUES); const it = rollBase(u.slot, il, cls); it.r = 3; it.bn = it.name; it.name = u.name; it.sp = u.sp; it.lore = u.lore; it.aff = Object.keys(u.st); for (const [k, v] of Object.entries(u.st)) it.st[k] = k === 'proj' ? v : Math.max(1, Math.round(v * rnd(.85, 1.15) * (/^(life|mana|add|lifeKill)/.test(k) && k !== 'leech' ? 1 + il * .05 : 1))); return it; }
  const it = rollBase(slot, il, cls); it.r = r; rollAffixes(it, r === 0 ? 0 : r === 1 ? irnd(1, 2) : irnd(3, 5)); nameItem(it); return it;
}
export const ORBS = {
  spark: { n: 'Искра пробуждения', s: 'Искра', icon: 'sparkles', c: '#8ea6ff', d: 'Делает обычный предмет магическим' },
  chaos: { n: 'Осколок скверны', s: 'Скверна', icon: 'crystal-cluster', c: '#e08a4a', d: 'Меняет все свойства редкого предмета' },
  crown: { n: 'Венец возвышения', s: 'Венец', icon: 'crystal-growth', c: '#f3d65b', d: 'Добавляет свойство или делает магический предмет редким' },
};
export function craft(it, orb) { if (orb === 'spark' && it.r === 0) { it.r = 1; rollAffixes(it, irnd(1, 2)); nameItem(it); return true; } if (orb === 'chaos' && it.r === 2) { rollAffixes(it, irnd(3, 5)); nameItem(it); return true; } if (orb === 'crown' && it.r === 1) { it.r = 2; addAffix(it); addAffix(it); nameItem(it); return true; } if (orb === 'crown' && it.r === 2 && it.aff.length < 6) return !!addAffix(it); return false; }
export const canCraft = (it, orb) => orb === 'spark' ? it.r === 0 : orb === 'chaos' ? it.r === 2 : it.r === 1 || (it.r === 2 && it.aff.length < 6);
export const salvage = it => it.r === 3 ? ['crown', 1] : it.r === 2 ? ['chaos', 1] : it.r === 1 ? ['spark', 1] : ['spark', chance(.34) ? 1 : 0];

// ---------- умения ----------
export const SKILLS = {
  war: [
    { id: 'w0', name: 'Рубка', icon: 'battle-axe', el: 'phys', pct: 1, d: 'Серия из трёх ударов. Третий бьёт шире и сильнее.' },
    { id: 'w1', name: 'Прыжок', icon: 'quake-stomp', el: 'phys', pct: 2.1, mana: 9, cd: 3.2, lv: 1, aim: 'point', range: 9, r: 3.4, d: 'Прыгает в точку и оглушает всех при приземлении.' },
    { id: 'w2', name: 'Раскол', icon: 'earth-crack', el: 'fire', pct: 1.7, mana: 11, cd: 3.6, lv: 2, aim: 'dir', range: 12, d: 'Огненная трещина бежит по земле и взрывается под врагами.' },
    { id: 'w3', name: 'Вихрь', icon: 'whirlwind', el: 'phys', pct: .62, mana: 16, cd: 6, lv: 4, aim: 'self', range: 3.2, r: 3, d: 'Крутится 2,6 с и режет всех вокруг. Во время вихря можно бежать.' },
    { id: 'w4', name: 'Клич', icon: 'shouting', el: 'phys', pct: 1.2, mana: 18, cd: 14, lv: 7, aim: 'self', range: 7, r: 7, d: 'Отбрасывает врагов, лечит на 20% и даёт +40% урона на 8 с.' },
    { id: 'w5', name: 'Бросок топора', icon: 'spinning-blades', el: 'phys', pct: .8, mana: 9, cd: 3, lv: 1, aim: 'dir', range: 9, d: 'Крутящийся топор летит вперёд и возвращается, режет всех на пути туда и обратно.' },
    { id: 'w6', name: 'Кровавый удар', icon: 'bleeding-wound', el: 'phys', pct: 2.6, mana: 12, cd: 4, lv: 3, aim: 'dir', range: 4, r: 4, d: 'Тяжёлый удар дугой. Раны кровоточат ещё 4 с на 120% урона.' },
    { id: 'w7', name: 'Рывок', icon: 'shield-bash', el: 'phys', pct: 1.6, mana: 8, cd: 4.5, lv: 5, aim: 'dir', range: 8, d: 'Проносится сквозь врагов, сбивает их с ног. Во время рывка вас нельзя ранить.' },
    { id: 'w8', name: 'Землетрясение', icon: 'earth-spit', el: 'fire', pct: 1.35, mana: 24, cd: 11, lv: 9, aim: 'self', range: 6, r: 5, d: 'Три толчка подряд, каждый шире и сильнее прошлого.' }],
  ran: [
    { id: 'r0', name: 'Выстрел', icon: 'crossbow', el: 'phys', pct: 1, range: 15, d: 'Быстрый болт в ближайшего врага.' },
    { id: 'r1', name: 'Залп', icon: 'arrow-cluster', el: 'phys', pct: .95, mana: 9, cd: 2.6, lv: 1, aim: 'dir', range: 13, d: 'Веер из семи болтов, каждый пробивает двух врагов.' },
    { id: 'r2', name: 'Морозная граната', icon: 'ice-bomb', el: 'cold', pct: 1.9, mana: 11, cd: 4, lv: 2, aim: 'point', range: 10, r: 3.6, d: 'Взрывается холодом и замораживает врагов.' },
    { id: 'r3', name: 'Ливень болтов', icon: 'heavy-rain', el: 'phys', pct: .6, mana: 16, cd: 7, lv: 4, aim: 'point', range: 11, r: 4, d: 'Три секунды осыпает область болтами.' },
    { id: 'r4', name: 'Самострел', icon: 'sentry-gun', el: 'light', pct: .75, mana: 18, cd: 11, lv: 7, aim: 'point', range: 7, r: 2, d: 'Ставит турель. Она 9 с сама стреляет разрядами.' },
    { id: 'r5', name: 'Облако яда', icon: 'poison-gas', el: 'chaos', pct: .42, mana: 10, cd: 5, lv: 1, aim: 'point', range: 10, r: 3.4, d: 'Ядовитый туман висит 5 с. Яд обходит сопротивления, его усиливает физический урон.' },
    { id: 'r6', name: 'Рикошет', icon: 'ricochet', el: 'phys', pct: 1.35, mana: 11, cd: 3.4, lv: 3, aim: 'dir', range: 12, d: 'Болт отскакивает от врага к врагу до пяти раз.' },
    { id: 'r7', name: 'Отскок', icon: 'jump-across', el: 'phys', pct: .9, mana: 8, cd: 5, lv: 5, aim: 'dir', range: 10, d: 'Отпрыгивает назад и выпускает веер из пяти болтов. В прыжке вас нельзя ранить.' },
    { id: 'r8', name: 'Пробивной выстрел', icon: 'supersonic-arrow', el: 'phys', pct: 4.2, mana: 20, cd: 7, lv: 9, aim: 'dir', range: 16, d: 'Долгий прицел, затем болт прошивает всех на линии. Шанс крита +20%.' }],
  mag: [
    { id: 'm0', name: 'Искры', icon: 'lightning-arc', el: 'light', pct: .95, range: 13, d: 'Искра сама доворачивает к врагу.' },
    { id: 'm1', name: 'Огненный шар', icon: 'fireball', el: 'fire', pct: 2, mana: 9, cd: 2.2, lv: 1, aim: 'dir', range: 14, r: 2.8, d: 'Взрывается при попадании и поджигает.' },
    { id: 'm2', name: 'Кольцо льда', icon: 'frozen-ring', el: 'cold', pct: 1.5, mana: 12, cd: 4.5, lv: 2, aim: 'self', range: 5.4, r: 5.4, d: 'Волна холода вокруг вас. Замораживает.' },
    { id: 'm3', name: 'Цепная молния', icon: 'chain-lightning', el: 'light', pct: 1.5, mana: 14, cd: 3.4, lv: 4, aim: 'dir', range: 12, d: 'Перескакивает между врагами до шести раз.' },
    { id: 'm4', name: 'Метеор', icon: 'burning-meteor', el: 'fire', pct: 4.4, mana: 22, cd: 9, lv: 7, aim: 'point', range: 12, r: 4.6, d: 'Падает с неба и оставляет горящую землю.' },
    { id: 'm5', name: 'Ледяное копьё', icon: 'ice-spear', el: 'cold', pct: 1.7, mana: 9, cd: 2, lv: 1, aim: 'dir', range: 15, d: 'Пробивает врагов насквозь. Шанс крита +12%.' },
    { id: 'm6', name: 'Буря', icon: 'lightning-storm', el: 'light', pct: .65, mana: 18, cd: 8, lv: 3, aim: 'point', range: 10, r: 4.5, d: 'Пять секунд бьёт молниями по врагам в области.' },
    { id: 'm7', name: 'Мерцание', icon: 'teleport', el: 'light', pct: 1.1, mana: 12, cd: 5, lv: 5, aim: 'point', range: 8, r: 3, d: 'Мгновенно переносит в точку. На старом и новом месте бьёт разряд.' },
    { id: 'm8', name: 'Стена огня', icon: 'fire-wave', el: 'fire', pct: .75, mana: 20, cd: 9, lv: 9, aim: 'point', range: 10, r: 4.5, d: 'Ставит поперёк пути стену пламени на 6 с.' }],
};
export const SOCKET_LV = [1, 8, 16, 28];
export const SUPPORTS = {
  multi: { n: 'Множество', icon: 'thrown-daggers', c: '#c9d36a', d: r => `+2 снаряда или повтора удара, урон −${28 - r * 3}%` },
  power: { n: 'Свирепость', icon: 'biceps', c: '#d86a4a', d: r => `+${25 + r * 9}% урона, расход маны +30%` },
  area: { n: 'Размах', icon: 'expand', c: '#c9a36a', d: r => `+${25 + r * 8}% области действия` },
  haste: { n: 'Спешка', icon: 'stopwatch', c: '#8fc6b0', d: r => `Перезарядка быстрее на ${22 + r * 5}%` },
  fire: { n: 'Пламя', icon: 'flame', c: '#ff7a2c', d: r => `Весь урон становится огненным, +${14 + r * 6}% урона, всегда поджигает` },
  cold: { n: 'Стужа', icon: 'snowflake-2', c: '#7ccaff', d: r => `Весь урон становится холодом, +${10 + r * 5}% урона, вдвое чаще морозит` },
  light: { n: 'Разряд', icon: 'lightning-helix', c: '#aab4ff', d: r => `Весь урон становится молнией. Шанс ${18 + r * 5}% ударить ещё и соседа` },
  leech: { n: 'Кровосос', icon: 'droplets', c: '#c23a3a', d: r => `${2 + r}% урона умения лечит вас` },
  echo: { n: 'Эхо', icon: 'echo-ripples', c: '#b79be0', d: r => `Умение повторяется с ${35 + r * 6}% силы` },
  cull: { n: 'Палач', icon: 'guillotine', c: '#a8a090', d: r => `+${40 + r * 12}% урона врагам, у которых меньше половины здоровья` },
  corpse: { n: 'Трупный взрыв', icon: 'mine-explosion', c: '#8bd06a', d: r => `Убитые умением взрываются на ${8 + r * 3}% своего здоровья` },
  pen: { n: 'Пронзание', icon: 'armor-punch', c: '#d8a05a', d: r => `Пробивает ${18 + r * 5}% сопротивления врага` },
  conc: { n: 'Сосредоточение', icon: 'concentric-crescents', c: '#e05a8a', d: r => `+${32 + r * 9}% урона, область действия меньше на 25%` },
  prec: { n: 'Точность', icon: 'eye-target', c: '#f0e08a', d: r => `Шанс крита +${5 + r * 2}%, сила крита +${15 + r * 8}%` },
  long: { n: 'Продление', icon: 'hourglass', c: '#6fc0d8', d: r => `Длительность умения больше на ${30 + r * 10}%, урон выше на ${4 + r * 3}%` },
  trig: { n: 'Спуск', icon: 'target-shot', c: '#7ad0a0', d: r => `Крит умением ускоряет перезарядку остальных на ${(.15 + r * .06).toFixed(2)} с` },
  curse: { n: 'Проклятие', icon: 'cursed-star', c: '#a050d0', d: r => `Задетые умением 4 с получают на ${8 + r * 4}% больше урона` },
};
export function supportMods(list, ranks) { // -> модификаторы
  const m = { more: 1, area: 1, proj: 0, cdr: 0, cost: 1, leech: 0, echo: 0, cull: 0, corpse: 0, chain: 0, el: null, elS: 0, ail: 1, crit: 0, critX: 0, pen: 0, dur: 1, freeze: 0, trig: 0, curse: 0, stunM: 0 }; for (const s of list) { if (!s) continue; const r = ranks[s] || 1; if (s === 'multi') { m.proj += 2; m.more *= 1 - (28 - r * 3) / 100; } else if (s === 'power') { m.more *= 1 + (25 + r * 9) / 100; m.cost *= 1.3; } else if (s === 'area') m.area *= 1 + (25 + r * 8) / 200; else if (s === 'haste') m.cdr += (22 + r * 5) / 100; else if (s === 'fire') { m.el = 'fire'; m.elS = 1; m.more *= 1 + (14 + r * 6) / 100; m.ail = 9; } else if (s === 'cold') { m.el = 'cold'; m.elS = 1; m.more *= 1 + (10 + r * 5) / 100; m.ail = 2; } else if (s === 'light') { m.el = 'light'; m.elS = 1; m.chain += (18 + r * 5) / 100; } else if (s === 'leech') m.leech += 2 + r; else if (s === 'echo') m.echo = (35 + r * 6) / 100; else if (s === 'cull') m.cull = (40 + r * 12) / 100; else if (s === 'corpse') m.corpse = (8 + r * 3) / 100; else if (s === 'pen') m.pen += (18 + r * 5) / 100; else if (s === 'conc') { m.more *= 1 + (32 + r * 9) / 100; m.area *= .75; } else if (s === 'prec') { m.crit += (5 + r * 2) / 100; m.critX += (15 + r * 8) / 100; } else if (s === 'long') { m.dur *= 1 + (30 + r * 10) / 100; m.more *= 1 + (4 + r * 3) / 100; } else if (s === 'trig') m.trig += .15 + r * .06; else if (s === 'curse') { m.curse += (8 + r * 4) / 100; m.curseT = 4; } } return m;
}

// ---------- древо талантов ----------
const SEC = [
  { a: -90, n: [['Сила', { life: 12, physD: 8 }], ['', { life: 10, dmg: 5 }], ['', { arm: 25, life: 6 }], ['', { physD: 10, stun: 10 }], ['Железная кожа', { armP: 30, life: 20, regen: 2 }], ['', { life: 14 }], ['Костолом', { physD: 24, stun: 35 }], ['', { regen: 2, resA: 3 }], ['', { lifeP: 4 }], ['', { dmg: 8 }], ['', { fireD: 12 }], ['Сердце горы', { lifeP: 12, regen: 4 }], ['Пепельный гнев', { fireD: 25, physD: 15, area: 8 }], ['Несокрушимый', { armP: 50, resA: 10, ms: -10 }, 'iron'], ['Кровавая ярость', { dmg: 35 }, 'bloodMagic'], ['', { lifeP: 4, dmg: 6 }], ['Берсерк', { aspd: 12, dmg: 20, leech: 1 }]] },
  { a: 30, n: [['Ловкость', { aspd: 4, eva: 15 }], ['', { dmg: 6, aspd: 3 }], ['', { eva: 25, ms: 2 }], ['', { crit: 15 }], ['Ветер в спину', { ms: 8, evaP: 25 }], ['', { aspd: 4 }], ['Меткий глаз', { crit: 40, critM: 15 }], ['', { eva: 30, life: 8 }], ['', { ms: 3, aspd: 3 }], ['', { critM: 12 }], ['', { physD: 12 }], ['Неуловимый', { evaP: 35, life: 25, ms: 4 }], ['Смертельный выстрел', { critM: 35, physD: 15 }], ['Танец теней', { ms: 6, evaP: 20 }, 'shadow'], ['Стеклянный клинок', { lifeP: -20 }, 'glass'], ['', { aspd: 5, crit: 12 }], ['Вихрь стрел', { proj: 1, aspd: 6 }]] },
  { a: 150, n: [['Разум', { mana: 14, dmg: 5 }], ['', { dmg: 6, mregen: 10 }], ['', { es: 14 }], ['', { fireD: 6, coldD: 6, lightD: 6 }], ['Мерцающий покров', { esP: 35, es: 20 }], ['', { mana: 14, mregen: 10 }], ['Стихийник', { fireD: 18, coldD: 18, lightD: 18 }], ['', { es: 12, resA: 3 }], ['', { cdr: 5 }], ['', { ail: 20 }], ['', { area: 6 }], ['Чистый разум', { manaP: 20, mregen: 40, cost: 10 }], ['Катаклизм', { area: 15, dmg: 20 }], ['Разум выше плоти', { manaP: 25 }, 'mom'], ['Резонанс', { ail: 40 }, 'resonance'], ['', { dmg: 8, cdr: 4 }], ['Архимаг', { cdr: 14, dmg: 18, crit: 25 }]] }];
const POL = [[1, 0], [1.9, 0], [2.8, -15], [2.8, 15], [3.75, -24], [3.7, 0], [3.75, 24], [4.8, -34], [4.8, -11], [4.8, 11], [4.8, 34], [5.9, -23], [5.9, 23], [7, -23], [7, 23], [5.85, 0], [6.9, 0]];
const ED = [[0, 1], [1, 2], [1, 3], [2, 4], [3, 6], [2, 5], [3, 5], [4, 7], [5, 8], [5, 9], [6, 10], [8, 11], [7, 11], [9, 12], [10, 12], [11, 13], [12, 14], [8, 15], [9, 15], [15, 16]];
export const TREE = { nodes: [], edges: [] };
SEC.forEach((s, k) => { POL.forEach(([r, o], i) => { const a = (s.a + o) * Math.PI / 180, [n, st, sp] = s.n[i]; TREE.nodes.push({ id: k * 17 + i, x: Math.cos(a) * r, y: Math.sin(a) * r, n: n || 'Малый талант', st, sp, k: sp ? 3 : n ? (i === 0 ? 1 : 2) : 0, start: i === 0 ? k : -1, sec: k }); }); ED.forEach(([a, b]) => TREE.edges.push([k * 17 + a, k * 17 + b])); });
[['', { life: 10, aspd: 3 }], ['', { crit: 12, mana: 10 }], ['', { life: 10, es: 10 }]].forEach(([n, st], k) => { const a = (SEC[k].a + 60) * Math.PI / 180, id = 51 + k; TREE.nodes.push({ id, x: Math.cos(a) * 2.5, y: Math.sin(a) * 2.5, n: 'Малый талант', st, k: 0, start: -1, sec: -1 }); TREE.edges.push([k * 17 + 3, id], [id, ((k + 1) % 3) * 17 + 2]); });
[['Кровь и сталь', { life: 25, aspd: 6, leech: 1 }], ['Чародей-убийца', { crit: 30, cdr: 8, dmg: 10 }], ['Боевой маг', { es: 25, life: 25, resA: 8 }]].forEach(([n, st], k) => { const a = (SEC[k].a + 60) * Math.PI / 180, id = 54 + k; TREE.nodes.push({ id, x: Math.cos(a) * 5.1, y: Math.sin(a) * 5.1, n, st, k: 2, start: -1, sec: -1 }); TREE.edges.push([k * 17 + 10, id], [id, ((k + 1) % 3) * 17 + 7]); });
// внешнее кольцо: по восемь узлов на класс
const OUT = [
  [['', { physD: 12, arm: 30 }], ['Кровопийца', { leech: 2, lifeKill: 8, physD: 15 }], ['', { lifeP: 5 }], ['Исполин', { lifeP: 15, stun: 40, aspd: -6 }, 'giant'], ['', { fireD: 14, area: 4 }], ['Дитя пепла', { fireD: 30, pen: 10 }], ['', { armP: 15, resA: 4 }], ['Неистовство', { physD: 10, aspd: 6 }, 'rage']],
  [['', { crit: 18, eva: 25 }], ['Ядовитый клык', { physD: 22, ail: 40 }], ['', { ms: 3, aspd: 4 }], ['Охотник за головами', { dmg: 12, rarity: 25 }, 'hunter'], ['', { critM: 15, life: 10 }], ['Пронзающий взгляд', { pen: 12, crit: 30 }], ['', { evaP: 15, resA: 4 }], ['Рука судьбы', { crit: 25 }, 'fate']],
  [['', { es: 22, resA: 3 }], ['Ледяная кровь', { coldD: 30, pen: 10, es: 15 }], ['', { mana: 25, dmg: 6 }], ['Заклинатель бездны', { manaP: 15, cost: -20 }, 'abyss'], ['', { lightD: 14, crit: 12 }], ['Громовержец', { lightD: 30, crit: 25 }], ['', { cdr: 5, esP: 12 }], ['Стихийная триада', { fireD: 12, coldD: 12, lightD: 12 }, 'triad']]];
const OP = [[6.1, -42], [7.3, -46], [8, -35], [8.8, -22], [8, 35], [7.3, 46], [6.1, 42], [8.8, 22]], OE = [[7, 'o0'], ['o0', 'o1'], ['o1', 'o2'], ['o2', 'o3'], [13, 'o2'], [10, 'o6'], ['o6', 'o5'], ['o5', 'o4'], ['o4', 'o7'], [14, 'o4']];
OUT.forEach((L, k) => { const id0 = 57 + k * 8; L.forEach(([n, st, sp], i) => { const a = (SEC[k].a + OP[i][1]) * Math.PI / 180, r = OP[i][0]; TREE.nodes.push({ id: id0 + i, x: Math.cos(a) * r, y: Math.sin(a) * r, n: n || 'Малый талант', st, sp, k: sp ? 3 : n ? 2 : 0, start: -1, sec: k }); }); const q = v => typeof v === 'string' ? id0 + +v[1] : k * 17 + v; OE.forEach(([a, b]) => TREE.edges.push([q(a), q(b)])); });
TREE.R = 9.4;
TREE.adj = TREE.nodes.map(() => []); TREE.edges.forEach(([a, b]) => { TREE.adj[a].push(b); TREE.adj[b].push(a); });

// ---------- зоны ----------
export const ZONES = [
  { n: 'Погост Забытых', b: 'grave' }, { n: 'Костяная роща', b: 'grave' }, { n: 'Врата склепа', b: 'grave', boss: 'warlord' },
  { n: 'Верхний склеп', b: 'crypt' }, { n: 'Залы молчания', b: 'crypt' }, { n: 'Трон Вейгара', b: 'crypt', boss: 'necro' },
  { n: 'Пепельные копи', b: 'abyss' }, { n: 'Жерло', b: 'abyss' }, { n: 'Суд Мальрека', b: 'abyss', boss: 'inquis' }];
export function zoneFor(d) { if (d <= 9) return { ...ZONES[d - 1], d }; const boss = d % 3 === 0; const b = ['grave', 'crypt', 'abyss'][Math.floor(d / 3) % 3]; const nm = { grave: ['Гнилые поля', 'Холм висельников', 'Мёртвая чаща'], crypt: ['Бездонный склеп', 'Галерея костей', 'Слепые залы'], abyss: ['Рудник грешников', 'Кузня пепла', 'Сердце бездны'] }[b]; return { n: nm[d % 3], b, d, boss: boss ? ['warlord', 'necro', 'inquis'][Math.floor(d / 3) % 3] : undefined }; }
export const ZMODS = [
  { id: 'fast', n: 'Враги на 25% быстрее', q: 35 }, { id: 'tough', n: 'У врагов на 40% больше здоровья', q: 35 }, { id: 'dmg', n: 'Враги бьют на 30% сильнее', q: 45 }, { id: 'packs', n: 'На 50% больше врагов', q: 40 },
  { id: 'rares', n: 'Вдвое больше редких врагов', q: 45 }, { id: 'boom', n: 'Мертвецы взрываются', q: 40 }, { id: 'regen', n: 'Здоровье и мана восстанавливаются вдвое медленнее', q: 40 }, { id: 'dark', n: 'Кромешная тьма', q: 25 }];
export const xpFor = l => Math.round(36 * Math.pow(l, 1.75) + 30);
