# Studio tools stack — @codewithnishant reel, 2027-01-01

Source: https://www.instagram.com/reel/DhUeccVgTyZ/ — watched in full,
frame-stepped, read-only. No comment/DM made (user's instruction).
Honest count: grid screen shows **18** tools, caption/CTA claim 20 repos;
the other 2 are never named in the reel. "Absolutely free" is marketing:
Remotion and LYGIA restrict commercial use, Theatre Studio is AGPL,
GSAP is proprietary-but-free, Claude Code/Opus are paid. Licences below
verified via GitHub API 2027-01-01. User's order: add to BOTH the website
skill and the video-ad generation project; use where each genuinely helps.

Core lesson: a model alone is not enough — pair the agent with specialised
libraries/skills/MCP tools; agent makes the first draft, human/agent
hand-polishes timing, easing, performance, mobile fallback, reduced motion.

## For websites / front ends (live in browser)
- **three.js** (MIT) — WebGL 3D engine; hero/product scenes.
- **react-three-fiber** (MIT) — declarative three.js in React sites.
- **gsap** (proprietary, free incl. plugins since 2025) — scroll/timeline/
  text animation choreography.
- **theatre.js** (core Apache-2.0; @theatre/studio AGPL, dev-only) —
  keyframed cinematic camera/object moves for DOM/Three.js.
- **postprocessing** (Zlib; vanruesc/pmndrs) — bloom, depth of field, film
  look over three.js/R3F. Budget performance; mobile fallback required.
- **rapier** (Apache-2.0, dimforge) — Rust/WASM physics: rigid bodies,
  vehicles, grip/slide/crash. Use only when interaction/physics sells.
- **tone.js** (MIT) — Web Audio generative/interactive sound in code.
  Sparingly; autoplay rules; never sound without user gesture.
- **lygia shaders** (Prosperity licence — NONCOMMERCIAL unless patron/
  sponsor) — GLSL shader library. Inspiration/reference for client work;
  do not ship in commercial sites without licence.
- **lottie / motion skills** (exact repos not named in reel — unverified)
  — Lottie itself is lightweight vector animation for web; verify any
  skill pack's owner/licence before installing.

## For video ads / offline render (also hero videos for sites)
- **hyperframes** (Apache-2.0, heygen-com) — HTML/CSS/JS → deterministic
  MP4, agent-friendly. Strong fit for motion-graphics-as-code ads.
- **remotion** (source-available; free individuals/small teams, paid
  company licence) — React → video. Check licence before commercial ads.
- **remotion skills** (repo not proven in reel) — agent skills for
  Remotion; verify owner/licence; Remotion licence still applies.
- **ffmpeg** (LGPL/GPL by build) — encode/convert/filter/mux everything;
  mind GPL builds when distributing.
- **blender mcp** (GPL-3.0, ahujasid/mcp-for-blender) — agent drives
  Blender for 3D scenes/assets/renders.
- **blender skills** (exact repo not named — unverified; project already
  carries arjun988 + el4cteo packs) — verify before adding another.
- **manim** (MIT) — Python explainer/math animation rendering.
- **moviepy** (MIT) — Python video editing/compositing.

## How to choose (every project)
- Live interactive 3D on a page → three.js/R3F + postprocessing (budgeted)
  + theatre.js/GSAP choreography; rapier only for real physics interaction.
- Deterministic ad/launch film from code → hyperframes or remotion
  (licence-checked) + ffmpeg finishing; blender mcp for true 3D shots.
- Sound in code → tone.js (web, gesture-gated) / generated audio + ffmpeg
  (video). Never reused/beep music (project rule).
- Continuous-shot zoom storytelling (forest→atoms example) → scroll-driven
  camera journey on landing pages, with real text facts revealed (SEO).
- Verify licence + maintenance before adopting anything new for a client.
