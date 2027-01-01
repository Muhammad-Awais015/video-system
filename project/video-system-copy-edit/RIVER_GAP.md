# RIVER GAP — our video vs the original river video

Honest comparison, studied 2026-12-08. No defending the old video: the
user is right, ours looks flat and empty next to the original.

- Original: `~/workspace/user/media_library/video/76/7652af81104b493a6f5d008a725369aa0213f9123c44843b28cda129f9b05f80.mp4`
  95 s, 368x368, realistic high-quality 3D (reads like a high-poly
  render with real textures — saturated colour, soft warm sun, detailed
  props). Studied frame by frame (32 frames, every 3 s).
- Ours: `~/workspace/your_files/river-water-final.mp4`
  105.5 s, 720x720, 7 scenes, Blender primitives only, Piper Alan voice.
  Frames checked at t=7, t=50, t=90.

## What makes the original look good

1. **Camera: high, wide, looking down.** The camera sits high and looks
   down at ~40-50 degrees, so the whole diorama — river, fields, house,
   garden — is visible in one shot. Slow smooth moves (drift / pull-back),
   never a flat side-on view. Ours is a low side view: the horizon cuts
   the frame in half and the top half is empty grey-blue sky.
2. **Environment: a lived-in farm, not an empty plane.** A house with a
   grey tiled roof, a stone wall, wooden picket fences, a garden with
   neat rows of plants, clay pots, trees, big rocks, dirt paths. Every
   shot has background. Ours has literally nothing: a tan plane, a grey
   sky, and the machine.
3. **Water: saturated bright blue with white foam.** The river is a
   vivid blue with white ripple streaks, splashes and foam where water
   moves, and rocks poking out of the stream. Ours is a flat pale-blue
   box (low saturation, roughness too high, no foam except a few thin
   pale boxes that read as paper strips).
4. **Fields: brown dirt + individual plants.** The fields are brown
   textured dirt with HUNDREDS of individual spiky rice tufts
   (yellow-green, in neat rows, each tuft its own little plant). Ours is
   one flat green slab with a noise texture — it reads as a green carpet,
   not a crop field.
5. **Trough: real wood, sitting IN a slope.** The trough is long wood
   planks with visible grain, sitting in a grassy, rocky slope with grass
   and stones around it. Ours reads as a flat wooden plank/beam: the
   slope itself is a rotated box whose edge is visible, so the whole
   thing looks like a plank floating in the air.
6. **Buckets: wooden, with metal bands, on a rope, with splashes.**
   The buckets are clearly barrels: wood staves + dark metal bands, and
   water splashes blue where they dip. Ours are plain wood cylinders
   (no bands, no staves) on a hair-thin rope, no splash.
7. **Pulley: a wooden A-frame with a log roller on top.** Thick wooden
   posts, a real roller, rope over it. Ours is a thin torus + thin sticks
   that reads as a wire hoop.
8. **Bamboo tubes: light green, angled, ON the rope loop.** The tubes
   are pale green, visibly tied to a rope loop that runs up the trough.
   Ours are pale cylinders floating in mid-air — the rope is too thin to
   see and the tubes are not attached to anything.
9. **Waterwheel: big, warm, thick wood + a channel that carries water.**
   Thick rim, thick spokes, paddles, hub, bamboo tubes on the rim, and
   a curved wooden aqueduct channel beside it with blue water visibly
   flowing in it all the way to the fields. Ours: a thin torus with thin
   sticks, tiny paddles, tubes floating off the rim, and a thin blue
   streak "channel" lying flat on the green slab.
10. **Lighting and colour: warm sun, saturated, soft shadows.** Warm
    sunlight, blue sky with clouds, soft contact shadows under objects.
    Ours: weak pale sun, flat grey-blue sky, washed-out colours, and a
    hard dark shadow slab under the field edge (a real artifact — the
    field box casts a big grey rectangle on the ground).
11. **A human, not a balloon.** The original opens with a realistic
    human hand digging the channel, and later a proper farmer figure.
    Ours is an orange stretched sphere with a yellow ball helmet — it
    reads as a balloon animal, and it is the only "person" in the video.
12. **On-screen text: big highlighted keywords.** ("Riverbank",
    "Clever", "Problem?", "Wood", "River", "Automatic") — large, centred,
    one or two words. This one we DO match: our centre keyword captions
    are the same idea. Not a gap.

## Scene-by-scene gaps (ours vs original at the same moment)

