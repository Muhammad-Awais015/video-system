# Blender AI Learnings — techniques to copy into our headless pipeline

Studied 2026-12-08 from the actual repos (cloned to /tmp, READMEs + skill files read).
Our context: script -> Piper/edge-tts -> Blender Python scenes (`blender/materials.py`,
`blender/template.py`, `blender/build_scene.py`) -> Eevee 720x720 24fps, Blender 4.0.2 here /
4.5 on Windows -> ffmpeg + centre captions. Textured look approved: rusted steel, dirt,
concrete, wood, construction-site surroundings, scaffold, barrels, worker figure.

## 1. ahujasid/mcp-for-blender (37.8k stars, GPL-3.0) — the inspect-render-fix loop

- **Visual verification loop:** render multi-angle / camera / wireframe / X-ray views and
  let the reviewer check its own work. Copy as: after `build_scene.py`, render 1 still per
  scene from the hero camera + a top view at low res, and eyeball (or auto-check) before the
  full animation render. Cheap catch for missing props, floating objects, wrong scale.
- **Scene-introspection helpers:** `get_scene_info`-style dumps (object list, bounds,
  materials). Copy as a `blender/diagnose.py --background` script that prints every object's
  name, location, dimensions and material — run it before rendering to catch e.g. a renamed
  pile or a figure standing off the ground.
- **Free asset sources:** Poly Haven (CC0 textures/HDRIs) and Poly Pizza (low-poly models).
  Copy the *idea*: download a few CC0 Poly Haven textures (rusted metal, concrete, dirt) once
  and reuse as image textures in `materials.py` — no API key needed. Do not fetch per render.
- **Socket server inside Blender:** the addon runs a server that executes Python sent to it.
  Copy only the pattern if ever needed (a persistent Blender process for fast iteration);
  our `--background` batch renders are simpler and already work.
- **NOT to copy:** needs Claude Desktop / Claude Code / Cursor / VS Code agent to drive it;
  premium features (Meshy, Tripo, Hunyuan3D, fal.ai video) are paid APIs; AI video
  generation is out of scope — Blender visuals only, per our rule.

## 2. ifBars/blender-agent-studio (139 stars, MIT) — specialist skills + staged workflow

- **Twelve specialist skills as separate modules:** modeling, rendering, animation,
  character, procedural, simulation, signage, asset-validation, iterative-refinement, etc.
  Copy the *structure*: split our growing `build_scene.py` into focused modules —
  `materials.py` (done), `lighting.py`, `props.py` (scaffold/barrels/crates),
  `figure.py` (worker), `camera.py` — one file per concern, each independently testable.
- **Graybox before materials:** turn the brief into parts/proportions, review a graybox
  (plain clay shapes) before spending time on materials and detail. Copy as a pipeline
  stage: render a clay pass of a new scene first; only texture it once the silhouette and
  layout read correctly.
- **Hero + 6 fixed views for checks:** render hero plus front/back/left/right/top; during
  repairs use two small views for fast feedback before the full check. Copy as: repair loop
  renders at 25% resolution, full check at final resolution.
- **Preview vs final denoising policies:** fast `preview` (low samples, no denoise) for
  iteration, higher-quality `final` for delivery; preserve the scene's authored settings.
  Copy in `render.py`: `--preview` flag with low samples for look tests.
- **Freeze the candidate + critic ledger:** before fixing, write pass/fail/unclear per
  requirement citing the view that proves it; never overwrite the only copy. Copy as:
  keep `output/scene3_v1/`, `scene3_v2/` folders and a short `CHECKS.md` note per scene.
- **NOT to copy:** requires Claude Code or Codex + Bun; tested on Blender 5.2 LTS; optional
  Rust runtime for scene understanding; Mixamo/Pixabay browser handoffs. None needed here.

## 3. TimothyVang/blender-character-skill (new, 0 stars) — worker-figure blockout

- **13-part blockout, proportions first:** head, neck, ears, 3 torso parts, per side upper/
  lower leg, foot, shoulder, upper/lower arm, hand — simple shapes only, one object per part,
  no detail until proportions are right. Copy for our small worker figure in `figure.py`:
  build from scaled UV spheres / round cubes at fixed height fractions, check the flat-black
  silhouette before adding helmet, vest, boots.
- **Silhouette rule:** a good blockout reads clearly as a flat black shape; straight-against-
  curve limbs (one straight side, one curved side). Copy as a check: render the figure
  orthographic front/side in solid black and look at it.
- **Round cube as base mesh:** a sphere built from a cube (all quads, no poles) — better
  starting point than a UV sphere. Copy: build `round_cube()` helper (subdivided cube +
  cast/to-sphere) in `figure.py`; their code targets 4.5, so verify on 4.0.2 here.
