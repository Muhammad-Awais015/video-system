"""v2 Scene 3 — Blast It Up From Inside (246 frames, 10.23 s).
MOTION_PLAN: split 0-2.5 s (ram 1.8 -> 2.6), then 3 blows only,
each tied to a word — B1 ~3.5 s, B2 ~6.5 s, B3 ~9.0 s. Rise =
BEZIER + EASE_OUT, fall = BEZIER + EASE_IN, 2-frame impact hold,
flash + dust + pile/anvil sink 0.25 per blow (total 0.75).
Camera pulled back so ram travel (Z 1.85-6.0) + pile top (Z 6.0)
stay in frame, slow push-in over the scene.
Fixes vs scene3_textured.py: stronger dirt, thicker/darker rods,
brace connected at both ends, pile depth 6 (top in frame), lighter
anvil, rust that shows, dust on impact."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    clear, dust_keys, dust_puffs, flash_keys, flash_obj, machine,
    make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights, sink_keys, site,
)

FRAMES = 246
OUT = "projects/diesel-pile-hammer/video/scene-03.mp4"
IMPACTS = (81, 140, 200)

clear()
setup_world_lights()
site()
m = machine()
ram, anvil, pile = m["ram"], m["anvil"], m["pile"]

flash = flash_obj(loc=(0, 0, 1.9), radius=0.5)
puffs = dust_puffs()

# --- camera: pulled back AND raised so ram travel (Z 1.85-6.0) +
# pile top (Z 6.0) stay in frame. Old (5.5,-8,4.2) sat below the
# pile top and cropped both ram and pile. Slow push-in. ---
cam, target = make_camera((7, -10.5, 6.8), (0, 0, 3.0))
set_keys(cam, "location", [
    (1, (7, -10.5, 6.8), "EASE_IN_OUT", None),
    (FRAMES, (6.5, -9.8, 6.5), None, None),
])

# --- ram: split, then 3 blows. Rest sinks 0.25 per blow:
# 2.60 -> 2.35 -> 2.10 -> 1.85. Ram top = rest + 2.8. ---
set_keys(ram, "location", [
    (1, (0, 0, 1.80), "EASE_OUT", None),    # split: block opens up
    (60, (0, 0, 2.60), None, None),
    (61, (0, 0, 2.60), "EASE_OUT", None),   # B1 rise
    (72, (0, 0, 5.40), None, None),
    (75, (0, 0, 5.40), "EASE_IN", None),    # B1 fall
    (81, (0, 0, 2.35), None, None),         # impact 1
    (84, (0, 0, 2.35), None, None),
    (120, (0, 0, 2.35), "EASE_OUT", None),  # B2 rise
    (131, (0, 0, 5.15), None, None),
    (134, (0, 0, 5.15), "EASE_IN", None),   # B2 fall
    (140, (0, 0, 2.10), None, None),        # impact 2
    (180, (0, 0, 2.10), "EASE_OUT", None),  # B3 rise
    (191, (0, 0, 4.90), None, None),
    (194, (0, 0, 4.90), "EASE_IN", None),   # B3 fall
    (200, (0, 0, 1.85), None, None),        # impact 3
    (FRAMES, (0, 0, 1.85), None, None),
])

# --- anvil + pile sink 0.25 per blow, in one frame, never back up ---
sink_keys(anvil, 1.20, IMPACTS, step=0.25, frames_end=FRAMES)
sink_keys(pile, 3.00, IMPACTS, step=0.25, frames_end=FRAMES)

flash_keys(flash, IMPACTS, peak=1.3)
dust_keys(puffs, IMPACTS)

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 72, 81, 85, 140, 246))
print("Scene 3 v2 done")
