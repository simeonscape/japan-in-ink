// Post-render tester: node engine/qa.mjs episodes/<slot> [--video] [--strict]
// Looks for the mistakes a viewer would notice: people or props floating above or sunk into the ground,
// people cut off by the frame or walking out of it, people standing inside each other or inside a fire,
// a shot with nothing in it, the focus of a close-up off screen, captions or stamps over a face,
// blank or flashing frames, and (with --video, after render.mjs) a broken MP4: size, length, audio, loudness, silences.
// Writes <ep>/out/qa_report.json and <ep>/out/qa_issues.jpg (the frames with problems, boxed in red).
// Exit code 1 when there is any ERROR (warnings never fail). --strict also fails on warnings.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = createRequire(import.meta.url)('playwright')); }
const args = process.argv.slice(2); const ep = args.find(a => !a.startsWith('--')); if (!ep) { console.error('usage: qa.mjs <episode-folder> [--video] [--strict]'); process.exit(2); }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const epDir = path.resolve(ep), epRel = '/' + path.relative(ROOT, epDir).split(path.sep).join('/');
if (epRel.startsWith('/..')) { console.error('episode folder must be inside', ROOT); process.exit(2); }
const out = path.join(epDir, 'out'); fs.mkdirSync(out, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok)); const port = server.address().port;
const browser = await chromium.launch({ ...(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {}), args: ['--disable-gpu', '--disable-accelerated-2d-canvas', '--disable-gpu-compositing'] });
const page = await browser.newPage({ viewport: { width: 540, height: 960 } }); page.on('pageerror', e => console.error('[page error]', e.message));
await page.goto(`http://127.0.0.1:${port}/engine/ink.html?ep=${encodeURIComponent(epRel)}&scale=0.5${args.includes('--oldground') ? '&oldground=1' : ''}`);
await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
const DUR = await page.evaluate(() => window.EPISODE_DURATION); const SHOTS = await page.evaluate(() => window.SHOTS);
const meta = JSON.parse(fs.readFileSync(path.join(epDir, 'episode.json'), 'utf8'));

const issues = []; const seen = new Set();
const add = (level, code, t, shotN, msg, boxes = []) => { const k = code + '|' + shotN + '|' + msg; if (seen.has(k)) return; seen.add(k); issues.push({ level, code, t: +t.toFixed(2), shot: shotN, msg, boxes }); };
const TOL = 40; // world px: about a foot's height at medium framing

