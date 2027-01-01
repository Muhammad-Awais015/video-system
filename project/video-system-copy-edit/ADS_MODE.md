# Ads Mode

Added 2026-12-08. The project now has two modes. The marked explainer
rules in `~/workspace/marked-approved/APPROVED_STYLE.md` are untouched
and still govern explainer videos.

## Explainer mode vs Ads mode

| | Explainer mode | Ads mode |
|---|---|---|
| Job | Teach how a system evolved | Make one product/app desirable in seconds |
| Length | ~85-105 s | 6-30 s (default 12 s) |
| Structure | Problem -> Fix -> New Problem -> Fix, title at end | Hook -> Show -> Detail -> Payoff/logo |
| Scenes | One continuous diorama world | Persistent elements + fast transitions between states |
| Camera | Gentle zoom to subject in context | Dynamic pushes, pops, carousel slides, mosaic zoom-out |
| Text | Small bottom captions, never blocking | Bold kinetic typography is part of the design |
| Audio | Narration first, music under | Beat first; motion pops land on beats; voice optional/short |
| Render route | Blender (3D diorama) | Blender for 3D product/phone; 2D motion-graphics renderer (`src/ads_motion.py`, canvas/`index.html` preview) for card/typography ads where crisp type and exact frame timing matter more than 3D |
| Approval gate | Plan + stills before full render | Style brief (3 concepts, 1 pick, fingerprint, palette) + stills before full render |

Use explainer mode when the viewer must understand a chain. Use ads mode
when the viewer must remember one name, one feeling, one action
("Listen free", "Download", "Shop now").

## Ad formats

1. **App ad** — phone/UI cards, playlist/product cards, feature detail,
   logo payoff. Spotify v1 (Blender phone) and v2 (poster cards) are examples.
2. **Product ad** — hero object (Blender), orbit/push-in, material close-up,
   price/name payoff. Keep surroundings minimal and premium.
3. **Poster color-block** — bold flat colour cards/bars stack and flip;
   best for music, food, fashion, events. Reference: Spotify v2 opening.
4. **Grainy gradient** — dark gradient + film grain + glow shapes;
   best for premium/tech/night moods. Grain must be subtle, type stays crisp.
5. **Phone-first** — device centre, UI bursts out of screen; best when the
   app screen itself is the proof.

## Durations and aspect ratios

- 6 s bumper: hook + logo only.
- 12 s Reel/Short (default): full fingerprint below.
- 15-20 s: add one feature/detail beat.
- 30 s: two features + testimonial/price; do not stretch a 12 s idea.
- **9:16** (720x1280) Reels/Shorts/TikTok — keep key text inside the
  centre 80% width and above the bottom 18% (platform UI zone).
- **1:1** (1080x1080) feed; **16:9** (1920x1080) YouTube/landscape.
  Re-layout per ratio; never crop a vertical master into landscape.

## Structure fingerprint (reusable for any app/product)

Machine-readable copy: `ads-templates/fingerprint.json`.

```text
0.0-2.0s  HOOK     Colour/type/object stack-in on beats. Name or promise visible by 2s.
2.0-6.0s  SHOW     Carousel/orbit: range/variety slides past, hero item pops.
6.0-9.0s  DETAIL   Hero expands to detail/UI/close-up; one feature proved.
9.0-12.0s PAYOFF   Zoom-out/mosaic or hero shot, bold promise, logo pulse, CTA.
```

Persistent element rule: carry one visual thread through every beat
(a coloured line, floating mini-cards, a ring, the product silhouette)
so transitions feel like one clip, not joined slides.

## Motion / transition library

Reusable code: `src/ads_motion.py` (easing, gradients, grain, mock-cover
generator, kinetic type, beat clock). Canvas preview of the same
fingerprint: `projects/spotify-ad/index.html`.

- **Card stack in** — cards enter staggered (~0.15-0.2 s apart) from
  alternating sides, slight rotation settling to 0, `ease_out_back`.
