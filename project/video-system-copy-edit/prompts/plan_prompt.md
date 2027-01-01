# Plan prompt — the fixed Plan step (after Script, before Voice)

You are planning a 85-second 3D-animation explainer video BEFORE any
voice-over, Blender building, or rendering happens. You have already
fully understood the script. Now make a COMPLETE plan.

## What the plan must contain

For the WHOLE video:
- Format: 720x720, 24 fps, Eevee, miniature diorama style, one small
  figure where it helps. Total seconds from the script.
- Visual style in one line: e.g. "textured construction-site diorama,
  warm sun, blue sky, rusted steel, dirt and concrete".
- The story arc in 2-3 lines: first problem -> ... -> final system.

For EACH of the 7 scenes:
- scene number, duration, on-screen keyword text, narration (short).
- What shows up: every object, prop, and surrounding thing in frame.
  Never "a pile" alone — say the pile, the ground it stands in, the
  planks, stones, scaffold, barrels, worker, sky behind it.
- What moves, from where to where, when in the narration, and what the
  camera does. If start frame and end frame look the same, the scene
  is wrong.
- Real-world reference: a search query (what to look up and CHECK, e.g.
  "diesel pile hammer ram anvil", "car engine piston cylinder cutaway").
  The reference is checked by a human or by chotu BEFORE building.
  It is visual guidance only. NEVER download a 3D model. Everything
  is built in Blender from real shapes.
- The Blender translation, in the 8 look steps from the alley video
  (Claude + Blender, 0 downloaded models):
  1. model — real shapes, one Blender primitive per part.
  2. base colour — one flat colour per object/material.
  3. texture — dirt, cracks, stains, rust, wood grain (procedural
     Noise / Voronoi in Blender, no image textures needed).
  4. shading — wet, shiny or dull: roughness and metalness per object.
  5. lighting — main light + a second light (sun + cool fill, or
     street lamp + blue window in a night scene).
  6. fog / atmosphere — fog, dust, or haze so the light is visible.
  7. effects — rain, dust, splashes, flash, glow (the scene's own
     equivalent: impact flash + dust puff, spark, ignition glow).
  8. post-processing — glow, contrast, film grain (Blender compositor
     Glare + ColorBalance, or ffmpeg eq/noise as a fallback).

## Rules
- Use ONLY the script given to you. Do not invent objects, steps, or
  facts that are not in the script.
- Every scene must have all 8 look steps filled in. "Same as scene 3"
  is not a plan — write it out per scene.
- Return STRICT JSON only, no markdown, no extra text:
  { "title": "...", "total_seconds": 85,
    "format": {"resolution": "720x720", "fps": 24, "engine": "Eevee",
               "style": "...", "arc": "..."},
    "scenes": [ { "scene": 1, "duration_sec": 12,
      "on_screen_text": "100x", "narration": "...",
      "shows_up": ["..."], "moves": "...", "camera": "...",
      "reference": {"query": "...", "setting_query": "...",
                    "status": "unchecked",
                    "note": "Check the real photo/video frame first: shape, colour, proportions. Visual guidance only — never download a model."},
      "look": { "1_model": "...", "2_base_colour": "...",
        "3_texture": "...", "4_shading": "...", "5_lighting": "...",
        "6_fog_atmosphere": "...", "7_effects": "...",
        "8_post_processing": "..." } } ] }
- Exactly 7 scenes, same order and durations as the script.
