# Daily task: write today's Stick Through Time episode

You are running unattended in the simeonscape/stick-through-time repo. Nobody is watching; do not ask questions.

1. `git pull`. Let DATE be today's UTC date (YYYY-MM-DD) and EP be `episodes/DATE`. If `EP/episode.json` already exists on main, stop: today is done.
2. `python3 scripts/daily_brief.py --dir . --date DATE`
3. Follow `prompts/pick_topic.md` with {{EPISODE_DIR}} = EP. This writes `EP/prompt.md` and adds today's entry to `history.json`.
4. Now act as the episode writer: read `EP/prompt.md` from the top as if you had never seen today's topic, and follow it exactly at high effort. Write `EP/episode.json`.
5. `npm install` if `node_modules` is missing, then `npx playwright install chromium` if the renderer can't find a browser. Run `node scripts/check.mjs EP` until it passes, then `node engine/render.mjs EP --scale 0.4 --stills`, open `EP/out/contact_sheet.jpg`, and fix weak shots (camera inside an object, focus off-screen, hidden faces, empty frames). Re-check after every change.
6. Verify every fact in `facts` once more against what you know; if one is shaky, change the story, never the facts.
7. Commit `history.json`, `EP/brief.json`, `EP/prompt.md` and `EP/episode.json` (never `EP/out/`) with the message "Episode DATE: <title>" and push straight to `main`. That push starts the Publish Short workflow, which voices, renders and uploads the video.
8. Finish with a 2-line summary: the title and the one-sentence mechanism.
