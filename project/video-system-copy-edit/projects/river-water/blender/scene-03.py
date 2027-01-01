"""River Scene 3 — A wooden trough. (302 frames, 12.57 s)
A bucket slides up the wooden trough on a rope, tips its water into
the high field, slides back down empty. Figure at the top pulls the
rope. Camera: side view along the trough. Blender only."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.getcwd(), "blender"))
from diorama import (  # noqa: E402
    clear, make_camera, render_or_stills, render_settings, set_keys,
    setup_world_lights,
)
from river_common import (  # noqa: E402
    animate_flow, bucket, figure, ground_and_river, move_figure,
    rope_runs, rot_keys, slope_and_fields, slope_pos, trough,
)

FRAMES = 302
OUT = "projects/river-water/video/scene-03.mp4"

clear()
setup_world_lights()
g = ground_and_river()
slope_and_fields(high=True, low=False)
trough()
rope_runs()

# figure at the top pulls the rope: small steady bob
top = slope_pos(0.98)
body, helm = figure((top[0] + 0.4, 1.0, top[2] + 0.48))
pull = [(1, (top[0] + 0.4, 1.0, top[2] + 0.48), None, "LINEAR")]
for k in range(1, 13):
    pull.append((k * 24, (top[0] + 0.4, 1.0,
                          top[2] + (0.40 if k % 2 else 0.48)), None,
                 "LINEAR"))
pull.append((FRAMES, (top[0] + 0.4, 1.0, top[2] + 0.48), None, "LINEAR"))
move_figure(body, helm, pull)

# bucket: up the trough (1-200), tip (200-225), back down (230-302)
bkt = bucket("bucket")
bkeys = []
for f, t in [(1, 0.05), (200, 0.95), (230, 0.95), (302, 0.05)]:
    x, _, z = slope_pos(t)
    bkeys.append((f, (x, 0, z + 0.55), None, "LINEAR"))
set_keys(bkt, "location", bkeys)
rot_keys(bkt, 1, [
    (1, 0.0, None, "LINEAR"),
    (200, 0.0, None, "LINEAR"),
    (215, 1.1, None, "LINEAR"),
    (225, 1.1, None, "LINEAR"),
    (235, 0.0, None, "LINEAR"),
    (FRAMES, 0.0, None, "LINEAR"),
])

animate_flow(g["water_mapping"], FRAMES, 3.0)

# --- camera: side view along the trough, slow push-in ---
cam, target = make_camera((-1, -19, 6.0), (0.5, 0, 1.8))
set_keys(cam, "location", [
    (1, (-1, -19, 6.0), None, None),
    (FRAMES, (0, -21, 7.0), None, None),
])
set_keys(target, "location", [
    (1, (0.5, 0, 1.8), None, None),
    (FRAMES, (1.5, 0, 2.2), None, None),
])

scene = render_settings(FRAMES, OUT)
render_or_stills(scene, OUT, still_frames=(1, 150, 215, 302))
print("River scene 3 done")
