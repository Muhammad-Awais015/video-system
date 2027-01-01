# TEST REPORT — video-system, end-to-end test
### Date: 2026-12-08 | Machine: this Linux test computer (not the user's Windows PC)
### Test input: script mode, `examples/diesel-pile-hammer/script.json`
### (verified chain: ordinary nail 100x → drop a heavy block → ram + anvil,
### explosives blast ram up → guide rods → car engine → diesel, NO steam)

## Machine checked
- Python 3.12.3, ffmpeg/ffprobe 8.1.2 — present
- 4 CPUs, 7.8 GB RAM (only ~380 MB free at start — tight), 149 GB disk free
- Blender: NOT installed at start. Installed with `sudo apt-get install -y blender`
  → **Blender 4.0.2** (`blender --version` verified). Headless Eevee works.
- No API key was used anywhere in this test. No real `.env` was read.

## What was tested, step by step

| Step | Command (run from `video-system/`) | Result |
|---|---|---|
| 0. Script mode setup | `cp examples/diesel-pile-hammer/script.json projects/diesel-pile-hammer/script.json` | PASS — 7 scenes, script total 85 s |
| 1. Voice-over | `TTS_ENGINE=piper PIPER_MODEL=/tmp/piper-voices/en_US-lessac-medium.onnx python src/voiceover.py diesel-pile-hammer` | PASS — 7 mp3s, total **72.18 s**, 27 s runtime |
| 2. Blender scenes | `python blender/build_scene.py diesel-pile-hammer` | PASS — 7 scene files, 1,729 frames total (368+142+249+145+215+296+314) |
| 3. Render | `python blender/render.py diesel-pile-hammer` (Blender 4.0.2, Eevee, 720x720, 24 fps, 4 TAA samples) | PASS — all 7 scenes rendered, ~21 min total (04:43–05:04 UTC) |
| 4. Combine | `python src/combine.py diesel-pile-hammer` | PASS — 11 s runtime |
| 5. Front end | Flask test client + live server + curl | PASS — see below |

## Final video — verified with ffprobe
- File: `output/diesel-pile-hammer-final.mp4`
- **Duration: 72.04 s** (not 85 s — see "Honest limits")
- **Resolution: 720x720, 24 fps, H.264 video + AAC audio**
- Size: 1,065,939 bytes (~1.1 MB)
- Audio: present, 72.03 s, mean volume −16.3 dB, max 0.0 dB (real narration, not silent)
- Scene videos: 15.33 + 5.92 + 10.38 + 6.04 + 8.96 + 12.33 + 13.08 s = 72.04 s
- Frames checked: 4 frames extracted (frames 100, 500, 1200, 1700) — all
  non-black, showing the diorama table, steel pile, small white figure,
  and big yellow centre captions ("Just drop it.", "THE DIESEL PILE HAMMER").
  I looked at two of them directly to confirm this.

## Front end — tested
- `GET /` → 200, 11,682 bytes, title pre-filled "Diesel Pile Hammer"
- `GET /api/status/diesel-pile-hammer` → 200, JSON
- `GET /static/style.css` → 200
- `POST /api/research` with no key / no Ollama → **500 with the real error
  text** ("Ollama is not running..." / "OPENROUTER_API_KEY is missing..."),
  **no KeyError** — the old `JOBS[slug]` bug is fixed, and the error log is
  now returned in the JSON and shown in the page's error box.
- Live server: `python web/app.py`, `curl http://127.0.0.1:5000/` → 200.
- UI: dark theme, 3-step stepper (Research → Script → Make video),
  research chain display, scene cards, live log, video player + download.

## Bugs found and fixed DURING this test (all in the shipped code)
1. **`blender/template.py` — Eevee Next does not exist in Blender 4.0.**
   `scene.render.engine = 'BLENDER_EEVEE_NEXT'` fails on Blender 4.0.2
   (Eevee Next is 4.2+). Fixed: pick `BLENDER_EEVEE_NEXT` only if this
   Blender lists it, otherwise `BLENDER_EEVEE`.
2. **`blender/template.py` — capsule does not exist in Blender 4.0.**
   `bpy.ops.mesh.primitive_capsule_add` (the small figure) fails on 4.0.2
   (capsules are 4.1+). Fixed: try capsule, fall back to a stretched sphere.
3. **`blender/build_scene.py` — "ground" renamed the wrong object.**
   The comment-only builder for "ground" still ran the rename lines, so
   it renamed the steel pile to "ground". Fixed: skip the rename when the
   builder is a comment.
