# Video System — End to End
### 85-second 3D explainer videos, like the river / dragon / diesel videos

One title in → one finished video out.
No title card. No intro. Start with an ordinary thing, scale it up,
then follow Problem → Fix → New Problem → Fix until you reach the
machine in the title.

## Two modes

| Mode | Input | Steps |
|---|---|---|
| **Title mode** | only a title, e.g. `Diesel Pile Hammer` | 0 Research → 1 Script → **1.5 Plan** → 2 Voice → 3 Blender elements → 4 Render → 5 Combine + captions |
| **Script mode** | a finished script file (JSON or .md) | **Plan first** → 2 Voice → 3 Blender elements → 4 Render → 5 Combine + captions |
| **Ads mode** | app/product + reference or brief | Style brief → fingerprint (hook/show/detail/payoff) → stills → render. See `ADS_MODE.md` |

## The 7 steps (Plan is the fixed step)

**Step 0 — Research (the most important step)**
Do NOT guess history. Research first, in one of two ways:
- **Best:** ask chotu in Muse. Give the title / video link. Chotu watches
  the video, searches, and gives you a `research.json` — the real chain,
  verified facts, opening, ending. Put that file in `projects/<slug>/`.
- **Automatic:** the host AI researches with web search. It can search the web, but it cannot
  watch a YouTube video like chotu can, so check its chain by hand.

Output: `projects/<slug>/research.json`
**STOP and check it before Step 1.** A wrong chain here = a wrong video.

**Step 1 — Script**
the host AI writes the script with
`prompts/system_prompt.md` + the research file.
Output is strict JSON: 7 scenes, ~85 seconds total, each scene has
`narration`, `on_screen_text` (1-3 big keywords only), `visual`,
`camera`, `blender_objects`, `blender_animation`, `duration_sec`.
The API must use ONLY the research. No steam, no boiler, no invented
facts. Each scene ends on a question. The answer comes only in the
next scene. Title is revealed only in the last scene.
Output: `projects/<slug>/script.json` + `script.md`
**STOP and read the script before the Plan.** Voice + render are expensive.

**Step 1.5 — Plan (THE fixed step, before anything is built)**
`src/plan.py` fully understands the script and makes a complete plan.
Title mode: research → script → **plan** → voice → … Script mode:
the user gives the script, so **plan is the first step**.
- Format for the whole video: 720×720, 24 fps, Eevee, miniature
  diorama, total seconds from the script.
- Per scene: what shows up (objects + props + surroundings), what
  moves, what the camera does.