- **Carousel slide** — row translates continuously; centre item scales
  1.0->1.15 with accent outline as it crosses centre. Never stop dead.
- **Pop / scale on beat** — scale 0.9->1.06->1.0 over ~0.22 s, timed to
  the beat grid (state BPM in the plan; default 120-128).
- **Expand to detail** — hero card grows from carousel size to detail
  size while UI/text slide in around it; background darkens.
- **Mosaic zoom-out** — grid of many items scales from >1 to 1 while
  fading in at edges; promise type punches over it.
- **Kinetic type punch-in** — words scale/translate in per word on beats,
  `ease_out_back`, slight overshoot; hold readable >=0.8 s.
- **Camera push / orbit** — in 2D ads simulate with global scale
  1.00->1.08 and small x/y drift; in Blender use a real camera path.
- **Line draw** — accent path reveals by progress (draw-on), then stays
  as the persistent thread, gently undulating.
- **Beat sync** — compute `beat_phase(t, bpm)`; schedule entrances on
  beat boundaries, not arbitrary times.

### Easing rules

- Snappy overshoot for entrances: `ease_out_back` (s=1.4-2.0).
- Smooth travel: `ease_in_out_cubic`. Exits: `ease_in_cubic`, faster
  than entrances.
- No linear motion except progress bars and continuous carousel drift.
- No plain cross-fades as the main transition; fade only for final
  logo blackout or background darkening, combined with scale/motion.
- Nothing static for >0.6 s: drift, pulse, grain, or floating elements
  keep the frame alive.

## Copyright / assets rule

Use original mock covers, made-up names, and original synth music unless
the user supplies licensed assets. Matching a reference's style, rhythm,
palette and structure is the goal — not copying its artwork or song.
Brand names/logos in tests are mockups, not official ads.

## Workflow

1. Study reference (if any): timing, palette, type, transitions.
2. Style brief: 3 concept candidates, 1 recommended pick, structure
   fingerprint, palette with sources. Stop for user pick if asked.
3. Build with `src/ads_motion.py` or Blender; render stills at each beat.
4. Look at stills; fix cropping, readability, logo, safe zones.
5. Render full MP4 (H.264+AAC), verify with ffprobe + sampled frames.
6. Append result and honest limits to `TEST_REPORT.md`.

## Product commercial in Blender (studied 2026-12-08, youtu.be/ungVekxD7ys)
- Mpho Vukea, "Making a Product Commercial in Blender" (8:32): cinematic
  beverage scene, not a finished animated ad — animation is the next step.
- Simple set: product + glass, brick wall, reflective dark table, warm
  hanging bulbs / bokeh, shallow depth of field.
- Lighting is the main lesson: large soft overhead area light, back light,
  background light, right-side key, rim light (~90 deg), blue accent vs
  warm orange. Lower lights to control table reflections.
- Materials: tinted glass, noise texture (scale 7.2) + color ramp into
  roughness, condensation droplets normal map, fluid scaled slightly
  (Alt+S) so it does not coincide with glass geometry.
- Foam/detail: sculpted top, subsurface scattering with yellow tint,
  Voronoi micro-normal detail, label graphics to sell the shot.
- Camera plan for Ads Mode: centered reveal / light sweep, pan up while
  product spins, pour or action shot, macro detail, final hero shot.

## Client intake — ask user first (added 2026-12-08)
Before making any ad, ask the user/client for these. Do not jump to render.
No deadline question.

1. Product: name, flavour/variant, bottle/can/glass, size, clear photos
   (front, side, label close-up).
2. Brand assets: logo file, label design, brand colours, font, tagline.
3. Goal: what viewer should do (buy, remember, visit, order), any offer/
   price/discount/launch.
4. Audience: who it is for, city/country, language.
5. Platform: Reel/TikTok/YouTube/TV, vertical/square/wide, duration.
6. Style: 1-2 reference ads they like + what they like in them, and any
   style they do NOT want.
