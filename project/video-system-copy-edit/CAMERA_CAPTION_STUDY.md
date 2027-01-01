# River Video — Camera & Caption Study (Step 1 only)

Date: 2026-12-08. No Blender/combine code was edited and no video was rendered for this study.

User corrections this study implements:

1. Camera must learn when to zoom in/out like the original — not too zoomed out.
2. Show the subject, but not ONLY the subject. Gentle zoom a little toward the
   buckets/mechanism so the viewer sees how it works, with context still in frame.
3. Captions move to the BOTTOM, small, completely visible. The old big centre
   captions block the view. **This overrides the old centre-keyword rule.**
4. The video must be ONE continuous clip, not pieces / a combination of clips.
5. Think step by step (below).

## 1. Evidence — what was actually looked at

- Original: `~/workspace/user/media_library/video/76/7652af81104b493a6f5d008a725369aa0213f9123c44843b28cda129f9b05f80.mp4`
  — 368×368, 30 fps, 95.24 s.
- Ours v3: `~/workspace/your_files/river-water-final-v3.mp4` — 720×720, 24 fps, 105.50 s.
- Frames extracted with ffmpeg every 2 s to `/tmp/camstudy/`:
  original 48 frames (`orig/f001.jpg`…`f048.jpg`, t≈0–94 s) + contact sheet
  `/tmp/camstudy/orig_sheet.jpg` (8×6); v3 53 frames (`v3/f001.jpg`…`f053.jpg`,
  t≈0–104 s) + contact sheet `/tmp/camstudy/v3_sheet.jpg` (8×7).
- Both contact sheets were viewed in full, plus larger individual frames:
  original at t = 2, 10, 20, 30, 45, 60, 75, 88 s and v3 at
  t = 7, 20, 34, 47, 61, 77, 95 s (`/tmp/camstudy/big/`).
- Cut check (ffmpeg scene detection): at threshold 0.4 neither video has a hard
  cut; at the much more sensitive 0.18 the original has exactly **one** flagged
  instant (t = 79.2 s, the waterwheel appearing) and v3 has none. So the
  original really is one continuous camera move over one diorama, and v3's
  "pieces" feeling does not come from literal cuts — see §3.

Beat timings used (from `projects/river-water/timings.json`, cumulative):
0, 13.89, 27.83, 40.40, 54.67, 68.63, 86.00, 105.49 s.
At 24 fps that is frames 1–333, 334–668, 669–970, 971–1312, 1313–1647,
1648–2064, 2065–2532 (2,532 frames total).

## 2. Findings — how the original camera behaves

Step by step, from the 2-second samples:

1. **Ground fills the frame; there is almost no sky.** The camera looks down at
   roughly 45–65° (high oblique). In nearly every original sample the diorama
   surface occupies 90–100% of the frame. No horizon, no empty background band.
2. **It is medium / medium-close, not wide.** The mechanism of the moment
   (channel mouth, bucket pair, trough, pulley, tube loop, waterwheel) typically
   occupies ~35–70% of frame width. A bucket is big enough to see its hoops and
   the rope. Examples: t=10 s two buckets centre-frame on the dry field;
   t=20/30 s trough runs diagonally corner-to-corner with one large bucket;
   t=60 s top pulley + bamboo-tube loop fill the diagonal; t=75/88 s the
   waterwheel alone is ~60–75% of frame height.
3. **But context is never fully lost for long.** River edge, rock, crop rows or
   field edge stay visible at one side, so you always know where the mechanism
   sits. The very tight shots (e.g. t=45 s bucket in the river) are brief beats
   inside a move, not the resting framing. This matches the user's "subject,
   but not ONLY subject" — we should sit slightly wider than the original's
   tightest moments (see zoom caps in §4).
4. **The camera never stops and never resets.** Between consecutive 2 s samples
   the viewpoint has always travelled: pan along the trough, tilt down to the
   river, orbit part-way around the wheel, push in on the buckets, pull back to
   reveal the next device. New devices (trough, wheels, tubes, waterwheel)
   appear/build **in the same diorama while the camera is moving**, so a beat
   change reads as "the camera took us to the next idea", not "a new clip".
5. **Zoom rhythm per idea: arrive medium → push in a little while it works →
   pull back / travel on.** Wide establishing framing is rare and brief
   (e.g. t≈68–72 s, a pull-back over river+field just before the waterwheel,
   and the final t≈90–94 s pull-back). The resting state is the closer framing.
6. **Angle changes are large in the original** (it orbits enough that the river
   swaps sides). We should NOT copy that part: keeping our river-left /
   field-right geography stable is clearer. Borrow the distance rhythm and the
   continuous travel, limit orbit to ~10–20° per beat.
7. **Original captions are tiny.** One small white word at a time near centre,
   roughly 12–15 px tall on its 368 px frame (≈3–4% of frame height), thin
   outline, no box, never covering the mechanism. The user wants ours at the
   bottom instead — same small scale, new position (§5).

## 3. v3 faults (from the v3 sheet + big frames)

