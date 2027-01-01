"""v2 Scene 7 — The Cycle, and the Title (314 frames, 13.08 s).
MOTION_PLAN: 0-6 s one slow cycle (drop 1.5 s, compress 1.5 s,
inject 1 s, ignite flash, rise 2 s); 6-11 s three fast cycles
(1.5 s each), pile sinking 0.25 per cycle — total sink 1.0, the
pile visibly disappearing into the ground; 11-13 s camera pulls
back to the wide hero shot, ram rests. Blender only."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, cyl, dust_keys, dust_puffs, emit_mat, flash_keys,
    flash_obj, machine, make_camera, render_or_stills, render_settings,
    set_keys, setup_world_lights, sink_keys, site,
)
from materials import galvanised_steel  # noqa: E402

FRAMES = 314
OUT = "projects/diesel-pile-hammer/video/scene-07.mp4"
# impacts: slow-cycle drop (36), then 3 fast cycles (176, 216, 256)
IMPACTS = (36, 176, 216, 256)

clear()
setup_world_lights()
site()
m = machine()
ram, anvil, pile = m["ram"], m["anvil"], m["pile"]
ram.location = (0, 0, 5.4)  # starts at the top

# --- injector nozzle slides in for the inject beat, then back out ---
nozzle = cyl("injector", galvanised_steel(), 0.1, 1.2, (1.6, 0, 2.0),
             rot=(0, 1.5708, 0))
# --- compression glow under the ram (slow cycle only) ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 2.0))
glow = bpy.context.active_object
glow.name = "AirGlow"
glow.data.materials.append(emit_mat("GlowMat", (1.0, 0.45, 0.08), 2.5))

flash = flash_obj(loc=(0, 0, 1.9), radius=0.5)
puffs = dust_puffs()

cam, target = make_camera((7, -10.5, 6.8), (0, 0, 3.0))
set_keys(cam, "location", [
    (1, (7, -10.5, 6.8), None, None),
    (264, (7, -10.5, 6.8), "EASE_IN_OUT", None),
    (FRAMES, (8, -11, 6.5), None, None),    # pull back to wide hero shot
])
set_keys(target, "location", [
    (1, (0, 0, 3.0), None, None),
    (264, (0, 0, 3.0), "EASE_IN_OUT", None),
    (FRAMES, (0, 0, 2.5), None, None),
])

# --- slow cycle: drop (1-36, ease-in), compress (36-72), inject
# (72-96, nozzle in), ignite (96, flash), rise (96-144, ease-out) ---
set_keys(ram, "location", [
    (1, (0, 0, 5.4), "EASE_IN", None),       # drop
    (36, (0, 0, 2.6), None, None),           # strike 1
    (72, (0, 0, 2.35), None, None),          # compress (sinks with anvil)
    (96, (0, 0, 2.35), "EASE_OUT", None),    # ignite -> rise
    (144, (0, 0, 5.15), None, None),         # top = rest 2.35 + 2.8
    # fast cycle 1: hold, fall 164-176, impact 176 -> rest 2.10
    (164, (0, 0, 5.15), "EASE_IN", None),
    (176, (0, 0, 2.10), None, None),
    # fast cycle 2: rise 184-204 to top 4.90, fall 204-216 -> rest 1.85
    (184, (0, 0, 2.10), "EASE_OUT", None),
    (204, (0, 0, 4.90), "EASE_IN", None),
    (216, (0, 0, 1.85), None, None),
    # fast cycle 3: rise 224-244 to top 4.65, fall 244-256 -> rest 1.60
    (224, (0, 0, 1.85), "EASE_OUT", None),
    (244, (0, 0, 4.65), "EASE_IN", None),
    (256, (0, 0, 1.60), None, None),
    (FRAMES, (0, 0, 1.60), None, None),
])

set_keys(nozzle, "location", [
    (1, (1.6, 0, 2.0), None, None),
    (72, (1.6, 0, 2.0), "EASE_IN_OUT", None),
    (96, (0.8, 0, 2.0), None, None),
    (110, (0.8, 0, 2.0), "EASE_IN_OUT", None),
    (130, (1.6, 0, 2.0), None, None),
    (FRAMES, (1.6, 0, 2.0), None, None),
])

set_keys(glow, "scale", [
    (1, (0.1, 0.1, 0.1), None, None),
    (36, (0.3, 0.3, 0.3), None, None),
    (72, (0.7, 0.7, 0.7), None, None),
    (96, (0.1, 0.1, 0.1), None, None),
    (FRAMES, (0.1, 0.1, 0.1), None, None),
])

sink_keys(anvil, 1.20, IMPACTS, step=0.25, frames_end=FRAMES)
sink_keys(pile, 3.00, IMPACTS, step=0.25, frames_end=FRAMES)
flash_keys(flash, IMPACTS)
dust_keys(puffs, IMPACTS)

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 36, 96, 176, 256, 314))
print("Scene 7 v2 done")
