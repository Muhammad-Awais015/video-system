---
name: video-system
description: Make campaign-quality product/app ads and 3D explainer videos. Research first, script first, template, still approval, render, QA. Model-agnostic skill for any host AI.
---
# Video System Skill
Host AI runs this skill with its own reasoning/tools. No specific model
or API dependency; assume the host model is the brain.
## Algorithm
1. Intake: product/app, photos, brand, goal, audience, platform, style,
   message, voice/music (make suitable music if user has none).
2. Research: explore product/app, best features, big-brand/reference ads,
   reverse-engineer hook/shots/camera/lighting/text/transitions/sound.
3. Classify: Blender-safe / still-first / needs-real-human.
4. Script first: timed beats, feature demos used on screen, big callouts,
   text, music/sound changes per beat. Duration as needed.
5. Template: pick by category, replace product/label/colours/logo/text.
6. Plan + still approval: fix toy/basic flaws before full render.
7. Build: Blender and/or motion graphics, editing, captions, typography.
   Music: proper chords+bass+drums+melody, light bg changing with action,
   beat drop on reveal. No beep synth.
8. Render high quality, QA frames/motion/audio/ffprobe, deliver MP4.
See ADS_MODE.md, PROJECT_FORMAT_AND_ALGORITHM.md,
BIG_BRAND_AD_REVERSE_ENGINEERING.md, ads-templates/.

## Distribution / optional video generation (2026-12-09)
Skill is meant to be uploaded to GitHub; user gives GitHub link, agent
downloads it as a skill into its dashboard. Host model's own video
generation MAY be used if it makes the video better; if not, remove/
disable that part. Core algorithm stays model-agnostic.

## Campaign layer
Use src/campaign.py: creative_brief(product,audience,goal,platform),
PLATFORM_SPECS (9:16/1:1/16:9, hook seconds, captions), audit_checklist()
before delivery.

## Prompt libraries + resources
Before script, check PromptLibrary/PromptFly/YouMind prompts for the
product, take idea or use better idea. Resources/tools list:
BEYOND_TAHIR_RESOURCES.md (OBS, Shotcut, Audacity, HandBrake, Upscayl,
Colorfigures 3D, Craft Anything reverse-engineering, Hallmark design).

## Image-first product ads (2026-12-09)
Generate good product pics first via prompt-library ideas — as many as
needed (hero/macro/exploded/lifestyle) — then animate them. Burst-
through-phone-screen is a strong template. Open product layer by layer
and label each part's quality/spec (like RAM in a watch ad). Highlight
only company-claimed qualities; agent decides per product unprompted.

## Image-to-animation (2026-12-09)
Generate as many good pics as needed first (prompt libraries), then
convert pics into animation: empty screen -> burst out, assembled ->
layers separate with quality labels -> snap back. Not just placing
images. Blender/project animation; host video generation optional if
available in region.

## General reasoning rule (2026-12-09)
Do not fix one specific animation for every product. Each product is
different. At every step - choosing image prompt, generating pics,
converting to animation, music, background, text - use proper reasoning,
think step by step, do not jump to conclusion. Small step or big step,
reason first, then conclude.

## Blender skills
Reference packs: arjun988/blender-skills (94 skills, MCP, director),
el4cteo/blender-skills (28 skills, UV/PBR/rigging/animation/sim/QA).
See BLENDER_AI_LEARNINGS.md.

## Approved animation is not an approved ad (2026-12-09)
Element-by-element animation style is approved: start with the proper
assembled product, then split it layer by layer (like the watch ad),
each feature/quality label appearing as that element moves, then
reassemble - all in ONE continuous clip, no pieces/tukde, no cuts
between scenes. But that animation is only ONE beat inside the full
confirmed ad path, never the whole ad: hook -> product intro ->
macro/detail -> features in use / big callouts -> element split beat
-> reassemble -> hero / price / CTA. Do not end the ad on the split.
When applying a new correction, do not focus on it alone and neglect
everything taught before - combine ALL rules at once: script/plan
first, research real product and claimed features, prompt-library
pics converted into animation (never pasted), product-matched
background/colours, one continuous flow, no shake, different proper
music changing with the action, natural sounds, innovation different
from the previous ad, proper step-by-step reasoning at every step.

