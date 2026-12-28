# Art test v2 (one street, one character)

A before/after test. The daily Shorts do not use anything in this folder, and it sits outside the paths that key the town cache in `film.yml`, so changing it never triggers a town rebuild.

Needs Python with `bpy numpy scipy OpenEXR pillow`, `INK_SPRITES` pointing at the town's sprites, and a saved `town.blend`.

1. `houses_v2.py lib.blend NAME,NAME` builds the new houses with the old names and footprints.
2. `prep.py town.blend street.blend --trim x,y,R --swap lib.blend` cuts out one street and swaps the houses in. Leave out `--swap` for the old look.
3. `node draw.mjs frames CASTDIR` draws the samurai as 24-frame loops (`sheet` and `one` give stills).
4. `look.py street.blend OUT.jpg --look v1|v2 --cast CASTDIR --pose stand --at x,y` renders it. `v1` is the current daily finish (`blender/ink_post.py`), `v2` the new one (`post_v2.py`).
5. `clip.sh v1|v2 street.blend CASTDIR OUTDIR` renders the short walking clip.