- **Three-pass shading:** (1) flat colour + roughness/metal per part, (2) painted/baked maps,
  (3) procedural nodes on top to break up flatness — "uniform colour and roughness read as
  dull; a material should hint at wear". Copy directly into `materials.py`: base colour,
  then Noise/Musgrave breakup, then rust/dirt edge variation.
- **Lighting sized to the subject:** measure the posed figure's bounding box first, place
  key/fill/rim relative to that box; three-point (key brightest, fill lifts shadows, rim
  separates from background) + dim world ambient. Copy in `template.py`/`lighting.py`.
- **NOT to copy:** full pipeline (sculpt, retopology, UVs, hair curves, Rigify 918-bone rig,
  outline-IoU likeness measurement vs reference photos) is massive overkill for a ~10 cm
  background figure; needs Blender 4.5+ and a live MCP session; skip likeness scoring.

## 4. kakajan/blenderAI (8 stars, MIT) — skill YAMLs as checklists

- **Skills as small YAML cards:** one file per job (`materials.create_pbr`, `lighting.
  three_point`, `modeling.blockout`, `review.critique`, `review.iterate`, `render.optimize`…),
  each naming its tools, risk level, and whether a viewport capture is required. Copy the
  *format*: write our recurring jobs as short prompt/checklist cards in `prompts/` (e.g.
  `prompts/material-rust.md`, `prompts/lighting-scene.md`) so scene work is repeatable.
- **Review-iterate skill:** capture viewport -> critique -> apply a few targeted fixes,
  capped at 12 steps. Copy as our fix discipline: max ~3 targeted fixes per look-test
  round, then re-render; don't spiral.
- **Autonomy levels (Ask / Auto-safe / Auto-full):** copy the idea for the web UI — Research
  and Script steps already stop for user check; keep render fixes in "ask" mode (show the
  still, wait for approval) rather than auto-iterating.
- **NOT to copy:** needs Blender 4.2+ extension + local sidecar + optional Node WebUI; chat
  inside Blender's N-panel doesn't fit our headless batch pipeline; cloud providers
  (OpenAI/Claude/DeepSeek) optional — our OpenRouter/Ollama setup already covers this.

## 5. BlenderAI/BlenderRL (100 stars, Apache-2.0, 2023) — experimental RL, do NOT train

- **Idea worth stealing, not the method:** map Blender controls to goals and score the
  result — i.e. our own deterministic checks (object exists? on ground? in frame? render
  not black?) are a "reward function" without any training. Add these as asserts in
  `build_scene.py` / `render.py`.
- **OpenUSD for reusable assets:** export finished props (pile, scaffold, barrel) as USD
  once, re-import across scenes instead of rebuilding. Optional; only if prop reuse
  becomes painful.
- **NOT to copy:** the whole premise — training an RL agent by trial-and-error inside
  Blender. No trained model ships in the repo (single `BRL.py` UI shell + voice input);
  training would take huge compute and is the opposite of our deterministic, scripted
  pipeline. Do not attempt.

## 6. Topics: blender-automation / blender-agents (browsed 2026-12-08)

- `blender-automation` has only 4 repos; one useful pattern: a batch camera-rendering
  add-on (multi-view exports in one run) — same idea as our per-scene stills; implement
  with a small loop over cameras in `render.py`, no add-on needed.
- `blender-agents` topic page lists no repos. Nothing else to copy; the five repos above
  are the current state of the art.

## What to build first (priority order)

1. `blender/lighting.py` — three-point + dim world, sized from the scene bounding box.
2. `blender/props.py` — scaffold, barrels, crates, dirt ground, fence (reused across scenes).
3. `blender/figure.py` — 13-part round-cube worker blockout, silhouette-checked.
4. `materials.py` pass 3 — Noise/Musgrave breakup + rust/dirt variation on every material.
5. `blender/diagnose.py` — scene dump + stills (hero + top) before each full render.
6. `prompts/` skill cards — one short checklist per recurring job (material, lighting, fix).

## Blender skill packs (2026-12-09)
- arjun988/blender-skills: 94-skill pack, MCP execution, blender-director
  workflow, scenes/props/characters/environments, optimize, engine export.
- el4cteo/blender-skills: 28-skill pack, Blender 5.2 LTS/5.3+, UVs, PBR
  baking, rigging, animation, simulations, QA, engine exports, with/without MCP.
- Skills-Hub registry for individual Blender skills.
Workflow: install skills -> connect Blender MCP or headless scripts ->
prompt asset/style/budget/engine -> execute -> QA -> export.
