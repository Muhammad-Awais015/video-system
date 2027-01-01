# MOTION PLAN — Diesel Pile Hammer
### Why the first video looked still, and what must move in every scene

## 1. Diagnosis first (measured, not guessed)

I measured the rejected video `output/diesel-pile-hammer-final.mp4` before
writing any plan.

- Scene 3, frames at 22 s vs 26 s vs 30 s: mean pixel difference **0.27,
  0.01, 0.27** (0–255 scale). That is a still image. The user was right.
- The later render `projects/diesel-pile-hammer/video/scene-03.mp4`
  (which *does* have keyframes in `blender/build_scene.py`): frames at
  1 s vs 5 s vs 9 s differ by only **0.35**. But frames *inside* one
  cycle differ: 0.2 s vs 1.0 s = **2.22**, 0.2 s vs 2.0 s = **2.21**.
  So motion existed — but only inside a 1.0-second loop that repeats
  exactly. Sampled once a second, every frame looks the same.

### Root causes — five of them, all must be fixed together

1. **Perfectly periodic motion, no progression.** Ram rose and fell once
   a second, 10 times, returning to exactly the same pose. Pile sank
   only 0.15 per hit — invisible at this framing. The eye sees a loop,
   not a story. *Fix: fewer, bigger blows (3 in 10 s, not 10), each
   blow leaves a visible permanent change — the pile is lower after
   every hit, and it never goes back up.*
2. **The moving object filled the frame.** The ram is a 1.2-unit cube
   and the CLOSEUP camera sat at (3, −4, 2.5). At rest the cube already
   fills most of the frame; when it rose to Z 6.0 it was mostly cropped
   out of frame, so the visible change was tiny (max diff 2.2).
   *Fix: pull the camera back until the ram's full travel (rest → top)
   is inside the frame, with headroom. A moving object must be seen
   moving, not leaving the picture.*
3. **LINEAR interpolation — constant speed.** The old code forced every
   keyframe to LINEAR. A hammer does not move at constant speed: it
   accelerates as it falls (ease-in) and decelerates as it rises
   (ease-out). Constant speed reads as a sliding box, not a blow.
   *Fix: ease-out on the rise (fast start, slow at the top), ease-in
   on the fall (slow start, fast at impact), plus a 2-frame impact hold.*
4. **Camera never moved.** Not one camera keyframe in any scene.
   In the reference videos the camera is always moving: pull-back as
   the nail grows, tracking the falling block, pushing in on the cutaway.
   A still camera + a looping object = a still image with a flicker.
   *Fix: every scene has camera keyframes — slow push-in, pull-back,
   or track — even if the objects were still, the frame would change.*
5. **No secondary motion, no impact event.** No flash on the blast, no
   dust, no shake, no figure reacting, no water flowing. A blow with
   no visible consequence is not a blow.
   *Fix: every impact has a flash (small orange sphere, scale 0.1 →
   1.0 in 3 frames, fade in 6) and the pile visibly sinks on that
   exact frame.*

### The motion rule for every scene from now on
- Something must change **permanently** in every scene (scale, height,
  position, water level) — never return to the exact starting pose.
- The moving object must be **fully inside the frame** at both ends of
  its travel.
- Every move has an **easing**: ease-in = accelerating (falls, drops),
  ease-out = decelerating (rises, pull-backs), ease-in-out = camera.
- Every scene has **camera keyframes**.
- Proof for every scene: frame at start vs frame at end must differ by
  **mean pixel difference > 5** (the old video scored 0.27), and the
  moving object's centre must move **> 100 px** between its two extremes.

Real voice timings (from `projects/diesel-pile-hammer/timings.json`,
Piper voice — the video follows the voice, not the 12 s estimates):
S1 15.33 s, S2 5.92 s, S3 10.38 s, S4 6.04 s, S5 8.96 s, S6 12.33 s,
S7 13.08 s. Total 72.18 s. Motion below is timed to these, and to the
narration words inside each scene.

---

## 2. Scene-by-scene motion plan

### Scene 1 — An Ordinary Nail, 100x Bigger (0.00–15.33 s, on-screen "100x")
Narration: "What if I tell you — you have to drive a huge steel pile,
not a small nail. And not into soft wood. Deep into the firm earth…
What would you do?"
- **What moves:** (a) The hammer taps the small nail 3 times: hammer
  Z 1.2 → 0.6 → 1.2, 0.3 s per tap, ease-in down, at 1.0 s, 2.0 s, 3.0 s
  ("not a small nail" / "not into soft wood"). Nail sinks 0.05 per tap.
  (b) 4.0–9.0 s, on "huge steel pile": the pile scales 0.1 → 1.0,
  ease-out (fast start, slow finish), 5 s — the growth itself is the
  spectacle. (c) The little hammer stays small beside it, visibly
  useless at the end.
- **Camera:** close-up on the nail (3, −4, 2.5) for the taps, then a
  fast pull-back to wide (7, −9, 6) during the 5 s growth, ease-in-out.
  The frame must widen as the pile grows, or the pile leaves the frame.
