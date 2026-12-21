# Japan in Ink episode format (engine: "ink")

An episode is one folder `episodes/YYYY-MM-DD/` with one file, `episode.json`. The renderer paints everything in code: sumi-e ink plates, brush-stroke characters, word-timed captions and Japanese-style music. Validate with `node scripts/check.mjs <dir>`, and look at `node engine/render.mjs <dir> --stills` (`out/contact_sheet.jpg`).

## Top level

| key | meaning |
|---|---|
| `engine` | always `"ink"` |
| `title` | YouTube title, under 50 characters, that creates the question and never gives the answer ("He Set the Fields on Fire, in the Dark") |
| `place`, `year` | painted letter by letter in the top right for the first 3 s, e.g. `"Kyoto"`, `1588` |
| `seal` | one kanji in the red seal under the place stamp (e.g. 刀 sword, 城 castle, 火 fire, 金 gold, 海 sea, 墨 ink) |
| `music_mood` | `"edo"` (koto + taiko). The 3D moods also work: playful, tense, mystery, heroic, calm |
| `voiceover` | the full narration, 175-215 words (about 50-60 s at 210 words a minute), told as one present-tense scene in the six beats of prompts/daily_task.md: hook, stakes and clock, doubt (a quoted line), three escalation beats, the why ("You see,"), and the payoff as the very last line. Hook of 12 words or fewer, the hero doing the strange action, never a setting, date, question or the answer |
| `hero` | the cast id of the one hero; the checker uses it for the shot-1 and face-variety gates |
| `cast` | `{ id: { type, robe?, obi?, scale? } }`. Colours are hex. Give each person a distinct robe colour |
| `shots` | list of shots, in order. Joined together, their `words` must equal `voiceover` exactly |
| `first_comment` | posted under the video right after upload: one short question or extra true detail that makes people reply, under 200 characters, no links |
| `title_options`, `description`, `hashtags`, `facts` | as before. `description` is 2-3 sentences (what happened, who, when) ending with 3-5 hashtags. `facts` lists every claim the script makes, each one checkable |
| `art` | optional. `"higgsfield"` paints every scene with the Higgsfield plates in `art/plates/` and the people with the cut-outs in `art/sprites/` (see below). `"town"` paints each scene with a backdrop rendered from the Blender town (`art/town/<scene>.jpg`, made by `blender/town/plates.py` from `art/town/plates.json`) and keeps the code-painted people. `"film"` (with `"film": "<folder>"`) plays frames filmed in the Blender town under the words, titles and effects (see Film below). Leave it out for the code-painted look |
| `umbrella_mark` | optional, with umbrellas: the one or two characters painted on oiled paper umbrellas (default `越`) |
| `temple_built` | 0-1, how finished the Great Buddha in the `temple` scene is (below 1 shows scaffolding) |

## The model episode

`episodes/example-inamura/episode.json` is the standard for the story formula (2026-12-05): the same true story as `episodes/2026-12-05-1700`, retold as one present-tense scene. Copy its structure, shot density, hero framing and payoff ending. `episodes/example-night-soil` is the older example, kept for shot and prop technique only. Neither is ever published.

## Shot

```json
{ "words": "He announced a giant Buddha.", "scene": "temple", "shot": "wide",
  "cast": [ { "id": "hideyoshi", "x": 0.35, "pose": "point", "face": "proud", "facing": "right", "holds": "scroll" } ],
  "props": [ { "type": "notice", "x": 0.6 } ], "focus": "hideyoshi", "fx": ["flash"] }
```