## Motion graphics as code (mr.pynk reel, 2026-12-09)
Free Claude skill pattern: idea + logo/brand assets -> motion-design
rules expand sentence into full brief -> numbered storyboard -> user
approval -> build animation as code -> render locally 4K, no video
model, no credit costs. Add to ad path: storyboard approval gate.

## GIF cuts from best parts (2026-12-09)
After video, make 2-3 (as many as comfortable) loop GIFs from best
parts. Identify best part by reasoning: hook moment, clearest feature
demo, element split/reassemble, hero/product large in frame, big
readable text, movement that loops cleanly start=end, no clipped text.

## Minimum quality bar (2026-12-09)
Every reel minimum quality like sunieo.ss7 Google/Gemini spec film:
fluid continuous motion, morph/match transitions (objects transform,
not exit), parallax 2.5D UI space, smooth easing, clean typography
hierarchy, glow/pill/card language. Better allowed, less not allowed.
Avoid its flaws: letterbox waste, tiny unreadable UI text.

## Quality gate for host agent
Whoever downloads this skill (Claude Code or any agent) MUST meet
minimum quality bar above. If render below bar, do not deliver:
fix easing/morph/parallax/typography and re-render. Quality over speed.

## Ask for missing important info (2026-12-09)
If user did not give necessary/important info about product/project
(assets, goal, audience, platform, price/offer, brand), ask for it
before rendering instead of guessing.

## Ad output package (2026-12-09)
Output provides everything needed to run ad: video cuts (full, short,
vertical), GIFs, thumbnail, headline options, caption/body copy,
hashtags/tags, CTA button text, product details/price/offer, audience
suggestion, platform specs (9:16/1:1/16:9), captions file, logo,
landing/UTM suggestion, disclosure if sponsored.

## Designer-surprise standard (2026-12-12)
Video must look like 3-4 days of professional hand work; a professional
designer seeing it should be surprised and ask how it was made.
Check user-sent Instagram clips, extract useful skills, add and use them.

## Sculta reel skills (2026-12-12)
Sculta (wrong-nebula/sculta): 1.7MB headless Blender modeling for AI,
pipe language box|bevel|shell, export glb/step/stl. Techniques: contrast
hook 2s, social proof, analogy, open loop, one stat comparison,
category reframe, input-to-object transform demo, kinetic captions.

## Music, SFX, starter/ending frames (2026-12-12, example pending)
Music carries ~30% of the ad: choose it well, light proper background
music (never tone-tone/beep), different every ad. Layer animation-matched
sounds as each animation happens: pop-up, slide, glass breaking when a
shoe bursts through a screen, etc. No voiceover script is fine if music
+ SFX carry it. Prompt-library images: generate a starter frame and an
ending frame, then animate from start to that final image. User's
"for example" for this was cut off mid-message 2026-12-12; confirm the
rest of the example before treating further detail as settled.

## Antigravity skills reel (2026-12-12)
Repos: 25Sandesh/roblox-in-this-town, zack-style-ai-video,
antigravity-animated-shorts. Useful: script->keyframes->clips->audio->
assemble pipeline, STYLE_BIBLE + templates, Remotion programmatic
variants, 2D-in-3D perspective rows, before/after proof, curiosity
headline + labeled diagram. Money claims unverified.

## Real assets business standard (2026-12-12)
Real photos, real features, real logos only - no icon templates.
Starter frame + ending frame from prompt pics, motions between:
screen intact, shoe visible behind glass, bursts, glass scatters, stops.
Project goes to client for social/TV ads; animation style must go
above reference examples, not just match them.

## Study real ads (2026-12-12)
Watch many ads: Upwork/Fiverr gigs, YouTube company ads, Facebook/social.
Understand animation construction and product representation, then make.
Ad must not look AI-made; must look like 4-5 person team, 3-4 days work.

