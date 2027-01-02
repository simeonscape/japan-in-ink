// Validate a Japan in Ink episode: node scripts/check.mjs <episode-dir>. Exit 1 on errors.
import fs from 'node:fs'; import path from 'node:path';
const dir = process.argv[2]; const ep = JSON.parse(fs.readFileSync(path.join(dir, 'episode.json'), 'utf8'));
// a Short filmed in the 3D town ("art": "film") describes each shot in a "film" block (blender/film/kit.py checks those):
// map it onto the 2D fields so the story gates below work the same way
const FILM = ep.art === 'film' && ep.film_cast;
const STICK = FILM && ep.figures === 'stick';      // stickmen (docs/stick_reference.md): a shot's "act" says pose, face and what changes during the shot
const acts = c => { const a = c.act ?? c.pose ?? 'stand', L = Array.isArray(a) ? a.map(k => k[1]) : [a]; let pose = 'stand', face = 'calm'; return L.map(k => { if (typeof k === 'string') pose = k; else { if (k.pose) pose = k.pose; if (k.face) face = k.face; } return { pose, face: k.face || (typeof k === 'string' || k.pose ? { shock: 'shock', cheer: 'happy', headhold: 'worried', shout: 'shout' }[pose] || face : face), own: Object.keys(k).some(x => /^(hand|lean|tilt|hip|foot|look)/.test(x)) }; }); };
if (FILM) {
  ep.cast = Object.fromEntries(Object.entries(ep.film_cast).map(([k, c]) => [k, { type: c.type }]));
  for (const s of ep.shots) { const f = s.film || {};
    s.scene = f.view || 'none'; s.shot = { establish: 'wide', aerial: 'wide' }[f.frame] || f.frame || 'medium';
    s.cast = (f.cast || []).map(c => ({ id: c.who, pose: (c.pose || 'stand').replace(/_h$/, ''), face: ep.film_cast[c.who]?.faces?.[c.pose] || 'neutral' }));
    s.props = (f.props || []).map(q => ({ type: q.kind === 'fire' ? 'fire' : 'umbrella' }));
    s._est = ['establish', 'aerial'].includes(f.frame);
    if (STICK) { s.cast = s.cast.map((q, i) => { const c = f.cast[i], A = acts(c); return { id: c.who, pose: c.gait || (A.at(-1).pose === 'stand' && (A.length > 1 || A[0].own || c.to) ? 'act' : A.at(-1).pose), face: A.at(-1).face, faces: A.map(a => a.face) }; });
      s.props = s.props.concat((f.sets || []).map(q => ({ type: q.set })), (f.cast || []).filter(c => c.hold).map(c => ({ type: c.hold }))); } }
}
const SCENES = ['valley', 'field', 'village', 'castle', 'temple', 'court', 'road', 'sea', 'night', 'snow', 'battlefield', 'market', 'shrine', 'room', 'bamboo'];
const SHOTS = ['wide', 'medium', 'close', 'insert'];
const TYPES = ['farmer', 'samurai', 'lord', 'monk', 'merchant', 'woman', 'soldier', 'ninja', 'child', 'scribe', 'foreigner'];
const POSES = ['stand', 'point', 'shock', 'think', 'laugh', 'give', 'hold', 'shrug', 'angry', 'cheer', 'bow', 'wave', 'scared', 'sneak', 'walk', 'run', 'kneel'];
const FACES = ['neutral', 'worried', 'sly', 'shock', 'happy', 'angry', 'proud', 'bored', 'sad'];
const PROPS = ['cart', 'cart_swords', 'swords_pile', 'weapons_pile', 'notice', 'sign', 'coins', 'rice', 'fire', 'buddha', 'castle', 'boat', 'table', 'banner', 'bucket', 'buckets', 'barrel', 'barrels', 'crowd', 'scroll', 'cormorant', 'cormorants', 'dummy', 'dummies', 'rocks', 'umbrella', 'umbrellas'];
const HOLDS = ['sword', 'scroll', 'coin', 'cup', 'gun', 'letter', 'lantern', 'bucket', 'yoke', 'cane', 'torch', 'umbrella'];
const FX = ['splash', 'flash', 'red', 'speed', 'snow', 'rain', 'shake'];
const err = [], warn = [];
const words = ep.voiceover.trim().split(/\s+/); const sents = ep.voiceover.split(/(?<=[.!?])\s+/);
if (words.length < 155 || words.length > 212) err.push(`word count ${words.length} (want 165-195, about 52-62 s at 190 wpm: hook, stakes, doubt, three escalation beats, the why, the payoff)`);
else if (words.length < 165 || words.length > 195) warn.push(`word count ${words.length} (aim for 165-195)`);
const hook = sents[0].trim(), hookN = hook.split(/\s+/).length;
if (hookN > 12) err.push(`the hook (first sentence) has ${hookN} words: 12 or fewer, so it is said in about 2 seconds`);
if (/^(in|on|at|during|back in|long ago|once)\b/i.test(hook) || /^\d/.test(hook)) err.push('the hook starts with a setting or date: start with the person and the strange action (see prompts/daily_task.md)');
if (/\?$/.test(hook)) err.push('the hook is a question: make it a surprising true claim');
if (hookN < 6) warn.push(`the hook has only ${hookN} words: show the hero AND the strange action`);
if (/\b1\d{3}\b/.test(hook)) err.push('the hook has a year in it: dates go after the hook (the hook is the hero doing the strange action)');
if (/\b(was|were|had|did)\b/i.test(hook)) warn.push('the hook sounds like past tense: tell it in the present tense ("He\'s setting fire to...")');
// ---- the story formula (prompts/daily_task.md step 4) ----
const lower = ep.voiceover.toLowerCase(), firstQuote = ep.voiceover.search(/["\u201c]/);
if (firstQuote < 0) err.push('no quoted line: add a doubter in the scene saying he is wrong, in one short quoted line, by about 12 s');
else if (ep.voiceover.slice(0, firstQuote).split(/\s+/).length > 60) warn.push('the first quoted line comes late: the doubter should speak by about 12 s (the first ~45 words)');
const turns = sents.slice(1).filter(x => /^(but|then|so|until|now|still)\b/i.test(x.trim())).length;
if (turns < 3) err.push(`${turns} escalation beats start with a turn word (want 3+: sentences starting But / Then / So / Until / Now / Still that raise the stakes)`);
const whyAt = lower.search(/\b(you see|it's called|it\u2019s called|well,)/);
if (whyAt < 0) err.push('no "You see," / "It\'s called" / "Well," beat: explain the mechanism plainly near the end');
else if (whyAt < lower.length * 0.55) warn.push('the why ("You see...") comes before the last ~45% of the script: hold the answer back longer');
const shotWords = ep.shots.map(s => s.words.trim()).join(' ').split(/\s+/);
if (shotWords.join(' ') !== words.join(' ')) err.push('shots[].words joined together must equal the voiceover exactly, in order');
const lo = Math.ceil(words.length / 8), hi = Math.floor(words.length / 3.5); if (ep.shots.length < lo || ep.shots.length > hi) err.push(`${ep.shots.length} shots for ${words.length} words (want ${lo}-${hi}: a new picture every 4-8 words)`);
// ---- quality gates: these are the mistakes that made weak episodes ----
const s0 = ep.shots[0] || {};
if (!(s0.fx || []).length) err.push('shot 1 needs an fx (splash or flash) so the opening hits');
if ((s0.cast || []).length + (s0.props || []).length < 2) err.push('shot 1 must be busy: at least 2 people/props that show the hook');
if (s0.shot === 'wide') err.push('shot 1 is wide: open on a close or medium shot of the hero doing the strange action');
const count = {}; ep.shots.forEach(s => (s.cast || []).forEach(c => { if (ep.cast?.[c.id]?.type !== 'scribe') count[c.id] = (count[c.id] || 0) + 1; }));
const hero = ep.hero || Object.keys(count).sort((a, b) => count[b] - count[a])[0];
if (ep.hero && !ep.cast?.[ep.hero]) err.push(`hero ${ep.hero} is not in cast`);
if (hero) {
  const h0 = (s0.cast || []).find(c => c.id === hero);
  if (!h0) err.push(`shot 1 must show the hero (${hero}) doing the strange action`);
  else if (!h0.pose || ['stand', 'bow'].includes(h0.pose)) err.push(`shot 1: the hero (${hero}) is just standing: give him an action pose and the key object`);
  const faces = new Set(ep.shots.flatMap(s => (s.cast || []).filter(c => c.id === hero).flatMap(c => c.faces || [c.face || 'neutral'])));
  if (faces.size < 4) err.push(`the hero (${hero}) has only ${faces.size} different faces: change his face with the story (want 4+)`);
}
if (!STICK && !ep.shots.some(s => s.shot === 'insert')) err.push('no insert shot: show the key object up close when the why is explained, so the mechanism is seen');
const last = ep.shots.at(-1) || {};
if (!(last.fx || []).length) err.push('the last shot is the payoff: give it the big fx (splash, shake or flash)');
if (ep.cast?.[(last.cast || [])[0]?.id]?.type === 'scribe' && (last.cast || []).length === 1) err.push('the last shot is the payoff moment, not the Scribe: end on the climax');
const lone = ep.shots.filter(s => (s.cast || []).length === 1 && !(s.props || []).length && ['stand', undefined].includes(s.cast[0].pose)).length;
if (lone > ep.shots.length / 4) err.push(`${lone} of ${ep.shots.length} shots are one person standing with nothing happening (max 1 in 4)`);
if (ep.title && ep.title.length > 60) err.push(`title is ${ep.title.length} characters (under 50: the question, never the answer)`);
else if (ep.title && ep.title.length > 50) warn.push(`title is ${ep.title.length} characters (aim for under 50)`);
const fxN = ep.shots.reduce((n, s) => n + (s.fx || []).length, 0); if (fxN < 2 || fxN > 6) err.push(`${fxN} fx in total (want 2-6: restraint looks premium)`);
const coN = ep.shots.filter(s => s.callout).length; if (coN < 1 || coN > 3) err.push(`${coN} callouts (want 1-3, only the single most important name, date or number)`);
let run = 1; ep.shots.forEach((s, i) => { const p = ep.shots[i - 1]; if (!p) return; run = p.scene === s.scene ? run + 1 : 1; if (run === (STICK ? 15 : 7)) err.push(`shots ${i - run + 2}-${i + 1}: ${run} shots in a row in ${s.scene} (cut away to another scene now and then)`);
  const sig = x => [x.scene, x.shot || 'medium', (x.cast || []).map(c => c.id + c.pose + c.face).sort().join(), (x.props || []).map(q => q.type).sort().join()].join('|');
  if (sig(s) === sig(p)) err.push(`shots ${i}-${i + 1} look the same (change the framing, pose, face or scene)`); });
for (const k of ['title', 'place', 'year', 'description', 'facts', 'hashtags', 'first_comment']) if (!ep[k]) err.push(`missing ${k}`);
for (const [id, c] of Object.entries(ep.cast || {})) if (!TYPES.includes(c.type)) err.push(`cast ${id}: unknown type ${c.type}`);
ep.shots.forEach((s, i) => { const n = `shot ${i + 1}`;
  if (FILM) { if (!s.film) err.push(`${n}: no "film" block`); } else if (ep.art === 'town' ? !fs.existsSync(path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'art', 'town', s.scene + '.jpg')) : !SCENES.includes(s.scene)) err.push(`${n}: unknown scene ${s.scene}` + (ep.art === 'town' ? ' (no art/town/' + s.scene + '.jpg: render it with blender/town/plates.py)' : ''));
  if (s.shot && !SHOTS.includes(s.shot)) err.push(`${n}: unknown shot ${s.shot}`);
  const wc = s.words.trim().split(/\s+/).length; if (wc > 12) warn.push(`${n}: ${wc} words in one shot (split it)`);
  for (const c of s.cast || []) { if (!ep.cast?.[c.id]) err.push(`${n}: cast id ${c.id} not in cast`); if (FILM) continue; if (c.pose && !POSES.includes(c.pose)) err.push(`${n}: pose ${c.pose}`); if (c.face && !FACES.includes(c.face)) err.push(`${n}: face ${c.face}`); if (c.holds && !HOLDS.includes(c.holds)) err.push(`${n}: holds ${c.holds}`); if (c.x != null && (c.x < 0.1 || c.x > 0.9)) warn.push(`${n}: ${c.id} x=${c.x} near the edge`); }
  for (const p of s.props || []) if (!FILM && !PROPS.includes(p.type)) err.push(`${n}: prop ${p.type}`);
  for (const f of s.fx || []) if (!FX.includes(f)) err.push(`${n}: fx ${f}`);
  if ((s.shot === 'close' || s.shot === 'insert') && s.focus && !(s.cast || []).some(c => c.id === s.focus) && !(s.props || []).some(p => (p.id || p.type) === s.focus)) err.push(`${n}: focus ${s.focus} is not in this shot`);
  if (!s._est && !(s.cast || []).length && !(s.props || []).length) err.push(`${n}: nobody and nothing in the shot (add the people or the prop the words are about)`);
  if (!s._est && s.shot === 'wide' && (s.cast || []).length === 1 && !(s.props || []).length) err.push(`${n}: one tiny person in a wide shot reads as empty (add people or a prop, or use medium)`);
});
if (STICK) {
  // ---- what made the first film Shorts feel stiff (Sonny, 2026-12-31): one frozen pose a shot, the same camera, people cut off ----
  // ---- and what makes a good one ("there is always action, and something happening"): something physical happens in every take ----
  const F = ep.shots.map(s => s.film || {}), far = p => Array.isArray(p) && p.slice(1).reduce((a, k, i) => a + Math.hypot(k[1] - p[i][1], k[2] - p[i][2]), 0) > .8, deed = /"(?:push|kick|windup|reach|tripped|liefront|lieback|lift|cheer|shock|swim|crawl)"|"struggle"/;
  const happens = f => (f.cast || []).some(c => far(c.path) || c.to || c.gait || c.jump || c.throw || c.drop != null || deed.test(JSON.stringify(c.act || ''))) || (f.sets || []).some(q => ['t', 'kick', 'alarm', 'push', 'grow'].some(k => q[k] != null));
  const idle = F.map((f, i) => happens(f) ? 0 : i + 1).filter(Boolean); if (idle.length > F.length * .1) err.push(`nothing physical happens in shots ${idle.join(', ')}: somebody runs, falls, throws, pushes, pulls, or a thing flies, breaks, burns, splashes (max 1 in 10 without)`);
  const still = F.filter(f => (f.cast || []).length && !(f.cast || []).some(c => c.path || c.gait || c.to || c.talk || (Array.isArray(c.act) && c.act.length > 1))).length; if (still) err.push(`in ${still} of ${F.length} shots nobody acts: "act": [[0, ...], ["@word", ...]], "path", "jump"`);
  const free = F.filter(f => f.cam).length; if (free < F.length * .6) err.push(`only ${free} of ${F.length} shots have a camera of their own ("cam"; want 6 in 10)`);
  F.forEach((f, i) => { if (i && f.cam && F[i - 1].cam && JSON.stringify(f.cam.keys?.[0] ?? f.cam.at) === JSON.stringify(F[i - 1].cam.keys?.[0] ?? F[i - 1].cam.at) && f.view === F[i - 1].view) err.push(`shots ${i}-${i + 1}: the same camera twice: change the side, height or distance`); });
  const moods = F.map(f => f.mood || ep.film_mood || 'day'); let sw = 0; moods.forEach((m, i) => { if (i && m !== moods[i - 1]) sw++; }); if (ep.shots.length > 34) err.push(`${ep.shots.length} cuts: join them into 20-30 takes of 2-4 s, the camera travels from one beat to the next`);
  if (sw > 6) warn.push(`day and night change ${sw} times: is the story told in the order it happens?`);
  const { spawnSync } = await import('node:child_process'), r = spawnSync('python3', [path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'blender/film/framing.py'), dir], { encoding: 'utf8' });
  if (!r.stdout && r.status) err.push('framing.py failed: ' + r.stderr.trim().split('\n').at(-1));
  for (const l of r.stdout.split('\n').filter(Boolean)) (l.startsWith('ERROR') ? err : warn).push(l.replace(/^\w+: /, ''));
  try { const tmp = fs.mkdtempSync(path.join((await import('node:os')).tmpdir(), 'act-')), k = spawnSync('python3', [path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'blender/film/kit.py'), dir, tmp, '--fake-timing'], { encoding: 'utf8' });
    if (!k.status) for (const [, m] of (await import('../blender/film/acting.mjs')).acting(JSON.parse(fs.readFileSync(path.join(tmp, 'cast.json'), 'utf8')))) warn.push(m); fs.rmSync(tmp, { recursive: true }); } catch (e) { warn.push('acting.mjs failed: ' + e.message); }      // a hand over a face, somebody who freezes
}
const back = /\b(years? (earlier|before|ago)|back in \d|earlier that|it all began|flash ?back)\b/i.exec(ep.voiceover); if (back) err.push(`"${back[0]}": the story jumps back in time. Tell it in the order it happens`);
const scenes = new Set(ep.shots.map(s => s.scene)); if (scenes.size < 3) warn.push(`only ${scenes.size} different scenes`);
console.log(`${words.length} words, ${ep.shots.length} shots, ${scenes.size} scenes, about ${(words.length / 190 * 60).toFixed(0)} s at 190 wpm`);
warn.forEach(w => console.log('warn:', w)); err.forEach(e => console.log('ERROR:', e)); process.exit(err.length ? 1 : 0);
