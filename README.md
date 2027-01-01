# Video System — Product Ads

Video System is a complete, agent-run production system for product and
app advertising. Given one product — its photos, features and offer — it
researches the product and comparable ads, writes and storyboards the
script, produces the ad film with motion graphics, 3D and sound, and
delivers a complete, ready-to-publish package: the ad video in platform
cuts, GIFs, thumbnail, headlines, caption and hashtags, call-to-action
text, audience and platform specifications.

A polished front end collects the product, script and reference material
(Manual, Script and Reference modes, with Continue / New Package resume);
the project "brain" — research, scripting, storyboard, motion-design and
rendering rules — is what an AI agent with a computer follows to produce
the finished package. Generation runs behind the front end; progress and
deliverables appear on it as each step completes.

This is the fresh distribution: History starts empty, and every ad
package you create is added to it as production completes.

## Highlights

- **Complete ad package, every time** — ad film in platform cuts, loop
  GIFs, thumbnail, headlines, caption, hashtags, call-to-action text,
  audience and platform specifications, ready to publish.
- **Research before production** — the real product, its claimed
  features and comparable brand ads are studied first; the script and
  storyboard are written and approved before anything renders.
- **Real assets, real features** — the product's own photos, logo and
  features shown in use, with large callouts for what cannot be shown.
- **Motion-graphics-as-code production** — hyperframes and remotion
  rendering, ffmpeg finishing, deterministic and repeatable output.
- **3D, physics and cinematic shots** — blender mcp product scenes and
  dismantle shots, three.js/react-three-fiber scenes, rapier physics,
  theatre.js/GSAP camera choreography, postprocessing film grade.
- **Sound designed in code** — tone.js soundtrack and effects matched to
  the action, a different musical identity for every ad.
- **One continuous flow** — smooth morph transitions, speed-controlled
  motion, product-matched colours, no disconnected pieces.
- **Three creation modes** — Manual (product photo and description),
  Script (your own scene-wise script), Reference Ad (a reference film
  analysed into a script), with Approve / Improve / Rewrite before
  generation.
- **Continue / New Package** — unfinished packages resume exactly where
  they stopped; finished work is never repeated.
- **Model-agnostic** — any AI agent with a computer can run the whole
  system from this repository.

## How it runs

Give this whole folder to any AI agent that has a computer. The agent:

1. Reads `START_HERE.md`, then the project brain in
   `project/video-system-copy-edit/` (`START_HERE.md`, `SKILL.md`,
   `AGENT_PROMPT.md`, `ADS_MODE.md`).
2. Serves the front end on localhost and gives you the link:

   ```bash
   python3 -m http.server 8000 --directory front-end
   # then open http://localhost:8000/video-system-front-end.html
   ```

   Any equivalent local server works. Serve the folder rather than
   opening the HTML file directly, so the images in `front-end/assets/`
   load correctly.
3. Stays running behind the front end as the backend. The front end is
   a static page: it collects details and shows progress and output.
   The agent does the real research, script writing and ad generation
   using the project brain, then presents the output back to you.

## Three ways to create an ad

1. **Manual — photo + details.** Upload the product photo and share the
   description and the company's claimed features. The professional
   script prompt in `ATTACHED_PROMPT.md` (also embedded in the front
   end) is fitted with your product details. The agent first writes a
   complete scene-wise script and shows it to you with three options —
   **Approve**, **Improve** (with your points, or improved by itself),
   and **Rewrite from scratch**. Production starts only after approval.
2. **Your own script.** Bring a scene-wise script and your product
   photo; the film is built exactly on your script.
3. **Script from a reference ad.** Upload a reference ad you like. The
   agent studies it beat by beat and writes it as a scene-wise script,
   which you can copy in one click (or send straight) into Script mode,
   add your own product photo, and generate. A reference teaches
   structure and quality only — it is never copied same-to-same.

## What every ad delivers

Not just a video — a complete package of about 20 pieces:

- **Video:** hero film (15 seconds to 2 minutes), 15-second cut,
  square 1:1 cut, wide 16:9 cut, and 2–3 loop GIFs of the best beats.
- **Pictures:** thumbnail, hero photo, one feature picture per claimed
  feature, a marketplace square set, and the logo lockup.
- **Copy & launch:** headline options, caption copy, hashtags and tags,
  call to action, product details and price, audience suggestion,
  platform specs, a captions file (.srt), a landing/UTM suggestion,
  and a disclosure line.

