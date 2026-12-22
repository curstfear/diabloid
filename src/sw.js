// Игра без интернета. Файл sw.js в корне собирает tools/build-sw.mjs: подставляет список файлов [отпечаток, байты].
const M = __FILES__, BOX = 'diabloid-files', ROOT = self.registration.scope;
const url = p => ROOT + p + '?h=' + M[p][0];
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const MIME = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json', webmanifest: 'application/manifest+json', png: 'image/png', webp: 'image/webp', woff2: 'font/woff2', mp3: 'audio/mpeg', gz: 'application/gzip' };
const tell = async m => { for (const c of await self.clients.matchAll({ includeUncontrolled: true })) c.postMessage(m); };
async function one(box, p) {
  for (let k = 0; ; k++) try {
    const r = await fetch(url(p), { cache: 'no-cache' }); if (!r.ok) throw new Error(p + ' ' + r.status); const b = await r.arrayBuffer();
    if (!hex(await crypto.subtle.digest('SHA-256', b)).startsWith(M[p][0])) throw new Error(p + ': другая версия'); // сайт ещё обновляется
    return await box.put(url(p), new Response(b, { headers: { 'content-type': MIME[p.split('.').pop()] || 'application/octet-stream' } }));
  } catch (e) { if (k > 1) throw e; await new Promise(r => setTimeout(r, 1500)); }
}
// уже скачанное не качаем снова: оборванная загрузка продолжится, обновление возьмёт только новое
async function fill() {
  const box = await caches.open(BOX), have = new Set((await box.keys()).map(r => r.url)), all = Object.keys(M), todo = all.filter(p => !have.has(url(p)));
  const size = l => l.reduce((a, p) => a + M[p][1], 0), total = size(all); let done = total - size(todo);
  await Promise.all([0, 1, 2].map(async () => { while (todo.length) { const p = todo.shift(); await one(box, p); done += M[p][1]; tell({ p: done / total }); } }));
}
self.addEventListener('install', e => e.waitUntil(fill()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  const box = await caches.open(BOX), good = new Set(Object.keys(M).map(url)); for (const r of await box.keys()) if (!good.has(r.url)) await box.delete(r); await self.clients.claim();
})()));
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = e.request.url.split(/[?#]/)[0]; if (e.request.method !== 'GET' || !u.startsWith(ROOT)) return; const p = decodeURI(u.slice(ROOT.length)) || 'index.html'; if (!Object.hasOwn(M, p)) return;
  e.respondWith(caches.open(BOX).then(b => b.match(url(p))).then(r => r || fetch(e.request)));
});
