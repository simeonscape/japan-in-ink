# Daily Shorts filmed in the 3D town ("art": "film")

From 2026-12-22 every daily Short is filmed inside the Blender town (one Edo castle town with a castle, temples, a shrine,
a merchant avenue with open shops, a river, a harbour, a mountain pass, a camp, farm hamlets and walking crowds). You write
the story exactly as before (`prompts/daily_task.md`, `docs/ink_reference.md` for `voiceover`, `title`, `facts`, `fx`,
`callout`, `description`...). The only difference is how each shot is pictured: instead of `scene`, `cast` and `props`,
each shot has a `film` block that names a **view** of the town, a **framing** and **who stands where in screen terms**.
`blender/film/kit.py` turns those into cameras and positions; GitHub voices, renders (about 30 min), cuts and uploads at
the slot time. You never type coordinates.

## Episode fields

```json
"art": "film",
"film_mood": "day",
"umbrella_mark": "",
"film_cast": {
  "hero":  {"type": "samurai", "robe": "#3a3f5c", "obi": "#b03a2e", "pattern": "kasuri",
            "faces": {"stand": "proud", "point": "angry", "think": "sly", "shock": "shock"}, "talks": ["talk", "point"]},
  "guard": {"type": "soldier", "robe": "#5a4a3a", "faces": {"stand": "bored", "laugh": "happy"}, "talks": ["laugh"]}
},
"shots": [
  {"words": "He walks through the enemy's front gate,", "fx": ["flash"],
   "film": {"view": "camp/gate", "frame": "medium", "mood": "night",
            "cast": [{"who": "hero", "pose": "walk", "x": -0.6, "to": [0.3, 0]},
                     {"who": "guard", "pose": "stand", "x": 0.6, "d": 0.4, "face": "hero"}]}}
]
```

