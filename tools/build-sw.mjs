// Собирает sw.js: список всех файлов игры с отпечатками, чтобы телефон хранил их у себя
import { readFileSync, writeFileSync, readdirSync, statSync } from 'node:fs'; import { createHash } from 'node:crypto';
const root = new URL('../', import.meta.url), list = d => readdirSync(new URL(d, root)).sort().flatMap(n => statSync(new URL(d + n, root)).isDirectory() ? list(d + n + '/') : [d + n]);
const files = ['index.html', 'style.css', 'panels.css', 'game.js', 'manifest.webmanifest', ...list('assets/').filter(f => !f.endsWith('.txt'))], M = {}; let sum = 0;
for (const f of files) { const b = readFileSync(new URL(f, root)); M[f] = [createHash('sha256').update(b).digest('hex').slice(0, 16), b.length]; sum += b.length; }
writeFileSync(new URL('sw.js', root), readFileSync(new URL('src/sw.js', root), 'utf8').replace('__FILES__', () => JSON.stringify(M))); console.log(`sw.js: ${files.length} файлов, ${(sum / 1048576).toFixed(1)} МБ`);
