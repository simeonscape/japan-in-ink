// Narrate an episode with ElevenLabs and save word timings.
// node scripts/voice.mjs episodes/<date>   (needs ELEVENLABS_API_KEY; voice id from channel.yaml or ELEVENLABS_VOICE_ID)
import fs from 'node:fs'; import path from 'node:path';
const dir = process.argv[2]; if (!dir) { console.error('usage: voice.mjs <episode-folder>'); process.exit(1); }
const key = process.env.ELEVENLABS_API_KEY; if (!key) { console.error('ELEVENLABS_API_KEY is not set'); process.exit(1); }
const yaml = fs.readFileSync('channel.yaml', 'utf8'); const voice = process.env.ELEVENLABS_VOICE_ID || (yaml.match(/elevenlabs_voice_id:\s*"?([^"\n]+)"?/) || [])[1];
if (!voice) { console.error('Set elevenlabs_voice_id in channel.yaml or ELEVENLABS_VOICE_ID'); process.exit(1); }
const ep = JSON.parse(fs.readFileSync(path.join(dir, 'episode.json'), 'utf8'));
const text = ep.voiceover.replace(/\s+/g, ' ').trim();
const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voice}/with-timestamps?output_format=mp3_44100_128`, {
  method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' },
  body: JSON.stringify({ text, model_id: process.env.ELEVENLABS_MODEL || 'eleven_multilingual_v2', voice_settings: { stability: 0.35, similarity_boost: 0.8, style: 0.45, use_speaker_boost: true, speed: 1.08 } }) });
if (!r.ok) { console.error('ElevenLabs error', r.status, await r.text()); process.exit(1); }
const j = await r.json(); fs.writeFileSync(path.join(dir, 'voice.mp3'), Buffer.from(j.audio_base64, 'base64'));
// characters -> words
const a = j.alignment; const words = []; let cur = null;
a.characters.forEach((ch, i) => { if (/\s/.test(ch)) { if (cur) { words.push(cur); cur = null; } return; }
  if (!cur) cur = { word: '', start: a.character_start_times_seconds[i], end: 0 }; cur.word += ch; cur.end = a.character_end_times_seconds[i]; });
if (cur) words.push(cur);
fs.writeFileSync(path.join(dir, 'words.json'), JSON.stringify(words, null, 1));
const dur = words.at(-1).end; console.log(`voice.mp3 + words.json: ${words.length} words, ${dur.toFixed(1)} s, ${(words.length / dur * 60).toFixed(0)} wpm`);
if (dur < 50 || dur > 68) console.warn('WARNING: length is outside 55-65 s; adjust speed or the script');
