# START HERE — Video System (fresh / GitHub version)

Give this whole zip/folder to any AI agent that has a computer.

## What the agent must do first
1. Read `project/video-system-copy-edit/START_HERE.md`, `SKILL.md`, `AGENT_PROMPT.md` and `ADS_MODE.md` in the project folder.
2. Serve the front end on localhost and give the user the link, for example:
   `python3 -m http.server 8000 --directory front-end`
   then open `http://localhost:8000/video-system-front-end.html`
   (Any equivalent local server is fine. Serve the `front-end/` folder
   rather than opening the HTML file directly, so the images in
   `front-end/assets/` load correctly.)
3. Stay running behind the front end as the backend/brain. The front end alone is a static page: it collects details and shows progress/output; the agent does the real research, script writing and ad generation using the project (the model/brain), then shows the output back to the user.

## Three modes
1. **Manual** — User uploads product photo + description + features. The attached prompt (`ATTACHED_PROMPT.md`, also embedded in the front end) is fitted with the product details. Agent first writes a complete scene-wise script and shows it to the user with three buttons/options: **Approve**, **Improve** (optional points, or improve by itself), **Rewrite from scratch**. Only after Approve does the agent generate the ad through the project.
2. **Script** — User gives their own scene-wise script + product photo (+ features if separate). Agent generates the ad from that script through the project.
3. **Reference** — User uploads a reference ad. Agent watches it point by point and writes it as a scene-wise script. User can one-click copy that script into Script mode, paste it, upload their own product picture, and generate. Reference teaches structure/quality only; never copy it same-to-same.

## Output
Show progress while working (what is being made, estimate), titles/tags as soon as ready, video under process, then reveal each item as it completes. Deliver the full package: video cuts, loop GIFs, thumbnail, headlines, caption, hashtags, CTA, product details, captions file, hero/feature/marketplace pictures. History starts empty in this fresh version: each ad the user creates gets a History card that shows production progress and completes with the full package when production finishes.

## Rules that must not be broken
- Uploaded product stays exactly same-to-same; background/introduction/presentation may change, product never changes.
- Real pictures, real logo, real company-claimed features. No icons, no generic templates, no invented substitutes, no generalised ad.
- Transitions are a very important part of the ad: never change scene without a transition. Not only morph — any transition that suits that part of the ad. Type and direction vary randomly: morph, left slide, right slide, centre break, top drop, bottom rise, zoom. Never all from one place, never repeat the same transition, never overlap/ghost/stick, never squeeze scenes to fit time.
- Dismantle/exploded view: only one specific main working area, only if it cannot be highlighted from the surface and opening it makes the ad more attractive/clearer. Quality first — exploded view must never lower ad quality or look messy/toy-like; if it cannot open cleanly, skip it. Examples: phone camera module only (display on surface, RAM with energetic effect), shoe sole/cushioning, watch dial/movement (not strap), DSLR/mirrorless front lens, motorcycle engine, earbud driver/chip, headphone driver, laptop cooling/board, hair dryer motor/airflow, robot vacuum, blender, gaming controller, mattress core, sunglasses lens layers. For a product not listed, identify its one working area by the same logic; never copy an example area onto a different product.
- One continuous clip, energetic, never boring, speed control throughout, natural colours, depth/parallax, light proper music (never beeps, never reused) with animation-matched SFX, duration fits content, maximum 2 minutes.
- Think step by step, do not jump to conclusions, self-audit frame by frame before delivering.

## Package contents
- `project/` — finalized video-system project (the brain/model that converts script to ad)
- `front-end/video-system-front-end.html` + `front-end/assets/` — complete front end (History starts empty; no pre-made ads are bundled)
- `ATTACHED_PROMPT.md` — the prompt attached to Manual mode
- `STATE_TEMPLATE.json` — template for the `STATE.json` resume/History file
- `README.md` — project overview
- `START_HERE.md` — this file

## Resume / History state system (important)
- The agent MUST save state after every step to a small file `STATE.json` in this package folder (create it if missing; template in `STATE_TEMPLATE.json`). Keep it small text/JSON only — a few KB, no memory problem. Do not store videos/images inside it, only paths/names.
- Save after each step: product details, mode, script (full text + version + approved/improved/rewritten status), titles/tags, generation stage (which step done, which step next), output file paths, and History entries (each created ad: name, date, video path, package path).
- On a new chat / new session: FIRST read `STATE.json` before doing anything else. Resume exactly where work stopped. Never redo scripting, titles or any completed step. Example: if script was approved and video generation was about to start when credits ended, new chat starts directly at video generation.
- History: read History entries from `STATE.json` and show them in the front end History section, so history survives chat changes within the same AI/project folder. If user shifts to a different AI, they carry this folder/zip (with STATE.json) and history continues there too.
- Update STATE.json immediately when a step completes, not only at the end, so an interruption never loses work.

## Continue / New Package (front end)
- The front end shows a **Continue / New Package** panel ONLY when an unfinished package exists — that is, when `STATE.json` shows a `current_job` whose stage is not `done` (details entered, a script awaiting approval, or production stopped before the final step). It must NEVER appear on first open, and NEVER after a package has completed.
- **Continue** resumes that same package from `STATE.json` at `generation_step_next`, exactly where it stopped. Finished work is never repeated: an approved script, titles and tags that already exist are reused as-is, not rewritten.
- **New Package** clears `current_job` in `STATE.json` and starts from a clean form. Completed History entries are kept.
- The chatbot/agent is only the brain behind the front end: everything the user sees and chooses happens on the front end; the agent reads the choice, does the research/scripting/generation behind it, and shows progress and output back on the front end.
- The agent MUST update `STATE.json` after every step (stage, script + status, titles/tags, `generation_step_done`, `generation_step_next`, output paths) and MUST set the stage to `done` when the package completes, so the Continue panel disappears and never shows for a finished package.
- Known limitation: an uploaded product photo cannot be restored from saved state; the front end shows the saved photo name and asks the user to re-upload it when continuing.
