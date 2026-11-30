# Stick Through Time

A fully automated YouTube Shorts channel: every day GitHub Actions writes, animates, voices and uploads one 60-second Short about one clever person and the real mechanism behind what they did. Everything you see is drawn in code (three.js); no image or video AI.

## How a day works

```
Daily Claude task (your Claude project, prompts/daily_task.md)
 1. scripts/daily_brief.py     rotates category, setting, light, palette, camera move, ending (never the same as the last 7)
 2. topic + prompt             picks a fresh true topic, fills prompts/master_prompt.md -> episodes/<date>/prompt.md, updates history.json
 3. episode writer             follows that prompt -> episodes/<date>/episode.json, checks it, looks at a contact sheet of every shot
 4. push to main               ...which starts GitHub Actions: Publish Short (.github/workflows/publish.yml)
 5. scripts/voice.py           free narration (Kokoro, or Edge TTS) + word timings
 6. engine/render.mjs          1080x1920, 30 FPS, captions, music bed, sound effects, -14 LUFS -> out/episode.mp4
 7. scripts/upload.py          uploads to YouTube (1,600 quota units)
 8. ntfy                       phone notification with the link (or the failure)
```

## Set it up

1. Push this folder to a new GitHub repo.
2. Follow **[docs/YOUTUBE_SETUP.md](docs/YOUTUBE_SETUP.md)** to connect YouTube (browser only).
3. Actions → Publish Short → Run workflow on `episodes/sample` (dry run) to test.
4. Start the daily Claude task (it follows `prompts/daily_task.md`).

## Run it on your computer

```bash
npm install && npx playwright install chromium     # plus ffmpeg on your PATH
npm run check   -- episodes/sample                 # validate the episode
npm run stills  -- episodes/sample                 # contact sheet of every shot (fast QC)
npm run preview -- episodes/sample                 # half-size video in episodes/sample/out/
python scripts/voice.py episodes/sample          # free Kokoro voice (pip install kokoro soundfile; apt install espeak-ng)
npm run render  -- episodes/sample                 # full 1080x1920
```

Without `voice.mp3` and `words.json` the renderer estimates word timings at about 215 words a minute and renders with music and effects only, which is handy for previews.

## Files

| Path | What it is |
| --- | --- |
| `engine/stage.js` | the 3D world: stickman cards, sets, 9 lighting rigs, camera moves, effects, grade, captions |
| `engine/render.mjs` | headless Chromium frame loop -> ffmpeg, audio mix and loudness |
| `engine/audio.mjs` | synthesised music beds (5 moods) and 10 sound effects |
| `docs/engine_reference.md` | everything an episode can use; pasted into every daily prompt |
| `docs/study.md` | the frame-by-frame study of the format (pacing, captions, grade, audio) |
| `prompts/` | the topic picker and the master episode prompt |
| `channel.yaml`, `topic_bank.yaml`, `history.json` | channel settings, the rotation, topics already used |
| `episodes/sample/` | a full example episode |

Fonts: Lilita One by Juan Montoreano, SIL Open Font License 1.1.
