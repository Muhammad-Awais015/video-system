# GitHub template / skill learnings (studied 2026-12-08)

## make-blender-education-video-skill (sunxiayi, MIT)
https://github.com/sunxiayi/make-blender-education-video-skill
- Brief first: duration, audience, learning outcome, visual reference,
  research choice. Do not start production until confirmed.
- Claim ledger for factual/geometric/temporal/visual accuracy.
- Search GitHub for reusable properly licensed Blender resources.
- Exactly one approval frame before full render. Burned subtitles,
  frame-exact assembly, final media QA. Check licenses of bundled assets.

## video-to-blender (gokayfem)
https://skillsllm.com/skill/video-to-blender
- Reference video/image/idea -> editable procedural Geometry/Shader/
  Compositor node system. 39 tested NK node groups: curve, shapes,
  scatter, motion, materials, post. Templates: fence, bunting, scatter,
  house, growth. Checker/validator, artist controls, presets, reuse on
  other inputs, temporal checks. Requires Blender 5.2+ (note version gap).

## Blender MCP
- AI assistant connects directly to Blender: generate scenes, camera
  moves, comparison animations from prompts / .blend templates.
- Our version: inspect -> render still -> fix loop.

## BlenderLore (FreedomIntelligence, Apache-2.0)
https://github.com/FreedomIntelligence/BlenderLore
- Learn procedural workflows from tutorial videos: align frames,
  narration, on-screen text into ordered steps; reconstruct in Blender
  Python; inspect geometry/appearance/motion; review and retain method
  with source/applicability/checks; adapt and combine across tutorials.
- Outputs: tutorial.md, reproduce.py, asset.blend, render.png,
  six_views/, final_effect.mp4, pipeline_review.json.

## 3D-To-Video (kinam0252)
https://github.com/kinam0252/3D-To-Video
- Motion/object data -> Blender orbit-camera multiview render -> video.
  Batch configs, headless render, HDRI, auto-frame by bounding box.
  V2V diffusion part needs large GPU; Blender render part is reusable.

## Awesome Code2Video / code-to-video topic
https://github.com/topics/code-to-video
- Directory of code-to-video galleries and reusable motion templates.

## DIY .blend template workflow (adopted)
1. Placeholder objects named clearly: Product_Mesh, Title_Text,
   Logo_Text, Label_Material, Hero_Camera.
2. Python bpy script swaps product/text/texture/colours via arguments.
3. Render headless: blender -b template.blend -P update_and_render.py -a
Template = structure/camera/lighting/motion; replace product only.
