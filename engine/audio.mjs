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
// edo: koto-style plucked pentatonic (Karplus-Strong) over taiko and a shakuhachi-like drone
function edo(dur) { const out = new Float32Array(Math.ceil(dur * SR)); const bpm = 128, beat = 60 / bpm; const scale = [0, 1, 5, 7, 8, 12, 13, 17, 19, 20]; // miyako-bushi (in) scale
  const base = 146.83; let s = 7; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const pluck = (t0, f, g) => { const n = Math.round(SR / f), buf = Float32Array.from({ length: n }, () => r() * 2 - 1); let idx = 0; const len = Math.round(SR * 1.6), o = Math.round(t0 * SR);
    for (let i = 0; i < len && o + i < out.length; i++) { const a = buf[idx], b = buf[(idx + 1) % n]; buf[idx] = (a + b) * 0.5 * 0.996; out[o + i] += a * g * Math.min(1, i / 40); idx = (idx + 1) % n; } };
  const pattern = [0, 2, 4, 3, 5, 4, 2, 1, 0, 3, 4, 6, 5, 3, 4, 2];
  for (let k = 0; k * beat / 2 < dur; k++) { const t = k * beat / 2, bar = Math.floor(k / 16); if (k % 2 === 0 || r() < 0.55) pluck(t, base * Math.pow(2, scale[(pattern[k % 16] + (bar % 2) * 2) % scale.length] / 12), k % 4 === 0 ? 0.22 : 0.13); }
  for (let i = 0; i < out.length; i++) { const t = i / SR, tb = t % (beat * 2), kb = Math.floor(t / beat) % 8;
    out[i] += Math.sin(2 * Math.PI * (70 - 30 * tb) * tb) * Math.exp(-tb * 7) * 0.32; // taiko on every other beat
    if (kb === 3 || kb === 7) { const tt = t % beat; out[i] += Math.sin(2 * Math.PI * (110 - 40 * tt) * tt) * Math.exp(-tt * 14) * 0.12; }
    out[i] += Math.sin(2 * Math.PI * base / 2 * t) * 0.025 * (0.7 + 0.3 * Math.sin(t * 0.7)); }
  const fade = SR * 0.05; for (let i = 0; i < fade; i++) { out[i] *= i / fade; out[out.length - 1 - i] *= i / fade; } return out; }
export function music(dur, moodName = 'playful') {
  if (moodName === 'edo') return edo(dur);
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
  taiko: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.05 * (rnd() - lp); return (Math.sin(2 * Math.PI * (75 - 35 * t) * t) * 0.9 + lp * 2) * Math.exp(-t * 6); }); },
  brush: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const x = i / n; lp += 0.12 * (rnd() - lp); return lp * Math.sin(Math.PI * x) * 1.2; }); },
  gong: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return (Math.sin(2 * Math.PI * 196 * t) + 0.6 * Math.sin(2 * Math.PI * 293 * t + Math.sin(t * 6)) + 0.3 * Math.sin(2 * Math.PI * 523 * t)) * Math.exp(-t * 1.4) * 0.25; }),
  clack: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; const a = Math.exp(-t * 90), b = t > 0.11 ? Math.exp(-(t - 0.11) * 90) : 0; // hyoshigi: two wooden clappers, struck twice
    return (Math.sin(2 * Math.PI * 1180 * t) * 0.6 + Math.sin(2 * Math.PI * 2420 * t) * 0.3 + rnd() * 0.25) * (a + b * 0.8) * 0.8; }),
  chime: (n) => Array.from({ length: n }, (_, i) => { const t = i / SR; return [2093, 2637, 3136, 3951].reduce((s, f, k) => s + Math.sin(2 * Math.PI * f * t) * Math.exp(-(t - k * 0.07) * 3) * (t > k * 0.07 ? 1 : 0), 0) * 0.07; }),
  wind: (n) => { let lp = 0, lp2 = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.012 * (rnd() - lp); lp2 += 0.05 * (lp - lp2); return lp2 * 9 * (0.6 + 0.4 * Math.sin(t * 0.8)); }); },
  waves: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.04 * (rnd() - lp); return lp * 3.2 * (0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 0.9), 2)); }); },
  crackle: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { lp += 0.02 * (rnd() - lp); const pop = Math.random() < 0.0009 ? rnd() * 0.9 : 0; return lp * 2.2 + pop; }); },
  splash: (n) => { let lp = 0; return Array.from({ length: n }, (_, i) => { const t = i / SR; lp += 0.3 * (rnd() - lp); return lp * Math.exp(-t * 5) * 0.8; }); },
};
const LEN = { whoosh: 0.35, pop: 0.15, ding: 0.9, boom: 2.2, thud: 0.3, sparkle: 0.8, tick: 0.05, roar: 1.2, sting: 1.2, splash: 0.9, taiko: 0.6, brush: 0.18, gong: 2.5, clack: 0.25, chime: 1.4, wind: 1, waves: 1, crackle: 1 };
export function sfxTrack(dur, events) { // events: [{t, name, gain}]
  const out = new Float32Array(Math.ceil(dur * SR));
  for (const e of events) { const name = SFX[e.name] ? e.name : 'pop'; const n = Math.round((e.len || LEN[name]) * SR); const s = SFX[name](n); const o = Math.round(e.t * SR), fd = e.len ? Math.min(n / 2, SR * 0.4) : 0;
    for (let i = 0; i < n && o + i < out.length; i++) if (o + i >= 0) out[o + i] += s[i] * (e.gain ?? 1) * (fd ? Math.min(1, i / fd, (n - i) / fd) : 1); }
  return out;
}
export const SFX_NAMES = Object.keys(SFX);
