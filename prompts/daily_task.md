# Daily task: write today's Japan in Ink episode

You are running unattended in the simeonscape/japan-in-ink repo. Nobody is watching, so don't ask questions.

1. `git pull`. Let DATE be today's UTC date (YYYY-MM-DD) and EP be `episodes/DATE`. If `EP/episode.json` already exists on main, stop: today is done.
2. **Pick a topic.** Read `topics_used.md` (never repeat a story, a person within 14 days, or a scene set within 3 days) and `prompts/japan_topic_bank.md` for the kind of story we want. Pick one true story from Japanese history (any era, from Jomon to the 1960s) that has:
   * a clever person, or a strange decision, with a real mechanism behind it (a trick, a loophole, psychology, engineering, money, or a rule that backfired);
   * a hook you can say in under 14 words that makes people need the answer;
   * facts you are confident about. If you'd have to guess a number or a name, pick another story. You may use the bank or find a new topic; aim for a mix of famous and little-known stories.
3. **Write `EP/episode.json`** in the format in `docs/ink_reference.md`, which is the only format the renderer understands. The script:
   * 165-190 words, short spoken sentences (about 60 s at a natural pace). Line 1 is the hook. Then the problem, the person, the clever move, the twist or the doubt, and the mechanism explained plainly. End with one dry closing line.
   * third person past tense, simple words, numbers written as digits only for years;
   * true. Change how the story is told, never the facts. If a detail is legend, say "legend says" or leave it out. List every claim in `facts`.
   * your own words. Never copy another channel's script, story framing, characters or titles.
   * 3-5 `callout` stamps on the key names, dates and numbers (see docs/ink_reference.md);
   * the content limits in `channel.yaml` (`banned_topics`). Violence is told, never shown in detail.
4. `npm install` if `node_modules` is missing, and `npx playwright install chromium` if no browser is found. Run `node scripts/check.mjs EP` until it passes. Then run `node engine/render.mjs EP --scale 0.4 --stills` and look at `EP/out/contact_sheet.jpg`. Fix weak shots: empty frames, captions covering a face, two shots in a row that look the same, or a prop that doesn't match the words. Re-check after every change.
5. Re-read `facts` once more. If one is shaky, fix the script.
6. Add a line to `topics_used.md`: `DATE | title | main person | era | scenes used`.
7. Commit `EP/episode.json` and `topics_used.md` (never `EP/out/`) with the message "Episode DATE: <title>", then push straight to `main`. The push starts the Publish Short workflow, which voices, renders and uploads the Short and sends the notification.
8. Finish with a 2-line summary: the title, and the clever move in one sentence.
