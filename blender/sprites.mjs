// node blender/sprites.mjs blender/cast.json  ->  blender/sprites/<type>/<name>[_NNNN].png (transparent 1000x1500, feet at y=1460)
// Draws the engine's own figures (engine/ink/figure.js, detail mode) through engine/sprites.html.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const require = createRequire(ROOT + '/package.json'); const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(ROOT, 'engine/ink/stage.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const T = { TYPES: eval('(' + grab('TYPES') + ')'), POSES: eval('(' + grab('POSES') + ')'), FACES: eval('(' + grab('FACES') + ')') };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : 'text/javascript' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}); const page = await browser.newPage(); page.on('pageerror', e => console.error(e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/engine/sprites.html?stick=1`); await page.waitForFunction(() => window.READY);
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
for (const j of jobs) { const dir = path.join(ROOT, 'blender', 'sprites', j.type); fs.mkdirSync(dir, { recursive: true }); const n = j.frames || 1, name = j.name || j.kind;
  for (let k = 0; k < n; k++) { const d = await page.evaluate(a => window.drawFrame(...a), [j.type, T, j.kind, k, n, j.face]);
    fs.writeFileSync(n > 1 ? `${dir}/${name}_${String(k + 1).padStart(4, '0')}.png` : `${dir}/${name}.png`, Buffer.from(d.split(',')[1], 'base64')); }
  console.log(j.type, name); }
await browser.close(); server.close();
