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

## The filmed town (daily Shorts)

`town/town.py` builds the whole town (sets above + houses, shops, props, crowd) into one .blend in about 9 minutes;
`.github/workflows/film.yml` keeps it cached and films every Short in it with `film/film.py`.

- `film/look.py` adds a white light layer to every flat ink material, `film/paint.py` paints the frame from the render
  passes: a sun wash and a blue-violet shade wash, brush lines, haze, sky, rain and snow. No other file knows about light.
- Houses and shops: `town/houses.py` (merchant house), `town/districts.py` (38 shops with rooms), `town/wares.py` (goods).
- Items: `props/library.py` holds names and sizes, `library_v2.py` and `library_v3.py` the models; paintings on them are
  JPGs in `props/paintings/` (`make_paintings.py`).
- Name see-through things (smoke, steam, glass) `noline_*`, or they get a black outline.
- Keep the build fast: Blender searches the whole town for every new part, `objects.remove`, `users_collection` and
  `view_layer.update()`. Use `models.placed()`, `models.merge()` and `tidy.drop()` instead.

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

## Town map

`blender/town/town.py` builds one made-up Edo castle town of about 3.4 x 3.4 km. It has:
- hills, a river with stone embankments and two bridges, a coast and sea, and mountain cards all round;
- about 20 main roads plus about 60 back lanes in 120 x 70 m blocks;
- the 10 sets placed as districts (castle hill, shop street, samurai room, temple, shrine, rice village, war camp,
  bamboo tea house, fishing beach, mountain pass), each joined to the streets;
- the castle hill: an outer moat ring with stone banks, battered walls with plastered walls on top, turrets, two
  gatehouses, the keep platform walled on all sides, bailey streets lined with samurai residences, the magistrate's
  office (bugyosho), a riding ground and a pond garden;
- streets of real trades from `blender/town/districts.py`: 38 shop types (rice, sake, pharmacy, kimono, books, tea,
  fish, greengrocer, tofu, pawnshop, money changer, soba, eel, sushi and more), each with brush-lettered signboards and
  noren from `blender/town/signs/`, and its goods out front; teahouses, bathhouses, writing schools (terakoya),
  physicians, inns and storehouses between them; covered drains along the shop streets;
- back alleys inside every block: row houses (nagaya) facing a narrow lane, shared wells and privies, laundry, potted
  plants and small Inari shrines; ward gates (kido) with guard huts at the lane mouths;
- two squares (hirokoji) at the ends of the main bridge, with two theatres, stalls, teahouse benches and banners;
- a row of four temples (teramachi), the big temple walled with a graveyard, lanterns along its approach; the shrine
  approach with a red gate, stone lanterns and a stone gate;
- riverside storehouses, willows, a cherry promenade; a cherry-blossom park; about 3,000 street buildings, about
  3,200 trees, rice paddies; a samurai quarter behind the castle;
- the waterfront of Hiroshige's ferry prints (`waterfront.py`): rows of wooden piles in front of the embankments, stone
  steps down to the water, cargo boats piled with straw bales or barrels, ferries full of passengers, boatmen poling,
  boats drifting along the river, white-sailed coastal ships (bezaisen) riding off the port;
- the port (`waterfront.port`): a stone quay in front of white storehouses, three wooden piers with cargo boats tied up,
  stacked rice bales and barrels, porters and sailors; a fishing beach with boats drawn up and nets drying on poles;
- a shrine festival on the shrine approach: men in white with red headbands carrying a portable shrine (mikoshi),
  banners, children running alongside, the lane lined with onlookers and strung with red and white paper lanterns;
- the countryside round the town: 28 farm hamlets (thatched farmhouses round a yard, sheds, a well, rice-drying
  racks, haystacks, scarecrows, a bamboo windbreak, vegetable plots in rows, a footpath to the nearest road) with
  farmers, children and dogs, and about 760 paddies;
- real Japanese trees (`trees.py`): black pines with flat cloud pads, tall cedars, cherries, zelkovas, maples, bamboo
  and plum;
- about 24,000 people (`crowd.py`): street crowds, vendors with shoulder-pole baskets (fish, vegetables, water,
  sweets), umbrellas and parasols, peddlers, pilgrims, komuso, children, a fish market, a packed bridge, a daimyo
  procession with spear, banner and box bearers and a palanquin while townspeople kneel at the roadside (a second
  one on the harbour shore), pack horses,
  palanquins, dogs, crows, rice planters in the paddies, and people in front of every bookmark camera.

People are 2D cut-outs drawn by the engine's figure code (`crowd.json` lists the 41 town kinds; draw them with
`node blender/town/crowd_sprites.mjs <sprites folder>`). Each person is an instance that turns to the camera; a facing
direction stored on it mirrors the drawing so people walk the right way and face each other from every side.

