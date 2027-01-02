# Stickman Shorts in the 3D town

Set `"art": "film"`, `"figures": "stick"` in episode.json. The story format (voiceover, words, fx, callouts, facts, titles) is the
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
A shot with two or three people who act well beats a crowd. The townspeople behind them are stickmen of the same kind and walk about by themselves in the town's streets.
Where they would spoil the story (a secret, a battlefield, an empty road at night), put `"crowd": false` in that shot's `film` block.

## Takes: something always happens

Sonny, 2026-12-31: "in Rick's Shorts there is always action, and something happening. And his movement and physics and overall motion are really good."
So a Short is **20 to 30 takes of 2 to 4 seconds**, not 45 still cuts. In every take:

1. **Somebody does something physical in the first half second**, with a cause and an effect you can see: he kicks the bars, they fly off, he crawls out; a guard sticks
   his spear out, the hero trips, slides, two spears pin him. Never "he stands and looks sad". A quiet line gets a small deed: a spear dropped over the wall, a bowl that rolls away.
2. **The camera travels with it.** It goes from one beat to the next inside the take (from the hero up over the wall to his friends; past him to the army) or runs along with him.
3. **People around react**: they jump back, run in, duck, look. Two or three things overlap, so nobody waits for his turn.
4. The deed lands **on its word**: use word cues for every time.

## A shot

```json
{"words": "But right outside the castle, they catch him.",
 "film": {"view": "camp/plain", "frame": "medium",
  "cam": {"keys": [[0, [-1.5,-3.6,1.1], [-1.2,2,1.4]], ["@castle", [-0.3,-3.4,1.0], [0.2,2,1.15]], [1, [1.15,-2.9,0.85], [1.4,1.5,0.85]]], "kick": [["@catch+.18", 1.3]]},
  "cast": [{"who": "hero", "path": [[0,-2.3,0.2], ["@castle+.2",0.05,0.2], ["@him",1.05,0.2], [1,1.05,0.2]], "jump": [["@castle+.27",0.22]],
            "act": [[0,{"face":"happy"}], ["@castle+.28",{"pose":"tripped"},"snap"], ["@catch",{"pose":"liefront","face":"shock"},"fall"]]}],
  "sets": [{"set": "fort", "x": 0, "d": 2.5}, {"set": "dust", "x": 0.95, "d": 0.1, "t": "@catch+.15", "size": 0.24, "w": 1.7}]}}
```

* **Times** everywhere: `0`..`1` along the take, `"@castle"` when the voice says that word of this shot, `"@castle+.2"`, `"@the#2"` the second one, `"1.2s"`.
* `cam`: `keys` = `[time, [x, d, height], [looks at x, d, height], lens]`. `follow`: a cast name (all the keys are then measured from him), `kick`: jolts `[[time, 0.3..1.5]]`.
  The camera eases by itself and is held by hand a little. Shots melt into each other over 4 frames; `"cut": true` in the film block makes a hard cut.
  In a take that follows a runner, put `{"set": "roadside"}` on the road, or the speed does not show.
* `path`: `[[time, x, d, up], ...]`. The person walks or runs by himself at the speed the path asks for (over 2 m/s it is a run: 40 cm to 6 m in a take look right), turns where the path turns,
  leans into the start and skids at the stop, and stirs up dust. Two keys at the same place = he stands there. `jump`: `[[time, height]]`: he crouches, flies, lands.
* `act`: `[[time, pose or {pose, face, ...}, how], ...]`. Poses are targets for a body with weight: it winds up, overshoots and settles. how: `"snap"` (a hit, a fright), `"soft"`, `"fall"`.
  Poses: stand talk point pointself think shrug crossed hips shock headhold cheer bow crouch sneak kneel sit beg shout bound hold lift swim wave whisper, and for action
  **windup push kick reach tripped liefront lieback crawl**. A blow is three keys: `windup`, then `push` or `kick` with `"snap"`, then what follows.
  Faces: calm smile happy proud sly think worried sad cry scared shock angry shout yell brave bored breath strain dead.
  Fine control on top of a pose: `handR`, `handL` ([right, up] in drawing units from the feet: 700 units = 1 m, up is negative, a shoulder is at -640), `kindR`/`kindL` (flat open fist
  point cup), `lean`, `tilt` (head), `look` ([-1..1, -1..1]), `dir` ("left"/"right": turn round), `back`: 1 (from behind), `backward`: 1 (walks backwards), `keep`: 1 (hands stay while walking),
  `shake`, `struggle`, `rot` (the whole body tips over).
  **Hands:** start from a pose and change a hand only when it really touches or shows something. The elbow finds its own side, sleeves follow, and a moving hand goes round the head by itself,
  so `bendL`/`bendR` are not needed. Keep a hand off the face: nearer than 190 units to the head's middle (0, -870) only for `headhold`, `think`, `whisper`, `sad` and the like. Somebody who
  waits shifts his weight and looks about by himself, and somebody who talks moves his hands, but give him something to do after 2 seconds all the same.
