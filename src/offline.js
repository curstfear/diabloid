// Хранение игры на телефоне: регистрация sw.js, ход загрузки, обновления
export const off = { text: '', fresh: false, on: () => { } };
const sw = navigator.serviceWorker, SEEN = 'diabloid.off'; let reg = null, tries = 0, timer = 0;
const say = t => { if (t !== off.text) { off.text = t; off.on(); } }, ready = () => { try { localStorage.setItem(SEEN, 1); } catch { } say('Можно играть без интернета'); };
const swap = () => new Promise(r => { sw.addEventListener('controllerchange', r, { once: true }); setTimeout(r, 4000); reg.waiting.postMessage('skip'); }).then(() => location.reload());
export const update = () => { if (reg?.waiting) swap(); };
// новая версия докачалась в прошлый раз: включаем её до запуска игры
export async function early() { if (!sw) return false; try { reg = await sw.getRegistration(); if (reg?.waiting && sw.controller && !sessionStorage.getItem('dsw')) { sessionStorage.setItem('dsw', 1); swap(); return true; } sessionStorage.removeItem('dsw'); } catch { } return false; }
function watch(w) {
  if (!w) return; const first = !reg.active; if (first) say('Сохраняю игру на телефон…');
  w.addEventListener('statechange', () => { if (w.state === 'activated') ready(); else if (w.state === 'installed' && !first) { off.fresh = true; off.on(); } else if (w.state === 'redundant' && first && !reg.active) { say('Для игры без интернета нужно докачать файлы'); if (navigator.onLine && tries++ < 6) { clearTimeout(timer); timer = setTimeout(go, 4000 * tries); } } });
}
async function go() {
  try { reg = await sw.register('sw.js', { updateViaCache: 'none' }); if (reg.active) ready(); if (reg.waiting && sw.controller) { off.fresh = true; off.on(); } watch(reg.installing); reg.onupdatefound = () => watch(reg.installing); if (reg.active) reg.update().catch(() => { }); } catch { if (!reg?.active) say(''); }
}
export function initOffline() {
  if (!sw) return; sw.addEventListener('message', e => { if (e.data?.p && !reg?.active) say(`Сохраняю игру на телефон: ${Math.round(e.data.p * 100)}%`); });
  addEventListener('online', () => { if (!reg?.active) { tries = 0; go(); } }); setTimeout(go, sw.controller ? 500 : 2500);
}