4. **`src/voiceover.py` — edge-tts failed behind this machine's proxy.**
   (a) edge-tts hardcodes the certifi CA bundle, ignoring the proxy CA in
   `SSL_CERT_FILE` → "certificate verify failed". Fixed: rebuild its SSL
   context from `SSL_CERT_FILE` + certifi (both modules patched).
   (b) edge-tts then failed the WebSocket handshake (101, "Invalid
   connection header") — this proxy blocks the Microsoft WebSocket.
   Fixed by adding an opt-in fallback: `TTS_ENGINE=piper` (local,
   offline, free; `pip install piper-tts` + a voice model from
   rhasspy/piper-voices, `PIPER_MODEL=...` in `.env`). Edge-tts is
   still the default — on a normal home network it is never needed.
   This test used Piper because edge-tts cannot reach Microsoft from
   this test machine.
5. **Render speed.** Eevee's default 64 samples took ~3.3 s/frame here
   (≈95 min for the full video). The template now sets 4 TAA samples
   for Blender 4.0 — measured ~0.8–1.2 s/frame, full render ~21 min.
   On the user's Windows PC with Blender 4.5 the same setting applies.

## Honest limits — read this before judging the video
- **Final video is 72 seconds, not 85.** The script's scene lengths
  (12 s each) were estimates. The real Piper narration is faster:
  15.34 + 5.93 + 10.40 + 6.07 + 8.97 + 12.36 + 13.11 = 72.18 s, and
  Blender scene lengths follow the real voice (by design). With
  edge-tts on Windows the total will be different again — the pipeline
  always follows the voice, so the video length is whatever the voice is.
- **The visuals are simple, mostly static dioramas.** Each scene shows
  the right objects (nail, pile, ram, anvil, guide rods) on a table with
  the right caption, but `build_scene.py` adds NO keyframe animation —
  the ram does not visibly move up and down in this version. The video
  moves because scenes, captions and narration change, not because
  objects animate inside a scene. Real per-scene animation (ram rising
  and falling, pile sinking) is the next thing to build.
- **Voice here is Piper (lessac, male, American), not edge-tts.**
  It is clear and understandable, but flatter than a real narrator.
  On Windows, edge-tts (`en-US-GuyNeural`) is the default and will
  sound better.
- **Research and Script steps were NOT tested with a live API here.**
  This test used the verified diesel `research.json` / `script.json`
  that were already in the project, in script mode, with no key.
  Title mode (Research → Script via OpenRouter) needs the user's own
  OpenRouter key on their PC. The OpenRouter default model is now
  `openrouter/free` with automatic fallback on a 404 (the old
  `meta-llama/llama-3.3-70b-instruct:free` returned 404 on 2026-12-08).
- **Render time on this weak machine was ~21 minutes** for 1,729 frames.
  On a normal Windows PC with Blender 4.5 it should be faster, but
  rendering is still the slow step — expect minutes, not seconds.

## What still needs the user (on their Windows PC)
1. Their own OpenRouter key in `.env` (for title mode only — script mode
   works without it, as tested here).
2. Blender 4.5 installed (their Gen project already has the path:
   `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`).
   Blender 4.5 has Eevee Next and capsules, so fixes 1 and 2 above do
   not even apply there — they are for older Blender versions.
3. ffmpeg on PATH (for voice timing and combining).

## Verdict
**The pipeline works end to end and produces a real, watchable video:**
research file → script → voice → Blender render → combined video with
captions, through the same code the user will run, with the front end
tested too. It is a simple first video, not a polished studio video —
static scenes, 72 s, flat voice here — but every step ran and was
verified, and the limits above are stated, not hidden.

## Addendum — moving-ram animation, 2026-12-08 (tested here, same machine)

**What changed:** `blender/build_scene.py` now adds real keyframe animation
to every generated scene file (new `animation_lines()`; `template.py`,
script, prompts, voice/combine untouched). Every block is guarded with
`bpy.data.objects.get(name)`, so a missing object never crashes a render.
- Ram scenes: ram rises slowly (18 frames) and falls fast (6 frames),
  one hammer blow per second, top Z 6.0, resting Z 2.6 on the anvil,
  LINEAR interpolation so the fall reads as a blow, not a float.
- Ram + pile scenes: the pile sinks 0.15 in Z on every hit, keyframed
  at the hit frames — 1.50 total over scene 3.
- Scene 1 (nail + steel pile, no ram): pile scales 0.1 → 1.0 over the
  first half of the scene (the 100x growth), and the hammer drops twice.
- Scenes with no ram otherwise drop their hammer/block instead of
  staying static.

**Rebuilt scenes:** `python blender/build_scene.py diesel-pile-hammer`
with the measured voice timings (15.33, 5.92, 10.38, 6.04, 8.96, 12.33,
13.08 s) — 7 scene files, all containing `keyframe_insert` calls.
Frame counts are 367+142+249+144+215+295+313 = 1,725, four fewer than
the first test's 1,729 because `int(duration × 24)` truncates
(e.g. 15.33 × 24 = 367.92 → 367).

**Test-rendered (Blender 4.0.2, Eevee, 720x720, 24 fps, 4 TAA samples):**
- Scene 3 (ram + anvil + steel pile + guide rods): 249 frames, 10.38 s,
  222,871 bytes, rendered in 3 min 11 s. Scene 2 (drop block): 142 frames,
  5.92 s, 125,545 bytes, rendered in 1 min 34 s. The other 5 scenes were
  NOT re-rendered (full re-render ≈ 21 min); their scene files were
  generated and contain the same keyframe code.

**Proof the ram actually moves (not file size):** evaluated the animation
inside Blender — ram Z is 2.60 at frame 1, 6.00 at frame 19, 2.60 at
frame 25, 6.00 at frame 43, 2.60 at frame 49; pile Z sinks 4.00 → 2.50
by frame 249. Frame-pixel check on scene 3: mean absolute pixel
difference vs frame 1 rises through the cycle (frame 7: 0.56, frame 19:
0.78) and falls back at the next hit (frame 25: 0.26); same-phase frames
agree closely (frame 19 vs frame 43: 0.12). Scene 2 shows the same
pattern (frame 1 vs 19: 0.93, frame 1 vs 25: 0.28). All frames non-black
(mean brightness ≈ 121). I looked at frames 1, 10 and 19 directly.

**Honest limits:**
- In scene 3's CLOSEUP framing the ram is very large in frame, so at the
  top of its travel it rises out of the top of the frame and slams back
  down, instead of staying fully visible through a complete up-down
  journey. The blow reads clearly (the block leaves the frame and the
  anvil top + pile are exposed, once a second), but a wider camera would
  show the travel better. The pile sink (0.15/hit) is real but subtle
  within a single cycle.
- The moving clip is scene 3 only. The full 7-scene video in
  `output/diesel-pile-hammer-final.mp4` is still the earlier static
  render — re-running `blender/render.py` + `combine.py` rebuilds it
  with the animation in every scene.
- Moving clip: `output/diesel-ram-moving-test.mp4` (first 6 s of scene 3),
  also saved for the user at `~/workspace/your_files/diesel-ram-moving-test.mp4`.

---

# TEST REPORT ADDENDUM — v2 full textured video (2026-12-08)
### GitHub Blender-AI learnings applied + all 7 scenes rebuilt textured, Blender only

## GitHub learnings (BLENDER_AI_LEARNINGS.md, 122 lines)
Studied from the actual repos (cloned to /tmp, READMEs + skill files read):
- **ahujasid/mcp-for-blender** (37.8k stars): copy the inspect-render-fix loop, multi-angle/wireframe verification renders, scene-introspection diagnose dump, free CC0 Poly Haven textures/HDRIs. Do NOT copy: needs Claude/Cursor to drive it; premium Meshy/Tripo features are paid.
- **ifBars/blender-agent-studio** (MIT): copy specialist-skills-as-separate-modules (split build_scene.py into lighting.py / props.py / figure.py / camera.py), graybox/clay pass before materials, hero + fixed views for checks, freeze-candidate + pass/fail critic ledger. Do NOT copy: requires Claude Code/Codex + Bun, tested on Blender 5.2.
- **TimothyVang/blender-character-skill**: copy the 13-part blockout for the small worker figure (simple shapes, one object per part, proportions before detail), flat-black silhouette check, three-pass shading, three-point lighting sized from the bounding box. Do NOT copy: full sculpt/retopo/UV/hair/Rigify pipeline — overkill for a background figure.
- **kakajan/blenderAI**: copy skills as small YAML checklist cards, review-iterate discipline (viewport capture -> critique -> few targeted fixes, capped steps). Do NOT copy: Blender 4.2+ extension + N-panel chat — does not fit a headless batch pipeline.
- **BlenderAI/BlenderRL**: steal only the idea — deterministic checks in build_scene.py/render.py act as a "reward function", no training. Do NOT train a model: no trained model ships in the repo.
- Topics: blender-automation has only 4 repos (batch multi-camera renders — implementable as a loop in render.py); blender-agents lists no repos.
Priority build order recorded in the file: (1) blender/lighting.py, (2) blender/props.py, (3) blender/figure.py, (4) procedural breakup pass in materials.py, (5) blender/diagnose.py, (6) prompt skill cards.

## v2 full video — verified
- File: `output/diesel-pile-hammer-final-v2.mp4`
- **Duration: 70.58 s, 720x720, 24 fps, H.264 + AAC, 2.74 MB**
- Scene renders: `projects/diesel-pile-hammer/video/scene-01.mp4` … `scene-07.mp4` (15.33 / 5.79 / 10.25 / 5.88 / 8.42 / 11.83 / 13.08 s, matching voice)
- Render time: ~47 min total (Blender 4.0.2, Eevee, 4 samples), inflated by a VM restart mid-render (Blender wiped, re-installed, scenes 4–7 re-rendered) and duplicate renders spawned by runtime recovery (4 killed; one corrupted scene-07.mp4 re-rendered cleanly and verified).
- New code: `blender/diorama.py` (shared textured-diorama builder) + `blender/v2_scene_01.py` … `v2_scene_07.py`.
- Voice: re-made with Piper (audio files were missing after the restart), 70.59 s total.

## What changed per scene (frame-verified)
- S1 nail -> 100x pile: wood grain, polished nail, hammer taps 3x (nail sinks), pile scales 0.1 -> 1.0, camera close-up -> pull-back.
- S2 drop block: one drop only — slow lift, hold, accelerating fall, impact flash + dust + pile sinks 0.4, then slow winch rise.
- S3 (fixed proof scene): dirt two-scale noise + 18 clods + stones; guide rods 0.16 radius galvanised steel; scaffold brace connected at both ends; pile top in frame; anvil lighter grey; ram rust ramp shifted; dust puffs at pile base on impact.
- S4 guide rods: rods slide down one after another, 2 blows, pile sinks 0.25/blow, figure steps sideways, camera tracks down.
- S5 car engine: brass piston cycles 5x in a dark-iron cutaway, then hard cut to the hammer. Timeline camera markers did NOT switch in Blender 4.0 background renders — fixed with a two-pass render + ffmpeg concat.
- S6 diesel: plug lifts out, one 6 s slow fall with growing orange glow, ignition flash, ram blasts up.
- S7 cycle + title: slow cycle + 3 fast cycles, pile sinks 1.0 total, camera pulls back to wide hero shot, title caption on screen.
- Motion proof (start-vs-end mean pixel diff, target > 5, all pass): S1 18.86, S2 8.10, S3 8.66, S4 8.74, S5 14.04, S6 8.86, S7 14.47.
- Frames checked by the coordinator directly in the final video (t8, t30, t66): "100x" over the blue pile with wood, hammer, stones and figure; "Blast it up." with rusty ram, guide rods, connected yellow scaffold brace, planks, barrels, figure; "THE DIESEL PILE HAMMER" title shot. Textures, surroundings, motion and captions all visible.

## Honest limits remaining
- Dirt variation is improved but still subtle at wide angles; the concrete pad is a large flat light-grey slab dominating the lower frame in several scenes; sky is flat blue.
- Impact flash reads pale peach/cream rather than deep orange; dust puffs are simple pale blobs.
- Figure is still a static stretched sphere (Blender 4.0, no capsule); it only steps sideways in S4.
- S6's lifted spark plug and S7's injector nozzle visibly float in mid-air at the frame edge.
- At rest the ram occludes most of the pile from the front camera, so pile-sink reads mainly via the dropping pile top.
- Voice is Piper (flatter than edge-tts; edge-tts is blocked by this machine's proxy). No hard cut to real footage at the end of S7 — that remains a post step.

### Independent verification (render subagent, 2026-12-08 06:45 UTC)
- All 7 scene mp4s re-checked with ffprobe after the final renders: 15.33 / 5.79 / 10.25 / 5.88 / 8.42 / 11.83 / 13.08 s — matches timings.json; voice total 70.59 s.
- Frames actually looked at from the rendered mp4s (not stills): scene 3 t=3.0 s (ram at top of rise, rust visible, pile/anvil/rods/scaffold/planks/barrels/worker in frame), scene 5 t=1.0 s (engine cutaway, piston mid-bore, plug, spark dot) and t=7.5 s (hammer half after the hard cut, pile + anvil present at x=-7 — the sink_keys loc fix works in the final render), scene 7 t=12.5 s (wide hero, pile visibly sunk, nozzle reads attached at the guide rod). Mean brightness 146-152, no black frames.
- Final-video frames checked: t=2 s ("100x" centre caption over hammer/plank close-up) and t=45 s ("A car engine." over the hammer set). Centre captions burn in correctly.
- Final video: output/diesel-pile-hammer-final.mp4 = output/diesel-pile-hammer-final-v2.mp4 = your_files/diesel-pile-hammer-final-v2.mp4 (md5 9c4f664bbfb9b0caf83e446505ae9629), 70.58 s, 720x720, H.264 + AAC, 2.74 MB.
- Environment note: a VM restart at ~06:05 wiped the apt-installed Blender 4.0.2 and killed the scene-4 render in progress (48-byte partial file). Blender was reinstalled from the local apt cache (blender_4.0.2+dfsg-1ubuntu8_amd64.deb, deps already present) and scenes 4-7 re-rendered cleanly. EGL_NOT_INITIALIZED warnings in the headless logs are harmless (Eevee falls back; frames render).

---

# TEST REPORT ADDENDUM — the fixed Plan step (2026-12-08)
### User's order: add one fixed step before every building step.
### Title mode: research -> script -> PLAN -> voice -> blender -> render -> combine.
### Script mode: PLAN first -> voice -> blender -> render -> combine.
### Plus the 8 look steps from the Claude + Blender alley video
### (flat blockout -> textured rainy alley, 0 downloaded models).

## What was built
- `src/plan.py` — `make_plan(slug)`: reads `projects/<slug>/script.json`
  (+ research.json if present), writes `plan.json` + `plan.md`.
  Whole-video format (720x720, 24 fps, Eevee, diorama) + per scene:
  shows_up (objects + props + surroundings), moves, camera,
  real-world reference query (status "unchecked" until a human / chotu
  checks the real photo/video frame — visual guidance only, never
  download a model), and the 8 look steps per scene: 1 model,
  2 base colour, 3 texture, 4 shading, 5 lighting, 6 fog/atmosphere,
  7 effects, 8 post-processing.
- `prompts/plan_prompt.md` — the plan rules (used only with PLAN_USE_API=1).
- `pipeline.py` — "plan" is a fixed step in the order above; the
  pipeline STOPS after plan for a user check, like after research and
  script. `--only plan` works.
- `web/app.py` + `templates/index.html` — "Make plan" button/step
  (step 3 of 4) and `POST /api/plan`; the plan is shown per scene with
  its reference and 8 look steps. Make video runs Plan first ONLY if
  plan.json is missing — it never overwrites a checked plan.
- Offline by default: no API key needed. PLAN_USE_API=1 optionally
  enriches via the model; on failure it falls back to the offline plan.

## Test — diesel, offline, no key (2026-12-08, this machine)
- Command: `python3 pipeline.py --script examples/diesel-pile-hammer/script.json --slug diesel-pile-hammer --only plan --yes`
  Result: PASS — `projects/diesel-pile-hammer/plan.json` + `plan.md`
  (7 scenes, 8 look steps each, asserted in code and re-checked).
- Per-scene references (sample): S1 "hammering a nail into wood close
  up", S3 "diesel pile hammer ram anvil", S5 "car engine piston cylinder
  cutaway diagram", S6 "diesel engine fuel injector compression ignition".
  All 7 scenes have format, shows_up, moves, camera, reference query.
- Bug found in testing and fixed: scenes 5/6 first got the ram's
  reference ("diesel pile hammer ram anvil") because their
  blender_objects list only has ram + anvil — the real subject (car
  engine / diesel ignition) is in the narration/visual. Fixed:
  plan.py now enriches objects from the script's visual + narration
  keywords (car engine, diesel, spark plug) before picking the reference.
- Web test (Flask test client, flask 3.1.3 in a /tmp venv):
  GET / -> 200; POST /api/plan -> 200, 7 scenes, 8 look steps, scene 5
  reference = car engine cutaway; POST /api/plan with no script -> 400
  "No script.json yet — make the script first."
- One still frame from the Plan, Scene 1, Blender only (5 s render,
  Eevee, 720x720): wood-grain block, polished nail, hammer (steel head +
  wood handle), dirt + stones, concrete pad, sky, shadows — the plan's
  Blender translation matches what blender/v2_scene_01.py already
  builds (wood_plank, polished_steel, galvanised_steel, close-up then
  pull-back). Frame: /tmp/plan_still.png, 720x720, mean brightness 153.9.
- Full video was NOT re-rendered (per instructions — implement + test
  the step itself). The v2 video (70.58 s) is unchanged.

## What still needs a human
- Every scene's reference is status "unchecked". A human (or chotu)
  must look at the real photo / video frame for each query and tick
  it checked in plan.json — shape, colour, proportions — before
  building. The Plan step gives the query; it does not do the looking.
- PLAN_USE_API=1 enrichment was NOT live-tested here (no key on this
  machine); the offline path is the tested default.

## River-water run — 2026-12-08 (script mode, Blender ONLY)

Title: "How Farmers Lifted River Water to Their Fields". Chain: riverbank
gap -> higher fields carry by hand -> wooden trough + rope bucket ->
several buckets too heavy -> pulley wheels from wells -> bamboo-tube
chain pump -> huge waterwheel in the stream, self-powered.

- Voice actually used: Piper en_GB-alan-medium (British male), NOT
  en-GB-RyanNeural. The user specified RyanNeural, but edge-tts failed
  on this machine twice: via proxy the WebSocket handshake breaks
  (101), direct gives SSL WRONG_VERSION_NUMBER. Do NOT claim RyanNeural.
  The audio files are Piper; on the user's Windows PC edge-tts may work
  and RyanNeural could be re-generated there.
- Durations from timings.json (Piper speaks slower than the 85 s plan):
  S1 13.89, S2 13.94, S3 12.57, S4 14.27, S5 13.96, S6 17.37, S7 19.49,
  TOTAL 105.49 s. Frame counts = duration*24 (333/335/302/342/335/417/
  468 = 2,532 frames). The video is ~105 s — accepted, audio not sped up.
- New code: blender/river_common.py (shared river world: water with
  animated texture offset, slope_dirt, grass, bamboo, rope, trough,
  pulley, waterwheel, flow streaks, figure) + projects/river-water/
  blender/scene-01.py..scene-07.py. render.py already globs
  projects/<slug>/blender/scene-*.py, so no render.py change; diesel
  project untouched.
- Inspect-render-fix loop: stills of S1 + S7 showed the worst flaw —
  camera too close (slope filled the frame as a giant wooden plank)
  and the S7 channel floating above the slope. Fixed once: cameras
  pulled back to y -19..-24, slope got fine-grain slope_dirt (noise
  scale 25, was stretched wood-like), S7 channel re-aimed onto the
  slope (z 0.6 -> 3.1, rot -0.277). Re-checked stills: river left,
  slope reads as dirt, channel sits on the slope, wheel + figure read.
- Render: Blender 4.0.2, Eevee, 720x720, 24 fps, 4 samples,
  07:17:24 -> 07:57:38, ~40 min, all 7 scenes, no failures.
  (Note: blender/render.py itself could not run here — system python3
  has no python-dotenv and pip install would not land; the same loop
  was run directly with blender --background --python per scene file.
  On the user's PC render.py should work if python-dotenv is in the
  .venv, as before.)
- Combine: src/combine.py river-water, ffmpeg + centre ASS captions
  from script.json on_screen_text. Output output/river-water-final.mp4,
  copied to ~/workspace/your_files/river-water-final.mp4.
- Verify (ffprobe): 105.50 s, 720x720, 24 fps, H.264 + AAC, 5,242,320
  bytes, md5 ea347889faa4809b6e75e373ddee7966 (both copies identical).
  Captions checked visually in the final: "Let it flow." at t=7 s,
  "THE WATERWHEEL CHAIN PUMP" at t=90 s.
- Per-scene pixel diff (start vs end, target >5; start vs mid):
  S1 10.14 / 6.54, S2 7.47 / 16.45, S3 6.76 / 4.83, S4 24.57 / 1.28,
  S5 21.26 / 1.34, S6 5.47 / 3.94, S7 13.24 / 9.81. All end diffs pass.
  S4/S5 start-vs-mid is low (1.28/1.34) because the buckets creep
  slowly and the camera only pulls wide in the second half — motion
  is real but slow in the first half.
- Frames looked at: S1 + S7 stills (before/after fix), S2/S4/S6
  mid-frames from the rendered scenes, final-video frames at t=7, t=90.
  S4 trough + buckets + figure read well; S6 tube on the trough and
  top pulley read; S2 figure pours at the top of the slope.
- Honest limits: lower-run bamboo tubes in S6 sit just below the slope
  surface, so the return leg of the loop is invisible (only the
  climbing tubes read); rope runs (0.05 radius) are too thin to read
  at this distance; the S2 bucket is small and partly hidden behind
  the figure during the pour; the riverbank ridge reads as a wooden
  beam (dirt_ground stretched along its 18-unit length); the wheel's
  bamboo tubes stick out at odd angles; the figure is still a
  stretched sphere + helmet; S4/S5 first half is slow; video is 105 s
  not 85 s; plan references still status "unchecked" (never checked
  against real photos — visual guidance only, no models downloaded).
- Zip rebuilt with the river-water run: script/plan/audio included,
  final video included, raw scene mp4s (projects/river-water/video/,
  6.6 MB) excluded.

## River-water v3 re-render (approved diorama style) — 2026-12-08
- User approved v3 stills ("i like the style"). All 7 scenes rebuilt
  on blender/river_diorama.py: blender/river_v3_common.py +
  blender/v3_scene_01.py .. v3_scene_07.py. Tree canopy 4 blobs,
  foam smaller/alpha 0.7, waterwheel rims rotated into X-Z plane so
  the wheel turns correctly. Beats: dug channel, carry by hand,
  trough+rope bucket, several heavy buckets, pulley wheels (one
  bucket jams), bamboo-tube chain pump loop, waterwheel+aqueduct.
- Engine: Blender 4.0.2 Eevee (BLENDER_EEVEE), taa_render_samples=1,
  720x720, 24 fps. Eevee works headless now (libEGL present);
  measured ~3.9 s/frame single-instance. Rendered 4 instances in
  parallel, 09:28:30 -> 09:54:44 UTC, ~26 min wall, 2,532 frames
  (333/335/302/342/335/417/468), all rc=0.
- Voice: existing audio reused, NOT re-made. Still Piper
  en_GB-alan-medium, NOT en-GB-RyanNeural (edge-tts fails on this
  machine via proxy). Total 105.5 s for that reason.
- Combine: ffmpeg concat of projects/river-water/video-v3/scene-*.mp4
  + existing voice.mp3 + centre captions.ass, libx264 crf 26.
  Output output/river-water-final-v3.mp4, copied to
  ~/workspace/your_files/river-water-final-v3.mp4.
- Verify (ffprobe): 105.50 s, 720x720, 24 fps, H.264 + AAC,
  12,917,866 bytes, md5 d10c439e69e4270c45f69c39954b3f01.
- Pixel diff start-vs-end per scene: S1 11.44, S2 11.31, S3 10.11,
  S4 18.11, S5 20.60, S6 10.45, S7 9.85 (all >5).
- Frames looked at: final t=7 "Let it flow.", t=50 "Too heavy.",
  t=90 "THE WATERWHEEL CHAIN PUMP", plus all 7 mid-scene stills
  before rendering. House/fences/trees/rice rows/river/rocks read;
  trough reads somewhat like a ramp from the high camera.
- Honest limits: voice is Piper Alan not RyanNeural; Eevee 1-sample
  look is paler than the Cycles approved stills; foam still pale
  ovals/pills; trees lollipop-like; figure orange balloon; title
  caption partly covers the waterwheel; toy-diorama style, not the
  original's realistic render.

## River-water v4 — ONE continuous clip, gentle zooms, bottom captions — 2026-12-08
- User feedback on v3: camera must zoom gently in/out like the original
  (subject in context, not only subject, not too zoomed out), captions
  BOTTOM small fully visible (overrides centre rule), ONE continuous
  clip not pieces. Study: CAMERA_CAPTION_STUDY.md.
- New blender/river_v4_continuous.py: one world (seed 23), one camera+
  target rig (lens 35, Track-To), one 2,532-frame timeline, all 7 beats.
  Camera zoom 1.25x-1.85x vs v3 wide, elevation ~49-53 deg (sky small
  top band), arrive medium -> push a little while it works -> travel to
  next beat; shared boundary keys, no cuts. Props reveal in place
  (trough/aqueduct sweep, pulleys/waterwheel scale pop-in, buckets ->
  bamboo tubes swap); built things stay. Frame-matched key helpers
  (set_keys_safe/rot_keys_safe); assemblies captured by object diff.
- Colour A/B on stills (AgX Punchy vs Filmic MHC vs Standard): chose
  AgX + "AgX - Punchy", exposure -0.1, SkyFill 150->90, GTAO on.
  Framing stills checked at f1/240/333/334/445/668/880/1120/1400/1562/
  1850/2064/2065/2200/2532 before rendering; elevation raised and
  waterwheel hero eased to 1.65x after first stills.
- Render: Blender 4.0.2 Eevee headless, 720x720, 24fps, TAA=2.
  TAA4 measured ~2.9 s/frame single / ~11 s/frame in 4-way parallel
  (~2 h wall) so TAA2 used (double v3's TAA1). One timeline rendered
  as 4 parallel absolute frame ranges of the same file
  (1-633/634-1266/1267-1899/1900-2532, 633 frames each verified),
  10:35:08->11:50:57 UTC (~76 min), concat-filter re-encode to
  projects/river-water/video-v4/river-continuous.mp4
  (2,532 frames, 105.50 s, H.264). Join frames checked visually +
  adjacent-frame diffs 2.54/3.43/3.49, in line with ordinary adjacent
  frames (camera always moving); no jump/cut.
- src/combine.py: caption styles dict (centre kept, bottom new and
  default), --video single continuous input, --reuse-voice,
  -t 105.49 instead of -shortest, captions-bottom.ass. Bottom style:
  Arial 32px white bold, black outline 2 + shadow 1, Alignment 2,
  margins L/R 54, MarginV 40, 150ms fades. Longest line
  "THE WATERWHEEL CHAIN PUMP" fully inside frame (checked at t=95 s).
- Voice: existing Piper en_GB-alan-medium voice.mp3 reused untouched
  (md5 97223a12138a44ac1eae03a097cf6928), NOT en-GB-RyanNeural
  (edge-tts fails on this machine).
- Output output/river-water-final-v4.mp4 = ~/workspace/your_files/
  river-water-final-v4.mp4: 105.50 s, 720x720, 24fps, H.264+AAC,
  20,828,258 bytes, md5 f3a37f26344f3645818853bcfa90d297.
  Small ~/workspace/your_files/river-water-v4-small.mp4: 540x540,
  crf28, 105.51 s, 5,231,347 bytes.
- Verify: frames looked at t=0.5/10/13.7/14.1/18.5 (bucket zoom)/
  26.35/26.44 (render join)/36.7/46.7/58.3/65/77/85.8/86.3/91.7/95/
  104.5. Beat transitions either side near-identical framing;
  captions bottom small, not blocking. Pixel diff start-vs-end per
  beat: 18.49/17.20/24.88/22.61/22.50/25.54/23.09 (all moving).
- Honest limits: voice Piper Alan not RyanNeural; TAA2 not 4-8
  (measured time); spread-water puddle reads as a flat blue blob with
  streak boxes visible; dark cloud-shadow ovals on river/slope; foam
  still pale pills; trees lollipop; figure orange balloon; prop
  pop-ins are visible as growing (by design, no cuts); toy-diorama
  style, not the original's realistic render; 105.5 s not 85 s.

## Spotify app ad v1 (mockup test, 2026-12-08)
- Blender only, one continuous camera, 720x1280, 24fps, 16.0s, H.264+AAC, 5.0MB: ~/workspace/your_files/spotify-ad-v1.mp4
- Code blender/spotify_ad.py, plan projects/spotify-ad/PLAN.md. Eevee TAA=2, 384 frames, 4 parallel chunks, ~17.4 min render.
- Original synth beat (120 BPM, Python), no copyrighted music/assets. Not an official Spotify ad.
- Stills checked and fixed before render: emission washout, play triangle, floating-card parenting offset, tagline crop.
- Limits: logo arcs read wifi-like/dark-green not black, album/floating cards are flat vinyl-disc shapes, phone is a simple slab, UI is a simplified mockup not real Spotify UI.

## Ads Mode + Spotify ad v2 (2026-12-08)
- Added ADS_MODE.md, ads-templates/fingerprint.json, src/ads_motion.py
  (easing/beat clock/gradients/grain/mock covers/kinetic type), README ads row.
  Marked explainer rules untouched.
- Spotify v2: poster color-block Reel matched to user reference structure
  (playlist stack -> carousel -> Now Playing -> mosaic "Millions of songs"
  -> logo), original mock covers/names/128 BPM synth beat, no real album
  art or copyrighted song. Route: deterministic 2D motion-graphics frame
  renderer (projects/spotify-ad/render_v2.py) + canvas preview index.html,
  chosen over Blender for crisp typography and exact beat timing on a
  card/typography ad; Blender remains route for 3D product/phone ads.
- Stills at 1/4/7/10/11.5s checked before full render; fixed centre-cover/
  caption mismatch, duplicate cover title, green line crossing text,
  mosaic title clutter. Final: ~/workspace/your_files/spotify-ad-v2.mp4,
  12.00s, 720x1280, 30fps, H.264+AAC, 3.19 MB (grain re-encoded crf23),
  mean volume -12.6 dB. Frames re-extracted from final MP4 and checked.
- Limits: mock covers are flat geometric posters (hero cover target-like),
  logo arcs still slightly wifi-like, 2D simulated camera not real 3D,
  beat is simple synth, not a produced track.

## Coca-Cola ad v1 (2026-12-08)
- Blender 4.0.2 Eevee only, procedural bottle/glass/ice/droplets/bubbles/label,
  no downloaded models/textures. 720x1280, 12.00s, 24fps, H.264+AAC, 2.9MB.
- One continuous camera: reveal/spin -> glass orbit -> macro droplets -> hero.
  End text "Coca-Cola / Taste the Feeling", original synth fizz/beat audio.
- Motion check mean abs diff ~29-31 between section samples.
- Honest limits: stylized not photorealistic; flat red backdrop, bulb discs
  instead of true DOF bokeh (DOF/bloom/SSR disabled for render speed),
  chunky ice, grey-blue tint on glass cola, simple label typography.

## Coca-Cola 3 templates (2026-12-09)
- T1 cinematic 12s, T2 splash/pour/ice 10s, T3 agency typography 10s;
  all 720x1280, 24fps, H.264+AAC, Blender Eevee procedural, original synth/fizz.
- Scripts: projects/coca-cola-ad/render_templates.py, make_audio_templates.py, make_finals.py
- Rendered at 62% + lanczos upscale for speed; stylized not photorealistic.

## AURA Watch ad 2026-12-09 - 15s 720x1280 exploded smartwatch, Blender Eevee procedural, still-gated iterations, frames 62% upscaled.

## ChatGPT + Spotify app ads 2026-12-09
Script-first 30s vertical app ads. ChatGPT: blank chat, typing, streamed
answer, Write/Code/Search+Sources/Create Images/Talk/Analyze Data beats,
end "Ask anything. Create everything." Spotify v3: home playlists, tap
zoom, song list, Now Playing with louder original melody, mosaic
"Millions of songs", Made For You, Podcasts+Offline, logo payoff.
Python/PIL UI motion graphics, original synth music/pops/whoosh/typing.
Files: your_files/chatgpt-ad-v1.mp4, your_files/spotify-ad-v3.mp4.