* Other fields of a cast entry: `x`, `d` (when he stays), `face` (left or right), `up` (in the path: on a wall 2.02, swimming -.52), `talk`: `[[from, to]]` only while he says the quoted line,
  `hold` (spear sword warfan torch lantern bucket letter, or an own one), `tilt` (degrees, or `[[time, deg], ...]`: a spear that swings down), `throw`: `[time, forward m/s, up m/s, turns/s]` or
  `drop`: time (it falls, bounces and stays there), `many`: [columns, rows, dx, dd] with `vary`: 3 to 5 (so nobody moves in step), `seed`, `lag`, `dust`: 0.
* `ropes`: `[{"a": "hero", "b": "tak", "len": 1.1}]` a rope from a's body to b's hand. `"flat": 1`: the ground is level here (a set stands on it).
* `sets`: 3D things built for the shot, each with `set`, `x`, `d`, `rot`. Scenery: fort (options drain, `kick` time the bars fly off, tower; men on the walkway: d of the wall + 1.1, `up` 2.02),
  river (ropes, near, swim, `alarm` [time, y]: the clappers knock), campfire, brazier, banner, banners, wood, roadside, ladder (`push`). Events: arrow (`from`, `hit`, `t`, `fire`), splash,
  dust, sparks (`t`, `size`). `hide`: parts of the town that do not belong: `["Set: camp"]`, or names that start with something: `["sk1*"]`.

## Own objects

Put them in `EP/sets.py`: `def set_NAME(a, q)` and `def held_NAME(a)`. `a` is the modelling kit at the top of `blender/film/sets.py`: `box tube lathe rock cloth
mesh` with colours by name (wood, stone, straw, rope, iron, gold, red, paper...) or `a.tint((r, g, b))`; `a.anims.append(fn(frame, t))` moves things. For things that move, build them with `ob = a.group(make)` and use `a.throw(ob, t, place, speed,
spin, lie=...)` (real flight, bounces, comes to rest; `roll=True`, `water=height`), `a.puff`, `a.splash`, `a.sparks`, `flame(a, at, h, grow=[t0, t1])`. Build the ONE or
TWO objects the story turns on with care (the right shape for its time, from the fact-check), 10 to 30 lines each.

## Before filming

1. `node scripts/check.mjs EP`: story, acting, cameras, who is cut off or hidden, whose face is behind somebody or crossed by a spear (`blender/film/framing.py`), and, from the
   drawn motion itself, hands that lie over a face and people who freeze (`blender/film/acting.mjs`). No ERROR may stay; fix each warn unless it is meant that way.
2. **Preview, always:** copy EP to `episodes/sample-SLOT`, add `"film_preview": true`, push it to a new branch `claude/preview-SLOT`. About 10 minutes later
   `films/sample-SLOT/preview/` is on the branch `films`: `preview_takes_1.jpg`, `_2` ... show every take as a strip of pictures (three a second). Look at every strip, enlarged, and ask: Does something physical happen, and does the next picture show what it caused? Can a stranger tell what happens with
   the sound off? Is anyone cut off, floating, inside something, or covering a face? Is the object from the sentence visible? Does anything
   cross the picture that does not belong? Is it different from the shot before? Fix, and preview again until every shot is good (usually 2 or 3 rounds).
   **Awkward poses** (Sonny, 2027-01-01: "there are maybe 2-3 awkward shots and poses, so put even more time into high-quality production"). Look for these in every strip:
   a body or legs cut flat by the ground or a wall; hands or arms across the face, or coming out of the wrong place (somebody tied up, kneeling or lying); a head cut off by a beam,
   a post or the edge of the picture; the hero standing stiff while others act; a take that ends on scenery with nobody doing anything; the place and year written over a face;
   a jump or fall where the feet or the landing do not match the ground. Give every take a mark from 1 to 5. Redo everything under 4, and in each round also the three weakest takes, even if they are fine.
3. After the film run, look at `contact_sheet_1fps.jpg` and at the frames of the finished video the same way before the slot.
   To film only some shots of a `sample-*` again (numbers from 0), put `"film_only": "3,7"` in its episode.json and push: about 30 minutes instead of 50.