* `film_cast`: everyone who appears. `type`: farmer, samurai, lord, monk, merchant, woman, soldier, ninja, child, scribe,
  foreigner. `robe`/`obi`: hex colours (give each person a clearly different robe). `pattern` (optional): kasuri, sakura,
  seigaiha, stripes. `faces`: the face for each pose (neutral, worried, sly, shock, happy, angry, proud, bored, sad): this
  is how the hero's face changes with the story, so give the hero 4 or more different faces across his poses.
  `talks`: poses whose mouth moves.
  Optional: `teeth`: "black" | "white" shows the teeth in open mouths (happy, proud, angry, shock, talking); `items`:
  `{"hold_h": "bowl"}` paints a small thing in the hand of a *_h pose (then no `hold`): brush, bowl, or brush_in
  (tip at the mouth, with the pose paint_h), or silk / silk_blue / silk_gold
  with give_h (a plain coat thrown open on a bright lining; also set `face`: "right" so the lining stays in frame), or courier (a red letter box on
  a pole over the shoulder), letterbox (the box alone, with offer_h) and goyo (a paper lantern marked 御用, "official business");
  run with them in dash_h, not run_h (its hand leaves the picture). Swords: blade (a drawn katana), katana (in its scabbard, with offer_h),
  hammer (with hold_h: the arm swings a hammer onto a bare sword on a block) and sword_mura / sword_masa / sword_masamune / sword_back
  (a bare blade with the smith's name on its tang; face these right, or the characters are mirrored). `kannon` (a white porcelain statue in the hand).
  Whole drawings as a cast member of their own (pose hold_h, face "right", sized with `h` in the shot's cast entry): kannon_stand (statue on an altar, h 1.1), mary (h 2),
  church (a white three-towered front: h 8 at d 1.6 in a wide, h 7 at d 2.6 in medium/close), nave (a church interior behind the cast, h 4.6, d 1.6 medium / 2.6 close, in harbour/shore).
  Castle on a hill (1590 one-night castle): fort_trees (the wooded hill) and fort_castle (same hill, trees felled, castle on top): d 2.6, h 3.8 in medium, h 3.1 with x 0.85 in close; fort_works / fort_keep (the keep in scaffolding / finished among cedars): h 7, d 2.6 in camp/plain. In the hand: axe (hold_h), stone (carry_h). Siege (Nagashino 1575): wall (worried defenders looking over a castle wall) / wall_cheer (the same men cheering) / wall_drain (nobody, a drain hole at its foot): h 7, d 2.6 in medium, h 4.6 in close/insert, in camp/plain; river (dark water with a rope of clappers, in front of someone wading: h 4.2, d -1, in town/river_walk angle right); bound (rope round the chest: hold_h, talk_h, walk_h, paint_h). Divorce temple (Tokeiji): gate (a temple gate whose doorway is a real hole: what stands behind it shows through): h 7, d 2.6 in medium, h 4.6 in close, in temple/gate_frame; h 7, d 1.2 in pass/road to look out from inside, with people outside at d 2; sandal_fly (h 2.7 with `to`), sandal_down (h 0.75, d -1.5 in medium). In the hand: sandal, letter (a husband's divorce letter), and nun (a monk in a white hood with prayer beads: set it for every *_h pose you use). Tea jar procession (Uji to Edo): a palanquin with two walking bearers is a cast member with `"special": "kago", "k": 0.68` and `"over"`: "jar" (the shogun's tea jar in an open lacquer frame), "lord" (a closed lord's palanquin) or "lord_open" (its door open, nobody inside); poses walk / stand, `h` 2.38. kite_fly (a kite in the sky: h 2.6, its string ends at a give_h hand 0.6 to its left). stove (a clay cooking stove with a pot: h 1.4; the `fire` prop is a burning house, not a kitchen fire). In the hand: teajar (hold_h, offer_h), kite (hold_h, carry_h), broom (hold_h). Pearl burning (Mikimoto, 1932): furnace (a brick furnace with a live fire, h 2.5), pearls (a tray heaped with pearls, h 1.2-2), pearl_arc (pearls flying left to right into it, h 1.5), redtide (red sea in front of people, h 5, d -1.55). In the hand: spade (hold_h, heaped with pearls), spade_toss (talk_h), spade_ash (hold_h), handful (offer_h), oyster / oyster_empty (offer_h). `"old": true` gives grey hair and a moustache, `"moustache": true` only that; for people after 1871 set `"hat"`: "none" (short hair) or "monk" (bald). `band`: hex colour of a cloth headband.
  Drawing a new thing for one Short: add it in `blender/film/cast_sprites.mjs` (never in `engine/ink/*.js`: that rebuilds the whole
  town) and draw it with the helpers there (`shape` for cards, `body` for hand-held things). They give every shape the same light
  from the upper left, cool shade and brush outline as the characters and the town, so do not paint your own shading.
* `film_mood`: day | rain | night | snow (a shot's own `mood` overrides it).
* `umbrella_mark`: one kanji painted on paper umbrellas, if any umbrellas appear.

## The film block of a shot

* `view`: a place in town. Eye-level views (people can stand in them):
  castle/wide castle/bridge street/crossroads street/corner_reveal street/shopfront street/eaves_low street/gate_end
  room/wide_room room/meeting room/tokonoma room/garden_view room/from_garden temple/courtyard temple/bell
  temple/incense temple/hall_front temple/gate_frame shrine/approach shrine/tunnel shrine/hall shrine/lanterns
  shrine/side shrine/looking_back village/terraces village/dike_walk village/paddy_low village/waterwheel
  village/bamboo camp/plain camp/gate camp/command camp/banners_low camp/drum bamboo/path bamboo/in_grove bamboo/fence
  bamboo/teahouse bamboo/basin harbour/shore harbour/pier harbour/boats_low harbour/nets harbour/sea_out
  harbour/from_sea pass/road pass/tea_stall pass/waterfall pass/bridge pass/jizo town/main_avenue
  town/merchant_south (the shop avenue: open shops, interiors) town/river_bridge town/east_west_road town/samurai_row
  town/hamlet town/print_paddies town/coast town/castle_gate town/castle_moat town/river_walk town/plaza_south
  town/plaza_north town/temple_approach town/shrine_approach town/teramachi town/castle_bailey town/bailey_garden
  town/bugyosho (magistrate's office) town/hanami_park town/riverside town/print_nihonbashi town/print_ferry
  town/print_procession town/matsuri (festival) town/print_bridge town/back_alley
  High views (no people, frame `establish` or `aerial`): castle/aerial castle/keep_hero castle/rampart castle/moat_low
  street/rooftops room/overhead temple/pagoda_up village/aerial camp/aerial bamboo/grove_high pass/vista
  town/aerial_south town/aerial_castle town/aerial_west town/rice_fields town/highway_hills town/print_harbour.
  `python3 blender/film/kit.py --views` prints the current list.
* `frame`: `insert` (the key object in someone's hands, 1 person: the mechanism shot the story gates ask for), `close` (a face and chest, 1 person, 2 at most), `medium` (people head to toe, 1-3), `wide` (a group in the
  place, 2-5), `establish` (the view itself, no cast: use it when the story moves to a new place), `aerial` (high views).
* `angle` (optional): front (default), left, right (the camera swings 30° round the spot), low (looking up: power,
  threat), high (looking down: smallness, defeat).
* `move` (optional): push (default, slow push in), pull, left, right, still.
* `mood` (optional): day, rain, night, snow.
* `cast`: `who`, `pose`, `x` (-1 left of frame .. 1 right; keep within -0.8..0.8), `d` (-1 nearer .. 1 farther, default
  0), `to` ([x, d]: walks there during the shot: use with walk/run poses), `face` (cam, left, right, or another cast
  name: people talking face each other), `hold` (open | closed paper umbrella, with a *_h pose).
  Poses: stand talk think shock scared bow kneel walk run wave point laugh angry cheer, and with an umbrella in hand
  give_h hold_h walk_h run_h cheer_h talk_h carry_h paint_h dash_h offer_h.
  The camera crew helps: people who would stand on water, on a table, in a wall or behind a post are moved to the nearest
  clear, dry, level place (up to 14 m, with the camera), so every eye-level view works with a cast.
* `props` (optional): `{"kind": "fire", "x": 0.5, "d": 1.5, "w": 4}` (w = width in metres), umbrella_closed, umbrella_open.

## Rules that make it look good

* Change place with an `establish` shot (or `aerial` for scale), then cut closer: establish → wide → medium → close.
* Shot 1: `close` or `medium` on the hero in an action pose, never `stand`.
* Two people in a shot face each other (`face`: the other's name) and stand at x -0.4 and 0.4; three at -0.6, 0, 0.6.
* Use `close` for every emotional line and change the hero's pose (so his face) with the story.
* Walkers: start them on one side and walk them across (`x` -0.7 → `to` [0.6, 0]); in a close shot nobody walks.
* Stay in 2-5 places per Short (each new place costs render time; one place with several views is fine), and vary the
  views inside a place: temple/courtyard, temple/bell and temple/hall_front are all the same temple.
* `mood` sets the feeling: night for danger, rain for hardship, snow for endings and stillness.
* The payoff is the last shot: `wide` or `aerial`, crowded, with the biggest fx.
* fx and callouts work as in docs/ink_reference.md (drawn over the film).

## Checking your work

```
node scripts/check.mjs EP                                # the story gates (as for every Short)
python3 blender/film/kit.py EP /tmp/kit --fake-timing    # every film block is valid (views, poses, cast names)
```
Optional preview (about 10 minutes, no upload): copy EP to `episodes/sample-<slot>`, add `"film_preview": true` to its
episode.json, push it to a new branch `claude/preview-<slot>`, then wait for `films/sample-<slot>/preview/preview_sheet.jpg`
to appear on the `films` branch (`git fetch origin films`, check every 2 minutes, give up after 15). The sheet shows the
middle frame of every shot: fix anyone cut off, hidden behind a wall or too small, then write EP.