Every set angle still works inside the town (for example `castle/bridge`), plus 30 town views such as
`town/main_avenue`, `town/plaza_south`, `town/back_alley`, `town/shrine_approach` and five views composed like the
prints: `town/print_nihonbashi`, `town/print_ferry`, `town/print_procession`, `town/print_harbour`,
`town/print_bridge`, plus `town/matsuri` (the festival), `town/coast` (the port from the end of a pier) and
`town/rice_fields` (planters in the paddies). All of them are listed in
`blender/town/bookmarks.json`. Sign textures are regenerated with `python blender/town/make_signs.py <brush font .ttf>`
(Yuji Syuku, SIL OFL).

```
python blender/town/town.py --list                                  # every bookmark
python blender/town/town.py --stills town/main_avenue,castle/bridge --still --frame 36 --res 540
python blender/town/town.py --overview --views town/aerial_south     # 1920x1080 aerials
python blender/town/town.py --save --out blender/out/town_blend      # the .blend (Bookmarks = one camera per view)
```

A full build takes about 10 minutes on 4 CPUs. Build once with `--save`, then render views from the saved .blend
(about 30 s a still) with `render_views.py`, which also switches seasons and the time of day:

```
python blender/town/render_views.py town.blend out town/print_nihonbashi,town/main_avenue --res 1080
python blender/town/render_views.py town.blend out town/samurai_row --snow             # snow, grey sky, falling snow
python blender/town/render_views.py town.blend out town/temple_approach --season autumn # or summer
python blender/town/render_views.py town.blend out town/main_avenue --night            # dusk, glowing lanterns, moon
python blender/town/render_views.py town.blend out town/print_bridge --rain            # rain lines, dark cloud, umbrellas
python blender/town/render_views.py town.blend out town/plaza_south --clip 1-72        # animated clip + mp4
python blender/town/render_views.py town.blend out "" --look "mine=0,-196,2,0,-262,4,24"  # any camera: x,y,z,target,lens
```

The ink pass (`ink_post.py`) adds the woodblock-print sky (blue graded top, `--sky dawn|snow|night|none`), mist bands
in the distance (`--mist`), falling snow and rain (both fall frame by frame in clips), and skeins of geese (`--birds 2`, 0 for none).

### Crowd spacing (no one walks through anyone)

`blender/town/declutter.py` runs at the end of every town build (`--no-declutter` skips it, `--cap N` sets how many
people may stand within 3 m of each other, `--density` sets the share of the crowd kept, 0.6 by default since 2026-12-16, 1.0 keeps everyone). Every person is a disc sized from
their drawing. It thins packed spots, takes out people standing inside each other, walks every walker through the
whole timeline so they look ahead, step aside and slow down for each other, then checks every frame and removes anyone
still touching. Processions, the festival and the big hand-placed people keep their paths; the crowd gives way to them.
The street props and the dressing (below) are obstacles too: walkers step round them and nobody stands inside one
(grass, flowers, reeds and stepping stones are soft and don't count).
It also works on a saved town: `python blender/town/declutter.py town.blend --out town_clean.blend`.

### Dressing (the small things everywhere)

`blender/town/dressing.py` places about 6,500 props from the prop library across the island during the build
(`--no-dressing` skips it), all in the collection `Dressing`: tubs, buckets, rain barrels with fire-bucket pyramids,
crates, barrels, baskets, potted plants, sign stands, drying umbrellas and vegetable and fish displays at the shop
fronts; tea benches and food tables on the temple streets, the squares and in the cherry park; cargo at the port;
firewood, straw and tools in the farm yards; Jizo, foxes and offering boxes at temples and shrines; rocks, shrubs,
grass, wild flowers, ferns, stumps and logs along the roads, river banks, field edges and forest edges.

### Dressing a view for a Short

Put the Short's cast and props in a collection whose name starts with `Short` (or pass `--avoid NAME`): the crowd
clears room round them, and `sight_from` keeps the camera's line of sight to them free. `blender/town/short_scene.py`
is a worked example (a sake merchant and a samurai with barrels, rice bales and an open money chest on the main avenue):

```
python blender/town/short_scene.py town.blend props_library.blend short.blend town/main_avenue
python blender/town/render_views.py short.blend out town/main_avenue --res 1080
```

## Prop library

`blender/props/library.py` models 139 Edo things a Short is likely to need, in the same ink-wash style: money and trade
(koban, mon strings, money chests, abacus, scales, ledger, rice bales), containers (buckets, sake barrels, jars,
baskets, chests), weapons and armour (swords, spears, naginata, bow and arrows, matchlock, armour, helmets, banners,
drums), household things (lanterns, braziers, hearths, tea sets, screens, umbrellas, fans, footwear), food, tools and
shrine pieces, plus nature (rocks, shrubs, grass, flowers, reeds, ferns, stumps, logs, fences) and street dressing
(food tables, tea benches, stacks of crates, barrels and baskets, firewood, laundry poles, rain barrels, stalls). The
fine detail (nails, hoops, bindings, labels, cords, contents) is added by `library_detail.py`. Each one is real size, at the origin, standing on z = 0, front facing -y.

```
python blender/props/build.py --out blender/out/props      # props_library.blend + catalogue.jpg + thumbs/
```

`props_library.blend` holds each prop as a collection `prop: <name>`, marked as an asset and tagged with its category
(add the folder as an asset library to drag props in).
