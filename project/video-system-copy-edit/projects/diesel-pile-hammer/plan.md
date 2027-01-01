# Plan — Diesel Pile Hammer — 85s

**Format:** 720x720, 24 fps, Eevee, textured miniature diorama, warm sun, blue sky

**Arc:** ordinary object -> problem -> fix -> new problem -> final system in the title

**Reference rule:** check the real photo / video frame first, shape + colour + proportions. Visual guidance only — never download a 3D model.

## Scene 1 — 12s — 100x

**Shows up:** nail, steel pile, hammer, wood block, wood offcuts, dirt ground, concrete pad, stones, scaffold, dirt clods, grass tufts at the edge, small worker figure, blue sky

**Moves:** nail scales up 100x into a giant pile; pile stays still
**Camera:** close-up, then fast pull-back

**Reference to check:** hammering a nail into wood close up | setting: carpenter hammering nail wood workshop (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: thin polished-steel cylinder (radius 0.05), head disc, sticking out of a wood block; tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth; wide dirt ground plane (20x20) with a concrete pad under the pile; steel head box + wooden handle cylinder, keyed together.
- 2_base_colour: One flat colour per object: polished steel grey, wood block warm brown; blue-grey galvanised steel; tan dirt, light-grey concrete pad; galvanised steel head, wood handle.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): wood grain (stretched Noise) on the block; smooth steel on the nail; vertical streaks (stretched Noise) + faint rust specks; dirt: two-scale Noise (large patches + fine grain) + scattered dirt clods; concrete: Voronoi cracks; wood grain on the handle; faint wear on the head.
- 4_shading: Wet, shiny or dull per object: nail shiny (roughness 0.2, metallic 1.0); wood dull (roughness 0.8); semi-matte steel (roughness 0.5, metallic 0.9); dirt dull (roughness 1.0); concrete dull (roughness 0.9); head semi-shiny (roughness 0.4); handle dull.
- 5_lighting: warm sun + cool sky fill; soft shadow under the wood block
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: hammer tap: tiny wood-chip dust puff per tap; pile growth has no flash, just scale
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 2 — 12s — Just drop it.

**Shows up:** steel pile, ram, dirt ground, concrete pad, stones, scaffold, anvil, guide rods, dust puffs, dirt clods, grass tufts at the edge, small worker figure, blue sky

**Moves:** iron block drops onto the pile, pile sinks a little, block rises slowly
**Camera:** side view, following the block up and down

**Reference to check:** steel pile foundation construction site | setting: pile driver crane construction site dropping weight (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth; heavy rusted-steel block (box) sliding between two guide rods, above the anvil; wide dirt ground plane (20x20) with a concrete pad under the pile.
- 2_base_colour: One flat colour per object: blue-grey galvanised steel; rusted steel: dark steel with orange rust patches; tan dirt, light-grey concrete pad.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): vertical streaks (stretched Noise) + faint rust specks; rust ramp (Noise -> ColorRamp steel to orange) + bump; dirt: two-scale Noise (large patches + fine grain) + scattered dirt clods; concrete: Voronoi cracks.
- 4_shading: Wet, shiny or dull per object: semi-matte steel (roughness 0.5, metallic 0.9); rough rust (roughness 0.8, metallic 0.6); dirt dull (roughness 1.0); concrete dull (roughness 0.9).
- 5_lighting: warm sun + cool fill; crane shadow across the dirt
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: impact flash + dust puff at the pile base on the drop; slow winch rise, no flash
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 3 — 12s — Blast it up.

**Shows up:** ram, anvil, steel pile, guide rods, scaffold, dust puffs, dirt ground, concrete pad, stones, small worker figure, blue sky

**Moves:** ram blasts up, then falls onto the anvil, again and again
**Camera:** close-up cutaway on ram and anvil