1. **Locked-off wide shot for the whole video.** All 53 samples show essentially
   the same framing: whole island, house top-right, river left, ~30–35% of the
   frame is empty pale sky. The camera does not meaningfully zoom in or out, pan,
   or follow anything between t=0 and t=104 s.
2. **Subject is far too small to read.** At t=34 s the trough is a thin line;
   at t=61 s both pulley wheels together are a small detail in the middle
   distance; buckets are a few pixels. The viewer cannot see *how* anything
   works — exactly the user's complaint. Mechanism ≈5–15% of frame width,
   versus 35–70% in the original.
3. **Captions block the picture.** Yellow text sits centre / upper-third,
   roughly 45–55 px tall on 720 (measured ≈30 px on the 480 px stills),
   spanning 60–85% of frame width ("A wooden trough.", "Wheels from wells.").
   The final two-line "THE WATERWHEEL / CHAIN PUMP" covers the wheel itself
   (t=95 s). One static phrase is held for the whole beat.
4. **It feels like pieces even though there are no hard cuts.** Because the
   camera never travels, each beat change is just props + caption popping in a
   static wide shot. Nothing carries the eye from one idea to the next, so it
   reads as 7 stills-with-motion stitched together, not one continuous clip.
5. **No reveal / no payoff framing.** The waterwheel — the title device — gets
   the same distant framing as everything else instead of a hero push-in
   followed by a final pull-back.

## 4. Camera plan — one continuous move, 7 beats

### Rules for the whole clip

- **One scene, one camera path, one render.** A single camera + target rig
  keyframed across all 2,532 frames. No per-scene cameras, no cuts, no fades,
  no title card. Props for the next beat appear/build (grow, slide in, fade in
  via material) *while the camera is travelling*, preferably entering from the
  frame edge the camera is moving toward.
