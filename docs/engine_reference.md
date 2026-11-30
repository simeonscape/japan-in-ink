# Engine reference: what episode.json can use

The renderer (`engine/stage.js`) draws everything in code with three.js: flat 2D stickman cards standing in lit 3D sets, captions from word timings, synthesised music and sound effects. Anything not listed here is ignored or fails `npm run check`.

## Top level

```json
{
  "title": "Why ... (5-7 words, Title Case)",
  "title_options": ["...5 options..."],
  "voiceover": "the full narration, exactly the shots' words joined with spaces",
  "voice_notes": "stress words in CAPS, pauses as ...",
  "music_mood": "playful | tense | mystery | heroic | calm",
  "characters": { "<id>": { ...card spec... } },
  "sets": { "<id>": { ...set spec... } },
  "shots": [ ...35-50 shots... ],
  "facts": [{ "fact": "...", "source_type": "..." }],
  "description": "1 sentence + 2-3 hashtags including #shorts",
  "hashtags": ["#shorts", "#history", "#science"],
  "series_ideas": ["...", "...", "..."]
}
```

## Character card spec

`body` (hex, one strong colour), `skin` (head colour, default white), `hat`: none | tophat | bowler | cap | helmet | hardhat | cowboy | crown | hood | beret | sailor | topknot | hair | curly | mane (animals), `hat_color`, `plume` (helmet), `detail`: tie | buttons | stripes | scarf, `detail_color`, `hold`: hourglass | paper | hammer | stopwatch | torch | bag, `height` (1 = 2 m), `width`, `head`. 2-5 characters per story, each with a different body colour and hat.

## Set spec

```json
{ "sky": { "top": "#hex", "horizon": "#hex", "bottom": "#hex", "sun_dir": [x,y,z], "sun_color": "#hex", "sun": true, "stars": false, "clouds": true },
  "ground": { "type": "grass|sand|gravel|stone|brick|tiles|checker|wood|metal|snow|dirt|water|floor|carpet|space|none", "color": "#hex", "tile": 3, "size": 120 },
  "light": "low_side_sun | sunset | overcast | single_lamp_cone_with_dust | window_shafts | campfire_night | cold_interior | interior_warm | starlight",
  "fog": "#hex", "fog_density": 0.012,
  "objects": [ { "type": "...", "name": "optional_id_for_camera_focus", "x": 0, "z": 0, "y": 0, "rot": 0, "scale": 1, ... } ] }
```

Make a time jump by declaring a second set with the same objects and a different sky and light (day to night, rain), never a title card.

### Object types and their options

| type | options |
| --- | --- |
| box, cylinder, sphere, cone | w h d / r r2 h / color, texture (ground type) |
| wall | w h d color texture |
| rock, cliff, mountain | r / w h d n color color2 / r h color |
| tree, acacia, bush | scale color color2 |
| house, tower | w h d color color2 lit / h r color color2 |
| rail_track, road, fence | length / w length / length color |
| water | w d color y |
| crate, barrel, table, cart | s color / color / w d color / w d color |
| lantern, torch, campfire | color intensity range (they are real lights) |
| sign | text (use \n for lines) w h bg fg pole y0 |
| screen | text w h y bg fg (glowing in-world display: countdowns, tallies, warnings) |
| newspaper | text w h y |
| pipe, flag | r h color / h color |
| window_light | w h y (glowing window) |
| ship_hull | length r color color2 y |
| cow | color spots mark: eyes or cross |

Text belongs on props (sign, screen, newspaper), never as an overlay.

## Shot spec

```json
{ "n": 1, "words": "exact narration for this shot",
  "set": "<set id>", "light": "optional override",
  "camera": { "move": "...", "focus": "<character id> | <named object> | [x,y,z]", "angle": 0, "dist": 4, "height": 0.5, "fov": 62, "shake": false },
  "characters": [ { "id": "hero", "x": 0, "z": 0, "pose": "...", "expression": "...", "facing": "left|right", "walk_to": [x,z], "speaking": true } ],
  "props": [ ...extra objects only for this shot... ],
  "effects": [ "dust", { "type": "explosion", "at": [x,y,z], "delay": 0.2 } ],
  "sfx": [ "pop", { "name": "boom", "at": 0.3, "gain": 1 } ],
  "overlay": "speed_lines | crack_lines", "flash": false, "cut": false }
```

- camera.move: push_in, orbit, pull_back_reveal, fly_through (low glide past focus; set height), low_wide_angle, insert_closeup (shallow focus, dist 1.2-2), top_down_map (height 15-30), cross_section_cutaway (clips the ground in front of focus), screen_ui (frames a screen), whip (fast swing for impacts). Every move eases and never stops. Consecutive shots in the same set glide into each other; set `cut: true` for a hard cut on an impact.
- angle is degrees around the focus (0 = camera at +z looking toward -z). Characters always turn to camera.
- pose: stand, walk, run, point, shrug, cheer, cower, hold, hands_on_hips, think, sit, wave.
- expression: neutral, smug, shocked, furious (red face + steam), scared (sweat drop), laughing, proud, sad, sleepy, determined.
- effects: dust (floating motes), dust_puff, sparks, fire, smoke, rain, snow, glitter, explosion (fireball + flash light + camera shake + boom).
- sfx: whoosh, pop, ding, boom, thud, sparkle, tick, roar, sting, splash. A soft whoosh plays on every shot change automatically.
- Shot timing comes from the words: each shot starts on its first word. 3-7 words per shot gives the 1-2 s rhythm.

## Layout tips

Keep the main action within about 6 m of the origin. Put characters at z 0-2 and the key props at z -1 to -3 so a camera at angle 0 sees both. Give every object the camera must find a `name`. Wide shots: dist 6-9. Faces: dist 2-3. Inserts: dist 1.2-1.8.