**Reference to check:** diesel pile hammer ram anvil | setting: diesel pile hammer construction site (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: heavy rusted-steel block (box) sliding between two guide rods, above the anvil; lighter-grey iron block under the ram, on top of the pile; tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth; two vertical galvanised-steel rods, radius 0.16, on either side of the ram.
- 2_base_colour: One flat colour per object: rusted steel: dark steel with orange rust patches; light grey iron (0.34), not near-black; blue-grey galvanised steel; blue-grey galvanised steel (dark enough to read against the sky).
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): rust ramp (Noise -> ColorRamp steel to orange) + bump; fine Noise wear, darker at the strike face; vertical streaks (stretched Noise) + faint rust specks; vertical streaks (stretched Noise).
- 4_shading: Wet, shiny or dull per object: rough rust (roughness 0.8, metallic 0.6); matte iron (roughness 0.7, metallic 0.8); semi-matte steel (roughness 0.5, metallic 0.9); semi-matte (roughness 0.5, metallic 0.9).
- 5_lighting: warm sun + cool fill; impact flash (orange point light, 2 frames)
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: impact flash + dust puff on every blow; pile sinks a little per hit
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 4 — 12s — Guide rods.

**Shows up:** ram, anvil, guide rods, steel pile, scaffold, dust puffs, dirt ground, concrete pad, stones, small worker figure, blue sky

**Moves:** ram slides straight up and down the guide rods
**Camera:** close-up on guide rods and straight fall

**Reference to check:** diesel pile hammer ram anvil | setting: pile driver guide frame construction (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: heavy rusted-steel block (box) sliding between two guide rods, above the anvil; lighter-grey iron block under the ram, on top of the pile; two vertical galvanised-steel rods, radius 0.16, on either side of the ram; tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth.
- 2_base_colour: One flat colour per object: rusted steel: dark steel with orange rust patches; light grey iron (0.34), not near-black; blue-grey galvanised steel (dark enough to read against the sky); blue-grey galvanised steel.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): rust ramp (Noise -> ColorRamp steel to orange) + bump; fine Noise wear, darker at the strike face; vertical streaks (stretched Noise); vertical streaks (stretched Noise) + faint rust specks.
- 4_shading: Wet, shiny or dull per object: rough rust (roughness 0.8, metallic 0.6); matte iron (roughness 0.7, metallic 0.8); semi-matte (roughness 0.5, metallic 0.9); semi-matte steel (roughness 0.5, metallic 0.9).
- 5_lighting: warm sun + cool fill; rods catch a bright edge highlight
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: small dust puff per blow; figure steps sideways
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 5 — 12s — A car engine.

**Shows up:** ram, anvil, car engine, spark plug, guide rods, scaffold, dust puffs, steel pile, fuel spray, spark flash, car engine cylinder, dirt ground, concrete pad, small worker figure, blue sky

**Moves:** fuel sprays in, spark flashes, ram is pushed up
**Camera:** cutaway inside the cylinder

**Reference to check:** car engine piston cylinder cutaway diagram | setting: car engine cylinder cutaway animation (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: heavy rusted-steel block (box) sliding between two guide rods, above the anvil; lighter-grey iron block under the ram, on top of the pile; dark-iron cylinder cutaway, brass piston inside, spark plug on top; small white ceramic cylinder with a steel tip, lifted out of the bore.
- 2_base_colour: One flat colour per object: rusted steel: dark steel with orange rust patches; light grey iron (0.34), not near-black; dark iron bore, brass piston, white ceramic plug; white ceramic, steel tip.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): rust ramp (Noise -> ColorRamp steel to orange) + bump; fine Noise wear, darker at the strike face; machined rings (fine Noise) on the piston; soot darkening in the bore; smooth ceramic, no texture.
- 4_shading: Wet, shiny or dull per object: rough rust (roughness 0.8, metallic 0.6); matte iron (roughness 0.7, metallic 0.8); piston shiny brass (roughness 0.3, metallic 1.0); bore dull dark iron; ceramic glossy (roughness 0.3); tip shiny steel.
- 5_lighting: dark cutaway: warm interior point light inside the bore + cool rim light; spark flash (white point light)
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: fuel spray cone + spark flash + piston push; hard cut to the hammer set
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 6 — 12s — No spark.