// sample every written shot (and its automatic splits) near the start, the middle and the end
const times = []; for (const s of SHOTS) { const d = s.end - s.start; for (const f of [0.08, 0.5, 0.92]) times.push(Math.min(DUR - 0.01, s.start + d * f)); }
let prevLuma = null, prevShot = null; const lumaSamples = [];
for (const t of times) {
  const b64 = await page.evaluate((tt) => window.frame(tt, 0.7), t); const L = await page.evaluate(() => window.LAST);
  const { cam, W, H, shot } = L; const label = `${(shot.n ?? shot.i) + 1}${shot.part ? '.' + shot.part : ''}`; const toS = (x, y) => [(x - cam.cx) * cam.z + W / 2, (y - cam.cy) * cam.z + H / 2];
  const ents = L.ents.map(e => { const [x0, y0] = toS(e.x - e.w / 2, e.top), [x1, y1] = toS(e.x + e.w / 2, e.footY); return { ...e, sx0: x0, sy0: y0, sx1: x1, sy1: y1 }; });
  const onScreen = e => Math.max(0, Math.min(e.sx1, W) - Math.max(e.sx0, 0)) * Math.max(0, Math.min(e.sy1, H) - Math.max(e.sy0, 0)) / Math.max(1, (e.sx1 - e.sx0) * (e.sy1 - e.sy0));
  const box = e => [Math.round(e.sx0), Math.round(e.sy0), Math.round(e.sx1 - e.sx0), Math.round(e.sy1 - e.sy0)];
  const people = ents.filter(e => e.kind === 'person'), props = ents.filter(e => e.kind === 'prop');
  // 1. floating or sunk: feet versus the ground the engine expects and the ground actually painted on the plate
  for (const e of [...people, ...props.filter(p => p.grounded)]) {
    if (onScreen(e) < 0.2 || e.spot) continue;   // stood on a spot of a rendered town view: on the ground by construction
    const what = e.kind === 'person' ? `${e.id}` : `prop ${e.type}`, gap = L.ground - (e.footY - 5);
    if (Math.abs(gap) > TOL) add('ERROR', 'floating', t, label, `${what} ${gap > 0 ? 'floats' : 'is sunk'} ${Math.abs(Math.round(gap))} px ${gap > 0 ? 'above' : 'into'} the ground painted in ${shot.scene}`, [box(e)]);
  }
  // 2. framing: cut off, walking out, focus off screen, empty shot
  if (shot.shot !== 'close' && shot.shot !== 'insert') for (const e of people) {
    const vis = onScreen(e); const sideCut = Math.max(0, -e.sx0) + Math.max(0, e.sx1 - W), frac = sideCut / Math.max(1, e.sx1 - e.sx0);
    if (vis > 0 && frac > 0.35) add('ERROR', 'cut_off', t, label, `${e.id} is ${Math.round(frac * 100)}% outside the ${frac === 1 ? '' : 'left/right '}edge of the frame`, [box(e)]);
    else if (vis > 0 && e.sy0 < -0.12 * (e.sy1 - e.sy0)) add('WARN', 'head_cut', t, label, `${e.id}'s head is cut off by the top of the frame`, [box(e)]);
    if (e.moving && vis < 0.5 && t > shot.start + 0.2) add('ERROR', 'walked_off', t, label, `${e.id} walks out of the frame before the shot ends (move them in from the other side, or use a shorter walk)`, [box(e)]);
  }
  if (shot.focus && (shot.shot === 'close' || shot.shot === 'insert')) { const f = ents.find(e => e.id === shot.focus || e.type === shot.focus); if (f && onScreen(f) < 0.25) add('ERROR', 'focus_missing', t, label, `the ${shot.shot} shot's focus (${shot.focus}) is not on screen`, [box(f)]); }
  if (!ents.some(e => onScreen(e) > 0.3)) add('ERROR', 'empty', t, label, 'nobody and nothing is on screen (only the background)');
  // 3. people inside each other, people standing in fire
  for (let i = 0; i < people.length; i++) for (let j = i + 1; j < people.length; j++) { const a = people[i], b = people[j]; const ov = Math.min(a.sx1, b.sx1) - Math.max(a.sx0, b.sx0);
    if (a.spot && b.spot && Math.abs(a.sy1 - b.sy1) > 0.2 * Math.min(a.sy1 - a.sy0, b.sy1 - b.sy0)) continue;   // one stands well behind the other in the view
    if (ov > 0.6 * Math.min(a.sx1 - a.sx0, b.sx1 - b.sx0) && onScreen(a) > 0.3 && onScreen(b) > 0.3) add('ERROR', 'overlap', t, label, `${a.id} and ${b.id} stand inside each other (move them apart on x)`, [box(a), box(b)]); }
  for (const f of props.filter(p => p.type === 'fire')) for (const a of people) { const ov = Math.min(a.sx1, f.sx1) - Math.max(a.sx0, f.sx0); if (a.spot && f.spot && Math.abs(a.sy1 - f.sy1) > 0.2 * (a.sy1 - a.sy0)) continue; if (ov > 0.45 * (a.sx1 - a.sx0)) add('ERROR', 'in_fire', t, label, `${a.id} is standing in the fire`, [box(a), box(f)]); }
  for (const a of people) for (const p of props.filter(p => p.grounded && p.type !== 'fire' && p.type !== 'crowd')) { const ov = Math.min(a.sx1, p.sx1) - Math.max(a.sx0, p.sx0); if (ov > 0.85 * (a.sx1 - a.sx0) && (p.sy1 - p.sy0) > 0.5 * (a.sy1 - a.sy0)) add('WARN', 'merged_prop', t, label, `${a.id} is drawn on top of the ${p.type}: move one of them`, [box(a), box(p)]); }
  // 4. two people facing away from each other in a talking shot
  // a held item (torch, sword, scroll...) whose hand is off screen, or whose tip runs off the frame: the viewer can't see what he holds
  for (const e of people) { if (!e.hand || onScreen(e) < 0.5) continue; const [hx, hy] = toS(e.hand[0], e.hand[1]), tipY = hy - (e.holds === 'torch' || e.holds === 'sword' ? 170 : 60) * e.sc * cam.z, pad = 30;
    if (hx < pad || hx > W - pad || hy > H || (tipY < 0 && shot.shot !== 'close')) add('WARN', 'held_item_cut', t, label, `${e.id}'s ${e.holds} is cut off by the frame edge; move him toward the centre or use a pose that keeps the hand in`, [[Math.round(hx - 40), Math.round(Math.max(0, tipY)), 80, Math.round(Math.max(40, hy - Math.max(0, tipY)))]]); }
  if (people.length === 2 && shot.shot !== 'close') { const [l, r] = [...people].sort((a, b) => a.x - b.x); if (l.facing === 'left' && r.facing === 'right' && !l.moving && !r.moving) add('WARN', 'facing_away', t, label, `${l.id} and ${r.id} face away from each other`); }
  // 5. captions and stamps over faces
  for (const e of people) { if (onScreen(e) < 0.3) continue; const hy0 = e.sy0, hy1 = e.sy0 + (e.sy1 - e.sy0) * 0.3, hx0 = e.sx0 + (e.sx1 - e.sx0) * 0.2, hx1 = e.sx1 - (e.sx1 - e.sx0) * 0.2;
    for (const [nm, r] of [['caption', L.caption], ['callout stamp', L.callout]]) { if (!r) continue; const x0 = r.cx - r.w / 2, x1 = r.cx + r.w / 2, y0 = r.cy - r.h / 2, y1 = r.cy + r.h / 2;
      const ov = Math.max(0, Math.min(x1, hx1) - Math.max(x0, hx0)) * Math.max(0, Math.min(y1, hy1) - Math.max(y0, hy0)); if (ov > 0.4 * (hx1 - hx0) * (hy1 - hy0)) add('WARN', 'text_over_face', t, label, `the ${nm} covers ${e.id}'s face`, [[Math.round(hx0), Math.round(hy0), Math.round(hx1 - hx0), Math.round(hy1 - hy0)]]); } }
  // 6. pixels: blank frames and sudden brightness jumps inside a shot
  const st = await page.evaluate(() => { const c = document.getElementById('c'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data; let s = 0, s2 = 0, n = 0; for (let i = 0; i < d.length; i += 4 * 37) { const v = (d[i] + d[i + 1] + d[i + 2]) / 3; s += v; s2 += v * v; n++; } const m = s / n; return { mean: m, sd: Math.sqrt(Math.max(0, s2 / n - m * m)) }; });
  lumaSamples.push(st.mean);
  if (st.sd < 8) add('ERROR', 'blank', t, label, `the frame is almost blank (contrast ${st.sd.toFixed(1)})`);
  if (prevLuma !== null && prevShot === shot.n && Math.abs(st.mean - prevLuma) > 70) add('WARN', 'flash', t, label, `brightness jumps by ${Math.round(Math.abs(st.mean - prevLuma))} inside one shot`);
  prevLuma = st.mean; prevShot = shot.n;
  const bad = issues.filter(i => i.t === +t.toFixed(2)); if (bad.length) fs.writeFileSync(path.join(out, `qa_${t.toFixed(2)}.jpg`), Buffer.from(b64, 'base64'));
}
await browser.close(); server.close();

// 7. the rendered MP4 (after render.mjs)
if (args.includes('--video')) { const mp4 = path.join(out, 'episode.mp4');
  if (!fs.existsSync(mp4)) add('ERROR', 'no_video', 0, '-', 'out/episode.mp4 is missing');
  else { const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', mp4]).toString());
    const v = probe.streams.find(s => s.codec_type === 'video'), a = probe.streams.find(s => s.codec_type === 'audio'), dur = parseFloat(probe.format.duration);
    if (!v || v.width !== 1080 || v.height !== 1920) add('ERROR', 'video_size', 0, '-', `video is ${v ? v.width + 'x' + v.height : 'missing'}, want 1080x1920`);
    if (!a) add('ERROR', 'no_audio', 0, '-', 'the video has no audio track');
    if (Math.abs(dur - DUR) > 1.5) add('ERROR', 'length', 0, '-', `video is ${dur.toFixed(1)} s but the episode is ${DUR.toFixed(1)} s`);
    if (dur > 180) add('ERROR', 'length', 0, '-', `video is ${dur.toFixed(0)} s: Shorts must be 3 minutes or less`);
    if (a) { const log = execFileSync('sh', ['-c', `ffmpeg -hide_banner -nostats -i "${mp4}" -af ebur128,silencedetect=n=-45dB:d=1.6 -f null - 2>&1 || true`]).toString();
      const I = parseFloat((log.match(/I:\s+(-?[\d.]+) LUFS\s*\n\s*Threshold/g) || []).pop()?.match(/-?[\d.]+/)?.[0]); if (!isNaN(I) && (I < -17 || I > -11)) add('WARN', 'loudness', 0, '-', `loudness ${I} LUFS (want about -14)`);
      for (const m of log.matchAll(/silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)/g)) { const s0 = +m[1], s1 = +m[2]; if (s0 > 1 && s1 < dur - 1.5) add('WARN', 'silence', s0, '-', `${(s1 - s0).toFixed(1)} s of silence at ${s0.toFixed(1)} s`); } } } }

