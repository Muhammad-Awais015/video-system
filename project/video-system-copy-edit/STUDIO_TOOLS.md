# Studio tools for ad generation — added 2027-01-01

This project makes product/app ad packages only. The tools below were
added to upgrade ad generation. Licences verified via GitHub API
2027-01-01. Source reel (@codewithnishant) showed 18 tools on screen
while claiming 20 repos; the other 2 were never named. "Absolutely free"
is overstated — see licence notes. Core lesson: a model alone is not
enough; pair the agent with specialised tools, agent makes the first
draft, then hand-polish timing, easing, sound and package QA.

## Ad rendering / motion graphics as code
- **hyperframes** (Apache-2.0, heygen-com) — HTML/CSS/JS → deterministic
  MP4. Strong fit for motion-graphics ads, callouts, spec films.
- **remotion** (source-available; free individuals/small teams, paid
  company licence) — React → video, programmatic variants/cuts.
  Licence-check before commercial client ads.
- **remotion skills** (exact repo not proven in reel) — agent skills for
  Remotion; verify owner/licence before installing.
- **ffmpeg** (LGPL/GPL by build) — encode, convert, filter, mux, captions,
  GIF cuts, loudness. Mind GPL builds when distributing.
- **moviepy** (MIT) — Python video editing/compositing.
- **manim** (MIT) — Python explainer/diagram animation rendering.

## 3D / physics / cinematic shots for ads
- **blender mcp** (GPL-3.0, ahujasid/mcp-for-blender) — agent drives
  Blender: product scenes, dismantle shots, studio lighting, renders.
- **blender skills** (exact repo not named in reel; project already
  carries arjun988 + el4cteo packs) — verify before adding another.
- **three.js** (MIT) + **react-three-fiber** (MIT) — real-time 3D scenes
  that can be recorded/rendered into ad shots.
- **postprocessing** (Zlib) — bloom, depth of field, film look over
  three.js scenes for a premium ad grade.
- **theatre.js** (core Apache-2.0; Studio AGPL dev-only) — keyframed
  cinematic camera/object moves.
- **gsap** (proprietary, free incl. plugins since 2025) — timeline/
  choreography for motion-graphics scenes.
- **rapier** (Apache-2.0) — real physics: grip, slide, crash, falling/
  stacking product shots.
- **lygia shaders** (Prosperity licence — noncommercial unless patron/
  sponsor) — GLSL effects library; reference only for client ads.

## Sound and lightweight motion
- **tone.js** (MIT) — soundtrack/SFX generated in code. Project rule
  still applies: light proper music matched to action, never beep/tu-tu,
  never reused across ads.
- **lottie / motion skills** (exact repos not named in reel) — lightweight
  vector animation assets for ad overlays; verify licence before use.

## How to choose per ad
- Motion-graphics/spec-film ad → hyperframes or remotion + ffmpeg finish.
- True 3D product shot → blender mcp; physics moment → rapier/three.js.
- Cinematic camera move → theatre.js/GSAP choreography, postprocessing
  grade. Every ad still follows Ads Mode rules: script/plan first, real
  assets/features, one continuous flow, complete package output.
