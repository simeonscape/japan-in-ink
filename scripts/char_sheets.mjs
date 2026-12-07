// Draw a character animation sheet for every cast type: node scripts/char_sheets.mjs [type ...]
// Writes art/character_sheets/<type>.png (walk + run cycles, every pose, every face) and overview.jpg.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { chromium } from 'playwright';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), OUT = path.join(ROOT, 'art', 'character_sheets'); fs.mkdirSync(OUT, { recursive: true });
const src = fs.readFileSync(path.join(ROOT, 'engine/ink/stage.js'), 'utf8');
const grab = (name) => { const i = src.indexOf(`const ${name} = {`); let d = 0, j = src.indexOf('{', i); for (let k = j; k < src.length; k++) { if (src[k] === '{') d++; else if (src[k] === '}' && --d === 0) return src.slice(j, k + 1); } };
const TABLES = { TYPES: eval('(' + grab('TYPES') + ')'), POSES: eval('(' + grab('POSES') + ')'), FACES: eval('(' + grab('FACES') + ')') };
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch(); const page = await browser.newPage(); page.on('pageerror', e => console.error('[page]', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/engine/sheet.html`); await page.waitForFunction(() => window.READY);
const types = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(TABLES.TYPES);
for (const t of types) { const d = await page.evaluate(([t, T]) => window.drawSheet(t, T), [t, TABLES]); fs.writeFileSync(path.join(OUT, t + '.png'), Buffer.from(d.split(',')[1], 'base64')); console.log('sheet', t); }
await browser.close(); server.close();
