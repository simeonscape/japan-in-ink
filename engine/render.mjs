// Render a Japan in Ink episode folder to MP4: node engine/render.mjs episodes/<date> [--scale 0.5] [--from 0 --to 10] [--stills] [--workers N]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn, execFileSync } from 'node:child_process';
import { createRequire } from 'node:module'; import os from 'node:os'; import { music, sfxTrack, writeWav } from './audio.mjs';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = createRequire(import.meta.url)('playwright')); }
const args = process.argv.slice(2); const ep = args.find(a => !a.startsWith('--')); if (!ep) { console.error('usage: render.mjs <episode-folder>'); process.exit(1); }
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const SCALE = parseFloat(opt('scale', '1')), ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const epDir = path.resolve(ep), epRel = '/' + path.relative(ROOT, epDir).split(path.sep).join('/');
// the 3D films are shot at 24 pictures a second: the video runs at 24 too, or every fourth picture shows twice and camera moves stutter
const FPS = (() => { try { return JSON.parse(fs.readFileSync(path.join(epDir, 'episode.json'), 'utf8')).art === 'film' ? 24 : 30; } catch { return 30; } })();
if (epRel.startsWith('/..')) { console.error('episode folder must be inside', ROOT); process.exit(1); }
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok)); const port = server.address().port;
const INK = true; const STAGE = 'ink.html'; // the ink (sumi-e 2D) stage is the only engine
// plain 2D canvas on the CPU (GitHub's machines have no GPU)
const browser = await chromium.launch({ ...(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {}), args: ['--disable-gpu', '--disable-accelerated-2d-canvas', '--disable-gpu-compositing'] });
const page = await browser.newPage({ viewport: { width: Math.round(1080 * SCALE), height: Math.round(1920 * SCALE) } });
page.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) console.error('[page]', m.text()); }); page.on('pageerror', e => { console.error('[page error]', e.message); });
const URL_ = `http://127.0.0.1:${port}/engine/${STAGE}?ep=${encodeURIComponent(epRel)}&scale=${SCALE}`;
await page.goto(`http://127.0.0.1:${port}/engine/${STAGE}?ep=${encodeURIComponent(epRel)}&scale=${SCALE}`);
await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
const DUR = await page.evaluate(() => window.EPISODE_DURATION); const SHOTS = await page.evaluate(() => window.SHOTS); const CALLOUTS = await page.evaluate(() => window.CALLOUTS || []);
const from = parseFloat(opt('from', '0')), to = Math.min(DUR, parseFloat(opt('to', String(DUR))));
const out = path.join(epDir, 'out'); fs.mkdirSync(out, { recursive: true });
if (opt('at', '')) { // QC: frames at given times, e.g. --at 0.2,5.1
  for (const t of opt('at', '').split(',').map(Number)) { const b64 = await page.evaluate((t) => window.frame(t, 0.9), t); fs.writeFileSync(path.join(out, `at_${t.toFixed(2)}.jpg`), Buffer.from(b64, 'base64')); }
  await browser.close(); server.close(); process.exit(0); }
if (args.includes('--stills')) { // QC: one frame from the middle of every shot, tiled into a contact sheet
  const sd = path.join(out, 'stills'); fs.rmSync(sd, { recursive: true, force: true }); fs.mkdirSync(sd);
  for (const [i, s] of SHOTS.entries()) { const b64 = await page.evaluate((t) => window.frame(t, 0.85), (s.start + s.end) / 2); fs.writeFileSync(path.join(sd, String(i).padStart(3, '0') + '.jpg'), Buffer.from(b64, 'base64')); }
  await browser.close(); server.close(); const cols = 8, rows = Math.ceil(SHOTS.length / cols);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-pattern_type', 'glob', '-i', path.join(sd, '*.jpg'), '-vf', `scale=180:-1,tile=${cols}x${rows}:padding=4`, '-frames:v', '1', path.join(out, 'contact_sheet.jpg')]);
  console.log('wrote', path.join(out, 'contact_sheet.jpg'), SHOTS.length, 'shots,', DUR.toFixed(1), 's'); process.exit(0);
}
const UP = args.includes('--upscale'); // optional: render smaller and upscale to 1080x1920
const tag = !UP && (args.includes('--preview') || SCALE < 1) ? '_preview' : '';
// ---- audio ----
const meta = JSON.parse(fs.readFileSync(path.join(epDir, 'episode.json'), 'utf8'));
const events = []; SHOTS.forEach((s, i) => { if (i > 0) events.push({ t: s.start - (INK ? 0.05 : 0.1), name: INK ? 'brush' : 'whoosh', gain: INK ? 0.1 : 0.12 }); if (INK) for (const e of s.effects) { if (e === 'splash') events.push({ t: s.start, name: 'taiko', gain: 0.5 }); if (e === 'shake') events.push({ t: s.start, name: 'taiko', gain: 0.6 }); if (e === 'flash') events.push({ t: s.start, name: 'gong', gain: 0.35 }); } for (const x of s.sfx || []) { const o = typeof x === 'string' ? { name: x } : x; events.push({ t: s.start + (o.at || 0), name: o.name, gain: (o.gain ?? 0.8) * 0.45 }); } for (const e of s.effects) if (e === 'explosion') events.push({ t: s.start, name: 'boom', gain: 0.6 }); });
if (INK) { // scene ambience beds, brush-wipe whooshes, hyoshigi clacks on number stamps
  const AMBS = { valley: 'wind', field: 'wind', road: 'wind', snow: 'wind', temple: 'wind', village: 'wind', sea: 'waves', battlefield: 'crackle', castle: 'crackle', market: 'crackle' };
  let a0 = 0; SHOTS.forEach((s, i) => { const nx = SHOTS[i + 1]; 
    if (!nx || nx.scene !== s.scene) { const nm = AMBS[s.scene]; if (nm) events.push({ t: a0, name: nm, gain: nm === 'crackle' ? 0.12 : 0.1, len: Math.max(0.5, s.end - a0 + 0.3) }); a0 = nx ? nx.start : 0; } });
  const HOOK_T = await page.evaluate(() => window.HOOK_T); if (HOOK_T !== null && HOOK_T !== undefined) { events.push({ t: HOOK_T + 0.02, name: 'clack', gain: 0.6 }); events.push({ t: HOOK_T + 0.02, name: 'boom', gain: 0.35 }); }
  for (const t of CALLOUTS) events.push({ t, name: 'clack', gain: 0.35 });
  SHOTS.forEach(s => { if (s.effects.includes('flash')) events.push({ t: s.start, name: 'chime', gain: 0.35 }); }); }
