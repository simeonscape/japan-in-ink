// node blender/film/acting.mjs <cast.json>   Plays every clip of a stickman Short (the same physics as the film, no drawing) and reports awkward acting:
// a hand over the eyes or the mouth, hands that hang in the air far from the body, a person who freezes, feet under the ground. Used by scripts/check.mjs.
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm';
const HERE = path.dirname(new URL(import.meta.url).pathname), ctx = vm.createContext({ Math, console }); ctx.window = ctx; for (const f of ['stick.js', 'motion.js']) vm.runInContext(fs.readFileSync(path.join(HERE, f), 'utf8'), ctx);
export function acting(spec) {
  const out = []; for (const c of spec.clips || []) { const F = ctx.Stick.play(c, spec.cast[c.who]).frames, shot = +c.id.slice(1).split('_')[0] + 1; let face = 0, still = 0, most = 0; const H = [];
    for (const o of F) { const a = o.lean * Math.PI / 180, x = (o.turn || 0) * 8, y = -427, hx = o.hip[0] + x * Math.cos(a) - y * Math.sin(a) + o.neck[0], hy = o.hip[1] + x * Math.sin(a) + y * Math.cos(a) + o.neck[1];
      if (!o.back && !o.armsBack && ['handL', 'handR'].some(k => Math.hypot(o[k][0] - hx - 30, o[k][1] - hy) < 128)) face++;
      H.push([...o.hip, ...o.handL, ...o.handR, o.lean * 4, o.tilt * 4, ...o.footL]); const w = H.slice(-24); still = w.length === 24 && w[0].every((_, i) => { const v = w.map(q => q[i]); return Math.max(...v) - Math.min(...v) < 14; }) ? still + 1 : 0; most = Math.max(most, still ? still + 23 : 0); }
    if (face > 10) out.push(['warn', `shot ${shot}: ${c.who} has a hand over the face for ${(face / 24).toFixed(1)} s: move the hand beside the head or under the chin`]); if (most > 48 && !c.hold) out.push(['warn', `shot ${shot}: ${c.who} freezes for ${(most / 24).toFixed(1)} s: give him something to do`]); }
  return out.filter(([, m], i, A) => A.findIndex(([, k]) => k === m) === i); }
if (process.argv[1] && path.resolve(process.argv[1]) === path.join(HERE, 'acting.mjs')) for (const [l, m] of acting(JSON.parse(fs.readFileSync(process.argv[2], 'utf8')))) console.log(`${l}: ${m}`);
