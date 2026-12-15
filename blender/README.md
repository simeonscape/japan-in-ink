# Japan in Ink: 3D ink sets (Blender) with 2D ink characters

Reusable 3D sets painted in the channel's sumi-e look, with the engine's 2D characters on cut-out planes.
Each set is built empty and has named camera angles, so one set serves many Shorts. People are placed per episode.

## Sets and angles

| Set | File | Angles |
|---|---|---|
| Castle across the moat | `sets/castle.py` | wide, moat_low, bridge, keep_hero, rampart, aerial |
| Shrine approach (torii tunnel) | `sets/shrine.py` | approach, tunnel, hall, lanterns, side, looking_back |
| Rice-field village | `sets/village.py` | terraces, dike_walk, paddy_low, waterwheel, bamboo, aerial |
| Merchant street | `sets/street.py` | crossroads, corner_reveal, shopfront, eaves_low, rooftops, gate_end |
| Tatami reception room | `sets/room.py` | wide_room, meeting, tokonoma, garden_view, from_garden, overhead |
| Fishing harbour | `sets/harbour.py` | shore, pier, boats_low, nets, sea_out, from_sea |
| Temple with five-storey pagoda | `sets/temple.py` | courtyard, pagoda_up, bell, incense, hall_front, gate_frame |
| War camp (curtain enclosure, banners) | `sets/camp.py` | plain, gate, command, banners_low, drum, aerial |
| Bamboo grove path and tea house | `sets/bamboo.py` | path, in_grove, fence, teahouse, basin, grove_high |
| Mountain pass road | `sets/pass.py` | road, tea_stall, waterfall, bridge, jizo, vista |

Every angle is a slow 3 s camera move by default (`--frames` changes the length; the move stretches to fit).

## Setup (no GPU needed)

```
python3.13 -m venv .venv && .venv/bin/pip install bpy numpy scipy OpenEXR pillow   # bpy = Blender 5.x as a Python module
CHROMIUM=/path/to/chromium node blender/sprites.mjs blender/cast.json             # character frames -> blender/sprites/
```

## Render

```
.venv/bin/python blender/shots.py castle still          # one still per angle + blender/out/castle/sheet.jpg
.venv/bin/python blender/shots.py castle anim wide,bridge   # 1080x1920 frames + blender/out/castle/castle_demo.mp4
.venv/bin/python blender/sets/castle.py --shot bridge --frames 96 --anim --empty   # one angle, no demo people
```

About 3 s a frame in Blender plus about 1.3 s for the ink pass on 4 CPU cores.

## How the look is made

- `inklib.py`: flat ink-wash materials (fake sun, wash blooms, wood/plaster/stone/thatch/water textures, fade to paper
  with distance), so no lights are needed and 5 samples are clean. Also the building parts (gable and hipped tile roofs,
  stone lanterns, lanterns, barrels), ink trees (pine, maple, cherry, cedar), bamboo leaves, mountains, petals,
  painted surfaces that reuse the Higgsfield plates (`picture()`), the camera and the character cut-outs (`sprite()`, `walk()`).
- `ink_post.py`: the brush lines. Blender writes depth, normal and object-id passes; lines are drawn where those
  change, bolder near the camera and fainter far away, with a hand-drawn wobble that re-draws every 3 frames,
  dry-brush breaks, watercolour pigment pooling along edges, and paper grain. Objects named `noline_*` and the
  characters get no outline.
- Characters: `engine/ink/figure.js` in detail mode (cloth patterns, crests, kesa, hair strands, lashes), exported by
  `engine/sprites.html` + `sprites.mjs`. Walk cycles are 24 frames = 1 s at 1.36 m/s, so feet do not slide.
  The cut-outs always face the camera, so they read best from the side; they cannot walk toward or away from it.

## Adding people to an angle

```python
walk('sam', 'samurai', x0=-3.4, y=-7.2, f0=1, f1=NF)                  # walks right; dirn=-1 walks left
sprite('lord', 'lord', [(1, (0.0, 3.85))], anim='kneel', mirror=True)  # any pose exported in cast.json
```

## One Blender project with every set

```
for s in castle shrine village street room harbour temple camp bamboo pass; do .venv/bin/python blender/export_blend.py $s blender/out/project; done
cp -r blender/sprites blender/out/project/sprites; cp -r art/plates blender/out/project/plates
.venv/bin/python blender/merge_blend.py blender/out/project      # -> blender/out/project/japan_in_ink_sets.blend
```
Each set is a scene; 6 cameras per scene switched by timeline markers (72 frames each); models sorted into collections
named "<Set>: <part>"; F12 renders with Freestyle lines (the clips use ink_post.py instead).

## Town map (Phases 1-2)

`blender/town/town.py` builds one made-up Edo castle town of about 3.4 x 3.4 km. It has:
- hills, a river with stone embankments and two bridges, a coast and sea, and mountain cards all round;
- 19 main roads plus about 70 back lanes;
- the 10 sets placed as districts (castle hill, shop street, samurai room, temple, shrine, rice village, war camp,
  bamboo tea house, harbour, mountain pass);
- about 3,000 houses, placed as instances of 13 reusable models in `blender/town/models.py` (townhouses, an inn,
  storehouses, farmhouses, sheds, samurai walls and gates);
- about 3,500 trees, 670 rice paddies;
- Phase 2: the castle hill (outer moat ring with stone banks, battered stone walls with plastered walls on top,
  7 corner turrets, a south gatehouse on an earth causeway and a west gatehouse with a bridge, 12 samurai mansions
  and gardens in the outer bailey), about 1,150 street props (handcarts, water tubs, stalls, wells, fire watch towers,
  notice boards, barrels), about 980 townspeople at the street edges, and ink ripples on the river and moat.

Every set angle still works inside the town (for example `castle/bridge`), plus 14 town views such as
`town/main_avenue` and `town/river_bridge`. All of them are listed in `blender/town/bookmarks.json`.

```
python blender/town/town.py --list                                  # every bookmark
python blender/town/town.py --stills town/main_avenue,castle/bridge --still --frame 36 --res 540
python blender/town/town.py --overview --views town/aerial_south     # 1920x1080 aerials
python blender/town/town.py --save --out blender/out/town_blend      # the .blend (Bookmarks = one camera per view)
```

A full build takes about 6 minutes on 4 CPUs. Building once with `--save` and rendering the `BM <view>` cameras
from the saved .blend is much faster (about 30 s a still) than `--stills`, which rebuilds the town each time.
