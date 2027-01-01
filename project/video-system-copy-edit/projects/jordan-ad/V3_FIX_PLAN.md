# Jordan 6 Retro — v3 Fix Plan (ready, not started)
Date: 2026-12-12. Status: awaiting user choice — Jordan v3 with these fixes, or next product.
Rule: NO full render first. Still-approval gate first (3 stills), user approves look, then full ad.
No finalize/repack of project without user asking (standing gate).

## Honest v2 state (checked in render_v2_blender.py)
- Shoe is procedural lofted geometry in Blender (not imported, not a scan) — capsule/blockout read is real.
- Delivered render was Eevee (TAA 8, bloom on, GTAO/SSR off) — soft, grain/fireflies, harsh floor shadow.
- A Cycles path already exists in the script (OpenImageDenoise, adaptive 0.06, motion blur 0.35) but was not used for delivery.
- Metal lace-lock roughness is already 0.25; eyelet glare is a lighting/bloom issue, not only roughness.

## The 4 upgrades, exact numbers
1. Geometry/silhouette: Bevel Modifier (Clamp Overlap off) / creased edges on heel spoiler, ankle collar, midsole ridges, lace-lock toggle; Subdivision Surface 2-3 on upper; heel logo as 3D relief or clean 4K normal map (no pixelated macro).
2. Noise/ground: Cycles + OpenImageDenoise, Clamp Indirect 4.0, eyelet roughness ~0.25, shadow-catcher plane or seamless cyclorama with radial gradient (no horizon band, no pixelated shadow edge).
3. Pacing/exploded: trim 15-20 frames off each hold, cut while camera/shoe still drifting; stagger exploded layers 2-3 frames (upper first, midsole follows, outsole drops), Bezier ease-out.
4. Typography: headline -10% size for breathing room, subhead all-caps wide tracking "BLACK / WHITE - $215", SHOP NOW button subtle dark drop shadow.

## Storyboard (one continuous clip, ~28-30s, 720x1280)
1. Hook: dark studio, rim light sweeps, 1991 / first championship line, shoe emerges from haze.
2. Hero orbit: 85-100mm, f/2 DOF, true 3D orbit, foreground dust/parallax.
3. Lace-lock macro: sharp bevels catch light, no blown eyelets.
4. Heel macro: crisp logo relief, perforations readable.
5. Nike Air cushioning: dip/compress shown happening, callout pin.
6. Exploded beat: upper/midsole/outsole stagger apart, each label as its element moves.
7. Reassemble into hero, end card typography per upgrade 4, $215 SHOP NOW.
Music: new track, not reused from v2; SFX synced (whoosh on orbit, pop on callouts, soft thud on reassemble).

## Gate before full render
Render 3 Cycles stills first: hero, heel macro, exploded. User approves look -> full render.
If stills still read capsule/toy, stop and say so plainly; do not deliver another hour-long soft render.
