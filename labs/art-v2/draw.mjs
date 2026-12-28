// node draw.mjs sheet OUT.png '[{"pose":"stand"}]'   |   node draw.mjs frames OUTDIR   (every pose as 24 frames: <pose>_0001.png ...)
import path from 'node:path'; import fs from 'node:fs'; import { createRequire } from 'node:module'; const D = path.dirname(new URL(import.meta.url).pathname), { chromium } = createRequire(path.join(D, '../../package.json'))('playwright');
const b = await chromium.launch(fs.existsSync('/opt/pw-browsers/chromium') ? { executablePath: '/opt/pw-browsers/chromium' } : {}), p = await b.newPage(); p.on('pageerror', e => console.error(e.message)); await p.goto('file://' + path.join(D, 'samurai.html')); const [, , mode, out, arg] = process.argv, save = (f, u) => fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64'));
if (mode === 'sheet') save(out, await p.evaluate(l => sheet(l), JSON.parse(arg)));
else if (mode === 'one') save(out, await p.evaluate(o => frame(o), JSON.parse(arg)));
else { fs.mkdirSync(out, { recursive: true }); const F = { walk: 'calm', stand: 'calm', talk: 'talk', hilt: 'stern', point: 'talk' };
  for (const [pose, face] of Object.entries(F)) for (let k = 0; k < 24; k++) save(`${out}/${pose}_${String(k + 1).padStart(4, '0')}.png`, await p.evaluate(o => frame(o), { pose, face, t: k / 24, blink: pose !== 'talk' && (k === 20 || k === 21), mouth: face === 'talk' ? ['open', 'half', 'flat', 'half'][Math.floor(k / 3) % 4] : undefined })); }
await b.close();
