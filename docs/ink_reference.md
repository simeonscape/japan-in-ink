# Japan in Ink episode format (engine: "ink")

An episode is one folder `episodes/YYYY-MM-DD/` with one file, `episode.json`. The renderer paints everything in code: sumi-e ink plates, brush-stroke characters, word-timed captions and Japanese-style music. Validate with `node scripts/check.mjs <dir>`, and look at `node engine/render.mjs <dir> --stills` (`out/contact_sheet.jpg`).

## Top level

| key | meaning |
|---|---|
| `engine` | always `"ink"` |
| `title` | YouTube title, under 60 characters, a question or a "How/Why" hook |
| `place`, `year` | painted letter by letter in the top right for the first 3 s, e.g. `"Kyoto"`, `1588` |
| `seal` | one kanji in the red seal under the place stamp (e.g. 刀 sword, 城 castle, 火 fire, 金 gold, 海 sea, 墨 ink) |
| `music_mood` | `"edo"` (koto + taiko). The 3D moods also work: playful, tense, mystery, heroic, calm |
| `voiceover` | the full narration, as long as the story needs and no longer: 85-110 words (about 30 s) for a one-trick story, 110-150 (about 40-50 s) for most, 150-190 only when the story truly has more turns. Hook sentence of 12 words or fewer (about 2 seconds), starting with the person and the strange action, never a setting, date or question (see prompts/daily_task.md) |
| `cast` | `{ id: { type, robe?, obi?, scale? } }`. Colours are hex. Give each person a distinct robe colour |
| `shots` | list of shots, in order. Joined together, their `words` must equal `voiceover` exactly |
| `first_comment` | posted under the video right after upload: one short question or extra true detail that makes people reply, under 200 characters, no links |
| `title_options`, `description`, `hashtags`, `facts` | as before. `description` is 2-3 sentences (what happened, who, when) ending with 3-5 hashtags. `facts` lists every claim the script makes, each one checkable |
| `temple_built` | 0-1, how finished the Great Buddha in the `temple` scene is (below 1 shows scaffolding) |

## The model episode

`episodes/example-night-soil/episode.json` is the approved example (Sonny, 2026-12-02): copy its pacing, shot density, prop use, callouts and length logic. It is never published.

## Shot

```json
{ "words": "He announced a giant Buddha.", "scene": "temple", "shot": "wide",
  "cast": [ { "id": "hideyoshi", "x": 0.35, "pose": "point", "face": "proud", "facing": "right", "holds": "scroll" } ],
  "props": [ { "type": "notice", "x": 0.6 } ], "focus": "hideyoshi", "fx": ["flash"] }
```

* `words`: the 2-10 words spoken during this shot. A shot lasts as long as its words. Shots longer than 1.2 s are split automatically into new framings of the same moment (medium → close → medium), so the video cuts about every second.
* `scene`: `valley` (mountains, sun, village, bamboo; good for openings and endings), `field` (rice paddies), `village` (thatched houses), `castle` (castle keep), `temple` (Great Buddha), `court` (indoors: shoji screens, tatami, a hanging scroll), `road` (red torii gate, bamboo), `sea` (waves, islands), `night` (dark sky, moon), `snow` (falling snow, bare tree), `battlefield` (war banners, smoke), `market` (shops, red lanterns).
* `shot`: `wide` (the whole scene), `medium` (default; frames the cast), `close` (the `focus` person's face), `insert` (the `focus` prop).
* `cast[]`: `x` from 0.15 to 0.85 across the scene. `facing` is `right` or `left`; face people toward each other. `holds` can be `sword`, `scroll`, `coin`, `cup`, `gun`, `letter`, `lantern`, `bucket`, `yoke` (a carrying pole with two pails) or `cane` (a plain wooden walking stick).
  * poses: `stand`, `point`, `shock`, `think`, `laugh`, `give`, `hold`, `shrug`, `angry`, `cheer`, `bow`, `wave`, `scared`, `sneak`, `walk`, `run` (walk and run move across the frame)
  * faces: `neutral`, `worried`, `sly`, `shock`, `happy`, `angry`, `proud`, `bored`, `sad`
* cast types: `farmer` (straw kasa hat), `samurai` (topknot, two swords), `lord` (tall black court cap, long robe, fan; use for shoguns, daimyo and Hideyoshi), `monk`, `merchant`, `woman` (hair bun, long robe), `soldier` (flat jingasa hat, spear), `ninja`, `child`, `scribe` (our narrator: a small monk with a red brush; use him in the first or last shot), `foreigner`.
* `props[]`: `{ type, x, size?, from?, to?, moving? }`. Types: `bucket`/`buckets` (wooden pails), `barrel`/`barrels` (sake barrels), `crowd` (a busy street of small people; use for cities, armies of workers, "a million people"), `scroll` (a big scroll that unrolls, for laws, letters, contracts), `cart` and `cart_swords` (`from`/`to` = how many blades pile up during the shot; `moving` spins the wheel), `swords_pile`/`weapons_pile` (`from`/`to`), `notice` (a posted edict board), `coins` (gold koban), `rice` (straw rice bales), `fire` (animated flames), `buddha`, `castle`, `boat`, `table`, `banner` (`color`). `cormorant`/`cormorants` (a black fishing bird with a red throat ring; `facing: "left"` turns it, `fish: true` puts a fish in its beak, `ring: false` hides the ring). An `insert` shot focuses on a prop by its `type` (or by `id` if you give it one).
* `fx`: `splash` (an ink splatter plus a taiko hit; use on twists), `flash` (a paper flash plus a gong; use on reveals and new chapters), `shake` (a camera shake plus a taiko hit), `red` (a red wash for danger or anger), `speed` (dry-brush speed lines), `snow`, `rain`.
* `callout` (optional): 1-3 words or a number (e.g. `"1591"`, `"Great Buddha"`, `"100 Years of War"`) slammed onto the screen as a red brush stamp with a wooden-clapper clack. Use 1-3 per episode, only on the most important name, date or number. Any digits spoken in the voiceover are stamped automatically.
* `move` (optional): `push`, `pull` or `pan`. The default rotates between them.

## Built in (nothing to write)

Every scene has living details: drifting clouds and birds, falling petals or leaves, rising embers (battlefield, castle, market), fireflies (night), sea spray, light shafts indoors, a swaying branch or lanterns in a top corner, drifting foreground mist, paper grain and a scroll vignette. A scene change sweeps a big brush stroke across the frame with a whoosh, and each scene has a quiet ambience bed (wind, waves or fire crackle).

## Quality gates (scripts/check.mjs fails the episode otherwise)

* Shot 1 has an `fx` and at least 2 people or props that show the hook.
* No shot is empty, and a `wide` shot never holds just one person with no props.
* No two shots in a row look the same, and never 4 shots in a row in one scene.
* 2-6 `fx` and 1-3 `callout`s in total. Restraint: it should feel like a calm, premium old Japanese ink painting, not a busy edit.

## Rules that make it feel fast

1. Change something every shot: the scene, the framing, the pose or the face. Never two identical shots in a row.
2. Use 4 or more scenes per episode and a new written shot every 4-8 words (about 15-40 shots).
3. Show what the words say. If the line is about guns, someone holds a gun. If it's about a decree, show the notice board.
4. Put `fx` only on the hook, the twist and the reveal, 2-6 per episode. Less is more: the look is a premium old ink painting.
5. End on the mechanism said plainly, then one dry closing line. No "subscribe" lines.
