// Synthesised music bed + sound effects (no samples needed). Writes 48 kHz mono WAV.
import fs from 'node:fs';
const SR = 48000;
export function writeWav(path, data) {
  const b = Buffer.alloc(44 + data.length * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + data.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(data.length * 2, 40);
  for (let i = 0; i < data.length; i++) b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(data[i] * 32767))), 44 + i * 2);
  fs.writeFileSync(path, b);
}
let seed = 1; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1;
const MOODS = { // root notes (semitones from A3) per bar, tempo, brightness
  playful: { prog: [0, 5, 7, 5], bpm: 112, oct: 0 }, tense: { prog: [0, 1, 0, -2], bpm: 96, oct: -12 }, mystery: { prog: [0, 3, -2, -4], bpm: 90, oct: -5 },
  heroic: { prog: [0, 7, 5, 9], bpm: 120, oct: 0 }, calm: { prog: [0, -4, 5, 3], bpm: 84, oct: 0 },
};
export function music(dur, moodName = 'playful') {
  const m = MOODS[moodName] || MOODS.playful; const out = new Float32Array(Math.ceil(dur * SR)); const beat = 60 / m.bpm, bar = beat * 4;
  const f = (st) => 220 * Math.pow(2, (st + m.oct) / 12);
  for (let i = 0; i < out.length; i++) {
    const t = i / SR, b = Math.floor(t / bar) % m.prog.length, root = m.prog[b], tb = t % beat, k = Math.floor(t / beat) % 4;
    const minor = moodName === 'tense' || moodName === 'mystery' ? 3 : 4;
    let pad = 0; for (const st of [0, minor, 7, 12]) pad += Math.sin(2 * Math.PI * f(root + st) * 0.5 * t) * 0.05;
    pad *= 0.8 + 0.2 * Math.sin(2 * Math.PI * 0.25 * t);
    const arpN = [0, minor, 7, 12][k]; const pl = Math.exp(-tb * 9) * Math.sin(2 * Math.PI * f(root + arpN + 12) * t) * 0.09;
    const bass = Math.exp(-tb * 5) * Math.sin(2 * Math.PI * f(root - 12) * t) * (k % 2 === 0 ? 0.16 : 0.08);
    const hat = (Math.floor(t / (beat / 2)) % 2 ? 1 : 0) * Math.exp(-((t % (beat / 2)) * 60)) * rnd() * 0.03;
    out[i] = pad + pl + bass + hat;
  }
  const fade = SR * 0.05; for (let i = 0; i < fade; i++) { out[i] *= i / fade; out[out.length - 1 - i] *= i / fade; }
  return out;
}
const SFX = {
  whoosh: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const x = i / n; const a = 0.02 + 0.25 * x; lp += a * (rnd() - lp); return lp * Math.sin(Math.PI * x) * 1.6; }); },
  pop: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return Math.sin(2 * Math.PI * (900 - 600 * t * 8) * t) * Math.exp(-t * 30) * 0.6; }),
  ding: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return (Math.sin(2 * Math.PI * 1320 * t) + 0.5 * Math.sin(2 * Math.PI * 2640 * t)) * Math.exp(-t * 4) * 0.3; }),
  boom: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.02 * (rnd() - lp); return (Math.sin(2 * Math.PI * (60 - 20 * t) * t) * 0.8 + lp * 6) * Math.exp(-t * 2.2); }); },
  thud: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return Math.sin(2 * Math.PI * (110 - 60 * t) * t) * Math.exp(-t * 18) * 0.9; }),
  sparkle: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; const f = 2000 + 1500 * Math.sin(t * 40); return Math.sin(2 * Math.PI * f * t) * Math.exp(-t * 3) * 0.12 * (Math.sin(t * 90) > 0 ? 1 : 0.3); }),
  tick: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return rnd() * Math.exp(-t * 400) * 0.6; }),
  roar: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.08 * (rnd() - lp); return (lp * 4 + Math.sin(2 * Math.PI * (140 + 30 * Math.sin(t * 20)) * t) * 0.3) * Math.sin(Math.PI * Math.min(1, t / 1.2)); }); },
  sting: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return [0, 4, 7].reduce((s, st) => s + Math.sin(2 * Math.PI * 440 * Math.pow(2, st / 12) * t), 0) * Math.exp(-t * 2) * 0.15; }),
  splash: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.3 * (rnd() - lp); return lp * Math.exp(-t * 5) * 0.8; }); },
};
const LEN = { whoosh: 0.35, pop: 0.15, ding: 0.9, boom: 2.2, thud: 0.3, sparkle: 0.8, tick: 0.05, roar: 1.2, sting: 1.2, splash: 0.9 };
export function sfxTrack(dur, events) { // events: [{t, name, gain}]
  const out = new Float32Array(Math.ceil(dur * SR));
  for (const e of events) { const name = SFX[e.name] ? e.name : 'pop'; const n = Math.round(LEN[name] * SR); const s = SFX[name](n); const o = Math.round(e.t * SR);
    for (let i = 0; i < n && o + i < out.length; i++) if (o + i >= 0) out[o + i] += s[i] * (e.gain ?? 1); }
  return out;
}
export const SFX_NAMES = Object.keys(SFX);