## Ad study techniques (see AD_STUDY.md)
Host agent need not search: techniques baked in. One idea/frame,
product centre, 3 colours, huge type 3-5 words, eased morph flow,
music-led pacing, SFX synced, hook frame1, sound-off captions,
retention beat 3-5s, real assets, starter/ending frames.

## 3D ads (2026-12-12)
User ads must be 3D. Use Blender/Sculta code 3D, depth, parallax,
realistic lighting. 2D flat ads not acceptable quality.

## 3D feel (2026-12-12)
Ads must feel 3D: depth, parallax layers, perspective tilt, realistic
lighting/shadows/reflection, not flat 2D.

## FINAL consolidated rules (2026-12-12)
- Real assets only: real photos, real logo, real company-claimed
  features. No icon templates, no invented substitutes, no mock boxes.
  Ask for missing necessary/important info/assets instead of guessing.
- 3D preference: ads in 3D (Blender/Sculta code 3D, depth, parallax,
  perspective, realistic lighting/shadows/reflection). Minimum 2.5D
  with real depth; flat 2D only when truly unavoidable, never default.
- Starter frame + ending frame: generate both from prompt-library
  images, animate the action between them element by element in ONE
  continuous clip (e.g. intact screen, shoe behind glass, burst,
  glass scatters, shoe stops). Never paste the finished image in.
- Music + SFX: music is ~30% of the ad - light, proper, well-chosen,
  different every ad, changes with action, never tone-tone/beep.
  Animation-matched sounds as each animation happens: pop, slide,
  whoosh, glass breaking. No voiceover is fine if music+SFX carry it.
- Retention pacing, professional ad-designer thinking: either slow
  start (small icon) then explosive managed flow, or explosive hook
  immediately; retention beat every 3-5s so viewers watch to the end.
- Minimum quality bar = sunieo.ss7 spec-film level (fluid morph
  transitions, parallax cards, smooth easing, clean typography);
  better allowed, less not. Below bar: fix and re-render, do not deliver.
- Designer-surprise standard: must look like 3-4 days of professional
  hand work by a 4-5 person team; a professional designer should be
  surprised and ask how it was made. Must not look AI-made.
- Study real ads (AD_STUDY.md techniques baked in, host need not
  search): one idea/frame, product centre, 3 colours, huge type
  3-5 words, macro details, music-led pacing, hook frame 1,
  sound-off captions, script->storyboard->animate->synced SFX->
  multi-format delivery.
- Full ad output package: video cuts, 2-3 best-part loop GIFs,
  thumbnail, headlines, caption copy, hashtags/tags, CTA, product
  details/price/offer, audience, platform specs, captions file,
  logo, landing/UTM, disclosure. GIF best parts: hook, clearest
  feature demo, split/reassemble, hero, readable text, clean loop.
- Animation style must go above reference examples, not merely match
  them; references teach style, never copy animation/script ditto.

## Blender true 3D pipeline (2026-12-12 critique)
Modeling, PBR shading, cyclorama/HDRI/area rim lights, 85-100mm camera orbit DOF f/2,
Mantaflow/Geometry Nodes, Cycles denoising, AgX, glare/grain, sound design.
FOOH: tracking, shadow catcher, lighting match.
Fix flat 2.5D: real 3D orbit, rim/key contrast, extruded beveled glass cards,
asymmetrical motion curves snappy in long settle, stagger 3-4 frames.

## Jordan v2 critique upgrades
Bevels/creased edges, subdivision 2-3, 4K normal logo, denoise clamp fireflies,
shadow catcher cyclorama, trim holds cut on movement, stagger exploded layers 2-3 frames,
typography breathing room tracking, button shadow.
Exact numbers: Bevel Modifier Clamp Overlap off on heel spoiler/collar/midsole ridges/
lace-lock; heel logo 3D relief or 4K normal map; Cycles OpenImageDenoise, Clamp Indirect 4.0,
metal eyelet roughness ~0.25; trim 15-20 frames off each hold, cut on drift; exploded stagger
upper first, midsole follows, outsole drops, Bezier ease-out; end headline -10%, subhead
all-caps wide tracking, CTA button dark drop shadow. Still-approval gate (hero/macro/exploded
Cycles stills) before any full re-render. Plan: projects/jordan-ad/V3_FIX_PLAN.md.

