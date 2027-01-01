"""v2 Scene 6 — Swap the Fuel (284 frames, 11.85 s).
MOTION_PLAN (the only slow scene): 0-3 s the spark plug lifts out
and the ignition box slides off-frame; 3-9 s ONE slow fall
(ram 5.4 -> 2.6 over 6 s, ease-in) while the trapped air glows —
an orange sphere under the ram scales 0.3 -> 1.0; 9-10 s flash,
diesel ignites, ram blasts back up; 10-12.3 s ram rises (ease-out).
Camera: very slow push-in the whole scene. Blender only."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, cyl, dust_keys, dust_puffs, emit_mat, flash_keys,
    flash_obj, machine, make_camera, render_or_stills, render_settings,
    set_keys, setup_world_lights, sink_keys, site,
)
from materials import galvanised_steel, polished_steel  # noqa: E402

FRAMES = 284
OUT = "projects/diesel-pile-hammer/video/scene-06.mp4"
IMPACT = 216  # end of the slow fall

clear()
setup_world_lights()
site()
m = machine()
ram, anvil, pile = m["ram"], m["anvil"], m["pile"]
ram.location = (0, 0, 5.4)  # starts at the top, held while plug lifts

# --- spark plug + ignition box, mounted on the side of the cutaway ---
plug = cyl("spark plug", polished_steel(), 0.12, 1.0, (1.3, 0, 2.2))
ignbox = box("ignition box", galvanised_steel(), 0.8, (2.2, 0, 2.0))

# --- trapped-air glow: outer orange sphere + bright core, under the ram ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 2.0))
glow = bpy.context.active_object
glow.name = "AirGlow"
glow.data.materials.append(emit_mat("GlowMat", (1.0, 0.45, 0.08), 2.5))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(0, 0, 2.0))
core = bpy.context.active_object
core.name = "GlowCore"
core.data.materials.append(emit_mat("GlowCoreMat", (1.0, 0.85, 0.4), 4.0))

flash = flash_obj(loc=(0, 0, 1.9), radius=0.5)
puffs = dust_puffs()

cam, target = make_camera((7, -10.5, 6.8), (0, 0, 3.0))
set_keys(cam, "location", [
    (1, (7, -10.5, 6.8), "EASE_IN_OUT", None),
    (FRAMES, (6.5, -9.8, 6.5), None, None),
])

# --- plug lifts out (0-3 s) and moves aside; ignition box slides off ---
set_keys(plug, "location", [
    (1, (1.3, 0, 2.2), "EASE_OUT", None),
    (72, (1.3, 0, 3.7), None, None),
    (96, (2.3, 0, 3.7), None, None),
    (FRAMES, (2.3, 0, 3.7), None, None),
])
set_keys(ignbox, "location", [
    (1, (2.2, 0, 2.0), "EASE_OUT", None),
    (72, (5.5, 0, 2.0), None, None),
    (FRAMES, (5.5, 0, 2.0), None, None),
])

# --- one slow fall, 3-9 s: ram 5.4 -> 2.6, ease-in (accelerating
# even in slow motion), then blast back up after ignition ---
set_keys(ram, "location", [
    (1, (0, 0, 5.4), None, None),
    (72, (0, 0, 5.4), "EASE_IN", None),
    (IMPACT, (0, 0, 2.6), None, None),
    (240, (0, 0, 2.35), "EASE_OUT", None),   # settles with the sunk anvil
    (FRAMES, (0, 0, 5.15), None, None),      # blast up: top = 2.35 + 2.8
])
sink_keys(anvil, 1.20, (IMPACT,), step=0.25, frames_end=FRAMES)
sink_keys(pile, 3.00, (IMPACT,), step=0.25, frames_end=FRAMES)

# --- air glow grows with the fall, dies at ignition ---
set_keys(glow, "scale", [
    (1, (0.1, 0.1, 0.1), None, None),
    (72, (0.3, 0.3, 0.3), None, None),
    (IMPACT, (1.0, 1.0, 1.0), None, None),
    (IMPACT + 6, (0.1, 0.1, 0.1), None, None),
    (FRAMES, (0.1, 0.1, 0.1), None, None),
])
set_keys(core, "scale", [
    (1, (0.1, 0.1, 0.1), None, None),
    (72, (0.1, 0.1, 0.1), None, None),
    (IMPACT, (0.6, 0.6, 0.6), None, None),
    (IMPACT + 6, (0.1, 0.1, 0.1), None, None),
    (FRAMES, (0.1, 0.1, 0.1), None, None),
])

# --- ignition flash at frame 216: pops to 1.5 in 3 frames ---
flash_keys(flash, [IMPACT], peak=1.5, fade=12)
dust_keys(puffs, [IMPACT])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 72, 150, 216, 284))
print("Scene 6 v2 done")