writeWav(path.join(out, 'music.wav'), music(DUR, meta.music_mood || (INK ? 'edo' : 'playful'))); writeWav(path.join(out, 'sfx.wav'), sfxTrack(DUR, events));
// ---- video frames ----
const vid = path.join(out, 'video_only.mp4');
const n0 = Math.round(from * FPS), n1 = Math.round(to * FPS); const t0 = Date.now();
const WORKERS = Math.max(1, Math.min(parseInt(opt('workers', String(INK ? os.cpus().length : 1))), 8));
const pages = [page]; for (let k = 1; k < WORKERS; k++) { const p = await browser.newPage({ viewport: { width: Math.round(1080 * SCALE), height: Math.round(1920 * SCALE) } }); p.on('pageerror', e => console.error('[page error]', e.message)); await p.goto(URL_); await p.waitForFunction(() => window.READY === true, null, { timeout: 120000 }); pages.push(p); }
const per = Math.ceil((n1 - n0) / WORKERS); let done = 0;
const segs = await Promise.all(pages.map(async (p, k) => { const a = n0 + k * per, b = Math.min(n1, a + per); const seg = path.join(out, `seg_${k}.mp4`); if (a >= b) return null;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', ...(UP ? ['-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.4'] : []), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', seg], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = a; f < b; f++) { const b64 = await p.evaluate((t) => window.frame(t, 0.92), f / FPS); const buf = Buffer.from(b64, 'base64'); if (f === n0) fs.writeFileSync(path.join(out, 'cover' + tag + '.jpg'), buf);
    if (!ff.stdin.write(buf)) await new Promise(ok => ff.stdin.once('drain', ok)); done++; if (k === 0 && (f - a) % 60 === 0) process.stdout.write(`\rframe ${done}/${n1 - n0}  ${((Date.now() - t0) / Math.max(1, done)).toFixed(0)} ms/frame (all workers)   `); }
  ff.stdin.end(); await new Promise(ok => ff.on('close', ok)); return seg; }));
const list = path.join(out, 'segs.txt'); fs.writeFileSync(list, segs.filter(Boolean).map(f => `file '${path.basename(f)}'`).join('\n'));
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', vid]); segs.filter(Boolean).forEach(f => fs.rmSync(f)); fs.rmSync(list);
await browser.close(); server.close(); console.log(`\nrendered ${n1 - n0} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s with ${WORKERS} workers`);
// ---- mix: voice + music bed (about 12 dB under) + sfx, loudness -14 LUFS ----
const voice = path.join(epDir, 'voice.mp3'); const hasVoice = fs.existsSync(voice); const final = path.join(out, `episode${tag}.mp4`);
const inputs = ['-i', vid, '-ss', String(from), '-t', String(to - from), '-i', path.join(out, 'music.wav'), '-ss', String(from), '-t', String(to - from), '-i', path.join(out, 'sfx.wav')];
if (hasVoice) inputs.push('-ss', String(from), '-t', String(to - from), '-i', voice);
const mix = hasVoice ? '[1:a]volume=0.35[m];[2:a]volume=0.5[s];[3:a]volume=1.6[v];[v][m][s]amix=inputs=3:normalize=0:duration=first[a]'
  : '[1:a]volume=1.0[m];[2:a]volume=0.5[s];[m][s]amix=inputs=2:normalize=0[a]';
const raw = path.join(out, 'mix.wav');
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...inputs.slice(2), '-filter_complex', mix.replace(/\[(\d)\:a\]/g, (m, d) => `[${d - 1}:a]`), '-map', '[a]', '-ar', '48000', raw]);
// two-pass loudness: measure, then apply linearly, then limit peaks
let m; try { const err = execFileSync('sh', ['-c', `ffmpeg -hide_banner -i "${raw}" -af loudnorm=I=-14:LRA=3:TP=-2:print_format=json -f null - 2>&1`]).toString(); m = JSON.parse(err.slice(err.lastIndexOf('{'), err.lastIndexOf('}') + 1)); } catch { m = null; }
const ln = m ? `loudnorm=I=-14:LRA=3:TP=-2:measured_I=${m.input_i}:measured_LRA=${m.input_lra}:measured_TP=${m.input_tp}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,alimiter=limit=0.79:level=false` : 'loudnorm=I=-14:LRA=3:TP=-2';
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', vid, '-i', raw, '-af', ln, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', final]);
fs.rmSync(raw); fs.rmSync(vid); console.log('wrote', final, `(${(to - from).toFixed(1)} s, ${n1 - n0} frames)`);
