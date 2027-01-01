# Plan — How Farmers Lifted River Water to Their Fields — 85s

**Format:** 720x720, 24 fps, Eevee, textured miniature diorama, warm sun, blue sky

**Arc:** ordinary object -> problem -> fix -> new problem -> final system in the title

**Reference rule:** check the real photo / video frame first, shape + colour + proportions. Visual guidance only — never download a 3D model.

## Scene 1 — 12s — Let it flow.

**Shows up:** river, riverbank, gap in bank, water channel, low fields, high field, small figure, dirt ground, blue sky

**Moves:** figure digs the gap, water flows down the channel and spreads across the low fields
**Camera:** wide side view, river on the left, low fields on the right

**Reference to check:** riverbank irrigation ditch water flowing to fields | setting: riverbank farmland irrigation channel real photo (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'river', built from the script's visual; simple Blender primitive shape for 'riverbank', built from the script's visual; simple Blender primitive shape for 'gap in bank', built from the script's visual; simple Blender primitive shape for 'water channel', built from the script's visual; simple Blender primitive shape for 'low fields', built from the script's visual; simple Blender primitive shape for 'high field', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool sky fill; bright sun glints on the water
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: water stream flows down the channel and spreads over the low fields; small splash where the gap is dug
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 2 — 12s — By hand.

**Shows up:** river, slope, high field, wooden bucket, small figure, dirt ground, blue sky

**Moves:** figure climbs the slope with a bucket, pours it out, walks back down empty-handed, repeats
**Camera:** side view following the figure up and down the slope

**Reference to check:** farmer carrying water bucket uphill field | setting: farmer carrying water bucket up slope farmland (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'river', built from the script's visual; simple Blender primitive shape for 'slope', built from the script's visual; simple Blender primitive shape for 'high field', built from the script's visual; simple Blender primitive shape for 'wooden bucket', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill; long shadow of the figure on the slope
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: figure climbs the slope with the bucket, pours it out, walks back down; small dust puff on each footstep
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 3 — 12s — A wooden trough.

**Shows up:** river, wooden trough, rope, wooden bucket, high field, small figure, dirt ground, blue sky

**Moves:** bucket slides up along the trough on the rope, tips its water into the field, slides back down empty
**Camera:** side view along the trough, river low left, field high right

**Reference to check:** wooden water trough irrigation channel | setting: wooden trough channel river to field (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'river', built from the script's visual; simple Blender primitive shape for 'wooden trough', built from the script's visual; simple Blender primitive shape for 'rope', built from the script's visual; simple Blender primitive shape for 'wooden bucket', built from the script's visual; simple Blender primitive shape for 'high field', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill; sun glints on the wet trough wood
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: bucket slides up the trough on the rope, tips its water into the field, slides back down empty
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 4 — 12s — Too heavy.

**Shows up:** wooden trough, rope, wooden buckets, high field, small figure, dirt ground, blue sky

**Moves:** several full buckets move slowly up the trough as the figure strains on the rope
**Camera:** close-up on the straining figure and the heavy buckets, then wide

**Reference to check:** wooden buckets rope hauling water uphill | setting: several wooden buckets on rope trough (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'wooden trough', built from the script's visual; simple Blender primitive shape for 'rope', built from the script's visual; simple Blender primitive shape for 'wooden buckets', built from the script's visual; simple Blender primitive shape for 'high field', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill; buckets catch a bright edge highlight
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: full buckets creep slowly uphill; rope sags under the weight; figure strains
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 5 — 12s — Wheels from wells.

**Shows up:** large pulley wheel, small pulley wheel, rope, wooden buckets, wooden trough, embankment, small figure, dirt ground, blue sky

**Moves:** wheels turn, rope runs over them, buckets rise — then one bucket wedges and sticks in the trough
**Camera:** wide view of both wheels and the rope loop, then close-up on the jammed bucket

**Reference to check:** wooden pulley wheel well lifting water | setting: wooden pulley wheels embankment river (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'large pulley wheel', built from the script's visual; simple Blender primitive shape for 'small pulley wheel', built from the script's visual; simple Blender primitive shape for 'rope', built from the script's visual; simple Blender primitive shape for 'wooden buckets', built from the script's visual; simple Blender primitive shape for 'wooden trough', built from the script's visual; simple Blender primitive shape for 'embankment', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill; wheels catch bright edge highlights
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: wheels turn, rope runs over them; one bulky bucket wedges and jams with a small dust puff
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 6 — 12s — The chain pump.

**Shows up:** pulley wheel, rope loop, bamboo tubes, wooden trough, high field, small figure, dirt ground, blue sky

**Moves:** wheel turns, rope loop carries bamboo tubes uphill, each tube tips and pours water into the field at the top
**Camera:** side view of the rope loop, tubes climbing and tipping at the top

**Reference to check:** ancient chain pump bamboo tubes irrigation | setting: traditional chain pump bamboo tubes (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'pulley wheel', built from the script's visual; simple Blender primitive shape for 'rope loop', built from the script's visual; simple Blender primitive shape for 'bamboo tubes', built from the script's visual; simple Blender primitive shape for 'wooden trough', built from the script's visual; simple Blender primitive shape for 'high field', built from the script's visual; simple Blender primitive shape for 'small figure', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill; water glints as the tubes tip at the top
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: rope loop carries bamboo tubes uphill; each tube tips and pours water into the field
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.

## Scene 7 — 13s — THE WATERWHEEL CHAIN PUMP

**Shows up:** river, huge waterwheel, bamboo tubes, water channel, fields, small figure watching, dirt ground, blue sky

**Moves:** waterwheel turns continuously in the stream, bamboo tubes scoop and lift water into the channel, water flows to the fields
**Camera:** wide hero shot of the waterwheel in the stream, then slow pull-back to the fields

**Reference to check:** waterwheel chain pump irrigation river | setting: wooden waterwheel in stream irrigation (status: unchecked)

- 1_model: Real shapes, 0 downloaded models: simple Blender primitive shape for 'river', built from the script's visual; simple Blender primitive shape for 'huge waterwheel', built from the script's visual; simple Blender primitive shape for 'bamboo tubes', built from the script's visual; simple Blender primitive shape for 'water channel', built from the script's visual; simple Blender primitive shape for 'fields', built from the script's visual; simple Blender primitive shape for 'small figure watching', built from the script's visual.
- 2_base_colour: One flat colour per object: one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first; one flat colour per part — check the real reference first.
- 3_texture: Procedural Noise / Voronoi in Blender (materials.py): procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference; procedural Noise / Voronoi to match the real reference.
- 4_shading: Wet, shiny or dull per object: roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface); roughness / metalness set from the real reference (shiny metal vs dull surface).
- 5_lighting: warm sun + cool fill, wide hero shot; title light — slightly brighter sun on the waterwheel
- 6_fog_atmosphere: Light dust haze over the fields so the sun is visible; world sky blue, strength 0.6.
- 7_effects: waterwheel turns continuously; bamboo tubes scoop and lift water; water pours into the channel; final wide shot, title on screen
- 8_post_processing: Blender compositor: Glare on sunlit water, ColorBalance for contrast; film grain via ffmpeg noise at combine time if the compositor pass is skipped.
