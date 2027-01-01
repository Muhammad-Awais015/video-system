"""River Scene 5 — Wheels from wells. (335 frames, 13.96 s)
Two wooden pulley wheels (top of embankment + near the river) turn,
rope runs over them, buckets rise — then one bulky bucket wedges and
sticks in the trough. Camera: wide, then close-up on the jammed bucket.
Blender only."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    clear, make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights,
)
from river_common import (  # noqa: E402
    SLOPE_ANG, animate_flow, bucket, figure, ground_and_river,
    pulley, rope_runs, rot_keys, slope_and_fields, slope_pos, trough,
)

FRAMES = 335
OUT = "projects/river-water/video/scene-05.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=False)
trough()
rope_runs()

# pulley wheels: large at the top, small near the river; both turn
top_wheel = pulley((4.6, 0, 3.6), 0.9, "top pulley")
low_wheel = pulley((-3.5, 0, 1.2), 0.6, "low pulley")
rot_keys(top_wheel, 1, [(1, 0.0, None, "LINEAR"),
                        (FRAMES, -3 * math.pi, None, "LINEAR")])
rot_keys(low_wheel, 1, [(1, 0.0, None, "LINEAR"),
                        (FRAMES, -3 * math.pi, None, "LINEAR")])

# buckets on the upper run; the third wedges and sticks at frame ~250
nx, nz = -math.sin(SLOPE_ANG), math.cos(SLOPE_ANG)
jam_pos = None
for i, t0 in enumerate((0.10, 0.35, 0.60)):
    b = bucket(f"bucket {i+1}")
    if i < 2:
        keys = []
        for f, t in [(1, t0), (FRAMES, t0 + 0.25)]:
            x, _, z = slope_pos(t)
            keys.append((f, (x + nx * 0.35, 0, z + nz * 0.35 + 0.3), None,
                         "LINEAR"))
        set_keys(b, "location", keys)
    else:
        # rises to t=0.78 by frame 250, then jams: stops + shakes
        keys = []
        for f, t in [(1, t0), (250, 0.78)]:
            x, _, z = slope_pos(t)
            keys.append((f, (x + nx * 0.35, 0, z + nz * 0.35 + 0.3), None,
                         "LINEAR"))
        jx, _, jz = slope_pos(0.78)
        jam_pos = (jx + nx * 0.35, 0, jz + nz * 0.35 + 0.3)
        for f, dx in [(260, 0.06), (270, -0.06), (280, 0.06),
                      (290, -0.06), (335, 0.0)]:
            keys.append((f, (jam_pos[0] + dx, 0, jam_pos[2]), None,
                         "LINEAR"))
        set_keys(b, "location", keys)

# figure at the top watches the wheels
top = slope_pos(0.98)
body, helm = figure((top[0] + 0.6, 1.2, top[2] + 0.48))
from river_common import move_figure
move_figure(body, helm, [
    (1, (top[0] + 0.6, 1.2, top[2] + 0.48), None, "LINEAR"),
    (FRAMES, (top[0] + 0.6, 1.2, top[2] + 0.48), None, "LINEAR"),
])

animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: wide view of both wheels, then close-up on the jam ---
cam, target = make_camera((0, -20, 6.0), (0.5, 0, 2.0))
set_keys(cam, "location", [
    (1, (0, -20, 6.0), None, None),
    (220, (0, -20, 6.0), "EASE_IN_OUT", None),
    (FRAMES, (2.0, -14, 5.0), None, None),
])
set_keys(target, "location", [
    (1, (0.5, 0, 2.0), None, None),
    (220, (0.5, 0, 2.0), "EASE_IN_OUT", None),
    (FRAMES, (jam_pos[0], 0, jam_pos[2]), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 200, 300, 335))
print("River scene 5 done")