## Image to 3D first (2026-12-12)
General product: first convert product image into exact 3D model,
verify against photo dot/logo/spec, then animate/use. Never direct procedural cartoon.

## Industrial audit (2026-12-12)
Geometry shrinkwrap stripes, silhouette, separate components, micro-bevels, stitching,
Boost pellets Voronoi, laces, tread. Materials knit maps, roughness noise, SSS foam,
matte toe, frosted pod. Lighting AgX, rim, gradient softboxes, soft shadow, bokeh particles, haze.
Camera alive drift, hover noise, stagger exploded, motion blur, macro DOF.
Post glare tame, outro contrast, animated callouts, typography masked reveal, micro-foley, S-curve grain.
Alter according to need but be specific.

## Drop procedural 3D model (2026-12-12)
Procedural model cartoon, abandon. Generate pictures, convert picture to video animation, Blender motion over pictures.

## Picture-ad improvement: 3 windows, don't demolish the house (2026-12-13)
When improving a good ad, keep all previous good things and ADD only the
improvement points (house = previous ad, windows = new points). Never
focus only on the new points and neglect the rest.
1. Engaging intro: Problem hook first (question/pain, macro, heartbeat/
   tension), then fast reveal/unboxing-style entrance, speed ramp into
   slow drift. Structure: Intro -> Problem -> Use Case -> CTA, with
   small sound-off chapter captions at bottom.
2. Exploded view = dismantle, not cutting: product separates into its
   real components (upper / midsole core / outsole etc.) so the inside
   mechanism is visible (cavity, tread, inner parts), staggered one by
   one with callout labels, guide lines, shadows. Never slice-cut the
   product picture into bands. Technique applies per product (watch =
   inner working, phone = boards/battery/screen, shoe = layers).
   Unboxing / exploded / teardown techniques may be used where they
   genuinely improve the ad, judged per product.
3. Engaging outro: question/energy ring, product rises, big readable
   name + tagline with breathing room, larger pulsing SHOP NOW CTA with
   arrow + drop shadow, continuous drift (camera never fully stops).
Gemini valid fixes kept: no flat/static holds, varied lighting/smoke
motion, typography hierarchy/tracking, trim long holds, stagger layers.
Obsolete 3D-model-era points (capsule mesh, render noise) do not apply
to picture-animation style.
Applied 2026-12-13 to both picture ads: picture-shoe-ad-v2-improved and
ultraboost-picture-ad-v4-improved (warm-beige v3 house kept, same 3 windows).

## Fix pass 2026-12-13
- Never show internal structure captions INTRO/USE CASE/CTA to viewer.
- Dismantle starts assembled shoe, parts separate, reassemble shoe; starting frame must be proper shoe.
- Label every part incl outsole, no clipped headlines, new music each ad, ads must differ not recolour.

## Dismantle start/end same product, slow open fast close (2026-12-13, every product)
- For EVERY product (not only shoes): dismantle/exploded beat starts with
  the exact same-to-same assembled product (same picture client/site gave,
  all parts aligned in correct direction) and ends with that exact same
  assembled product. Features/qualities/inside parts show only in the
  middle, while it is open.
- If a middle/center part is shown flipped/rotated 180 degrees in the
  exploded view, it must rotate DURING the opening (not start flipped),
  and rotate back while closing, so start and end are identical.
  Never start with a part already flipped/misaligned - assembled product
  then does not look like the product.
- Speed: open slowly (staggered, feature labels appear as each part
  separates, viewer can read), close faster than it opened (snap back
  together). Slow open + fast close gives the animation its feel.
- Verify with stills: assembled start frame, exploded frame, reassembled
  end frame must match start/end exact product.
Applied 2026-12-13: picture-shoe-ad-v4-centerflip (dark) and
ultraboost-picture-ad-v6-centerflip (beige); center Light Boost core
rotates 180deg horizontally during slow open, back during fast close.

