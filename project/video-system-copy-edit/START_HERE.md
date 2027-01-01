# START HERE - Video System (FINAL package, 2026-12-14 FINAL)

> FINAL zip note: render media (output/, reference-ads/ videos) is NOT inside the final zip; lists below describe the working folder. Scripts/docs/templates are included. Reference = quality bar only, never copy same-to-same.

## Watch these first (in output/)
1. `output/spotify-real-ad-v2.mp4` - 26s vertical. Real Spotify covers, clean black, thin 3D brick flow, centre song into Now Playing, mosaic "Millions of songs".
2. `output/chatgpt-ad-v3.mp4` - 28s vertical. Desktop dashboard, idea cards burst out of the screen, feature demos, converge back.
3. `output/adidas-ad-v2.mp4` - 20s vertical. Empty phone screen cracks, shoe bursts out, sole macro, layers separate with quality labels, snap back to hero. Images are converted into animation, not pasted in.
4. `output/jellyfish-ad-v4.mp4` - 30s vertical. Virginia Adistar Jellyfish by Pharrell, full ad path in one continuous ocean clip: hook, intro, macro, feature callouts, element-by-element split (one beat), reassemble, hero $300 / SHOP NOW. Animation style approved by user; v4 verdict pending. Supersedes Jellyfish v2/v3, which are not in output/.
5. `output/river-water-v4-small.mp4` - marked approved explainer style: one continuous Blender clip, gentle zoom to subject in context, small bottom captions.

## Rules added since the morning package
- Element-by-element animation (proper assembled product first, then layer-by-layer split, each feature label as that element moves, then reassemble, one continuous clip) is approved as ONE beat inside the full ad path - hook, intro, macro, features, split, reassemble, hero/price/CTA. Animation approved is not ad approved; never end the ad on the split.
- Applying a new correction must not neglect everything taught before. Combine all rules at once.
- Every product is different. Do not copy a fixed burst/layers sequence onto every ad; figure out what fits that product.
- Generate as many good product pictures as needed (check prompt libraries), then convert the concept into actual animation showing the action happen. Never paste finished images in as the ad.
- Highlight only qualities the company actually claims, part by part where that fits.
- At every step, small or big - choosing prompts, making images, building animation, music, background, text - use proper reasoning, think step by step, do not jump to a conclusion.
- Blender reference skill packs added: arjun988/blender-skills (94 skills, MCP, blender-director) and el4cteo/blender-skills (28 skills, UV/PBR/rigging/animation/simulations/QA), plus Skills-Hub registry. See BLENDER_AI_LEARNINGS.md and SKILL.md.
- Campaign layer added: src/campaign.py, GITHUB_PAID_ADS_SKILLS.md.
- Beyond Tahir resources and audit added: BEYOND_TAHIR_RESOURCES.md, RESOURCE_AUDIT.md (unverified links are marked as unverified there).

## Rules added in v5 (evening, 2026-12-09)
- Storyboard approval gate (mr.pynk motion-graphics-as-code pattern): idea + logo/brand assets -> full brief -> numbered storyboard -> approval -> animation built as code -> local render, no video model/credits needed.
- Minimum quality bar for EVERY reel: fluid continuous motion, morph/match transitions, parallax floating cards, smooth easing, clean typography, glow/pill/card language (sunieo.ss7 spec-film level). Better allowed, less not allowed. Below the bar = fix and re-render, do not deliver. Whoever uses this skill (Claude Code or any agent) must meet this bar.
- After the video, also deliver 2-3 loop GIFs (as many as comfortable) from the best parts: hook, clearest feature demo, element split/reassemble, hero, big readable text, clean loop.
- `AGENT_PROMPT.md` is the ready-to-copy prompt to give Claude Code / any agent with this project. Replace the brackets with the product details.

## How the system works (algorithm)
Intake -> research + explore the real product/app fully -> best claimed features -> production gate -> SCRIPT FIRST -> numbered storyboard approval -> hero still approval -> build/edit/captions/sound in one continuous flow -> render -> QA against minimum quality bar -> final MP4 + 2-3 best-part GIFs.
Background, colours and music are matched to each product/app; never repeat the same template, background or music across ads. Each ad needs its own idea.
Full detail: PROJECT_FORMAT_AND_ALGORITHM.md, ADS_MODE.md, SKILL.md.

## Honest limits
- No real API key is included. Copy `.env.example` to `.env` and add your own key locally.
- Real human/lifestyle drink promotion needs real footage; Blender inserts only. See gate in ADS_MODE.md.
- Rejected ads (shoe v1, tu-tu music versions) are not in output/.


## Rules added in v6 (after v5 was packed)
- If the user did not give necessary/important info (assets, goal,
  audience, platform, price/offer, brand), ask for it before
  rendering instead of guessing.
- Output is the full ad package, not only the video: video cuts,
  GIFs, thumbnail, headline options, caption/body copy,
  hashtags/tags, CTA text, product details/price/offer, audience
  suggestion, platform specs, captions file, logo, landing/UTM
  suggestion, sponsored disclosure if needed.

## FINAL rules (2026-12-12)
Real photos/logo/features only, no icon templates. 3D preference,
2.5D minimum with depth, flat 2D only if unavoidable. Starter +
ending frames, animate action between them element by element, one
continuous clip. Music ~30%: light proper music, different every
ad, plus animation-matched SFX (pop/slide/glass break). Retention
pacing: slow start then explosive flow, or explosive hook; beat
every 3-5s. Minimum quality bar sunieo.ss7 level; designer-surprise
standard (3-4 days hand work, not AI-looking). AD_STUDY.md
techniques baked in. Full output package + 2-3 best-part GIFs.
Ask for missing important info. See SKILL.md FINAL section.

## Update 2026-12-13
Read SKILL.md "FINAL CONSOLIDATED RULES" first. Complete package incl. pictures/cuts/.srt is mandatory; dismantle hero-match slow-open/fast-close rule applies to every product.

## Reference ads (2026-12-13)
Start by watching `reference-ads/` (two reference ads + contact sheets +
REFERENCE_QUALITY.md). That is the quality bar every new ad must match
or beat, with the complete client output package from SKILL.md.

## FINAL (2026-12-14)
Project finalized. Read SKILL.md "FINAL CONSOLIDATED RULES
(2026-12-14)" first - it supersedes earlier contradictions.
Transitions: varied morph variants, never repeated, never
tukde/overlap/sticking; flip/side minimal. Reference ads are a
quality bar only, never to copy same-to-same; every ad comes from
that product/company/features. Complete client package mandatory.