**Shows up:** ram, anvil, steel pile, diesel, spark plug, guide rods, scaffold, dust puffs, dirt ground, concrete pad, stones, car engine cylinder, small worker figure, blue sky

**Moves:** ram falls slowly, compresses air, flash of ignition, ram rises
**Camera:** slow-motion cutaway, ram falling, air glowing

**Reference to check:** diesel engine fuel injector compression ignition | setting: diesel engine combustion chamber ignition (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: heavy rusted-steel block (box) sliding between two guide rods, above the anvil; lighter-grey iron block under the ram, on top of the pile; tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth; injector nozzle at the top of the cylinder, diesel spray cone, glowing compressed air below; small white ceramic cylinder with a steel tip, lifted out of the bore.
- 2_base_colour: One flat colour per object: rusted steel: dark steel with orange rust patches; light grey iron (0.34), not near-black; blue-grey galvanised steel; steel nozzle, orange glow for the hot air; white ceramic, steel tip.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): rust ramp (Noise -> ColorRamp steel to orange) + bump; fine Noise wear, darker at the strike face; vertical streaks (stretched Noise) + faint rust specks; spray as a translucent cone; glow as an emissive sphere; smooth ceramic, no texture.
- 4_shading: Wet, shiny or dull per object: rough rust (roughness 0.8, metallic 0.6); matte iron (roughness 0.7, metallic 0.8); semi-matte steel (roughness 0.5, metallic 0.9); nozzle shiny steel; glow emissive (strength 3); ceramic glossy (roughness 0.3); tip shiny steel.
- 5_lighting: warm sun + cool fill; growing orange glow light under the falling ram, ignition flash
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: air glow grows as the ram falls; ignition flash; ram blasts up
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 7 — 13s — THE DIESEL PILE HAMMER

**Shows up:** ram, anvil, steel pile, guide rods, diesel, scaffold, dust puffs, dirt ground, concrete pad, stones, small worker figure, blue sky

**Moves:** full cycle loop: drop, compress, inject, ignite, rise
**Camera:** slow-motion cutaway, then wide hero shot

**Reference to check:** diesel engine fuel injector compression ignition | setting: pile driver working construction site wide shot (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: heavy rusted-steel block (box) sliding between two guide rods, above the anvil; lighter-grey iron block under the ram, on top of the pile; tall galvanised-steel cylinder, radius 0.6, height 6, standing in firm earth; two vertical galvanised-steel rods, radius 0.16, on either side of the ram; injector nozzle at the top of the cylinder, diesel spray cone, glowing compressed air below.
- 2_base_colour: One flat colour per object: rusted steel: dark steel with orange rust patches; light grey iron (0.34), not near-black; blue-grey galvanised steel; blue-grey galvanised steel (dark enough to read against the sky); steel nozzle, orange glow for the hot air.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): rust ramp (Noise -> ColorRamp steel to orange) + bump; fine Noise wear, darker at the strike face; vertical streaks (stretched Noise) + faint rust specks; vertical streaks (stretched Noise); spray as a translucent cone; glow as an emissive sphere.
- 4_shading: Wet, shiny or dull per object: rough rust (roughness 0.8, metallic 0.6); matte iron (roughness 0.7, metallic 0.8); semi-matte steel (roughness 0.5, metallic 0.9); semi-matte (roughness 0.5, metallic 0.9); nozzle shiny steel; glow emissive (strength 3).
- 5_lighting: warm sun + cool fill, wide hero shot; title light — slightly brighter sun on the pile
- 6_fog_atmosphere: Light dust haze over the dirt so the sun is visible; world sky blue, strength 0.6. In the dark cutaway (scene 5) the haze is inside the bore, not the sky.
- 7_effects: flash + dust on each cycle; final wide shot, title on screen
- 8_post_processing: Blender compositor: Glare on the impact/spark flash, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.