### Scene 1 — river + low field (ours t=7 vs original t=0-10)
- Original: wide high shot — river left with foam and rocks, a hand
  digging a channel in brown dirt, green crop rows, house + fence +
  garden in the background, warm sun.
- Ours: flat pale-blue river box, flat tan dirt, the slope reads as a
  brown wooden beam, a flat green slab for the field, a dark grey
  shadow rectangle under the slab, empty grey sky above, no house, no
  fence, no trees, no plants, no rocks in the water, no hand.
- Worst single gap: **the world is empty** — there is nothing behind
  or around the river.

### Scenes 3-5 — trough / buckets / pulley (ours t=50 vs original t=30-60)
- Original: trough of real wood planks in a grassy rocky slope, wooden
  barrel-buckets with metal bands sliding in it, a wooden A-frame
  pulley with a log roller, blue water splashing at the bottom, rock
  cliff with texture on the right.
- Ours: the trough is a thin plank on stilts, the bucket is a plain
  cylinder, the rope is nearly invisible, the pulley is a wire hoop,
  the slope is a bare brown plank with no grass or rocks, and the whole
  middle of the frame is empty sky.
- Worst single gap: **the slope reads as a plank, not a hillside** —
  no grass, no stones, no texture variation on it.

### Scene 7 — waterwheel (ours t=90 vs original t=70-95)
- Original: huge warm wooden wheel in a blue river, thick rim and
  spokes, bamboo tubes on the rim, a curved wooden aqueduct carrying
  blue water away to the fields, rice rows, rocks, fence, trees and a
  house behind — the final shot is a wide high view of the whole system
  working.
- Ours: thin torus wheel with stick spokes, tubes floating off the rim,
  a thin blue streak for a channel, a flat green slab field, a dark
  shadow slab, empty grey sky. The wheel is small in frame and the
  "channel" does not look like it carries anything anywhere.
- Worst single gap: **the wheel looks like a wire toy, and the channel
  is a blue stripe on a green carpet.**

## Top 10 gaps (priority order for the rebuild)

1. No environment at all — no house, fence, trees, garden, rocks, paths.
2. Camera too low and side-on; original is high, wide, looking down.
3. Fields are flat green slabs, not brown dirt with rows of individual
   rice plants.
4. The slope reads as a wooden plank/beam, not a grassy hillside.
5. Water is a flat pale-blue box — no foam, no ripples, no rocks, low
   saturation.
6. Waterwheel is a thin wire toy; original is thick warm wood with
   paddles and a real aqueduct channel.
7. Buckets are plain cylinders — no metal bands, no staves, no splash.
8. Pulley is a thin hoop; original is a wooden A-frame with a log roller.
9. Figure is an orange balloon with a yellow ball; original has a real
   hand / farmer.
10. Lighting is flat and washed out; original has warm sun, blue sky,
    clouds, soft shadows. Plus the dark shadow-slab artifact under our
    field boxes.

## What Blender primitives CAN do about this (honest assessment)

- Achievable: a real landscape (winding river, dirt banks, rocks,
  grass, trees, house, fences, garden rows), hundreds of small rice
  plants, thick wooden wheel/pulley/trough, metal-banded buckets, a
  high wide camera, warm sun + blue sky + clouds, saturated water with
  foam streaks. All of that is primitives + procedural materials, and
  it is what river-v3 (river_diorama.py) builds.
- NOT achievable 1:1: the original's photorealistic textures (wood
  grain, rock faces, skin, roof tiles), its realistic human hand and
  farmer, its water (real refraction, foam particles, splashes), and
  its fine detail (individual leaves, rope fibres, water droplets).
  Blender primitives + procedural noise can get to a good stylised
  diorama — clearly better than our v1 — but it will still read as a
  clean 3D model scene, not a photoreal render. The gap that remains
  after v3 is texture realism and human figures, not layout or props.
- What it would take to get closer: (a) more props and clutter
  (pots, tools, paths, more trees/rocks, garden rows); (b) a better
  water shader (layered noise + white foam patches + a second
  semi-transparent surface); (c) more plants (hundreds more tufts,
  grass blades on the slope); (d) displaced terrain instead of flat
  planes/boxes so nothing reads as a plank; (e) a better figure
  (blockout body: torso, limbs, head, hat — still stylised, never a
  real hand); (f) Cycles instead of Eevee for soft shadows and richer
  light — much slower, so only for stills, not the full video.

## v3 rebuild (this session)

