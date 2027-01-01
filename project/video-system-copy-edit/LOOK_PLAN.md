# LOOK PLAN — Diesel scene 3, Blender-only rebuild
Date: 2026-12-08. Reason: the moving-ram test clip looked the same as the
static video — flat grey objects, no texture, no design, no surroundings,
camera so close the ram left the frame. The fix is NOT video generation.
It is Blender: procedural materials, a construction-site diorama around
the machine, better light, and a camera far enough to see the whole blow.

## What was wrong with the old frame (looked at directly)
- Ram / anvil / pile: one flat `diffuse_color` grey each. No rust, no
  scratches, no variation. In Eevee with 4 samples they read as plain
  grey boxes — like a screenshot, not a machine.
- Ground: one flat brown 10x10 cube. No dirt, no stones, no concrete.
- Surroundings: none. Empty beige table, one white egg-shaped figure
  floating at the edge. No site, no scale, no story.
- Light: one sun + one fill, no colour contrast (warm sun vs cool fill).
- Camera: CLOSEUP (3, -4, 2.5). Ram top Z 6.0 leaves the top of frame;
  you never see a complete rise-and-fall.

## Scene 1 (nail in wood) — plan, not built yet
- Nail: small polished steel, roughness 0.25, metallic 1.0.
- Wood: warm brown planks, stretched Noise grain (scale 2, 12, 2),
  roughness 0.8, bump 0.3. Visible grain lines, plank gaps.
- Steel pile (100x): same galvanised steel as scene 3, so the growth
  reads as the same object getting bigger.
- Surroundings: workbench / dirt, a few wood offcuts, hammer.
- Camera: close-up on the nail, then fast pull-back (keyframed camera
  location) as the pile scales up.

## Scene 3 (ram / anvil) — the proof scene, built now
### Textures (all procedural nodes in `blender/materials.py`, no images)
| Object | Material | Colour / roughness / metal | Texture |
|---|---|---|---|
| Ram | Rusted steel | dark steel grey + orange rust patches, rough 0.45, metal 0.9 | Noise (scale 8) -> ColorRamp (steel -> rust) into Base Color; same Noise -> Bump 0.4 |
| Anvil | Cast iron | near-black grey, rough 0.65, metal 0.7 | Noise scale 5, Bump 0.3 |
| Steel pile | Galvanised steel | blue-grey, rough 0.5, metal 0.85 | Noise stretched vertical (1, 1, 6) -> subtle streaks + Bump 0.2 |
| Guide rods | Polished steel | light grey, rough 0.25, metal 1.0 | almost smooth, tiny Noise bump 0.1 |
| Ground | Dirt | warm brown, rough 1.0, metal 0 | Noise scale 6 + Voronoi (stones) -> Bump 0.6, colour variation brown -> dark brown |
| Concrete pad | Concrete | mid grey, rough 0.9 | Voronoi scale 12 (cracks) + Noise, Bump 0.4 |
| Wood planks | Pine | warm brown, rough 0.8 | Noise stretched (2, 12, 2) grain + Bump 0.3 |
| Stones | Rock | grey, rough 1.0 | Voronoi scale 8, Bump 0.5, random size/rotation |
| Scaffold / crane | Safety yellow | yellow, rough 0.5, metal 0.6 | light Noise, Bump 0.15 |
| Barrels | Painted metal | blue / red, rough 0.5, metal 0.4 | light Noise |
| Figure | Hi-vis worker | orange body, yellow helmet, rough 0.7 | flat colours on purpose — a person, not a machine |

### Surroundings in frame (all Blender objects, seeded random)
- Dirt ground 20x20, concrete pad 6x6 under the pile.
- Scaffold / crane frame BEHIND the pile (y = +2.5): two yellow posts
  at x = +/-3.5, height 8, top crossbeam + a diagonal brace.
- Wood plank stack on the left (-3.5, -1), 4 planks.
- 10 stones scattered on the dirt (seed 7, so it is the same every run).
- 2 barrels on the right (3.5, 1.5) and (4.2, 0.5).
- Small worker figure at (2.4, 2.0), orange, watching the pile.

### Lighting
- Sun: warm (1.0, 0.85, 0.65), energy 4, from (5, -6, 10), shadows on.
- Fill: cool blue area light (0.7, 0.8, 1.0), energy 150, from (-5, -3, 5).
- World: sky-blue background (Sky Texture, or flat 0.6, 0.75, 0.9),
  so the top of frame is sky, not flat dark grey.

### Camera
- Pulled back: (8.5, -11.5, 7.5), tracked to an empty at (0, 0, 3.0)
  (Track To constraint, not hand-tuned Euler angles). Ram top Z 6.0
  must stay inside the frame at frame 19. Camera does NOT move in
  this proof — the ram movement must be the thing you see.

### Animation (same as before, now visible)
- Ram: Z 2.6 (rest, frame 1) -> 6.0 (top, frame 19) -> 2.6 (hit,
  frame 25), one blow per second, LINEAR fall. 144 frames = 6 s.
- Pile: sinks 0.12 in Z on every hit.
- Guide rods, anvil, scaffold: static.

## What a good frame should look like vs the old flat frame
- OLD: big flat grey box, beige void, white egg figure, dark grey top.
- GOOD: you can tell the ram is rusty steel without anyone telling you;
  the ground has dirt and stones; yellow scaffold and blue/red barrels
  give colour behind the machine; the whole ram + pile + rods fit in
  frame; the worker gives scale. Frame 1 vs frame 19 must differ in
  the ram's height, and frame 19 must still show the ram's top edge.

## Loop used (BlenderGPT / 3D-Agent / MCP + Sardi Pax)
Blockout -> materials -> render 3 test frames -> LOOK at them ->
fix only the worst problem once -> re-render the 6 s clip.
No full 7-scene render until scene 3 looks right.