- Real-world reference per scene: a search query (e.g. "diesel pile
  hammer ram anvil", "car engine piston cylinder cutaway"). A human —
  or chotu — CHECKS the real photo / video frame first (shape, colour,
  proportions) before anything is built. Visual guidance only. NEVER
  download a 3D model; everything is built in Blender from real shapes.
  The plan records `status: "unchecked"` until someone checks it.
- Blender translation per scene, in the 8 look steps from the
  Claude + Blender alley video (0 downloaded models, just Claude +
  Blender + custom skills): 1 model (real shapes), 2 base colour,
  3 texture (dirt, cracks, stains, rust), 4 shading (wet, shiny, dull),
  5 lighting (sun + cool fill; a lamp + blue window in a night scene),
  6 fog / atmosphere (so the light is visible), 7 effects (dust, flash,
  spark, rain equivalent), 8 post-processing (glow, contrast, film grain).
Output: `projects/<slug>/plan.json` + `plan.md`
**STOP and check the plan before voice.** A wrong plan = a wrong video.
Runs OFFLINE by default — no API key needed, it builds from script.json
alone. Set `PLAN_USE_API=1` to optionally enrich it with a model call
(`prompts/plan_prompt.md`); if that call fails, the offline plan is used.

**Step 2 — Voice-over**
`src/voiceover.py` makes one audio file per scene with edge-tts
(free, no key), then measures each file with ffprobe.
Scene length in Blender = real voice length, not a guess.
Output: `projects/<slug>/audio/scene-01.mp3` … + `timings.json`
Voice fallback: edge-tts needs a WebSocket to Microsoft. Behind a
proxy / corporate network that blocks WebSockets it fails — the code
then needs `TTS_ENGINE=piper` (see `src/voiceover.py`): install
`piper-tts`, download a voice model (e.g. `en_US-lessac-medium.onnx`
from rhasspy/piper-voices), set `PIPER_MODEL=/path/to/model.onnx`
in `.env`. Piper runs fully offline. On a normal home network you
never need it — edge-tts is the default.

**Step 3 — Blender elements**
`blender/template.py` is the reusable world: diorama table, ground,
sun light, 3 camera presets (wide / close-up / cross-section),
one small figure. Every video reuses it.
`blender/build_scene.py` reads `script.json` and builds one Blender
Python file per scene from `blender_objects` + `blender_animation`.
Objects are simple shapes — cylinder = pile, cube = ground, box = ram.
No perfect real models needed. This is the diorama style.

**Step 4 — Render**
`blender/render.py` runs Blender headless, no window:
`blender --background --python scene-01.py`
Eevee (fast), 720×720, 24 fps, PNG frames.
Output: silent video per scene, `projects/<slug>/video/scene-01.mp4`

**Step 5 — Combine + captions**
`src/combine.py` uses ffmpeg:
concat scene videos → add voice-over (timed to each scene) →
burn in centre keyword captions from `on_screen_text` (ASS subtitles,
big yellow/white words in the centre, not small subtitles at the bottom).
Output: `output/<slug>-final.mp4`

## TESTED — read TEST_REPORT.md for the full proof
This project was run end to end on 2026-12-08 (script mode, diesel
video, no API key): voice (72.18 s) → Blender 4.0.2 Eevee render,
720x720, 24 fps, all 7 scenes, 1,729 frames, ~21 min → combine →
**final video `output/diesel-pile-hammer-final.mp4`: 72.04 s, 720x720,
H.264 + AAC, 1.1 MB, real narration (mean −16.3 dB), centre captions,
frames checked visually (not black).** The test video is included in
the zip. Honest limits are in TEST_REPORT.md: the video is 72 s not
85 s (Piper voice is faster than the script estimates), the first
render's scenes were simple static dioramas, and the voice here is
Piper, not edge-tts. Title mode (Research → Script) was not live-tested
here — it needs your OpenRouter key. **Update 2026-12-08:** the ram now
moves — `build_scene.py` adds keyframe animation (ram rises/falls once
a second, pile sinks 0.15 per hit), test-rendered and frame-verified on
scenes 2 and 3; see the TEST_REPORT addendum. The full 7-scene video
still needs a re-render to pick the animation up in every scene.

## Windows run steps (exact)
```powershell
# 1. Unzip, open the video-system folder in VSCode
# 2. Make the venv and install
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# 3. Make .env from .env.example, put your real OpenRouter key in it
Copy-Item .env.example .env
#    (edit .env: OPENROUTER_API_KEY=..., PROVIDER=openrouter,
#     OPENROUTER_MODEL=openrouter/free,
#     BLENDER_PATH=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe)
# 4. Install Blender 4.5 and ffmpeg, make sure both are on PATH
# 5. Start the front end
python web\app.py
#    open http://localhost:5000 — or http://127.0.0.1:5000
# 6. Type a title, Research, check the chain, Make script, check the
#    7 scenes, Make video, watch / download the final video.
#    Rendering is the slow step — expect minutes, not seconds.
```

## Front end — yes, now it has one
No terminal needed after setup. Run the web page instead:
```bash
pip install -r requirements.txt
python web/app.py
```
Then open http://localhost:5000 in your browser.
Type a title, click **1. Research**, check the chain, click
**2. Make script**, check the 7 scenes, click **3. Make plan**,
check the plan (what shows up, reference, 8 look steps per scene),
click **4. Make video**, then watch / download the final video on
the same page. (If you skip Make plan, Make video runs it first —
it never overwrites a plan you already checked.)
The page is in `web/` — `app.py`, `templates/index.html`,
`static/style.css`. The terminal way (`pipeline.py`) still works
exactly the same, if you prefer it.

## Quick start (terminal way)

```bash
cd video-system
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Free mode (default): no key needed — see FREE_SETUP.md
cp .env.example .env
# FREE_MODE=1 is already set in .env.example. Install Ollama, then:
#   ollama pull qwen2.5:7b-instruct
# Paid mode only: set FREE_MODE=0 in .env and add MODEL_API_KEY from dev.meta.ai

# 2. Install Blender + ffmpeg
#    Ubuntu: sudo apt install blender ffmpeg
#    Mac: brew install blender ffmpeg

# 3. Title mode — diesel example is already in examples/
python3 pipeline.py --title "Diesel Pile Hammer" --slug diesel-pile-hammer

# 4. Script mode — you already have a script
python3 pipeline.py --script examples/diesel-pile-hammer/script.json --slug diesel-pile-hammer

# 5. Run one step only
python3 pipeline.py --slug diesel-pile-hammer --only script
python3 pipeline.py --slug diesel-pile-hammer --only voice
python3 pipeline.py --slug diesel-pile-hammer --only render
python3 pipeline.py --slug diesel-pile-hammer --only combine
```

## Project layout

```
video-system/
  pipeline.py            # one command, runs steps 0-5, stops for checks
  prompts/
    system_prompt.md     # the full pattern rules for the API — DO NOT shorten
    research_prompt.md   # prompt for automatic research (Responses API)
    plan_prompt.md       # prompt for Plan enrichment (PLAN_USE_API=1 only)
  src/
    research.py          # Step 0, Responses API + web_search
    script.py            # Step 1, Chat Completions, JSON script
    plan.py              # Step 1.5, the fixed Plan step (offline by default)
    api_client.py        # one client for both APIs
    voiceover.py         # Step 2, edge-tts + ffprobe timings
    combine.py           # Step 5, ffmpeg + ASS centre captions
  blender/
    template.py          # reusable diorama world
    build_scene.py       # script.json -> scene-01.py, scene-02.py...
    render.py            # headless Blender render
  examples/diesel-pile-hammer/
    research.json        # real chain, studied from the actual video
    script.json          # 7 scenes, ~85 sec (example output)
  projects/<slug>/       # your real work goes here
  output/                # final mp4s
```

## Which AI? Your choice — OpenRouter is now the default
You already have an OpenRouter key (from your Gen project), so the
project now uses that first. In `.env`:
```
PROVIDER=openrouter
OPENROUTER_API_KEY=your key from your Gen .env file
OPENROUTER_MODEL=openrouter/free
BLENDER_PATH=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe
```
That `:free` model costs $0 on OpenRouter. If it is unavailable, pick
any other model ending in `:free` at openrouter.ai/models. Paid
OpenRouter models work with the same key — just change the model name.
OpenRouter has no built-in web search, so research uses the free
DuckDuckGo / Wikipedia search in the code.

**Other options, same code, just change PROVIDER in `.env`:**
- `PROVIDER=ollama` — free local model, no key at all. Install Ollama,
  run `ollama pull qwen2.5:7b-instruct`. See `FREE_SETUP.md`.
- `PROVIDER=meta` — paid Meta API, Muse Wonder `muse-wonder-1.0`:
  $4.00 / 1M input tokens, $0.20 / 1M cached input, $20.00 / 1M output.
  One 85-sec script is only a few thousand tokens, so a few cents.
Blender, ffmpeg, edge-tts voice, VSCode and Python were already free.
Free models are weaker than Muse Wonder, so check their script extra
carefully for invented steps. Best free combo: chotu here does the
research, the free model writes the script from that research.

## Rules that must never be removed from the prompt
1. Start with the basic problem. Do not rush to the title.
2. Each fix must create the next problem.
3. Show the problem only, end the scene on a question. Solution next scene.
4. Second person: "you try / you imagine / you have to..."
5. On-screen text = large keywords only, never the next solution.
6. Use ONLY the research file. If it is not in the research, do not invent it.
7. ~85 seconds, 7 scenes, title only in the last scene.

## What chotu is for, in this project
- Research a title / link, watch the video, verify the chain.
- Fix the system prompt when a script goes wrong.
- Write / fix Blender template and scene builders.
- Review a script before you spend time rendering it.

What the API is for: writing the script from chotu's research, fast,
inside your VSCode system. It has no memory, no browser, no Blender —
your code gives it the research, the prompt, and the facts.

## Latest Ads rules (2026-12-13, see SKILL.md final section)
Keep the house, add windows; engaging intro/outro; dismantle (not slice-cut) starting/ending exact same hero product, slow open/fast close, center part rotates during open and back on close; never show INTRO/USE CASE/CTA captions; label all parts, no clipped text, new music each ad, self-audit. Delivery = complete client package: video cuts, .srt, GIFs, thumbnail, hero/feature/marketplace pictures, headlines, caption, hashtags, CTA, verified details, audience, specs, logo, UTM, disclosure.

## FINAL (2026-12-14)
Finalized after Spotify v9 test. Transition rule: morph family
(centre gather/expand/zoom-through/centre-rise/swirl/iris/mosaic),
a different variant at every scene change, never repeated, never
tukde-tukde/overlap/ghost/sticking, flip/side minimal, no squeezed
or frozen scenes. See SKILL.md FINAL CONSOLIDATED RULES (2026-12-14).
