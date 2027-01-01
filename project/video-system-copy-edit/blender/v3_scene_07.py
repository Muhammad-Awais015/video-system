"""River v3 Scene 7 — THE WATERWHEEL CHAIN PUMP. (468 frames)
Huge wooden waterwheel turns in the stream; bamboo tubes on its rim
lift water into the aqueduct channel flowing to the high field.
Figure watches from the high field. High wide hero shot."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import set_keys  # noqa: E402
from river_common import figure, flow_streaks, rot_keys, streak_mat  # noqa: E402
from river_diorama import aqueduct, waterwheel_v3  # noqa: E402
from river_v3_common import (  # noqa: E402
    bob_figure, camera_v3, render_v3, setup_world,
)

FRAMES = 468
setup_world(FRAMES)

wheel = waterwheel_v3((-5.5, 0, 2.0), radius=2.2)  # returns pivot
rot_keys(wheel, 1, [(1, 0.0, None, "LINEAR"),
                    (FRAMES, 4 * math.pi, None, "LINEAR")])
aqueduct()  # y=1.6, wheel -> high field, water strip inside
flow_streaks((-4.0, 1.6, 3.5), (4.6, 1.6, 3.15), 4, FRAMES,
             y=1.6, size=0.22)

# splash puffs at the wheel base, pulsing
smat = streak_mat("SplashMat")
for i, (dx, dy) in enumerate([(0.7, 0.8), (-0.7, -0.7)]):
    bpy.ops.mesh.primitive_uv_sphere_add(
        radius=0.4, location=(-5.5 + dx, dy, 0.35))
    p = bpy.context.active_object
    p.name = f"wheel splash {i+1}"
    p.data.materials.append(smat)
    keys = [(1, (0.1, 0.1, 0.1), None, "LINEAR")]
    for k in range(1, 12):
        keys.append((k * 40, (1.0, 1.0, 0.7) if k % 2 else (0.1, 0.1, 0.1),
                     None, "LINEAR"))
    keys.append((FRAMES, (0.1, 0.1, 0.1), None, "LINEAR"))
    set_keys(p, "scale", keys)

body, helm = figure((5.5, -1.0, 3.38))
bob_figure(body, helm, 5.5, -1.0, FRAMES, period=48, amp=0.03)

camera_v3(FRAMES, (0, -16, 10), (0.5, -17, 11),
          (-1.5, 0.5, 1.6), (-1.0, 0.5, 1.5))
render_v3(FRAMES, 7)
print("River v3 scene 7 done")
