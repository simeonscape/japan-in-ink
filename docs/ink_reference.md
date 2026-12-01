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
| `voiceover` | the full narration, 165-190 words (about 60 s at a natural 180 wpm). Hook sentence of 14 words or fewer |
| `cast` | `{ id: { type, robe?, obi?, scale? } }`. Colours are hex. Give each person a distinct robe colour |
| `shots` | list of shots, in order. Joined together, their `words` must equal `voiceover` exactly |
| `first_comment` | posted under the video right after upload: one short question or extra true detail that makes people reply, under 200 characters, no links |
| `title_options`, `description`, `hashtags`, `facts` | as before. `description` is 2-3 sentences (what happened, who, when) ending with 3-5 hashtags. `facts` lists every claim the script makes, each one checkable |
| `temple_built` | 0-1, how finished the Great Buddha in the `temple` scene is (below 1 shows scaffolding) |

## Shot

```json
{ "words": "He announced a giant Buddha.", "scene": "temple", "shot": "wide",
  "cast": [ { "id": "hideyoshi", "x": 0.35, "pose": "point", "face": "proud", "facing": "right", "holds": "scroll" } ],
  "props": [ { "type": "notice", "x": 0.6 } ], "focus": "hideyoshi", "fx": ["flash"] }
```

* `words`: the 2-10 words spoken during this shot. A shot lasts as long as its words. Shots longer than 1.2 s are split automatically into new framings of the same moment (medium → close → medium), so the video cuts about every second.
* `scene`: `valley` (mountains, sun, village, bamboo; good for openings and endings), `field` (rice paddies), `village` (thatched houses), `castle` (castle keep), `temple` (Great Buddha), `court` (indoors: shoji screens, tatami, a hanging scroll), `road` (red torii gate, bamboo), `sea` (waves, islands), `night` (dark sky, moon), `snow` (falling snow, bare tree), `battlefield` (war banners, smoke), `market` (shops, red lanterns).
* `shot`: `wide` (the whole scene), `medium` (default; frames the cast), `close` (the `focus` person's face), `insert` (the `focus` prop).
* `cast[]`: `x` from 0.15 to 0.85 across the scene. `facing` is `right` or `left`; face people toward each other. `holds` can be `sword`, `scroll`, `coin`, `cup`, `gun`, `letter` or `lantern`.
  * poses: `stand`, `point`, `shock`, `think`, `laugh`, `give`, `hold`, `shrug`, `angry`, `cheer`, `bow`, `wave`, `scared`, `sneak`, `walk`, `run` (walk and run move across the frame)
  * faces: `neutral`, `worried`, `sly`, `shock`, `happy`, `angry`, `proud`, `bored`, `sad`
* cast types: `farmer` (straw kasa hat), `samurai` (topknot, two swords), `lord` (tall black court cap, long robe, fan; use for shoguns, daimyo and Hideyoshi), `monk`, `merchant`, `woman` (hair bun, long robe), `soldier` (flat jingasa hat, spear), `ninja`, `child`, `scribe` (our narrator: a small monk with a red brush; use him in the first or last shot), `foreigner`.
* `props[]`: `{ type, x, size?, from?, to?, moving? }`. Types: `cart` and `cart_swords` (`from`/`to` = how many blades pile up during the shot; `moving` spins the wheel), `swords_pile`/`weapons_pile` (`from`/`to`), `notice` (a posted edict board), `coins` (gold koban), `rice` (straw rice bales), `fire` (animated flames), `buddha`, `castle`, `boat`, `table`, `banner` (`color`). An `insert` shot focuses on a prop by its `type` (or by `id` if you give it one).
* `fx`: `splash` (an ink splatter plus a taiko hit; use on twists), `flash` (a paper flash plus a gong; use on reveals and new chapters), `shake` (a camera shake plus a taiko hit), `red` (a red wash for danger or anger), `speed` (dry-brush speed lines), `snow`, `rain`.
* `callout` (optional): 1-3 words or a number (e.g. `"1591"`, `"Great Buddha"`, `"100 Years of War"`) slammed onto the screen as a red brush stamp with a wooden-clapper clack. Use 3-5 per episode on key names, dates and numbers. Any digits spoken in the voiceover are stamped automatically.
* `move` (optional): `push`, `pull` or `pan`. The default rotates between them.

## Built in (nothing to write)

Every scene has living details: drifting clouds and birds, falling petals or leaves, rising embers (battlefield, castle, market), fireflies (night), sea spray, light shafts indoors, a swaying branch or lanterns in a top corner, drifting foreground mist, paper grain and a scroll vignette. A scene change sweeps a big brush stroke across the frame with a whoosh, and each scene has a quiet ambience bed (wind, waves or fire crackle). `flash` and `shake` add ink focus lines; `splash` throws ink droplets.

## Rules that make it feel fast

1. Change something every shot: the scene, the framing, the pose or the face. Never two identical shots in a row.
2. Use 4 or more scenes per episode and 25-40 written shots (they become 45-60 cuts after splitting).
3. Show what the words say. If the line is about guns, someone holds a gun. If it's about a decree, show the notice board.
4. Put `fx` on the hook, on the twist and on the reveal, about 6-9 per episode. More than that stops meaning anything.
5. End on the mechanism said plainly, then one dry closing line. No "subscribe" lines.