* `words`: the 2-10 words spoken during this shot. A shot lasts as long as its words. Shots longer than 1.2 s are split automatically into new framings of the same moment (medium → close → medium), so the video cuts about every second.
* `scene`: `valley` (mountains, sun, village, bamboo; good for openings and endings), `field` (rice paddies), `village` (thatched houses), `castle` (castle keep), `temple` (Great Buddha), `court` (indoors: shoji screens, tatami, a hanging scroll), `road` (red torii gate, bamboo), `sea` (waves, islands), `night` (dark sky, moon), `snow` (falling snow, bare tree), `battlefield` (war banners, smoke), `market` (shops, red lanterns).
* `shot`: `wide` (the whole scene), `medium` (default; frames the cast), `close` (the `focus` person's face), `insert` (the `focus` prop).
* `cast[]`: `x` from 0.15 to 0.85 across the scene. `facing` is `right` or `left`; face people toward each other. `holds` can be `sword`, `scroll`, `coin`, `cup`, `gun`, `letter`, `lantern`, `bucket`, `yoke` (a carrying pole with two pails), `cane` (a plain wooden walking stick) or `torch` (a burning pine torch).
* People are painted by engine/ink/figure.js (`Sumi.person2`): illustrated figures with real faces, kimono sleeves, obi, swords and hats, drawn in fine ink over watercolour washes. A raised forearm shows the bare arm and the sleeve falls to the elbow. Add `&oldfig=1` to the ink.html URL to compare with the old stick figures.
  * poses: `stand`, `point`, `shock`, `think`, `laugh`, `give`, `hold`, `shrug`, `angry`, `cheer`, `bow`, `wave`, `scared`, `sneak`, `walk`, `run` (walk and run move across the frame)
  * faces: `neutral`, `worried`, `sly`, `shock`, `happy`, `angry`, `proud`, `bored`, `sad`
* cast types: `farmer` (straw kasa hat), `samurai` (topknot, two swords), `lord` (tall black court cap, long robe, fan; use for shoguns, daimyo and Hideyoshi), `monk`, `merchant`, `woman` (hair bun, long robe), `soldier` (flat jingasa hat, spear), `ninja`, `child`, `scribe` (our narrator: a small monk with a red brush; use him in the first or last shot), `foreigner`.
* `props[]`: `{ type, x, size?, from?, to?, moving? }`. Types: `bucket`/`buckets` (wooden pails), `barrel`/`barrels` (sake barrels), `crowd` (a busy street of small people; use for cities, armies of workers, "a million people"), `scroll` (a big scroll that unrolls, for laws, letters, contracts), `cart` and `cart_swords` (`from`/`to` = how many blades pile up during the shot; `moving` spins the wheel), `swords_pile`/`weapons_pile` (`from`/`to`), `notice` (a posted edict board), `coins` (gold koban), `rice` (straw rice bales), `fire` (animated flames), `buddha`, `castle`, `boat`, `table`, `banner` (`color`), `umbrella` (one big open oiled umbrella with the `umbrella_mark`; `moving` opens it), `umbrellas` (closed umbrellas standing in a pail), `sign` with `text` (a dark shop board with cream vertical characters, e.g. `"text": "現金掛値なし"`). People can hold `umbrella`. `cormorant`/`cormorants` (a black fishing bird with a red throat ring; `facing: "left"` turns it, `fish: true` puts a fish in its beak, `ring: false` hides the ring). An `insert` shot focuses on a prop by its `type` (or by `id` if you give it one).
* `fx`: `splash` (an ink splatter plus a taiko hit; use on twists), `flash` (a paper flash plus a gong; use on reveals and new chapters), `shake` (a camera shake plus a taiko hit), `red` (a red wash for danger or anger), `speed` (dry-brush speed lines), `snow`, `rain`.
* `callout` (optional): 1-3 words or a number (e.g. `"1591"`, `"Great Buddha"`, `"100 Years of War"`) slammed onto the screen as a red brush stamp with a wooden-clapper clack. Use 1-3 per episode, only on the most important name, date or number. Any digits spoken in the voiceover are stamped automatically.
* `move` (optional): `push`, `pull` or `pan`. The default rotates between them.

## Higgsfield art (`"art": "higgsfield"`, test stage)

Plates: `field`, `village`, `sea`, `road` (mountain path), `castle`, `shrine`, `temple`, `room` (also used for `court`), `night`, `bamboo`, `market`, `battlefield`. People are cut-outs chosen by type, pose and held object: samurai `stand`, `walk`, `run`, `point`/`give`/`wave`/`angry`, `bow`, `kneel`/`think`, and `holds: "torch"`; farmer `stand`, `shock`/`scared`/`angry`/`wave`, `cheer`/`laugh`, `holds: "yoke"`, and in a `close` shot on the farmer the face follows `face` (worried, angry, happy); every other type has one standing drawing. Faces of other types and robe colours don't change yet. Props `dummy`/`dummies` (straw men in armour) and `rocks` (`moving: true` drops them) work in both looks. `scripts/cut_sprites.py` cuts the sheets (boxes in `art/library.json` "cuts").

## Film (`"art": "film"`, test stage)

The whole Short is filmed inside the animated Blender town by `blender/film/film.py`: a moving camera per shot, the crowds walking, the cast standing in the town as animated ink sprite cards (drawn by the figure code with `blender/film/cast_sprites.mjs`, gestures and talking mouths loop over 24 frames) holding real 3D props (umbrellas with the shop's mark, `blender/film/mark_tex.py`). The shot list is a Python file that writes film.json (see `blender/film/umbrellas_shots.py`: one entry per episode shot, same words; cameras, cast positions in metres, props, mood groups). Render: `python blender/film/film.py town.blend film.json <episode>/film --res 1080`, then `python blender/film/manifest.py <episode>/film`. The frames are not committed (gitignored). The stage then only lays the voice, captions, callouts, title, fx and paper over the frames; `scene`, `cast` and `props` in episode.json are ignored in this mode.

## Town art (`"art": "town"`, test stage)

Each `scene` name is a backdrop in `art/town/` rendered from the Blender town with a level camera at eye height, so the ground line sits where the code-painted people stand. To add one, put an entry in `art/town/plates.json` (`name`, `stage` = the x,y in metres where the people stand, `toward` = the point the camera looks at, optional `lens` (30), `mood` `day`/`rain`/`night`, `mist`, `clear` = metres kept empty in front of the stage) and run `blender/town/plates.py town.blend art/town art/town/plates.json --only <name>`. The renderer hides town people and props between the camera and the stage. The sample episode `episodes/sample-echigoya` uses six of them. A view can also be a free camera (`cam`, `look`: x, y, height; `cam_z`/`look_z` pin the ground height) with named `spots` ([x, y] or [x, y, ground z]): the renderer writes `<view>.json` (where each spot lands and how tall a person is there) and `<view>_fg.png` (the town nearer than the cast). In the episode, a cast member or prop with `"at": "<spot>"` stands there at the right size (`dx`/`dy` nudge it, `pace` slows a walk, `zoom` scales tiny aerial walkers), and the camera keeps the view's framing: wide = the whole view, medium pushes in on the people, close on the `focus`. See `episodes/sample-umbrellas` and `art/town/umbrellas_views.json`.

## Built in (nothing to write)

Every scene has living details: drifting clouds and birds, falling petals or leaves, rising embers (battlefield, castle, market), fireflies (night), sea spray, light shafts indoors, a swaying branch or lanterns in a top corner, drifting foreground mist, paper grain and a scroll vignette. A scene change sweeps a big brush stroke across the frame with a whoosh, and each scene has a quiet ambience bed (wind, waves or fire crackle).

## Quality gates (scripts/check.mjs fails the episode otherwise)

* 170-220 words (aim 175-215). Hook of 12 words or fewer with no year and no question.
* A quoted line (the doubter), at least 3 sentences that start with a turn word (But / Then / So / Until / Now / Still), and a "You see," / "It's called" / "Well," beat.
* Shot 1 is close or medium, shows the hero in an action pose (not `stand`) with an fx and at least 2 people or props.
* The hero shows at least 4 different faces; at least one `insert` shot; the last shot has an fx and is the payoff, not the Scribe.
* At most 1 in 4 shots is one person standing with nothing else; no shot is empty; a `wide` shot never holds just one person with no props.
* No two shots in a row look the same, and never 7 shots in a row in one scene.
* 2-6 `fx` and 1-3 `callout`s in total. Title over 60 characters fails (aim under 50).

## Post-render tester (engine/qa.mjs)

`node engine/qa.mjs <dir>` renders 3 frames of every shot and checks what a viewer would notice: people or props floating above or sunk into the ground, people cut off by the frame edge or walking out of it, two people standing inside each other or someone standing in a fire, empty shots, a close-up whose focus is off screen, captions or stamps over a face, blank frames. With `--video` (after rendering) it also checks the MP4's size, length, audio, loudness and long silences. It writes `out/qa_report.json` and `out/qa_issues.jpg` (problem frames boxed in red) and exits 1 on any ERROR; the publish workflow runs it and does not upload on errors. `walk` and `run` poses move the person about a quarter of the frame per second, so give them room in the direction they face.

## Rules that make it feel fast

1. Change something every shot: the scene, the framing, the pose or the face. Never two identical shots in a row.
2. Use 3 or more scenes per episode and a new written shot every 4-8 words (about 25-45 shots). One story scene may hold the same plate for several shots if the framing, pose and face change.
3. Show what the words say. If the line is about guns, someone holds a gun. If it's about a decree, show the notice board.
4. Put `fx` only on the hook, the turns and the payoff, 2-6 per episode. Less is more: the look is a premium old ink painting.
5. Explain the mechanism plainly in the "You see" beat, then end on the payoff moment itself, with the biggest picture and fx. Nothing after it: no quip, no later history, no "subscribe" lines.
