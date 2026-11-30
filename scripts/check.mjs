// Validate an episode before voicing/rendering: node scripts/check.mjs episodes/<date>
import fs from 'node:fs'; import path from 'node:path';
{ const _d = process.argv[2]; try { const _e = JSON.parse(fs.readFileSync(path.join(_d, 'episode.json'), 'utf8')); if (_e.engine === 'ink') { await import('./check_ink.mjs'); await new Promise(() => {}); } } catch (e) { if (e.code !== 'ENOENT' && !(e instanceof SyntaxError)) throw e; } }
const dir = process.argv[2]; const ep = JSON.parse(fs.readFileSync(path.join(dir, 'episode.json'), 'utf8'));
const MOVES = ['push_in', 'orbit', 'pull_back_reveal', 'fly_through', 'low_wide_angle', 'insert_closeup', 'top_down_map', 'cross_section_cutaway', 'screen_ui', 'whip'];
const POSES = ['stand', 'walk', 'run', 'point', 'shrug', 'cheer', 'cower', 'hold', 'hands_on_hips', 'think', 'sit', 'wave'];
const EXPR = ['neutral', 'smug', 'shocked', 'furious', 'scared', 'laughing', 'proud', 'sad', 'sleepy', 'determined'];
const FX = ['dust', 'dust_puff', 'sparks', 'fire', 'smoke', 'rain', 'snow', 'glitter', 'explosion'];
const SFX = ['whoosh', 'pop', 'ding', 'boom', 'thud', 'sparkle', 'tick', 'roar', 'sting', 'splash'];
const OBJ = ['box', 'cylinder', 'sphere', 'cone', 'wall', 'rock', 'cliff', 'mountain', 'tree', 'house', 'tower', 'rail_track', 'road', 'water', 'crate', 'barrel', 'table', 'cart', 'lantern', 'torch', 'sign', 'screen', 'newspaper', 'pipe', 'fence', 'flag', 'window_light', 'ship_hull', 'cow', 'bush', 'acacia', 'campfire'];
const LIGHT = ['low_side_sun', 'sunset', 'overcast', 'single_lamp_cone_with_dust', 'window_shafts', 'campfire_night', 'cold_interior', 'interior_warm', 'starlight'];
const err = [], warn = []; const words = ep.voiceover.trim().split(/\s+/); const sentences = ep.voiceover.split(/(?<=[.!?]["”]?)\s+/).filter(Boolean);
const joined = ep.shots.map(s => s.words).join(' ').replace(/\s+/g, ' ').trim();
if (joined !== ep.voiceover.replace(/\s+/g, ' ').trim()) err.push('shots[].words joined together must equal voiceover exactly');
if (words.length < 195 || words.length > 240) err.push(`word count ${words.length} (want 200-235)`);
if (sentences[0].split(/\s+/).length >= 15) err.push('first sentence must be under 15 words');
if (/\?$/.test(sentences[0])) err.push('cold open must not be a question');
if (ep.shots.length < 35 || ep.shots.length > 55) warn.push(`${ep.shots.length} shots (want 35-50)`);
if (/subscribe|follow for more|comment below/i.test(sentences.at(-1))) err.push('no outro at the end');
const sets = Object.keys(ep.sets || {}); const chars = Object.keys(ep.characters || {}); const named = {};
for (const [id, s] of Object.entries(ep.sets || {})) { if (s.light && !LIGHT.includes(s.light)) err.push(`set ${id}: unknown light ${s.light}`); for (const o of s.objects || []) { if (!OBJ.includes(o.type)) err.push(`set ${id}: unknown object ${o.type}`); if (o.name) (named[id] ||= new Set()).add(o.name); } }
ep.shots.forEach((s, i) => { const at = `shot ${i + 1}`;
  if (!sets.includes(s.set)) err.push(`${at}: unknown set ${s.set}`);
  if (!MOVES.includes(s.camera?.move)) err.push(`${at}: camera.move ${s.camera?.move} not supported`);
  const f = s.camera?.focus; if (typeof f === 'string' && !chars.includes(f) && !named[s.set]?.has(f)) err.push(`${at}: focus "${f}" is not a character or named object in ${s.set}`);
  if (s.light && !LIGHT.includes(s.light)) err.push(`${at}: unknown light ${s.light}`);
  for (const c of s.characters || []) { if (!chars.includes(c.id)) err.push(`${at}: unknown character ${c.id}`); if (c.pose && !POSES.includes(c.pose)) err.push(`${at}: pose ${c.pose}`); if (c.expression && !EXPR.includes(c.expression)) err.push(`${at}: expression ${c.expression}`); }
  for (const e of s.effects || []) { const t = e.type || e; if (!FX.includes(t)) err.push(`${at}: effect ${t}`); }
  for (const x of s.sfx || []) { const t = x.name || x; if (!SFX.includes(t)) warn.push(`${at}: sfx ${t} will play as "pop"`); }
  for (const o of s.props || []) if (!OBJ.includes(o.type)) err.push(`${at}: prop ${o.type}`);
  if (i > 0 && ep.shots[i - 1].camera?.move === s.camera?.move && ep.shots[i - 1].camera?.focus === s.camera?.focus) warn.push(`${at}: same move and focus as the shot before`); });
for (const k of ['title', 'description', 'facts']) if (!ep[k]) warn.push(`missing ${k}`);
console.log(`${words.length} words, ${sentences.length} sentences, ${ep.shots.length} shots, about ${(words.length / 215 * 60).toFixed(0)} s at 215 wpm`);
warn.forEach(w => console.log('warn:', w)); err.forEach(e => console.log('ERROR:', e));
process.exit(err.length ? 1 : 0);