While production runs, the front end shows progress with time
estimates: titles and tags are ready right away, the film shows as
under process, and each finished step reveals its output. The History
card for the ad completes when production finishes.

## Resume and History

The agent saves state after every step to a small `STATE.json` file in
this folder (template: `STATE_TEMPLATE.json`) — product details, mode,
the script with its version and approval status, titles and tags, the
generation stage, output file paths, and History entries. Text only, a
few KB; media files are referenced by path, never embedded.

On a new chat or session the agent reads `STATE.json` first and resumes
exactly where work stopped — no scripting or completed step is ever
redone. History is read from `STATE.json`, so it survives chat changes;
carry this folder (with `STATE.json`) to another agent and your history
continues there too. `STATE.json` holds your own work, so it is
git-ignored by default — remove that line from `.gitignore` only if you
deliberately want to commit your history.

## Quality rules (summary)

- Real product, real logo, real company-claimed features only — no
  icons, generic templates or invented substitutes. An uploaded
  product stays exactly the same; presentation may change, the product
  never does.
- Research first: the real product or app is explored before scripting,
  and existing ads for the product type are studied.
- One continuous flow. Transitions are a core part of the ad — never a
  bare scene change, never morph-only: type and direction vary to fit
  each beat and never repeat. No piece-by-piece arrivals, overlap,
  ghosting or sticking; scenes are never squeezed to fit a time limit.
- Dismantle/exploded beats open only one specific main working area,
  only when it cannot be shown from the surface and opening it makes
  the ad clearer — and are skipped if they would lower quality.
- Light, fitting background music (never beeps, never reused) with
  animation-matched sound effects; natural colours; depth and
  parallax; energetic pacing so the viewer watches to the end.
- Step-by-step reasoning and a frame-by-frame self-audit before
  delivery.

The full rules live in the project brain — `SKILL.md`, `ADS_MODE.md`
and `AGENT_PROMPT.md` in `project/video-system-copy-edit/`, plus
`ATTACHED_PROMPT.md` for Manual mode.

## Repository layout

```
video-system/
├── README.md                  this file
├── START_HERE.md              agent instructions (read first)
├── ATTACHED_PROMPT.md         Manual-mode script prompt
├── STATE_TEMPLATE.json        resume/History state template
├── front-end/
│   ├── video-system-front-end.html
│   └── assets/                hero images used by the front end
└── project/
    └── video-system-copy-edit/   the project brain (finalized)
```

## Notes

- No API key is required to use the front end. Optional provider keys
  for parts of the project brain are documented in
  `project/video-system-copy-edit/.env.example`; copy it to `.env` and
  add your own keys there. `.env` is git-ignored — never commit real
  keys.
- Generated ads and packages are your output; they are git-ignored by
  default so the repository stays light.

## Continue / New Package (front end)
- The front end shows a **Continue / New Package** panel ONLY when an unfinished package exists — that is, when `STATE.json` shows a `current_job` whose stage is not `done` (details entered, a script awaiting approval, or production stopped before the final step). It must NEVER appear on first open, and NEVER after a package has completed.
- **Continue** resumes that same package from `STATE.json` at `generation_step_next`, exactly where it stopped. Finished work is never repeated: an approved script, titles and tags that already exist are reused as-is, not rewritten.
- **New Package** clears `current_job` in `STATE.json` and starts from a clean form. Completed History entries are kept.
- The chatbot/agent is only the brain behind the front end: everything the user sees and chooses happens on the front end; the agent reads the choice, does the research/scripting/generation behind it, and shows progress and output back on the front end.
- The agent MUST update `STATE.json` after every step (stage, script + status, titles/tags, `generation_step_done`, `generation_step_next`, output paths) and MUST set the stage to `done` when the package completes, so the Continue panel disappears and never shows for a finished package.
- Known limitation: an uploaded product photo cannot be restored from saved state; the front end shows the saved photo name and asks the user to re-upload it when continuing.

## Upgrade — studio tools for ad generation (2027-01-01)
Ad generation upgraded with a verified studio-tools stack: hyperframes,
remotion, ffmpeg, moviepy, manim for rendering; blender mcp, three.js/
react-three-fiber, postprocessing, theatre.js, gsap, rapier for 3D,
physics and cinematic shots; tone.js for coded sound. Full list with
licences and when-to-use: `project/video-system-copy-edit/STUDIO_TOOLS.md`.
