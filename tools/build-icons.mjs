// Вшивает нужные иконки game-icons.net (CC BY 3.0) в src/icons.js
import { createRequire } from 'module'; import fs from 'fs';
const req = createRequire(process.argv[2] ? process.argv[2] + '/x.js' : import.meta.url); const s = req('@iconify-json/game-icons/icons.json');
const src = ['data', 'ui', 'actors', 'game', 'player', 'enemies', 'main', 'hud', 'build', 'cast2', 'stroke', 'veins', 'craftui', 'campaign', 'hub'].map(f => new URL(`../src/${f}.js`, import.meta.url)).filter(f => fs.existsSync(f)).map(f => fs.readFileSync(f, 'utf8')).join('\n') + fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const names = new Set([...src.matchAll(/['"`]([a-z0-9]+(?:-[a-z0-9]+)*)['"`]/g)].map(m => m[1]).filter(n => s.icons[n])); const STOP = new Set(['a', 'b']);
const out = {}; for (const n of [...names].sort()) if (!STOP.has(n)) out[n] = (s.icons[n].body.match(/ d="([^"]+)"/) || [])[1];
fs.writeFileSync(new URL('../src/icons.js', import.meta.url), '// Иконки: game-icons.net, CC BY 3.0 (Lorc, Delapouite и другие)\nexport const ICONS = ' + JSON.stringify(out, null, 0).replaceAll('","', '",\n"') + ';\n'); console.log(Object.keys(out).join(' '));
