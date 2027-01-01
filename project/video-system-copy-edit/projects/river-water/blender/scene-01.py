"""River Scene 1 — Let it flow. (333 frames, 13.89 s)
Figure digs a gap in the riverbank; water flows down the channel and
spreads across the low fields. Camera: wide side view, slow pull-back.
Blender only, textured diorama."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    box, clear, make_camera, render_or_stills, render_settings,
    set_keys, setup_world_lights,
)
from river_common import (  # noqa: E402
    animate_flow, figure, flow_streaks, ground_and_river, move_figure,
    slope_and_fields, water_mat,
)

FRAMES = 333
OUT = "projects/river-water/video/scene-01.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=True)

# --- water channel from the gap in the bank across the low fields ---
wmat, _ = water_mat("ChannelWater")
channel = box("water channel", wmat, 1.0, (-1.5, 0, 0.32))
channel.scale = (4.2, 0.7, 0.08)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
flow_streaks((-3.2, 0, 0.4), (0.4, 0, 0.4), 4, FRAMES, y=0, size=0.3)

# --- dug gap: two dirt mounds either side of the channel at the bank ---
for i, y in enumerate((-1.3, 1.3)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35,
                                         location=(-3.1, y, 0.35))
    m = bpy.context.active_object
    m.name = f"gap mound {i+1}"
    from diorama import dirt_strong
    m.data.materials.append(dirt_strong())
    m.scale = (1, 1, 0.6)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# --- water spreading over the low fields: grows over the scene ---
spread = box("spreading water", wmat, 1.0, (-0.8, 0, 0.34))
set_keys(spread, "scale", [
    (1, (0.6, 1.2, 0.08), None, None),
    (120, (1.6, 3.0, 0.08), "EASE_IN_OUT", None),
    (FRAMES, (4.0, 8.0, 0.08), None, None),
])

# --- figure digs at the gap: bobs up and down ---
body, helm = figure((-2.6, 1.2, 0.98))
dig = [(1, (-2.6, 1.2, 0.98), None, "LINEAR")]
for k in range(1, 15):
    dig.append((k * 24, (-2.6, 1.2, 0.86 if k % 2 else 0.98), None,
                "LINEAR"))
dig.append((FRAMES, (-2.6, 1.2, 0.98), None, "LINEAR"))
move_figure(body, helm, dig)

# --- river water flows (texture offset) ---
animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: wide side view, slow pull-back ---
# World spans x -9..7.5 (~17 units), so the camera must sit ~20 back.
cam, target = make_camera((3, -20, 7.0), (0, 0, 1.2))
set_keys(cam, "location", [
    (1, (3, -20, 7.0), None, None),
    (FRAMES, (6, -24, 9.0), None, None),
])
set_keys(target, "location", [
    (1, (0, 0, 1.0), None, None),
    (FRAMES, (-0.5, 0, 1.2), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 120, 333))
print("River scene 1 done")
