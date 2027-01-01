"""v2 Scene 4 — Guide It Straight (141 frames, 5.87 s).
MOTION_PLAN: 0-1.5 s the two guide rods slide down into place from
above (one after the other, ease-in); 1.5-6.0 s two blows like
Scene 3, ram exactly vertical, pile sinks 0.25 per blow; the figure
steps 0.5 to the side at ~4.5 s. Camera: close-up on the rods,
slow track down following one fall, then hold. Blender only."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    clear, dust_keys, dust_puffs, flash_keys, flash_obj, machine,
    make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights, sink_keys, site,
)

FRAMES = 141
OUT = "projects/diesel-pile-hammer/video/scene-04.mp4"
IMPACTS = (68, 116)

clear()
setup_world_lights()
s = site()
m = machine()
ram, anvil, pile = m["ram"], m["anvil"], m["pile"]
rodL, rodR = m["rodL"], m["rodR"]
fig, helm = s["figure"], s["helmet"]

flash = flash_obj(loc=(0, 0, 1.9), radius=0.5)
puffs = dust_puffs()

cam, target = make_camera((7, -10.5, 6.8), (0, 0, 3.0))
set_keys(cam, "location", [
    (1, (7, -10.5, 6.8), None, None),
    (62, (7, -10.5, 6.8), "EASE_IN_OUT", None),
    (68, (7, -10.5, 6.4), None, None),       # track down with the fall
    (FRAMES, (6.5, -9.8, 6.5), None, None),
])

# --- rods slide down into place, one after the other (ease-in) ---
set_keys(rodL, "location", [
    (1, (-0.9, 0, 6.0), "EASE_IN", None),
    (18, (-0.9, 0, 3.5), None, None),
    (FRAMES, (-0.9, 0, 3.5), None, None),
])
set_keys(rodR, "location", [
    (1, (0.9, 0, 6.0), None, None),
    (18, (0.9, 0, 6.0), "EASE_IN", None),
    (36, (0.9, 0, 3.5), None, None),
    (FRAMES, (0.9, 0, 3.5), None, None),
])

# --- two blows, ram exactly vertical ---
set_keys(ram, "location", [
    (1, (0, 0, 2.60), None, None),
    (48, (0, 0, 2.60), "EASE_OUT", None),   # B1 rise
    (59, (0, 0, 5.40), None, None),
    (62, (0, 0, 5.40), "EASE_IN", None),    # B1 fall
    (68, (0, 0, 2.35), None, None),         # impact 1
    (96, (0, 0, 2.35), "EASE_OUT", None),   # B2 rise
    (107, (0, 0, 5.15), None, None),
    (110, (0, 0, 5.15), "EASE_IN", None),   # B2 fall
    (116, (0, 0, 2.10), None, None),        # impact 2
    (FRAMES, (0, 0, 2.10), None, None),
])

sink_keys(anvil, 1.20, IMPACTS, step=0.25, frames_end=FRAMES)
sink_keys(pile, 3.00, IMPACTS, step=0.25, frames_end=FRAMES)
flash_keys(flash, IMPACTS)
dust_keys(puffs, IMPACTS)

# --- figure steps 0.5 to the side at ~4.5 s (frame 108) and watches ---
set_keys(fig, "location", [
    (1, (2.4, 2.0, 0.7), None, None),
    (108, (2.4, 2.0, 0.7), "EASE_IN_OUT", None),
    (120, (1.9, 2.0, 0.7), None, None),
    (FRAMES, (1.9, 2.0, 0.7), None, None),
])
set_keys(helm, "location", [
    (1, (2.4, 2.0, 1.35), None, None),
    (108, (2.4, 2.0, 1.35), "EASE_IN_OUT", None),
    (120, (1.9, 2.0, 1.35), None, None),
    (FRAMES, (1.9, 2.0, 1.35), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 36, 68, 141))
print("Scene 4 v2 done")