## Dismantle hero-match rule (2026-12-13)
Dismantle shoe/product must be exact same as hero product: same stripes/logo colour, same sole/core colour and thickness, same orientation. Recolor/flip/resize parts to match hero if source layers differ. Start and end morph to exact hero frame. Slow open, fast close.

## Complete client output package (2026-12-13)
Every ad delivery is a complete package exactly as client receives: final videos, hero section photo, feature pictures, product photos for marketplace listing (incl. 1080x1080 square crops), best-parts loop GIFs, thumbnail, headline options, caption/body copy, hashtags/tags, CTA button text, product details/price/offer (only verified, never invented), audience suggestion, platform specs, captions note, logo/landing/UTM suggestion, disclosure where needed.

## FINAL CONSOLIDATED RULES (2026-12-13) - supersedes earlier contradictions
- Improving a good ad: keep the house, add only the windows. Never demolish previous good work for new points; combine ALL rules every time.
- Structure Intro->Problem->Use Case->CTA is INTERNAL planning only. NEVER show literal INTRO/USE CASE/CTA captions to viewer. Sound-off captions = real benefit/feature words only, small, readable, not clipped.
- Engaging intro: problem hook/question/macro first, then fast reveal/unboxing-style entrance, speed-ramp to slow drift. Engaging outro: question/energy, product rises, readable name/tagline, large pulsing CTA, continuous drift, no frozen hold.
- Dismantle/exploded = real components separating to show inside mechanism, NOT slice-cutting picture into bands. Per product: shoe layers, watch inner working, phone boards/battery/screen, etc. Unboxing/exploded/teardown only where genuinely useful.
- EVERY product: dismantle starts exact same-to-same assembled product as hero (same stripes/logo colour, sole/core colour+thickness, orientation, same client/site picture) and ends exact same product. Features only in middle. If center part flips 180deg in exploded view, it rotates DURING slow opening and rotates back during fast close; never start pre-flipped/misaligned.
- Speed everywhere: slow open (staggered, labels one-by-one as parts move, viewer can read), close faster than open (snap-back). Speed control in every part of ad, not only dismantle.
- Label every part incl outsole/bottom part; no clipped headlines/text; typography hierarchy/tracking/breathing room; varied lighting/atmosphere motion; no flat static holds; stagger layers, never all at once.
- New different proper music every ad (never reuse, never tone-tone/beep), ~30% of ad, changes with action + animation-matched SFX (pop/slide/whoosh/glass/click). Natural man-made colours, no AI blue/green grade. Ads must differ creatively, not recolours of previous.
- Self-audit before showing: frame-check intro/dismantle start-exploded-end/outro stills, text clipping, labels, hero-match, audio levels; compare against real professional ads; fix below-bar work, do not oversell. No sugar-coating.
- COMPLETE client output package every time, exactly as client receives (not video alone): final video + short cutdown (e.g. 15s) + 9:16/1:1/16:9 cuts, .srt captions file, 2-3 best-part loop GIFs, thumbnail, hero section photo, feature pictures, product/marketplace listing photos incl 1080x1080 square, headline options, caption/body copy, hashtags/tags, CTA text, product details/price/offer (verified only, never invented), audience, platform specs, logo note/file, landing/UTM suggestion, disclosure. Verify every item exists before delivery; missing item = package incomplete, fix before showing.
- Picture-animation honesty: generated pictures animated with depth/parallax; do not claim true 3D rotation/official product photo if not. Exact product needs official model/scan or high-res all-side photos; disclose limits.

## Reference quality ads inside package (2026-12-13)
`reference-ads/` contains the two approved-quality reference ads
(Ultraboost v7 heromatch, picture-shoe v5 heromatch, compressed copies +
contact sheets + REFERENCE_QUALITY.md) and their render scripts/assets
are in `projects/ultraboost-picture-ad/` and `projects/picture-shoe-ad/`
with relative paths. Before a new ad, study these references; new ads
vary by product but must match or beat this quality, and the complete
package must be delivered. Compare your contact sheet against the
reference contact sheets before showing the client.

