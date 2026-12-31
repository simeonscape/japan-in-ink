# Stickman Shorts in the 3D town

Set `"art": "film"`, `"figures": "stick"`, `"film_crowd": false` in episode.json. The story format (voiceover, words, fx, callouts, facts, titles) is the
same as always and the list of `view`s is in `docs/film_reference.md`. The finished example is `episodes/sample-betray-v2/episode.json` (with its own
objects in `sets.py`). Two things are different from the older film Shorts: **every shot has its own acting and its own camera**, and **everything
the story needs is a real 3D object in the scene, never a flat picture**.

## Distances

Everything is in metres from the spot of the view: `x` to the right, `d` away from the camera, height up. A person is 1.55 tall, their head's middle is at
1.22 and it is 0.54 wide. The picture at a distance D is 0.53·D wide and 0.95·D tall (lens 28). So a face fills the picture at D 1.5, a whole person
at D 3, two people at D 3, a group at D 4.5. Captions cover the picture from about 70% down: keep faces and key objects above.

## film_cast

`"hero": {"type": "farmer", "hat": "band", "robe": "#2f6fb0", "obi": "#e8e0ce"}`. Types: samurai lord farmer merchant woman monk scribe soldier ninja child
foreigner. Hats and hair: topknot bun towel band ponytail child none bald wig hood jingasa kasa kabuto eboshi. Also `pattern` (kasuri, stripes...),
`hak` (hakama), and for armour `lac` (plates), `lace`, `hatCol`. Give the hero one strong colour nobody else wears, and each side of a war its own colour.

Keep people simple (Sonny, 2026-12-31: "a bit simpler, and accurate, quality over quantity"): plain cloth in one colour, no extra ornaments; a `pattern` only when
the story needs it. Accurate means right for the year: a kimono closes with the wearer's left side on top (the renderer does this, also for people who face
left), foot soldiers wear a plain cuirass and a flat war hat, only lords and samurai in armour wear a kabuto, swords only on samurai and lords.
A shot with two or three people who act well beats a crowd.

## A shot

```json
{"words": "Suneemon takes a deep breath:",
 "film": {"view": "camp/plain", "frame": "medium", "mood": "day",
  "cam": {"at": [0.15, -2.6, 1.0], "look": [0, 1, 1.1], "to": [0.1, -1.8, 1.1], "lens": 28},
  "cast": [{"who": "hero", "x": 0, "d": -0.1, "act": [[0, {"pose": "bound", "face": "sad", "tilt": 8}], [0.35, {"pose": "bound", "face": "breath", "lean": -5}]]},
           {"who": "lord", "x": 0.74, "d": 1.1, "face": "left", "act": {"pose": "hips", "face": "sly"}}],
  "sets": [{"set": "fort", "x": 0, "d": 2.5}]}}
```

* `cam`: `at` and `look` are [x, d, height]; `to` / `look_to` where they are at the end; `lens`, `lens_to`. Move it a little in every shot. Change side,
  height or distance from one shot to the next: low (0.6) makes people strong, high (2+) makes them small, over a shoulder shows who faces whom.
* `act`: a pose name, or `{pose, face, ...}`, or a list of `[moment 0..1, ...]`. **Let something change in the shot**: a face turns, an arm goes up.
  Poses: stand talk point pointself think shrug crossed hips shock headhold cheer bow crouch sneak kneel sit beg shout bound hold lift swim wave whisper.
  Faces: calm smile happy proud sly think worried sad cry scared shock angry shout yell brave bored breath strain dead.
  Fine control on top of any pose: `handR`, `handL` ([right, up] in drawing units from the feet: 700 units = 1 m, up is negative, a shoulder is at -640),
  `kindR`/`kindL` (flat open fist point), `lean`, `tilt` (head), `look` ([-1..1, -1..1]), `back`: 1 (seen from behind), `shake`.
* On a cast entry: `x`, `d`, `face` (left or right), `to` [x, d] (moves there), `gait` (walk run crawl; with `keep`: 1 in the act the hands stay in the
  pose), `pace`, `talk`: 1 (mouth moves: only for the one who says the quoted line), `up` (stands higher or lower: on a wall, in water),
  `hold` (spear sword warfan torch lantern bucket letter, or an own one), `tilt` (degrees the held thing leans), `many`: [columns, rows, dx, dd] (a block of people).
* `sets`: 3D things built for the shot, each with `set`, `x`, `d`, `rot`: fort (options drain, tower; men on the walkway: d of the wall + 1.1, `up` 2.02),
  river (ropes, near, swim), campfire, brazier, banner (col, crest, h), banners (n, dx), wood.
* `hide`: parts of the town that do not belong: `["Set: camp"]`, or names that start with something: `["sk1*"]`.

## Own objects

Put them in `EP/sets.py`: `def set_NAME(a, q)` and `def held_NAME(a)`. `a` is the modelling kit at the top of `blender/film/sets.py`: `box tube lathe rock cloth
mesh` with colours by name (wood, stone, straw, rope, iron, gold, red, paper...) or `a.tint((r, g, b))`; `a.anims.append(fn(frame, t))` moves things. Build the ONE or
TWO objects the story turns on with care (the right shape for its time, from the fact-check), 10 to 30 lines each.

## Before filming

1. `node scripts/check.mjs EP`: story, acting, cameras, and who is cut off or hidden (`blender/film/framing.py`). No ERROR may stay; look at each warn.
2. **Preview, always:** copy EP to `episodes/sample-SLOT`, add `"film_preview": true`, push it to a new branch `claude/preview-SLOT`. About 10 minutes later
   `films/sample-SLOT/preview/preview_sheet.jpg` is on the branch `films`. Look at every shot, enlarged, and ask: Can a stranger tell what happens with
   the sound off? Is anyone cut off, floating, inside something, or covering a face? Is the object from the sentence visible? Does anything
   cross the picture that does not belong? Is it different from the shot before? Fix, and preview again until every shot is good (usually 2 or 3 rounds).
3. After the film run, look at `contact_sheet_1fps.jpg` and at the frames of the finished video the same way before the slot.
   To film only some shots of a `sample-*` again (numbers from 0), put `"film_only": "3,7"` in its episode.json and push: about 15 minutes instead of 45.
