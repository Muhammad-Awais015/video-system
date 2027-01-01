"""River Scene 7 — THE WATERWHEEL CHAIN PUMP. (468 frames, 19.49 s)
A huge wooden waterwheel turns continuously in the stream, bamboo
tubes angled around its rim lift water into a channel that runs to
the fields. Figure watches from the high field. Camera: wide hero
shot, then slow pull-back to the fields. Blender only."""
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
    animate_flow, figure, flow_streaks, ground_and_river,
    move_figure, rot_keys, slope_and_fields, streak_mat, water_mat,
    waterwheel,
)

FRAMES = 468
OUT = "projects/river-water/video/scene-07.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=True)

# huge waterwheel in the middle of the stream, turning continuously
wheel = waterwheel((-5.5, 0, 2.2), radius=2.2)
rot_keys(wheel, 1, [(1, 0.0, None, "LINEAR"),
                    (FRAMES, -4 * math.pi, None, "LINEAR")])

# splash puffs at the wheel base: pulse every ~40 frames
smat = streak_mat("SplashMat")
for i, (dx, dy) in enumerate([(0.6, 0.8), (-0.6, -0.7)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4,
                                         location=(-5.5 + dx, dy, 0.4))
    p = bpy.context.active_object
    p.name = f"wheel splash {i+1}"
    p.data.materials.append(smat)
    keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
    for k in range(1, 12):
        f = k * 40
        keys.append((f, (1.0, 1.0, 0.7) if k % 2 else (0.1, 0.1, 0.1),
                     None, "LINEAR"))
    keys.append((FRAMES, (0.1, 0.1, 0.1), None, "LINEAR"))
    set_keys(p, "scale", keys)

# water channel beside the wheel, running up to the high field:
# follows the slope (z 0.6 at x=-4.2 -> z 3.1 at x=4.6), so it sits
# ON the slope instead of floating above it.
wmat, _ = water_mat("WheelChannelWater")
chan = box("wheel channel", wmat, 1.0, (0.2, 1.4, 1.85),
           rot=(0, -0.277, 0))
chan.scale = (8.8, 0.7, 0.08)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
flow_streaks((-4.0, 1.4, 0.75), (4.4, 1.4, 3.15), 4, FRAMES, y=1.4,
             size=0.3)

# figure watches from the high field
body, helm = figure((5.5, -1.0, 3.23))
move_figure(body, helm, [
    (1, (5.5, -1.0, 3.23), None, "LINEAR"),
    (FRAMES, (5.5, -1.0, 3.23), None, "LINEAR"),
])

animate_flow(g["water_mapping"], FRAMES, 4.0)

# --- camera: wide hero shot of the wheel, slow pull-back to fields ---
cam, target = make_camera((-2, -20, 6.0), (-2.0, 0, 2.0))
set_keys(cam, "location", [
    (1, (-2, -20, 6.0), None, None),
    (FRAMES, (0, -24, 8.0), None, None),
])
set_keys(target, "location", [
    (1, (-2.0, 0, 2.0), None, None),
    (FRAMES, (0, 0, 1.8), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 150, 300, 468))
print("River scene 7 done")