- New shared environment: `blender/river_diorama.py` — winding river
  with rocks + foam, dirt banks, crop rows of individual rice tufts,
  house + fence + trees + garden, rocks, grass, sky + sun + clouds.
  Reuses `blender/materials.py` procedural textures and
  `blender/diorama.py` helpers; keeps `river_common.py` layout
  (river x -9..-3.5, slope to high field x +4..+7.5) so the 7 scene
  scripts can adopt it without re-blocking the world.
- Stills (720x720, Cycles CPU — see note below):
  `output/river-v3-still-scene1.png`,
  `output/river-v3-still-scene7.png` (also in `~/workspace/your_files/`).
- Render script: `blender/render_river_v3_stills.py`.
- NOTE on the machine: Blender 4.0.2 was NOT installed here despite
  the task note (no /usr/bin/blender; only the .deb files in the apt
  cache). apt's index was empty and a system apt-get update held the
  lock for 15+ minutes, and download.blender.org is proxy-blocked
  (403). Blender 4.0.2 was fetched from the NLUUG mirror and streamed
  to /home/hatch/blender-4.0.2-linux-x64/ (kept — /tmp is a 512 MB
  tmpfs and cannot hold it). Eevee then crashed headless: libEGL.so.1
  is missing on this machine and cannot be installed while apt has no
  index. The stills were therefore rendered with **Cycles CPU**
  (48 samples + denoising, ~90 s per still) instead of Eevee — same
  materials, softer shadows, richer light. On the user's Windows PC
  (Blender 4.5, real GPU) Eevee will work; `render_still()` is the
  only place to switch back.

### v3 round 1 → round 2 (worst 3 flaws fixed once, then re-rendered)

1. Slope was a flat green carpet → patchy grass/dirt material
   (dirt + grass mixed by large-scale noise), 150 grass tufts and
   24 dirt clods on the slope, stronger terrain undulation.
2. Foam was white paper rectangles + pale river → irregular flattened
   foam blobs, deeper blue water ramp.
3. Floating-island edge (sky showing under the terrain slab) →
   terrain now has a skirt dropping to z=-1.2, so it reads as a solid
   diorama block; cameras pulled in tighter to fill the frame.

### What improved vs our old (v1) video — verified by looking

- The world is no longer empty: house, fences, trees, garden rows,
  rocks, boulders, clouds, crop rows are all in frame.
- Camera is high and wide, looking down — the diorama fills the frame
  instead of a low side view with half empty sky.
- Fields are brown dirt with rows of individual rice tufts, not a
  green slab; the dark shadow-slab artifact is gone.
- The slope is a hillside with grass, dirt patches and clods, not a
  wooden plank.
- The waterwheel is a thick wooden wheel (fat rim, 8 spokes, big
  paddles, bamboo tubes on the rim) on A-frame supports, not a wire toy.
- The aqueduct is a real wooden channel on posts with blue water
  inside, running from the wheel to the high field.
- The dug channel in Scene 1 is now visible: blue water running from
  the river into the low field, figure standing beside it.

### What still does not match the original (honest)

- Foam blobs are still too big, too white and too oval — they read as
  white pills/lozenges on the water, not foam or ripples.
- The slope is better but still smoother and flatter than a real
  hillside; the grass tufts are sparse in the middle of it.
- Trees are lollipops: perfect green spheres on sticks. The most
  "toy-like" element left.
- The figure is still an orange balloon with a yellow ball for a head.
- The water is bluer but still paler than the original's vivid blue,
  and it has no real flow, refraction or splashes.
- The aqueduct still reads a bit like a bridge on tall thin stilts,
  and the water inside it is barely visible.
- Clouds are not visible in either still (out of frame / too high).
- The top-left of both frames is still empty sky.

### What it would take to get closer

- Water: a proper shader — layered noise + white foam patches that
  follow the flow, a second semi-transparent surface, and small
  splash particles at the wheel and channel mouth. The single Principled
  surface with a colour ramp is the ceiling of what we have now.
- Trees: canopies built from 3-5 overlapping blobs of different sizes
  + darker undersides, instead of one perfect sphere.
- Figure: a blockout body (torso, arms, legs, head, straw hat) — still
  stylised, never a real hand like the original's opening shot.
- More clutter: pots, tools, a dirt path, more rocks/trees, denser
  grass on the slope, garden rows with different plants.
- Displaced terrain with finer detail (more grid resolution + a second
  noise octave) so the hillside is lumpy, not smooth.
- The 7 scene scripts still use the old river_common world — adopting
  river_diorama.py into them is the next step, not done here (task
  was stills only, no full re-render).