## Transition smoothness rule (2026-12-14, final)
- Animations must NEVER arrive tukde-tukde (in pieces) or overlap/stick: when the next screen/page comes, it must arrive smoothly, never stuck, ghosted, or double-exposed over the previous screen.
- Do not squeeze scenes to fit a time limit. Give each scene proper timing: element animations finish, a short readable hold, then transition. If needed, extend duration (e.g. 27s -> 30s) rather than overlapping animations.
- During a transition both scenes keep playing in real time. Never freeze or time-remap (slow to a crawl) a scene to make a crossfade fit — that reads as stuck.
- Use sequential morph: outgoing scales/translates out and fades first, incoming scales/translates in slightly later; never two full-opacity screens blended together.
- Ease with continuous velocity (easeInOutCubic or similar), one continuous camera/canvas feel, and frame-check transition midpoints before delivery.
- Verified failure mode (Spotify v5): 1s crossfade with time-remapped scenes produced ghost double-exposure (both headlines/UI/mini-player visible together) and a stuck feel. Fix that passed frame-check: opaque camera-pan slide across one continuous canvas, outgoing parallaxes, headlines bound to their own scene, transition midpoints inspected. Avoid fade-to-black dips too.

## Transition variety rule (2026-12-14)
Transitions must vary by page/scene: sometimes from bottom, sometimes top, sometimes side, sometimes flip/morph/zoom. Never same direction every time like book pages. Previous smooth morph transitions were good, only slight sticking needed fixing, not replacing with one repeated slide.

## Transition quality rule refined (2026-12-14)
Best transition is morph/centre gather/expand: elements gather to centre, expand from centre, camera zoom through element into next scene, carry one element across cut. Flip/side slides use minimally, only when page logic demands. Project chooses best transition per page itself. Smoothness is high importance presentation point. Research: morph, carry element, cut mid-motion, easing, motion blur.

## Transition variety within morph family (2026-12-14, v9)
Never repeat the same transition through an ad — repeated transition kills the feeling. Each scene change uses a DIFFERENT morph variant chosen per page (centre gather, expand/bloom, zoom-through, centre-rise, swirl, iris reveal, mosaic tiles, etc.), all smooth, sequential alpha, no ghost overlap, no sticking, flip/side slides minimal. Variety + smoothness both required.

## FINAL CONSOLIDATED RULES (2026-12-14) - supersedes earlier contradictions
This is the finalized project. Testing is complete; use it as-is for
client work. Every rule below applies together, every ad, every product.

### Transitions (high-importance presentation point)
- Smoothness presents the ad. Transitions must NEVER arrive
  tukde-tukde (in pieces), overlap, stick, ghost/double-expose, or
  dip to black. Next screen arrives smoothly in one continuous
  canvas/camera flow.
- Best family = morph: centre gather, expand/bloom, zoom-through an
  element into the next scene, centre-rise, carry one element across
  the cut, cut mid-motion, eased (easeInOutCubic), motion blur on
  fast moves. Sequential alpha: outgoing leaves first, incoming
  enters slightly later; never two full-opacity screens blended,
  never two headlines/UI visible together.
- VARIETY WITHIN MORPH: never repeat the same transition through an
  ad - repetition kills the feeling. Each scene change uses a
  DIFFERENT morph variant chosen by the project itself for that page
  (centre gather, expand/bloom, zoom-through, centre-rise, swirl,
  iris reveal, mosaic tiles, etc.). Flip/side/top/bottom slides are
  minimal, only when page logic genuinely demands; never the same
  direction every time like book pages.
- Never squeeze scenes to fit a time limit and never freeze/
  time-remap a scene during a transition (reads as stuck). Give each
  scene proper timing + readable hold; extend duration instead.
  Both scenes play in real time during the transition. Headlines
  stay bound to their own scene. Frame-check every transition
  midpoint before delivery.
- Verified failure (Spotify v5): crossfade + time-remapped scenes =
  ghost headlines/UI + stuck feel. Verified pass (v8/v9): varied
  sequential morph variants, no ghost, no sticking.