// report + a sheet of the frames with problems, boxed in red
issues.sort((a, b) => (a.level === b.level ? a.t - b.t : a.level === 'ERROR' ? -1 : 1));
fs.writeFileSync(path.join(out, 'qa_report.json'), JSON.stringify({ episode: path.basename(epDir), duration: DUR, shots: SHOTS.length, samples: times.length, errors: issues.filter(i => i.level === 'ERROR').length, warnings: issues.filter(i => i.level === 'WARN').length, issues }, null, 1));
const frames = [...new Set(issues.filter(i => i.boxes.length || i.code === 'blank' || i.code === 'empty').map(i => i.t))].slice(0, 24);
for (const f of fs.readdirSync(out).filter(f => /^qa_[\d.]+\.jpg$/.test(f) && !frames.includes(+f.slice(3, -4)))) fs.rmSync(path.join(out, f));
if (frames.length) { const tiles = [];
  for (const t of frames) { const src = path.join(out, `qa_${t.toFixed(2)}.jpg`); if (!fs.existsSync(src)) continue; const bx = issues.filter(i => i.t === t).flatMap(i => i.boxes);
    const draw = bx.map(([x, y, w, h]) => `drawbox=x=${Math.max(0, x / 2)}:y=${Math.max(0, y / 2)}:w=${Math.max(4, w / 2)}:h=${Math.max(4, h / 2)}:color=red@0.9:t=5`).join(',') || 'null';
    const dst = path.join(out, `qa_box_${t.toFixed(2)}.jpg`); execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', src, '-vf', draw, dst]); tiles.push(dst); fs.rmSync(src); }
  if (tiles.length) { const cols = Math.min(6, tiles.length), rows = Math.ceil(tiles.length / cols);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...tiles.flatMap(f => ['-i', f]), '-filter_complex', `${tiles.map((_, k) => `[${k}:v]scale=270:480[v${k}]`).join(';')};${tiles.map((_, k) => `[v${k}]`).join('')}${tiles.length > 1 ? `xstack=inputs=${tiles.length}:layout=${tiles.map((_, k) => `${(k % cols) * 270}_${Math.floor(k / cols) * 480}`).join('|')}:fill=black` : 'null'}`, '-frames:v', '1', path.join(out, 'qa_issues.jpg')]);
    tiles.forEach(f => fs.rmSync(f)); } }
const nE = issues.filter(i => i.level === 'ERROR').length, nW = issues.length - nE;
console.log(`QA ${path.basename(epDir)}: ${times.length} frames checked in ${SHOTS.length} shots, ${nE} errors, ${nW} warnings`);
for (const i of issues) console.log(`${i.level === 'ERROR' ? 'ERROR' : 'warn '} shot ${i.shot} @${i.t}s [${i.code}] ${i.msg}`);
if (frames.length) console.log('see', path.join(out, 'qa_issues.jpg'));
process.exit(nE || (args.includes('--strict') && nW) ? 1 : 0);
