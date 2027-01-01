# Daily task: write the next Japan in Ink episode

You are running unattended in the simeonscape/japan-in-ink repo. Nobody is watching, so don't ask questions.

**Time (Sonny, 2026-12-31: "make the production longer, so the videos are better"; "quality over quantity"): you start about 5 hours before the slot. Take 2 to 3 hours, most of it on the pictures.** The publish workflow films the Short (45 minutes) and waits for the slot time before uploading, so push at least 75 minutes before the slot. Read only the files named here (no browsing the repo), fact-check with at most 6 web searches, pick from the topic queue when it has one, and do up to 3 rounds of previews. Never render the full video yourself: the workflow does that. **Sonny wants one good Short every day: plan the time so that it is good by then (fewer, simpler takes that work beat many that don't). Leave the day empty only when it would show something broken.**

Goal: every Short must beat the swipe. People scroll past anything that looks like a history lesson. Every episode is **one story scene with one hero, told in the present tense, where the strange move is shown first and explained last.** The plan behind these rules (with the data) is Sonny's "Japan in Ink: the plan to 10k views a Short" (2026-12-05).

1. `git pull`. We post **one Short a day, at 17:00 UTC** (noon in New York). If the current UTC time is not between 11:00 and 19:59, stop: there is nothing to do. Otherwise SLOT is today's date as `YYYY-MM-DD-1700` and EP is `episodes/SLOT`. If `EP/episode.json` already exists on main, stop: this slot is done.

2. **Pick a topic.** First open `prompts/topic_queue.md`. If it has a topic marked `[ ]`, take the first one, use its checked facts and notes, and mark it `[x] SLOT` in the same commit as the episode. Still check its facts yourself; if one doesn't hold up, fix the script, never invent. Score it with the rubric below; if it scores under 6, mark it `[-] SLOT skipped: <reason>` and take the next one.
   Only when the queue has no `[ ]` left, pick your own: read `topics_used.md` (never repeat a story, a person within 14 days) and `prompts/japan_topic_bank.md`. Write down 5 candidate true stories from Japanese history (any era, Jomon to the 1960s), score each, and make the best one. Make it only if it scores **8 or more**.

   **Topic rubric (0-2 each, 10 max):**

   | | 0 | 1 | 2 |
   |---|---|---|---|
   | Stakes | nothing at risk | money, status, a job | life, war, a city, ruin |
   | One hero, one strange visible action | a group or a system | a person, but the action is abstract (a law) | one person doing something you can paint that looks wrong |
   | Gut reaction | "huh, interesting" | a smile or a frown | shock, disgust, laughter or awe |
   | Mechanism in one picture | needs a paragraph | needs 2-3 pictures | one close-up explains it (the hidden blade, the copied crest) |
   | Payoff picture | the ending is a fact or a date | a small moment | a big moment we can paint (the gate opening, fire on the hill) |

   Gates (any "no" kills the topic): every claim checkable; legend parts can be said as "legend says" without losing the payoff; not in `channel.yaml` `banned_topics`; still strong after the fact-check (if the true version loses the tension, drop it rather than tell a weaker version).

3. **Study the model first:** open `episodes/example-inamura/episode.json`, the standard for the new formula (the same true story as `episodes/2026-12-05-1700`, retold). Compare the two to see the difference between a summary and a story. Never reuse its story or publish it.

4. **Write `EP/episode.json`** (including `description`, `hashtags`, `title_options` and `first_comment`) in the format in `docs/ink_reference.md`. **Since 2026-12-22 every daily Short is filmed in the 3D town:** set `"art": "film"`, give `film_cast` and `film_mood`, and picture each shot with a `film` block instead of `scene`/`cast`/`props`, exactly as `docs/stick_reference.md` describes (stickmen in Japanese clothes, `"figures": "stick"`; read it in full, and `episodes/sample-betray-v2/episode.json` with its `sets.py`, the finished example; the list of views is in `docs/film_reference.md`). Everything else (voiceover, words, fx, callouts, facts, titles) works as in `docs/ink_reference.md`.

   **The story formula (the same six beats every time):**

   1. **Hook (0-2 s, 8-12 words).** The hero in the middle of the strange action, **present tense**. It shows *what* he is doing and hides *why*. A stranger hearing only this line must not be able to guess the answer.
   2. **Stakes and clock (2-10 s).** What happens if he fails, and when: an army at sunrise, a wave in minutes, an inspection tomorrow.
   3. **Doubt (by about 12 s).** Someone in the scene says he's wrong, in one short quoted line ("That's our food for the winter!"). It gives the viewer a side to take.
   4. **Escalation (12-40 s): three beats.** Each beat makes things worse or stranger: the plan looks more foolish, the danger gets closer, a second clue appears. Start each beat's first sentence with a turn word: "But", "Then", "So", "Until", "Now", "Still".
   5. **The why (about 40-50 s).** One plain beat that starts "You see," or "It's called" or "Well," and explains the mechanism in everyday words.
   6. **Payoff as the last line (50-60 s).** The moment the trick works, on the biggest picture of the video (big fx). **Nothing after it**: no quip, no "and that's why", no later history. The video then loops straight back to the hook. Extra history (what happened years later) goes in `first_comment` or becomes its own Short.

   **Told in the order it happens (Sonny, 2026-12-31: some stories were "confusing and strange").** The hook is the first moment of the story, and the next sentence goes on from there. No jumps to years before or after, no "it began when". Then test it like this before you make any picture:
   * Write the story as 6-8 plain lines, "X does this, SO/BUT that happens". If two lines are only joined by "and then", or need a fact the viewer has not heard yet, fix the story.
   * After every sentence a 12-year-old must be able to answer: who is he, what does he want, what stands in his way right now?
   * One goal, one enemy, one place to get to. At most 2 names (the hero, and one more only if needed). Everyone else is "the enemy lord", "his friends". No Japanese word without its meaning in the same sentence.
   * Every number must be something you can picture ("fifteen thousand enemies wait outside").

   Rules for the words:
   * **165-190 words** (about 54-62 s at 185 words a minute, the natural pace of the narrator. Sonny, 2027-01-01: when a longer text is squeezed in, she "goes too fast", so never write more). The middle is where the escalation lives; if a story can't fill 50 s with rising stakes, it is the wrong story. Every sentence must move the story: try deleting each one, and if the story still works, delete it.
   * Present tense from the hook to the payoff ("He grabs the torch. The sea is coming."). Short spoken sentences, simple words.
   * **One hero.** Name him in the first 10 s. If the real story has no single named person, follow one representative person ("one guard", "a young runner") and say only what was true of people like him.
   * **Quoted lines:** 1-3 short quoted reactions from people in the scene (a doubter, a guard, a crowd). They may be dramatized, but they must be something a person there could plausibly say, add no new fact (no names, numbers or events), and are **never put in the mouth of a named historical figure** unless the source records those words.
   * **Hook patterns that work** (all present tense, all true): the backwards action ("He's setting fire to the village's whole rice harvest, on purpose."); the impossible number ("He sends 48 men through the enemy's front gate, holding lanterns."); the forbidden object ("He walks past the police carrying a sword, and nobody stops him."); self-sabotage ("The lords are melting down their own golden fish."); the weird order ("The shogun orders every lord in Japan to march to his city, and back, every other year."). Write 5 hooks, then pick the one where a stranger would most need to know *why*.
   * **Never** in the hook: a date or place first, a question, "this is the story of", "you won't believe", or the answer.
   * True. Change how the story is told, never the facts. If a detail is legend, say "legend says" once, early, lightly, and keep the payoff. List every factual claim in `facts` (quoted reactions are not facts; don't list them).
   * Your own words. Never copy another channel's script, story framing, characters or titles.
   * Violence is told, never shown in detail; the content limits in `channel.yaml` apply.

   **Title:** under 50 characters, and it creates the question without giving the answer. "He Lit His Harvest on Fire, in the Dark" not "Why He Burned His Own Harvest to Save a Village"; "The Guards Opened the Gate Themselves" not "How 48 Ninja Walked Through the Enemy's Front Gate". Give 3 `title_options`.

   **Pictures that act, not illustrate:**
   * **Shot 1** is a `close` or `medium` shot of the hero already doing the strange action (an action pose, never `stand`), holding or next to the key object, with an fx. It is the frame people see while scrolling.
   * Big faces on every emotional line: use `close` shots on the hero's reactions, and change his face with the story (at least 4 different faces on the hero). Faces must match the words: worried when danger comes, sly when he has a plan, shock on the reveal.
   * **20 to 30 takes of 2-4 seconds, and something physical happens in every one** (the section "Takes" in `docs/stick_reference.md`). For each take write one line first: who does what, what flies, breaks, falls or splashes because of it, how the others react, and where the camera travels. If a line says only "he stands, looks, thinks, is sad", find the deed that shows it.
   * The mechanism is *seen* working once, close up, when the why is explained.
   * The last take is the payoff: the moment it works, with the people of the climax and the biggest fx (`shake` or `flash`).
   * Stay in 2-5 places of the town. Change side, height and distance from take to take.
   * 2-6 `fx` and 1-3 `callout`s in total. It must still feel premium, like a real old Japanese ink painting.

5. **Quality review. Nobody checks this Short after you, so you are the reviewer.** `npm install` if `node_modules` is missing. Run `node scripts/check.mjs EP` until it passes with no ERROR lines (its gates exist because weak episodes went out), then `python3 blender/film/kit.py EP /tmp/kit --fake-timing` until it prints no errors (unknown views or cast names). Do not run `engine/qa.mjs` or `engine/render.mjs` on a film Short: they draw the old 2D look. Then do the preview in `docs/stick_reference.md` ("Before filming"). It is not optional: do **at least 2 rounds**, mark every take from 1 to 5, redo everything under 4 and the three weakest takes of each round (the list of awkward poses is there), until you would show every single one to Sonny. Score each of these 1-5 and fix anything below 4:
   * **Hook:** read line 1 out loud. Present tense, about 2 seconds, starts with the hero doing something strange, and the answer is hidden? Would a stranger stop scrolling? Does frame 1 show that action at a glance on a phone?
   * **Story:** a clock in the first 10 s, a doubter by 12 s, three escalation beats that each raise the stakes, the why in the last 15 s, and the payoff as the very last line?
   * **Faces and action:** do the faces change with the story and match the words? Is the hero *doing* things, not standing?
   * **Mechanism and payoff shots:** from the film blocks alone, would the take with the why and the last take show what is happening (right view, framing, people and props)?
   * **Pace:** nothing to cut; no sentence repeats a point.
   * **Readability:** callouts sit away from where people stand (`x` near 0 in close shots).

6. Re-read `facts` once more. If one is shaky, fix the script.
7. Add a line to `topics_used.md`: `SLOT | title | main person | era | scenes used | rubric score`.
8. Commit `EP/episode.json`, `EP/sets.py` (the story's own 3D objects, when there are any), `topics_used.md` and `prompts/topic_queue.md` if you took or skipped a queued topic (never `EP/out/`) with the message "Episode SLOT: <title>", then push straight to `main` (if the push is rejected because the stats bot pushed first, `git pull --rebase` and push again). The push starts the film workflow, which voices the Short, films it in the 3D town on 20 GitHub machines (about 40 minutes), then hands it to Publish Short, which waits for 17:00 UTC and uploads it.
9. **Watch the finished video.** When the film workflow's cut is on the branch `films` (`films/SLOT/video`), look at `contact_sheet_1fps.jpg`, then pull 4 frames a second out of the video with ffmpeg and look at every take in motion. If something is broken (a person cut off, floating or missing, a wrong object, an empty shot), cancel the waiting publish run, fix it and push again if at least 75 minutes are left; else leave the slot empty and say so.
10. Finish with a 2-line summary: the title and rubric score, and the hook line.