- **Proof:** frame at 0 s (small nail, close-up) vs frame at 15 s
  (giant pile, wide shot) — pile height in frame goes from ~30 px to
  ~500 px. Pixel diff target > 20.

### Scene 2 — Drop Something Heavy (15.33–21.25 s, 5.92 s, "Just drop it.")
Narration: "You lift a huge iron block, and drop it onto the pile.
Gravity does the work. The pile sinks a little."
- **What moves:** One single drop, not a loop. Block rises slowly
  0–2.0 s (Z 1.0 → 5.0, ease-out, the lift is the work), holds 0.3 s,
  then falls 2.3–2.8 s (Z 5.0 → 1.0, ease-in, accelerating — gravity),
  impact at 2.8 s: flash + pile sinks 0.4 in one frame and stays down.
  Then the block rises again *slowly*, 3.0–5.9 s (Z 1.0 → 5.0, linear
  slow — the winch is the problem, and slowness is the point).
- **Camera:** side view, tracking the block down: camera Z follows the
  block from 4.0 to 2.0 during the fall, then holds on the slow winch.
- **Proof:** frame at 0 s (block low) vs 2.5 s (block high, falling) vs
  5.9 s (block high again, pile 0.4 lower than at 0 s). Pile top Y in
  frame must be lower at the end than at the start.

### Scene 3 — Blast It Up From Inside (21.25–31.63 s, 10.38 s, "Blast it up.")
Narration: "Split the block in two — a ram on top, an anvil on the
pile — and blast the ram back up from inside. No winch. No waiting.
It flies up on its own, and falls again."
- **What moves — 3 blows only, each tied to a word:**
  - 0.0–2.5 s, "Split the block in two": the block *splits* — ram
    slides up 0.8 and anvil stays, a visible gap opens between them.
    Ease-out.
  - Blow 1 at ~3.5 s ("blast"): flash between ram and anvil, ram
    2.6 → 5.4 in 0.45 s (11 frames, ease-out), hold 0.15 s at top,
    fall 5.4 → 2.6 in 0.25 s (6 frames, ease-in), impact hold 0.08 s,
    pile sinks 0.25, flash.
  - Blow 2 at ~6.5 s ("flies up"): same, pile sinks another 0.25.
  - Blow 3 at ~9.0 s ("falls again"): same, pile sinks another 0.25.
    Total pile sink 0.75 — visible against the fixed guide rods.
  - Between blows the ram *rests*. The story is in the blows, not in
    a loop.
- **Camera:** close-up cutaway, pulled back to (4.5, −6.5, 3.5) so the
  ram's full travel (Z 2.6–5.4) is inside the frame with headroom.
  Slow push-in over the whole 10 s (camera moves ~0.8 closer,
  ease-in-out) — the frame tightens as the blows land.
- **Proof:** frame 0 s (ram rest, pile tall) vs 3.8 s (ram at top,
  flash) vs 10 s (ram rest, pile 0.75 lower). Ram centre Y must differ
  by > 150 px between top and rest frames; pixel diff start vs end
  > 5 (pile is lower, camera is closer).

### Scene 4 — Guide It Straight (31.63–37.67 s, 6.04 s, "Guide rods.")
Narration: "Guide rods on either side. Now the ram can only move up
and down — straight onto the pile, every time."
- **What moves:** (a) 0–1.5 s: the two guide rods *slide down into
  place* from above (Z +3 → final, ease-in), one after the other.
  (b) 1.5–6.0 s: two blows like Scene 3, but the ram now slides
  *exactly* vertical — no sideways drift at all (that is the point:
  before, it could miss; now it cannot). Pile sinks 0.25 per blow.
  (c) The figure steps 0.5 to the side at 4.5 s and watches — a small
  secondary motion that proves the scene is alive.
- **Camera:** close-up on the rods, slow track down following one fall,
  then hold on the figure.
- **Proof:** frame 0 s (no rods, ram rest) vs 6 s (rods in place, pile
  0.5 lower, figure moved). Rods present at end, absent at start.

### Scene 5 — Look at a Car Engine (37.67–46.63 s, 8.96 s, "A car engine.")
Narration: "Look at a car engine. Petrol, and a spark plug. A tiny
explosion inside the cylinder, pushing the piston — over and over,
all by itself."
- **What moves:** Cut to a cutaway engine cylinder (new set, same
  diorama table). Piston cycles 3 times: down fast on the spark
  (ease-in, 0.3 s), up slow (ease-out, 0.8 s). Each down-stroke has a
  spark flash (tiny white-yellow sphere at the plug, 2 frames) and the
  piston *stays* lower each time? No — a piston returns; the
  progression here is the *idea* transferring: at 6.5 s the camera
  cuts back to the pile hammer, and the ram now moves on the same
  rhythm as the piston (one blow, same timing as the last piston
  stroke). The cut itself is motion.
- **Camera:** cutaway inside the cylinder (camera inside the cutaway,
  close), then a hard cut at 6.5 s to the hammer cutaway — two cameras,
  two framings, never a held still.