7. Message in one line: the one main feeling of the ad.
8. Voice / text / music: voiceover or text only, language, music mood.
   If the user does not have voice/music, the system makes the ad with
   suitable original music (and a suitable voiceover if needed) matched
   to product, audience and mood.
9. Use: posting, shop screen, or test only.

After intake: research -> plan -> still look for approval -> full ad.
Template: ads-templates/client-intake.json

## Template library (all approved 2026-12-08)
All 11 candidates approved by user. Library: ads-templates/template-library.json
Show user templates by category (drink/shoes/perfume/watch/tech/app),
user picks one, system replaces product model/label/colours/logo/text/music.
GitHub learnings: GITHUB_TEMPLATE_LEARNINGS.md

## Correction 2026-12-09 — real drink ads, no toy renders
The three Coca-Cola template videos were rejected as toy/cartoon-like:
no human drinking, flat red background, basic bottle/glass/ice.
Research brief: ~/workspace/proactivity/real-drink-ad-research-2026-12-09.md

New gate before rendering any product ad:
1. Classify first: human/lifestyle ad, pure CGI product film, or
   motion-graphics ad.
2. If the reference shows real people drinking/eating/wearing/using the
   product, require real footage or licensed stock for that part.
   Do not substitute a cartoon figure or a bottle-only scene.
3. Show ONE professional still for approval. No still approval = no video.
4. Never render multiple template variants until one look passes.
5. State limits before rendering, not after delivery.
Real drink structure: human moment/meal -> cold bottle + cap fizz ->
pour over ice -> real sip/reaction/sharing -> hero + logo.

## Template audit 2026-12-09
All 11 templates now carry `production_gate` + `gate_note` in
ads-templates/template-library.json:
- blender_safe: #6 exploded shoe, #7 shoe X-ray, #11 app/poster
- blender_possible (still gate first): #4/#5 shoes, #8/#10 perfume/tech
- mixed: #9 (drink splash part follows drink gate)
- needs_real_human_for_promotion: #1/#2/#3 drink templates

## Script-first app/product ad rule (2026-12-09)
Script is most important. Research product, explore app/product, list best
features company claims, actually use/show features on screen, big feature
callouts slide/pop with zoom/pop sounds, light background music that
changes with action, duration as needed (~30s). Dribbble/AI template sites
study: ads-templates/dribbble-watch-and-ai-template-sites.md

## STRICT REAL-ASSET RULE (2026-12-09)
No made-up blue boxes/mock templates as final ad. Explore real product/app
by hand. For app ads: user logs in / connects account, use real screenshots/
screen recording/real covers. If product photo/footage needed, ASK user,
they will provide. Real assets first, then script, then edit.

## Think yourself rule (2026-12-09)
User will not specify every detail every time. Agent must think, research,
innovate, bring creativity different from previous ad. Use all skills
(research, browser, editing, captions, music, Blender, documents) except
video-generation skill. Background/music/animation chosen per product/scene.

## Image-first + exploded-parts rule (2026-12-09, shoe/Adidas feedback)
User taught with a reference pic: do not animate a weak single photo.
1. Use the prompt libraries first to generate good product pics — as
   many as the ad needs (hero, macro sole/knit/grip, exploded, lifestyle
   hero), not only one. Then animate those pics.
2. Strong template: product bursts through a phone screen (screen
   cracks, product comes out toward viewer), then its qualities are
   highlighted one by one. 5-15s is fine for this shape.
3. Maximum reveal: open the product layer by layer (exploded view, like
   the watch ad) and label each part with its quality/spec — the shoe
   version of phone/watch RAM/storage callouts (laces=secure fit,
   upper=breathable, insole=comfort, midsole=energy return, outsole=grip).
4. Only highlight qualities the company actually claims (e.g.
   long-lasting/strong only if claimed) — research claims first.
5. Agent figures out per product what to highlight; user will not
   specify this every time.
Test: projects/adidas-ad/ (15s burst-through-phone + exploded layers),
delivered 2026-12-09, user verdict pending (he will compare with the
original Adidas ad).
