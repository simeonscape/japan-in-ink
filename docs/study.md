# Frame-by-frame study: 10 "clever person + real mechanism" Shorts

Studied November 2026. 10 consecutive Shorts from one successful channel in this format.

## Method

- 10 MP4 files, 720x1280, 30 FPS, stereo 44.1 kHz; 18,561 frames total.
- Every frame measured with ffmpeg `signalstats` (brightness average, 10th/90th percentile, saturation, frame-to-frame difference). A frame "in motion" has a frame difference above 0.5.
- Hard cuts detected with ffmpeg scene score > 0.25.
- 1 frame per second of every video viewed as contact sheets; openings viewed at 6 FPS; selected frames viewed at full size.
- Scripts read from the burned-in captions at 10 FPS with OCR (rapidocr), deduplicated and cleaned by hand.
- Loudness with ffmpeg `ebur128`; voice pitch with librosa `pyin` on the first 30 s.
- Sound effects are inferred from the picture (the audio was measured, not listened to).

## Measured table

| Video topic | Length (s) | Words | Words/min | Caption on screen (s) | Hard cuts | Avg brightness | Dark / bright tenth | Frames in motion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rail expansion gaps | 65 | 216 | 199 | 0.26 | 2 | 115 | 57 / 172 | 99% |
| Calming pink jail cell | 65 | 235 | 217 | 0.23 | 2 | 131 | 78 / 186 | 99% |
| Roller coaster loop shape | 63 | 237 | 226 | 0.22 | 1 | 107 | 59 / 161 | 99% |
| Insurance crash scam and dashcams | 62 | 231 | 224 | 0.25 | 7 | 104 | 45 / 176 | 96% |
| Mine salting | 61 | 224 | 220 | 0.24 | 16 | 102 | 50 / 161 | 99% |
| Multi-rocket arrow cart | 67 | 236 | 211 | 0.24 | 0 | 112 | 59 / 169 | 100% |
| Target fixation | 60 | 217 | 217 | 0.22 | 12 | 113 | 58 / 170 | 99% |
| Slow-fuse bomb | 59 | 208 | 212 | 0.27 | 6 | 83 | 51 / 124 | 98% |
| Prison tunnel into a bank | 55 | 217 | 237 | 0.21 | 1 | 119 | 61 / 185 | 99% |
| Venting a space toilet | 61 | 203 | 200 | 0.19 | 7 | 70 | 22 / 145 | 99% |

Loudness: -14.0 to -14.2 LUFS integrated, loudness range 1.6-3.2 LU, true peak about -2 dBFS on every video. Voice median pitch 193-218 Hz (same narrator in all 10), 10th-90th percentile about 130-315 Hz. Quietest audio only about 12 dB below speech: a bed is always playing.

## Beat maps (structure only, short quotes)

| Topic | 1. Cold open | 3. Skeptic line | 5. Turn | 6. Reveal device | 7. Ending |
| --- | --- | --- | --- | --- | --- |
| Rail gaps | "He sawed gaps into a railroad..." | boss: "You're wrecking my railroad!" | "Then summer comes" | rails expand in heat (shown, not named) | the smooth rival line buckles as a train rolls on |
| Pink cell | "They painted the jail cell pink." | guards joke about the colour | "Until one night, a guard forgets..." | "You see, the scientist swore..." | "...it does the exact opposite." |
| Coaster loop | "He bent the roller coaster's loop out of shape." | rival laughs, sabotages | "The next morning..." | "You see, a car can creep around a hairpin..." | the rival's cart hits the perfect circle |
| Crash scam | "He slammed the brakes on the highway..." | insurer: "fifth neck injury this year" | "Then one rainy morning..." | the box on the windshield is a camera | "...that's how the dashcam was invented." |
| Mine salting | "He loaded the shotgun with gold..." | buddy: "...shooting gold into a gold mine?" | "Next morning, the rich guy rolls up..." | "You see, it's called salting." | real vein "ten feet past where the last guy gave up" |
| Arrow cart | "He drilled 82 holes into the wood..." | commander: grating-cheese joke | "The next morning, ladders slam..." | each tube is a rocket arrow | "Not a single one misses." |
| Target fixation | "If you plant a tree beside an empty road..." | (the sheriff himself crashes) | "Eventually, the sheriff drives out..." | "Well, it's called target fixation." | "Even when it's just a stump." |
| Slow fuse | "He rolled the bomb into the enemy camp..." | captain: "Get out of my tent." | "So the second his captain falls asleep..." | "Well, it's called flying thunder." | "...it finally reaches the powder." |
| Prison tunnel | "He dug a tunnel under his prison cell..." | cellmate: "first guy to ever break back in" | "Then one morning, the guards storm..." | "You see, some prison guards figured out..." | half the cash waits for the day he gets out |
| Space toilet | "If you flush the toilet on a spaceship..." | new guy: "It's a toilet. What's it going to do?" | "The next morning, the navigator looks out..." | "Well, a spaceship toilet doesn't have pipes." | lining up the real stars to get home |

Counts: 8 of 10 open "He/They [did X]", 2 open "If you [X], [Y]". 6 of 10 say "You see" within 5 s. Every video has 1-3 quoted lines, at least one list of three or repetition, a time-jump turn, a one-sentence mechanism with a comparison, and no outro.

Recurring phrases: "You see," / "But" (sentence opener, many per script) / "So of course" / "But it gets weirder." / "Then nothing happens." / "So what's in there? Well," / "So how does this keep happening? Well," / "And that's how X was invented."

Titles (shapes): "Why ... Don't Work", "The ... Experiment", "This Shape Saved ...", "Why ... Started ...", "How ... Worked", "How One ... Stopped ...", "The Instinct That ...", "Why ... Feared ...", "The Prisoner Who ...", "Why ... Can't ...". Title Case, 5-7 words, the answer is never in the title.

## Visual findings

- Characters: flat 2D cartoon cut-outs (thick black outline, white round heads, simple faces, stick limbs, one body colour, one identifying hat), placed in 3D so they receive scene light and cast shadows. 2-5 per story.
- Worlds: full 3D, game-quality, PBR materials, dense props, one dominant palette per story.
- Light: one motivated key per shot, soft coloured shadows, bloom on lights, volumetric cones and window shafts, depth of field on close-ups.
- Grade: lifted blacks and held highlights (soft filmic), saturated mid-tones, brightness steady within a video.
- Camera: always moving; wide-angle and low; insert close-up for every key noun; cross-section cutaways, maps, in-world screens to explain; time jumps by relighting the set.
- Openings: frame 1 is mid-action with the first word spoken; no logo or title card.
- Endings: biggest visual in the last 1-2 s (explosion or mushroom cloud in 3 of 10; reveal or punchline face in the rest).
- Captions: 1-2 words, white heavy rounded sans with thin black outline and soft shadow, about 70% down, small, no highlight colours.
- Effects seen: fireballs, mushroom clouds, sparks, dust, rain, smoke, steam, speed lines, glints, glitter, anger steam, sweat drops, red crack lines, spinning newspapers, countdown and warning screens, phone UI, hand-drawn arrows with labels.