- **Zoom scale** below is linear scale relative to v3's wide framing = 1.0×
  (1.7× ≈ camera distance 59% of v3's at the same focal length; prefer dolly +
  target move, keep focal length constant so perspective doesn't pump).
- **Working range 1.25×–1.85×.** Never rest at 1.0× (v3's fault), never exceed
  ~1.85× (that is where it becomes "only the subject" and context is lost).
  Mechanism should occupy ~35–55% of frame width, with river edge or field edge
  still visible on at least one side.
- **Tilt down more than v3:** elevation ~40–55° looking down, ground filling
  ≥90% of frame, sky ≤10% (only in the final pull-back). Removing v3's empty
  sky band is half the perceived zoom.
- **Gentle speed:** zoom change ≤ ~0.35× over any 8 s (≈4%/s), eased in/out
  (Bezier), no linear robotic moves, no sudden stops. Camera is always drifting
  at least slightly, even during a "hold" (slow 2–3% push or 3–5° arc).
- **Transitions are travel, not cuts:** the last 1.5–2.0 s of each beat is the
  camera easing toward the next beat's start framing; the first ~1 s of the
  next beat continues the same move at the same velocity. Beat boundaries
  (13.89 / 27.83 / 40.40 / 54.67 / 68.63 / 86.00 s) must be invisible — if you
  freeze either side of a boundary, framing differs only slightly.
- **Compose for bottom captions:** keep the action in the upper ~85% of frame;
  the bottom ~15% (≈108 px) is the caption zone (§5). Aim the camera target
  slightly above the mechanism so nothing important sits under the text.
- Geography stays fixed: river left, slope/trough diagonal centre, high field
  + house right. Orbit ≤10–20° per beat, never flip sides.

### Per-beat plan

**Beat 1 — Channel (0.00–13.89 s, frames 1–333)**
- Start (f1): 1.25× medium-wide, river left third, bank/gap centre, low field
  right; house just visible top-right for place. No sky band.
- Push (f1–240, 0–10 s): gentle push to **1.55×** on the gap/channel mouth as
  water flows in; slight pan right following the water into the low field.
  Channel + spreading water ≈45% of width, river edge still in frame left.
- End / transition (f241–333, 10–13.89 s): ease back to 1.40× and pan/tilt up
  toward the dry high field as narration asks "what if your field is higher?" —
  this move *becomes* Beat 2's opening. No cut at 13.89 s.

**Beat 2 — Hand-carry buckets (13.89–27.83 s, frames 334–668)**
- Start: exactly where Beat 1 ended (1.40×, high field + slope).
- Push/track (f334–560): push to **1.70×** and track the figure+bucket up the
  slope (pan up-right), bucket pair clearly readable (~15–20% of width each,
  figure + slope + field edge = the ~50% subject group). This is the user's
  "gentle zoom a little to the buckets so viewer sees how they work".
- Hold (f561–620): near-hold at 1.65×, slow drift, figure pours / returns —
  repetition reads as tiring because we are close enough to see it.
- End / transition (f621–668): ease to 1.50×, pan down-left toward the river
  end of the slope where the trough will appear.

**Beat 3 — Wooden trough (27.83–40.40 s, frames 669–970)**
- Start: 1.50×, trough diagonal from lower-left (river) to upper-right (field),
  built/appearing during the Beat-2→3 travel.
- Push/track (f669–900): push to **1.75×** following the single bucket up the
  trough (pan up-right along the diagonal). Trough+bucket ≈55% of width;
  river visible at start of the move, field edge at the end — context handed
  over, never both lost.
- End / transition (f901–970): settle 1.60× at the top of the trough, slight
  pull-back so several buckets can enter frame for Beat 4.

**Beat 4 — Several buckets, too heavy (40.40–54.67 s, frames 971–1312)**
- Start: 1.60× at trough top, figure + rope.
- Push (f971–1180): the closest resting framing of the video, **1.85× max**,
  on the line of full buckets + straining figure; slow pan down the line of
  buckets so weight/quantity is visible. Still keep trough rails + a strip of
  field/river at one edge (not buckets-only).
- End / transition (f1181–1312): ease out to 1.55× and pan to take in the
  embankment top where the large pulley wheel will stand.

**Beat 5 — Pulley wheels (54.67–68.63 s, frames 1313–1647)**
- Start: pull to **1.45×** — this beat needs the widest framing since Beat 1,
  because the idea is a *system*: both wheels + rope loop must be in frame
  together at least once (f1313–1420).
- Push (f1421–1580): push to **1.70×** toward the lower wheel / jammed bucket
  as buckets stick; rope loop still crossing the frame diagonally.
- End / transition (f1581–1647): ease to 1.55×, pan up the loop toward the top
  wheel, where bamboo tubes replace buckets during the travel.

**Beat 6 — Bamboo tubes / chain pump (68.63–86.00 s, frames 1648–2064)**
- Start: 1.55×, tube loop diagonal, top wheel upper-right.
- Push/track (f1648–1960): push to **1.75×**, slow pan following tubes up and
  tipping at the top, then drift back down the returning side — one slow
  camera loop echoing the rope loop. Tubes individually readable; trough +
  field edge retained.
- End / transition (f1961–2064): ease out to 1.50× and pan/tilt down-left to
  the river itself ("Look at the river itself") — camera leaves the hand-crank
  and finds the stream, setting up the wheel. No cut at 86.00 s.

**Beat 7 — Waterwheel (86.00–105.49 s, frames 2065–2532)**
- Start: 1.50× on the stream where the wheel stands/builds during arrival.
- Hero push (f2065–2320): push to **1.80×**, wheel ≈50–60% of frame height,
  bamboo tubes + channel beside it visible, river at bottom, field edge right.
  Slow 10–15° arc so the wheel's depth/rotation reads.
- Final pull-back (f2321–2532, last ~8.8 s, easing out over final ~4 s):
  pull back to **1.25×** medium-wide — wheel + channel + fields + house in one
  frame, sky ≤10% — and hold with a barely-there drift to the end. This is the
  only deliberate "wide" since Beat 1 and it is the payoff, matching the
  original's closing pull-back (t≈90–94 s). Still closer than v3's 1.0×.

## 5. Caption plan (overrides old centre rule)

- **Position:** bottom-centre, always. Baseline 36–48 px above the bottom edge
  of the 720×720 frame (5–6.5% safe margin); caption block occupies the bottom
  ~15% zone that the camera plan keeps clear of action.
- **Size:** 28–32 px font on 720 (≈4–4.4% of frame height — same small scale as
  the original's captions, ~40% smaller than v3's). One line preferred, two
  lines maximum, line-height ~1.15×.
- **Completely visible:** max text width 85% of frame (612 px), centred, wrap
  rather than shrink/clip; check the longest line ("THE WATERWHEEL CHAIN
  PUMP" ≈ 430 px at 30 px bold — fits on one line; if not, wrap to two lines,
  never let it touch the edges). Safe margins: ≥54 px left/right, ≥36 px bottom.
- **Style:** white bold sans, 3–4 px black outline **or** semi-transparent black
  box (padding ~8 px vertical / 14 px horizontal, rounded corners) — pick one,
  not both heavy. No yellow, no centre placement, no full-sentence walls:
  short phrase per beat (existing on-screen texts are fine at this size).
- **Timing:** fade/slide in over ~6 frames at beat start, out over ~6 frames
  before the next — caption change must not feel like a cut either. Keep the
  same bottom position for all 7 beats so the eye never hunts.

## 6. What "done" looks like for the next step (checklist)

- [ ] Single timeline render; freeze-frames either side of 13.89 / 27.83 /
      40.40 / 54.67 / 68.63 / 86.00 s show near-identical framing (no jump).
- [ ] Every 2 s sample differs in framing from the previous (camera always
      travelling); no sample rests at v3's 1.0× whole-island wide.
- [ ] Buckets/tubes readable at Beats 2, 4, 6 (mechanism 35–55% of width)
      with river or field context still visible.
- [ ] Sky ≤10% of frame except final pull-back; ground fills the frame.
- [ ] Captions bottom-centre, 28–32 px, fully inside safe margins, action
      clear of the bottom 15%.