### Reference ads = quality bar only, never copy
- Any reference/example ad teaches QUALITY LEVEL and technique only.
  Never recreate it same-to-same. Every ad is built from THAT
  product, THAT company, and ITS OWN claimed features, which differ
  per product - so the ad must differ. Structure/examples are
  fallbacks to adapt, not fixed sequences to copy.

### All earlier final rules still apply
House/windows improvement; engaging problem-hook intro + fast
reveal; engaging outro with large CTA; Intro->Problem->Use Case->CTA
internal only, never shown as captions; dismantle (not slice-cut)
start/end exact same-to-same hero product, features only in middle,
centre part rotates during slow open and back during fast close,
never pre-flipped, slow open/fast close, label every part, no
clipped text; real assets/logo/company-claimed features shown in
use; new proper music every ad (~30%, never tone-tone/reused) +
animation-matched SFX; natural colours; retention beat every 3-5s;
self-audit frame-by-frame before showing, no sugar-coating;
COMPLETE client package every time (video cuts full/short/9:16/
1:1/16:9, .srt, 2-3 GIFs, thumbnail, hero/feature/marketplace
pictures incl. 1080x1080, headlines, caption, hashtags, CTA,
verified details/price, audience, platform specs, logo, UTM,
disclosure), verified complete before delivery.

### Final errata / small bugs fixed (2026-12-14, last edit)
- SUPERSEDED earlier sections (do not follow): "ads must be true 3D /
  image-to-exact-3D-model first" (procedural models looked cartoon/
  toy; final direction = picture/photo motion graphics with depth,
  parallax, 2.5D minimum, Blender motion over pictures allowed);
  "small sound-off chapter captions" (never INTRO/USE CASE/CTA);
  large centre keyword captions (explainer = small bottom captions,
  fully visible). Where any older section conflicts with FINAL
  CONSOLIDATED RULES, FINAL wins.
- FINAL zip excludes render media (output/, reference-ads/ videos,
  mp4/mp3/png/jpg) to stay light and to avoid same-to-same copying.
  START_HERE output/reference lists describe the working folder,
  not files inside the final zip. Scripts/docs/templates are included.
- Old example project scripts may contain machine-specific paths
  (~/workspace/your_files, /home/hatch/...). Treat them as examples:
  change OUT/BASE to relative paths inside the extracted project
  before running; never assume those folders exist for a client.
- Clean real data before showing: strip file extensions from titles
  (e.g. ".WAV"), never truncate a title mid-word, verify price/logo
  (official logo file for paid placement; recreated logo = disclose),
  never invent price/features.
- Explainer rules (see APPROVED_STYLE.md, applies to explainers):
  research the actual source first; Problem->Fix->New Problem->Fix
  chain, never rush to title; suspense - problem/question in one
  scene, solution only in next, no spoiler on-screen text; engaging
  second-person opening; fixed Plan step (script mode first, title
  mode after script, before voice) with real-world reference check
  and 8 look steps; Blender only, textured environment/props/motion,
  stills approval when look is new; one continuous clip, gentle
  zoom toward narrated subject keeping surroundings, small bottom
  captions fully visible. Voice: use requested voice if available,
  disclose any fallback (e.g. Piper) - never claim a voice not used.
- Drink/human ads: real promotion needs real human footage +
  product inserts; pure CGI only if one still passes professional
  approval first. No multiple variants before that gate.
- Delivery check: file existing is not delivery - verify it plays,
  audio levels, captions, and package completeness before claiming
  done. If a link/file cannot be verified, say so plainly.

## Studio tools stack (2027-01-01, @codewithnishant reel)
18 tools shown on screen (caption claims 20; 2 unnamed). Full verified
list, licences and when-to-use: STUDIO_TOOLS.md. Ads-relevant: hyperframes
(Apache-2.0, HTML→MP4), remotion (licence-checked), ffmpeg, blender mcp
(GPL-3.0), manim, moviepy, tone.js for coded sound, three.js/R3F +
postprocessing + theatre.js/GSAP + rapier for 3D/physics shots.
LYGIA is noncommercial — reference only for client work. Model alone is
not enough: agent + specialised tools, first draft then hand polish.