- **Proof:** frame 0 s (piston up) vs 2 s (piston down, flash) vs 8 s
  (back at the hammer, ram mid-fall). Three different framings.

### Scene 6 — Swap the Fuel (46.63–58.96 s, 12.33 s, "No spark.")
Narration: "Swap the petrol for diesel. As the ram falls, it squeezes
the air trapped underneath — so tight, so hot, that the diesel lights
itself. No spark plug. No outside ignition. No explosives to load."
- **What moves — slow motion, the only slow scene:** (a) 0–3 s: the
  spark plug *lifts out* and moves aside (Z +1.5, ease-out), the
  bulky ignition box slides off-frame. (b) 3–9 s: one single fall in
  slow motion — ram 5.4 → 2.6 over 6 s (ease-in, accelerating even in
  slow motion), and as it falls the trapped air *glows*: an orange
  sphere under the ram scales 0.3 → 1.0 and brightens from pale yellow
  to orange-red, tied to the ram's height. (c) 9–10 s: flash — diesel
  ignites, white-orange flash sphere scales to 1.5 in 3 frames, ram
  blasts back up. (d) 10–12.3 s: ram rises, ease-out.
- **Camera:** slow-motion cutaway, very slow push-in the whole scene
  (camera moves 1.0 closer over 12 s) — the slowness is the point, the
  camera creep makes it feel tense, not still.
- **Proof:** frame 0 s (plug in place, air dark) vs 8 s (plug gone,
  air glowing orange, ram halfway down) vs 12 s (ram up, flash faded).
  The glow colour must change measurably (mean red channel rises).

### Scene 7 — The Cycle, and the Title (58.96–72.04 s, 13.08 s, "THE DIESEL PILE HAMMER")
Narration: "Drop. Compress. Inject. Ignite. Rise. Forty times a
minute, the blast drives the pile down — and throws the ram back up
to do it all again. Congratulations, you have just reinvented the
diesel pile hammer."
- **What moves:** One clean full cycle, slow at first then at speed:
  0–6 s, one slow cycle (drop 1.5 s, compress 1.5 s, inject 1 s,
  ignite flash, rise 2 s) with the on-screen words changing per beat;
  6–11 s, three fast cycles (1.5 s each), pile sinking 0.25 per cycle
  — total sink 1.0 over the scene, the pile visibly disappearing into
  the ground; 11–13 s, camera pulls back to the wide hero shot, title
  appears, ram rests. (Real footage cut is a post step, not Blender.)
- **Camera:** slow-motion cutaway for the slow cycle, then a pull-back
  to wide (7, −9, 6) for the hero shot, ease-in-out.
- **Proof:** frame 0 s (pile tall, ram up) vs 13 s (pile 1.0 lower,
  wide shot, title text). Pile top Y in frame must be lower at the
  end, and the framing must be wider.

---

## 3. What the full-video motion workflow should be (my own steps)

Not the old 5 steps. Motion is designed first, then everything else
serves it:

1. **Reason first (this file).** Watch the reference, measure the old
   video's pixel diffs, name every root cause before writing code.
   No keyframes until the plan says what moves, when, and how it is
   proved.
2. **Blockout + framing check (1 scene, 1 frame each).** Build the
   objects, render ONE frame at the rest pose and ONE at the extreme
   pose, and check both are inside the frame. If the moving object
   leaves the frame, pull the camera back *before* animating.
   (This is the Blender MCP / 3D-Agent loop: blockout → inspect →
   fix only the failed item.)
3. **Motion proof (1 scene, full).** Animate one scene with real
   easing, render it, extract start/mid/end frames, measure pixel
   diffs and object displacement. Only when a scene proves it moves
   do you copy its motion pattern to the other scenes.
4. **Per-scene motion, from the plan.** Each scene gets its own
   keyframes from Section 2 — never copy Scene 3's loop to every
   scene, because every scene's motion is different (growth, drop,
   blow, guide, piston, slow fall, cycle).
5. **Camera pass.** Add camera keyframes to every scene after the
   object motion is proved. Camera moves slowly (push-in / pull-back /
   track), ease-in-out, never faster than the objects.
6. **Secondary motion + impact pass.** Flash on every blast/ignition,
   pile sink on every impact, figure or water reacting once per scene.
   No impact without a visible consequence.
7. **Render + measure.** Render all scenes, then measure: pixel diff
   start vs end per scene (> 5), object displacement (> 100 px),
   duration vs voice. Any scene below the threshold is re-animated,
   not shipped.
8. **Combine + captions.** Only after motion is proved. Captions are
   the last layer, never a substitute for motion.

## 4. What still does not move (honest, after this plan)
- The figure is a static stretched sphere on Blender 4.0 (capsule is
  4.1+). It can step sideways (Scene 4) but cannot walk or bend.
- Water, dust and smoke are not in this plan — the flash sphere is the
  only effect, by design, to keep the proof simple.
- The "hard cut to real footage" at the end of Scene 7 is not a Blender
  motion; it is an edit step after combining.
