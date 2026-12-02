# Daily task: write the next Japan in Ink episode

You are running unattended in the simeonscape/japan-in-ink repo. Nobody is watching, so don't ask questions.

1. `git pull`. We post twice a day, at 17:00 UTC and 00:00 UTC (noon and 7 PM in New York). Pick the slot this run is for from the current UTC time: between 12:00 and 19:59 UTC the slot is 17:00 today; otherwise it is the next 00:00 (if it is after 20:00, that is tomorrow's date). Let SLOT be the slot's UTC date and time as `YYYY-MM-DD-HHMM` (e.g. `2026-12-02-0000`) and EP be `episodes/SLOT`. If `EP/episode.json` already exists on main, stop: this slot is done.
2. **Pick a topic.** Read `topics_used.md` (never repeat a story, a person within 14 days, or a scene set within 3 days) and `prompts/japan_topic_bank.md` for the kind of story we want. Pick one true story from Japanese history (any era, from Jomon to the 1960s) that has:
   * a clever person, or a strange decision, with a real mechanism behind it (a trick, a loophole, psychology, engineering, money, or a rule that backfired);
   * a hook you can say in under 14 words that makes people need the answer;
   * facts you are confident about. If you'd have to guess a number or a name, pick another story. You may use the bank or find a new topic; aim for a mix of famous and little-known stories.
3. **Study the model first:** open `episodes/example-night-soil/episode.json`, the episode Sonny approved as the standard (48 s, a busy matching picture every 4-8 words, 2 people and a prop in most shots, calm and uncluttered). Match that quality and style with a new story; never reuse its story or publish it.
   **Write `EP/episode.json`** (including `description`, `hashtags` and `first_comment`) in the format in `docs/ink_reference.md`, which is the only format the renderer understands. The script:
   * **as long as the story needs, never longer.** A one-trick story is 85-110 words (about 30 s); most stories are 110-150 (40-50 s); use 150-190 only when the story really has more turns. Never pad to reach a length: every sentence must add a new fact or a turn. Before you finish, try deleting each sentence; if the story still works without it, delete it. Viewers leave the moment it drags, and a tight 35 s Short beats a padded 60 s one.
   * structure (the same every time): line 1 is the hook (14 words or fewer, a strange true claim that makes people need the answer). Then the problem, the person, the clever move, the twist, and the mechanism said plainly. End with one dry closing line. Short spoken sentences.
   * pictures that match every line. Use the props (`buckets`, `barrels`, `crowd`, `scroll`, `coins`, `rice`, `cart`, `boat`, ...) and hand items (`yoke`, `bucket`, `coin`, `scroll`, ...) so each shot shows what the words say. Prefer 2 people per shot, facing each other, with a prop. Never leave a frame empty or one tiny person in a wide shot.
   * third person past tense, simple words, numbers written as digits only for years;
   * true. Change how the story is told, never the facts. If a detail is legend, say "legend says" or leave it out. List every claim in `facts`.
   * your own words. Never copy another channel's script, story framing, characters or titles.
   * 1-3 `callout` stamps on only the most important name, date or number, and 2-6 `fx` in total. Don't overload effects: it must feel premium, like an actual old Japanese ink painting (see docs/ink_reference.md);
   * the content limits in `channel.yaml` (`banned_topics`). Violence is told, never shown in detail.
4. **Quality review. Nobody checks this Short after you, so you are the reviewer.** `npm install` if `node_modules` is missing, and `npx playwright install chromium` if no browser is found. Run `node scripts/check.mjs EP` until it passes with no ERROR lines (its quality gates exist because a weak episode went out). Then run `node engine/render.mjs EP --stills` and look at `EP/out/contact_sheet.jpg`, and run `node engine/render.mjs EP --at 0.6` and look at `EP/out/at_0.60.jpg` (the opening frame people see while scrolling). Score each of these 1-5 and fix anything below 4, then look again:
   * **Hook:** would a stranger stop scrolling? The opening frame shows people and props that make the hook line visible at a glance.
   * **Every frame busy and matching:** no empty or near-empty frames; every shot shows what its words say (a prop or pose for the key noun or verb).
   * **Variety:** no two neighbouring frames look alike; scenes change often; poses and faces change.
   * **Pace:** no sentence that could be cut; the last 10 seconds still bring something new (the twist or the mechanism), not a recap.
   * **Readability:** captions and callouts never cover a face.
5. Re-read `facts` once more. If one is shaky, fix the script.
6. Add a line to `topics_used.md`: `SLOT | title | main person | era | scenes used`.
7. Commit `EP/episode.json` and `topics_used.md` (never `EP/out/`) with the message "Episode SLOT: <title>", then push straight to `main`. The push starts the Publish Short workflow, which voices, renders and uploads the Short and sends the notification.
8. Finish with a 2-line summary: the title, and the clever move in one sentence.
