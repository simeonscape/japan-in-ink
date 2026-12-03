# Japan in Ink 墨

Daily 60-second YouTube Shorts: true stories from Japanese history, painted in sumi-e ink, made entirely in code.

**How a day works**
1. A scheduled Claude task follows `prompts/daily_task.md`. It takes the next topic from `prompts/topic_queue.md`, or picks a new true topic (`prompts/japan_topic_bank.md`, never repeating `topics_used.md`), writes `episodes/<date>/episode.json`, checks it, and pushes to `main`.
2. That push starts **Publish Short** (`.github/workflows/publish.yml`). It records the voice with Gemini (free; Edge voice as a backup), gets word timings with Whisper, renders the 1080x1920 video in a few minutes, uploads it to YouTube, and sends a notification.

**Try a test video:** Actions → Publish Short → Run workflow, with episode `episodes/japan-sample` and dry run ticked. The preview lands on the `previews` branch and as a download on the run page.

| path | what it is |
|---|---|
| `engine/ink/paint.js` | the brush painter: bristle strokes, ink washes, mist, mountains, bamboo, the sun, seals, brush lettering, characters |
| `engine/ink/stage.js` | turns an episode into frames: 12 painted scenes, 11 character types, poses, props, a cut about every second, captions, effects |
| `engine/render.mjs` | renders frames on every CPU core, then mixes voice, koto and taiko music and sound effects to -14 LUFS |
| `engine/audio.mjs` | synthesised music and sound effects (no samples) |
| `docs/ink_reference.md` | everything an episode can use |
| `scripts/check.mjs` | episode validator |
| `scripts/voice.py` | voice plus word timings |
| `scripts/upload.py` | YouTube upload |
| `scripts/stats.py` | views, likes and comments for every Short, saved by **Channel stats** (`.github/workflows/stats.yml`, every 2 hours) to `stats.json` and `stats_history.json` (one snapshot per UTC day) |
| `prompts/topic_queue.md` | topics Sonny picked; the daily task takes the first `[ ]` one before choosing its own |
| `docs/YOUTUBE_SETUP.md` | one-time YouTube and GitHub setup, all in the browser |
