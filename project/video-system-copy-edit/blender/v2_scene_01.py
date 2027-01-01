"""v2 Scene 1 — An Ordinary Nail, 100x Bigger (368 frames, 15.35 s).
MOTION_PLAN: hammer taps the nail 3x (1.0/2.0/3.0 s, nail sinks 0.05
per tap), pile scales 0.1 -> 1.0 over 4.0-9.0 s (ease-out), hammer
ends up small beside the giant pile. Camera: close-up, then fast
pull-back during the growth. Blender only, textured diorama."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, cyl, make_camera, render_or_stills, render_settings,
    set_keys, setup_world_lights, site,
)
from materials import galvanised_steel, polished_steel, wood_plank  # noqa: E402

FRAMES = 368
OUT = "projects/diesel-pile-hammer/video/scene-01.mp4"

clear()
setup_world_lights()
site(scaffold=False, barrels=False, planks=False, stones=6, clods=10)

# --- wood block the nail goes into ---
wood = box("wood block", wood_plank(), 0.5, (0, 0, 0.25))
wood.scale = (6, 4, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# wood offcuts nearby
for i, (x, y) in enumerate([(-2.2, 1.6), (2.4, -1.4)]):
    p = box(f"offcut {i+1}", wood_plank(), 0.12, (x, y, 0.12),
            rot=(0, 0, 0.3 * (i + 1)))
    p.scale = (10, 2.5, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# --- nail: polished steel, sticks out of the wood ---
nail = cyl("nail", polished_steel(), 0.05, 0.6, (0, 0, 0.55))

# --- hammer: head + handle, keyed together ---
head = box("hammer head", galvanised_steel(), 0.3, (0, 0, 1.2))
head.scale = (1.7, 1, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
handle = cyl("hammer handle", wood_plank(), 0.06, 1.4, (0.75, 0, 1.2),
             rot=(0, 1.5708, 0))

# --- the steel pile: grows out of the nail spot ---
pile = cyl("steel pile", galvanised_steel(), 0.6, 6, (0, 0, 0.3))
pile.scale = (0.1, 0.1, 0.1)

# --- camera: close-up, then fast pull-back during the growth ---
cam, target = make_camera((3, -4, 2.5), (0, 0, 0.5))
set_keys(cam, "location", [
    (1, (3, -4, 2.5), None, None),
    (96, (3, -4, 2.5), "EASE_IN_OUT", None),
    (216, (9, -12, 8), None, None),
    (FRAMES, (9, -12, 8), None, None),
])
set_keys(target, "location", [
    (1, (0, 0, 0.5), None, None),
    (96, (0, 0, 0.5), "EASE_IN_OUT", None),
    (216, (0, 0, 3.0), None, None),
    (FRAMES, (0, 0, 3.0), None, None),
])

# --- hammer taps at 1.0 / 2.0 / 3.0 s (frames 24 / 48 / 72):
# 5 frames down (ease-in), 5 frames back up (ease-out). ---
tap_keys = [(1, (0, 0, 1.2), None, None)]
for tap in (24, 48, 72):
    tap_keys += [(tap - 5, (0, 0, 1.2), "EASE_IN", None),
                 (tap, (0, 0, 0.62), "EASE_OUT", None),
                 (tap + 5, (0, 0, 1.2), None, None)]
# after the last tap the hammer slides aside to rest on the ground,
# small beside the giant pile.
tap_keys += [(96, (2.0, -1.0, 0.2), None, None),
             (FRAMES, (2.0, -1.0, 0.2), None, None)]
set_keys(head, "location", tap_keys)
handle_keys = [(f, (x + 0.75, y, z), e, i) for f, (x, y, z), e, i in tap_keys]
set_keys(handle, "location", handle_keys)

# --- nail sinks 0.05 per tap ---
set_keys(nail, "location", [
    (1, (0, 0, 0.55), None, "LINEAR"),
    (24, (0, 0, 0.50), None, "LINEAR"),
    (48, (0, 0, 0.45), None, "LINEAR"),
    (72, (0, 0, 0.40), None, "LINEAR"),
    (FRAMES, (0, 0, 0.40), None, "LINEAR"),
])

# --- pile grows 0.1 -> 1.0 over frames 96-216 (4.0-9.0 s), ease-out.
# Location tracks scale so the pile grows UP from the ground, not
# floating at its centre. ---
set_keys(pile, "scale", [
    (1, (0.1, 0.1, 0.1), None, None),
    (96, (0.1, 0.1, 0.1), "EASE_OUT", None),
    (216, (1.0, 1.0, 1.0), None, None),
    (FRAMES, (1.0, 1.0, 1.0), None, None),
])
set_keys(pile, "location", [
    (1, (0, 0, 0.3), None, None),
    (96, (0, 0, 0.3), "EASE_OUT", None),
    (216, (0, 0, 3.0), None, None),
    (FRAMES, (0, 0, 3.0), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 24, 150, 368))
print("Scene 1 v2 done")
