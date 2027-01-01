"""v2 Scene 2 — Drop Something Heavy (139 frames, 5.78 s).
MOTION_PLAN: ONE drop, not a loop. Block lifts slowly 0-2.0 s
(Z 6.9 -> 9.6, ease-out), holds 0.3 s, falls 2.3-2.8 s (ease-in,
gravity), impact at frame 67: flash + dust + pile sinks 0.4 in one
frame and stays down. Then the block winches back up slowly
3.0-5.9 s (linear — the slowness is the point). Camera: side view,
tracks down during the fall. Blender only, textured diorama."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    anvil_iron, box, clear, cyl, dust_keys, dust_puffs, flash_keys,
    flash_obj, make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights, site,
)
from materials import galvanised_steel  # noqa: E402

FRAMES = 139
OUT = "projects/diesel-pile-hammer/video/scene-02.mp4"
IMPACT = 67

clear()
setup_world_lights()
site()

# --- pile only (no anvil/ram yet — the block drops straight on it) ---
pile = cyl("steel pile", galvanised_steel(), 0.6, 6, (0, 0, 3.0))

# --- huge iron block: 1.8 cube, rests on the pile top (Z 6.0 + 0.9) ---
block = box("iron block", anvil_iron(), 1.8, (0, 0, 6.9))

flash = flash_obj(loc=(1.0, 0, 6.0), radius=0.7)
puffs = dust_puffs()

# --- camera: far enough to fit the block's whole travel (Z 6.5-10.5)
# plus the pile. Old (8,-10,6.5) cropped the block at the top. ---
cam, target = make_camera((11, -14, 9.5), (0, 0, 5.0))
set_keys(cam, "location", [
    (1, (11, -14, 9.5), None, None),
    (55, (11, -14, 9.5), "EASE_IN_OUT", None),
    (67, (11, -14, 8.8), None, None),
    (FRAMES, (10.5, -13.4, 9.2), None, None),
])
set_keys(target, "location", [
    (1, (0, 0, 5.0), None, None),
    (55, (0, 0, 5.0), "EASE_IN_OUT", None),
    (67, (0, 0, 4.8), None, None),
    (FRAMES, (0, 0, 4.8), None, None),
])

# --- block: lift (ease-out), hold, fall (ease-in), impact, slow winch ---
set_keys(block, "location", [
    (1, (0, 0, 6.9), "EASE_OUT", None),
    (48, (0, 0, 9.6), None, None),
    (55, (0, 0, 9.6), "EASE_IN", None),
    (IMPACT, (0, 0, 6.5), None, None),
    (72, (0, 0, 6.5), None, "LINEAR"),
    (FRAMES, (0, 0, 9.6), None, "LINEAR"),
])
# --- pile sinks 0.4 in one frame at impact, stays down ---
set_keys(pile, "location", [
    (1, (0, 0, 3.0), None, "LINEAR"),
    (IMPACT - 1, (0, 0, 3.0), None, "LINEAR"),
    (IMPACT, (0, 0, 2.6), None, "LINEAR"),
    (FRAMES, (0, 0, 2.6), None, "LINEAR"),
])

flash_keys(flash, [IMPACT], peak=1.2)
dust_keys(puffs, [IMPACT])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 48, 67, 139))
print("Scene 2 v2 done")
