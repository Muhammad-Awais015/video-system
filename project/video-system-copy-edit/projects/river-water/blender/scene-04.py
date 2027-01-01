"""River Scene 4 — Too heavy. (342 frames, 14.27 s)
Several full buckets creep slowly up the trough together while the
figure strains on the rope at the top. Camera: close-up, then wide.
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
    move_figure, rope_runs, slope_and_fields, slope_pos, trough,
)

FRAMES = 342
OUT = "projects/river-water/video/scene-04.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=False)
trough()
rope_runs()

# three full buckets on the upper rope run, creeping slowly uphill
nx, nz = -math.sin(SLOPE_ANG), math.cos(SLOPE_ANG)
for i, t0 in enumerate((0.15, 0.40, 0.65)):
    b = bucket(f"bucket {i+1}")
    keys = []
    for f, t in [(1, t0), (FRAMES, t0 + 0.20)]:
        x, _, z = slope_pos(t)
        keys.append((f, (x + nx * 0.35, 0, z + nz * 0.35 + 0.3), None,
                     "LINEAR"))
    set_keys(b, "location", keys)

# figure at the top strains: fast small bob, leaning into the rope
top = slope_pos(0.98)
body, helm = figure((top[0] + 0.4, 1.0, top[2] + 0.48))
strain = [(1, (top[0] + 0.4, 1.0, top[2] + 0.48), None, "LINEAR")]
for k in range(1, 23):
    strain.append((k * 15, (top[0] + 0.4, 1.0,
                            top[2] + (0.38 if k % 2 else 0.48)), None,
                   "LINEAR"))
strain.append((FRAMES, (top[0] + 0.4, 1.0, top[2] + 0.48), None, "LINEAR"))
move_figure(body, helm, strain)

animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: close-up on the straining figure and buckets, then wide ---
cam, target = make_camera((3, -12, 5.0), (3.5, 0, 2.8))
set_keys(cam, "location", [
    (1, (3, -12, 5.0), None, None),
    (200, (3, -12, 5.0), "EASE_IN_OUT", None),
    (FRAMES, (0, -21, 7.0), None, None),
])
set_keys(target, "location", [
    (1, (3.5, 0, 2.8), None, None),
    (200, (3.5, 0, 2.8), "EASE_IN_OUT", None),
    (FRAMES, (0.5, 0, 1.8), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 170, 342))
print("River scene 4 done")
